"""Orquestador del chat: clasifica, valida en código, consulta, redacta y verifica.

El LLM solo propone una intención y parámetros; todo lo demás se decide aquí (reglas de alcance del
diseño): intención en lista cerrada, capacidad finita en 0–1, perfil y escenario existentes en `datos.json`.
Capacidad o escenario que el mensaje no dice salen de `controles`; si el mensaje los dice y no valen, o
aún faltan, hay una frase de aclaración fija. Un perfil solo vale si el mensaje lo nombra. Toda cifra
sale de `dominio/consulta.py` y el texto del LLM pasa por `verificar`; si falla, plantilla. El historial no
participa: no decide cifras. Ninguna frase fija repite texto de la persona.
"""

import logging
import math
import re
import threading
from typing import Any

from pydantic import BaseModel

from app.chat import redactor
from app.chat.candado import verificar
from app.chat.intenciones import (
    FRASE_AYUDA,
    FRASE_FUERA_DE_ALCANCE,
    Intencion,
)
from app.chat.palabras_clave import clasificar_por_palabras
from app.dominio import consulta
from app.dominio.datos import Datos
from app.errores import ErrorDeDominio
from app.llm.cliente import ClienteLLM, ErrorLLM
from app.schemas.chat import PeticionChat, RespuestaChat

log = logging.getLogger(__name__)

FRASE_ACLARAR_CAPACIDAD = (
    "¿Con qué capacidad quieres el plan? Dime un porcentaje de clientes entre 0 y 100 %, por ejemplo "
    "«plan al 25 %»."
)
FRASE_ACLARAR_PERFIL = "¿De qué perfil hablas? Dime uno de la lista, por ejemplo P16."
FRASE_ESCENARIO_DESCONOCIDO = (
    "No conozco ese escenario. Pregunta «compara escenarios» para ver los disponibles."
)
FRASE_ERROR_DATOS = "No pude consultar los datos con esos parámetros. Prueba con otra pregunta."


# «25 %», «250 por ciento»: el mensaje dijo una capacidad, aunque el clasificador no la haya aceptado.
_DICE_PORCENTAJE = re.compile(r"\d\s*(?:%|por\s*ciento)", re.IGNORECASE)
_PERFIL_DICHO = re.compile(r"\bp(?:erfil\s*)?0*(\d{1,2})\b", re.IGNORECASE)


class PuertaLLM:
    """Cuántas peticiones usan el LLM a la vez. No bloquea: sin turno libre, la petición responde por
    palabras clave y plantilla en vez de esperar (ni ocupar otro hilo) a un modelo lento."""

    def __init__(self, concurrencia: int = 2) -> None:
        self._turnos = threading.BoundedSemaphore(concurrencia)

    def tomar(self) -> bool:
        return self._turnos.acquire(blocking=False)

    def soltar(self) -> None:
        self._turnos.release()


class _Aclarar(Exception):
    """Falta o sobra un parámetro: se responde con esta frase fija."""

    def __init__(self, frase: str):
        super().__init__(frase)
        self.frase = frase


def _disponible(cliente: ClienteLLM) -> bool:
    try:
        return bool(cliente.disponible())
    except Exception as e:  # el contrato dice que no lanza; si lo hace, sin LLM
        log.error("disponible() del LLM lanzó: %s", type(e).__name__)
        return False


def _clasificar(mensaje: str, cliente: ClienteLLM | None) -> tuple[Intencion, dict[str, Any], bool]:
    """(intención, parámetros, ¿sigue valiendo el LLM?). Sin LLM o si falla, palabras clave y sin LLM.

    Solo se registra el tipo de la excepción, nunca su texto (podría repetir el mensaje).
    """
    llm_ok = cliente is not None
    clasificacion: Any = None
    if cliente is not None:
        try:
            clasificacion = cliente.clasificar(mensaje)
        except ErrorLLM:  # Ollama caído, sin modelo o sin respuesta a tiempo
            log.warning("el LLM no respondió al clasificar: se usan las palabras clave")
            llm_ok = False
        except Exception as e:  # último recurso: un cliente que rompe su contrato
            log.error("error inesperado del LLM al clasificar: %s", type(e).__name__)
            llm_ok = False
    if not llm_ok:
        clasificacion = clasificar_por_palabras(mensaje)
    try:
        intencion = Intencion(clasificacion.intencion)
    except ValueError:
        return Intencion.fuera_de_alcance, {}, llm_ok
    parametros = clasificacion.parametros
    return intencion, dict(parametros) if isinstance(parametros, dict) else {}, llm_ok


def _capacidad(parametros: dict[str, Any], peticion: PeticionChat) -> float:
    """Fracción 0–1. Los controles solo cuentan si el mensaje no dijo capacidad: si la dijo y no vale
    (25, «250 %», `True`, texto), se pide aclarar en vez de usar otra en silencio."""
    crudo = parametros.get("capacidad")
    if crudo is None and not _DICE_PORCENTAJE.search(peticion.mensaje) and peticion.controles:
        crudo = peticion.controles.capacidad
    if crudo is None or isinstance(crudo, bool) or not isinstance(crudo, int | float | str):
        raise _Aclarar(FRASE_ACLARAR_CAPACIDAD)
    try:
        valor = float(crudo)
    except (ValueError, OverflowError):
        raise _Aclarar(FRASE_ACLARAR_CAPACIDAD) from None
    if not (math.isfinite(valor) and 0 <= valor <= 1):
        raise _Aclarar(FRASE_ACLARAR_CAPACIDAD)
    return valor + 0.0  # -0.0 -> 0.0


def _perfil(parametros: dict[str, Any], mensaje: str, datos: Datos) -> str:
    """Perfil existente y dicho en el mensaje («P16», «p16», «p3», «perfil 3»): el LLM a veces inventa uno."""
    perfil = str(parametros.get("perfil") or "").strip().upper()
    dichos = {f"P{int(n):02d}" for n in _PERFIL_DICHO.findall(mensaje)}
    if perfil not in dichos or perfil not in datos.perfiles:
        raise _Aclarar(FRASE_ACLARAR_PERFIL)
    return perfil


def _escenario(parametros: dict[str, Any], peticion: PeticionChat, datos: Datos) -> str | None:
    """Id real del escenario: lo dicho en el mensaje, o el de los controles, o `None` (el por defecto).

    «06» se traduce al id real: tal cual, `envio-06` o el que termine en `-06`.
    """
    dicho = str(parametros.get("escenario") or "").strip().casefold()
    if not dicho and peticion.controles and peticion.controles.escenario:
        dicho = peticion.controles.escenario.strip().casefold()
    if not dicho:
        return None
    if dicho.isdigit():
        dicho = dicho.zfill(2)
    ids = {k.casefold(): k for k in datos.escenarios}
    for candidato in (dicho, f"envio-{dicho}"):
        if candidato in ids:
            return ids[candidato]
    sufijos = [k for c, k in ids.items() if c.endswith(f"-{dicho}")]
    if len(sufijos) == 1:
        return sufijos[0]
    raise _Aclarar(FRASE_ESCENARIO_DESCONOCIDO)


def _consultar(
    intencion: Intencion, parametros: dict[str, Any], peticion: PeticionChat, datos: Datos
) -> BaseModel | list[BaseModel]:
    match intencion:
        case Intencion.plan:
            capacidad = _capacidad(parametros, peticion)
            return consulta.consultar_plan(datos, capacidad, _escenario(parametros, peticion, datos))
        case Intencion.perfil:
            perfil = _perfil(parametros, peticion.mensaje, datos)
            return consulta.consultar_perfil(datos, perfil, _escenario(parametros, peticion, datos))
        case Intencion.historia:
            return consulta.consultar_historia(datos, _perfil(parametros, peticion.mensaje, datos))
        case Intencion.escenarios:
            return consulta.consultar_escenarios(datos)
        case _:
            return consulta.consultar_evidencia(datos)


def _como_dict(resultado: BaseModel | list[BaseModel]) -> dict[str, Any]:
    if isinstance(resultado, list):
        return {"escenarios": [r.model_dump(mode="json") for r in resultado]}
    return resultado.model_dump(mode="json")


def _fija(frase: str, intencion: Intencion) -> RespuestaChat:
    return RespuestaChat(respuesta=frase, intencion=intencion, fuente="plantilla", resultado=None)


def responder(
    peticion: PeticionChat, datos: Datos, cliente: ClienteLLM, puerta: PuertaLLM | None = None
) -> RespuestaChat:
    """Respuesta del chat. Nunca lanza por datos, parámetros malos o un LLM caído: frase fija o plantilla.

    `puerta` acota las llamadas simultáneas al LLM (la app comparte una); sin turno, no se usa el LLM.
    """
    puerta = puerta or PuertaLLM()
    if not puerta.tomar():
        return _responder(peticion, datos, None)
    try:
        return _responder(peticion, datos, cliente if _disponible(cliente) else None)
    finally:
        puerta.soltar()


def _responder(peticion: PeticionChat, datos: Datos, cliente: ClienteLLM | None) -> RespuestaChat:
    intencion, parametros, usar_llm = _clasificar(peticion.mensaje, cliente)
    if intencion is Intencion.ayuda:
        return _fija(FRASE_AYUDA, intencion)
    if intencion is Intencion.fuera_de_alcance:
        return _fija(FRASE_FUERA_DE_ALCANCE, intencion)
    try:
        resultado = _consultar(intencion, parametros, peticion, datos)
    except _Aclarar as a:
        return _fija(a.frase, intencion)
    except ErrorDeDominio:
        return _fija(FRASE_ERROR_DATOS, intencion)
    texto = None
    if usar_llm and cliente is not None:
        texto = redactor.redactar(cliente, peticion.mensaje, intencion, resultado)
    fuente = "llm"
    if texto is None or not verificar(texto, resultado):
        texto, fuente = redactor.formatear(intencion, resultado), "plantilla"
    return RespuestaChat(respuesta=texto, intencion=intencion, fuente=fuente, resultado=_como_dict(resultado))
