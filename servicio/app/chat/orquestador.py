"""Orquestador del chat: clasifica, valida en código, consulta, redacta y verifica.

El LLM solo propone una intención y parámetros; todo lo demás se decide aquí (reglas de alcance del
diseño): intención en lista cerrada, capacidad finita en 0–1, perfil y escenario existentes en `datos.json`.
Parámetros que faltan salen de `controles` y, si aún faltan, hay una frase de aclaración fija. Toda cifra
sale de `dominio/consulta.py` y el texto del LLM pasa por `verificar`; si falla, plantilla. El historial no
participa: no decide cifras. Ninguna frase fija repite texto de la persona.
"""

import logging
import math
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
from app.llm.cliente import ClienteLLM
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


class _Aclarar(Exception):
    """Falta o sobra un parámetro: se responde con esta frase fija."""

    def __init__(self, frase: str):
        super().__init__(frase)
        self.frase = frase


def _clasificar(mensaje: str, cliente: ClienteLLM) -> tuple[Intencion, dict[str, Any], bool]:
    """(intención, parámetros, ¿sigue valiendo el LLM?). Si el LLM lanza, palabras clave y sin LLM."""
    try:
        clasificacion: Any = cliente.clasificar(mensaje)
        llm_ok = True
    except Exception as e:
        log.warning("clasificación con LLM fallida: %s", type(e).__name__)  # solo el tipo
        clasificacion, llm_ok = clasificar_por_palabras(mensaje), False
    try:
        intencion = Intencion(clasificacion.intencion)
    except ValueError:
        return Intencion.fuera_de_alcance, {}, llm_ok
    parametros = clasificacion.parametros
    return intencion, dict(parametros) if isinstance(parametros, dict) else {}, llm_ok


def _capacidad(parametros: dict[str, Any], peticion: PeticionChat) -> float:
    """Fracción 0–1 del mensaje; un valor inválido (p. ej. 25) no se acepta ni se «arregla»."""
    for crudo in (parametros.get("capacidad"), peticion.controles and peticion.controles.capacidad):
        if isinstance(crudo, bool) or crudo is None:
            continue
        try:
            valor = float(crudo)
        except (TypeError, ValueError, OverflowError):
            continue
        if math.isfinite(valor) and 0 <= valor <= 1:
            return valor
    raise _Aclarar(FRASE_ACLARAR_CAPACIDAD)


def _perfil(parametros: dict[str, Any], datos: Datos) -> str:
    perfil = str(parametros.get("perfil") or "").strip().upper()
    if perfil not in datos.perfiles:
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
            perfil = _perfil(parametros, datos)
            return consulta.consultar_perfil(datos, perfil, _escenario(parametros, peticion, datos))
        case Intencion.historia:
            return consulta.consultar_historia(datos, _perfil(parametros, datos))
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


def responder(peticion: PeticionChat, datos: Datos, cliente: ClienteLLM) -> RespuestaChat:
    """Respuesta del chat. Nunca lanza por datos o parámetros malos: devuelve una frase fija."""
    try:
        usar_llm = bool(cliente.disponible())
    except Exception:
        usar_llm = False
    if usar_llm:
        intencion, parametros, usar_llm = _clasificar(peticion.mensaje, cliente)
    else:
        clasificacion = clasificar_por_palabras(peticion.mensaje)
        intencion, parametros = clasificacion.intencion, dict(clasificacion.parametros)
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
    texto = redactor.redactar(cliente, peticion.mensaje, intencion, resultado) if usar_llm else None
    fuente = "llm"
    if texto is None or not verificar(texto, resultado):
        texto, fuente = redactor.formatear(intencion, resultado), "plantilla"
    return RespuestaChat(
        respuesta=texto, intencion=intencion, fuente=fuente, resultado=_como_dict(resultado)
    )
