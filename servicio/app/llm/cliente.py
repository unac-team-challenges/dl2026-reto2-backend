"""Clientes del LLM local: Protocol, doble para pruebas y Ollama vía `langchain-ollama`.

`ErrorLLM` es la señal única de «el modelo no respondió»: el orquestador la espera y cae a las palabras
clave (clasificar) o a la plantilla (redactar). Solo una salida inválida del modelo (valor fuera del enum,
capacidad fuera de 0–1) es `fuera_de_alcance`.

Según la documentación oficial de `langchain-ollama` 1.2.0: `ChatOllama(model, base_url, temperature,
reasoning, num_predict, client_kwargs)` y `with_structured_output(schema, method="json_schema")`, que
devuelve una instancia del esquema pydantic (o lanza si la salida no lo cumple).
"""

import contextlib
import http.client
import json
import logging
import threading
from typing import Annotated, Any, Protocol, runtime_checkable
from urllib.parse import urlsplit

from langchain_core.exceptions import OutputParserException
from langchain_ollama import ChatOllama
from pydantic import BaseModel, BeforeValidator, Field, ValidationError

from app.chat.intenciones import ClasificacionIntencion, Intencion
from app.llm.prompts import PROMPT_CLASIFICADOR, PROMPT_REDACTOR, mensaje_redactor

log = logging.getLogger(__name__)

# El modelo no necesita más para clasificar o redactar; también acota tokens y tiempo en una laptop modesta.
MAX_MENSAJE = 500
SONDEO_SEGUNDOS = 1.5  # tope TOTAL de `disponible()`
MAX_RESULTADO = 4000  # caracteres del resultado formateado que ve el redactor
MAX_SALIDA = 1500  # caracteres de texto que se aceptan del redactor
# Tokens que puede generar el modelo: la clasificación es un JSON corto y la redacción, una a tres frases.
NUM_PREDICT_CLASIFICAR = 150
NUM_PREDICT_REDACTAR = 200
_MAX_CUERPO_TAGS = 1_048_576


class ErrorLLM(Exception):
    """El modelo no respondió (red, Ollama caído, modelo ausente, respuesta que no es texto)."""


__all__ = [
    "MAX_MENSAJE",
    "MAX_RESULTADO",
    "MAX_SALIDA",
    "ClasificacionIntencion",
    "ClienteFalso",
    "ClienteLLM",
    "ClienteOllama",
    "ErrorLLM",
]

_FUERA = ClasificacionIntencion(intencion=Intencion.fuera_de_alcance)


@runtime_checkable
class ClienteLLM(Protocol):
    def clasificar(self, mensaje: str) -> ClasificacionIntencion:
        """Intención y parámetros. Salida inválida del modelo: `fuera_de_alcance`. Si el modelo no
        responde lanza `ErrorLLM` (el orquestador usa las palabras clave)."""
        ...

    def redactar(self, mensaje: str, resultado_formateado: str) -> str:
        """Texto en español del resultado ya formateado; «» si el modelo devolvió vacío (el orquestador
        lo trata como fallo). Si el modelo no responde lanza `ErrorLLM` (el llamador usa la plantilla)."""
        ...

    def disponible(self) -> bool:
        """¿Responde el modelo? Nunca lanza."""
        ...


class ClienteFalso:
    """Doble configurable para pruebas: devuelve lo que se le diga y guarda lo que recibe.

    `falla` es la excepción que lanzan `clasificar` y `redactar`; pasa `ErrorLLM(...)`, que es la señal que
    el orquestador espera cuando el modelo no responde.
    """

    def __init__(
        self,
        clasificacion: ClasificacionIntencion = _FUERA,
        texto: str = "",
        disponible: bool = True,
        falla: ErrorLLM | None = None,
    ) -> None:
        self.clasificacion = clasificacion
        self.texto = texto
        self._disponible = disponible
        self.falla = falla
        self.mensajes: list[str] = []
        self.redacciones: list[tuple[str, str]] = []

    def clasificar(self, mensaje: str) -> ClasificacionIntencion:
        self.mensajes.append(mensaje)
        if self.falla:
            raise self.falla
        return self.clasificacion

    def redactar(self, mensaje: str, resultado_formateado: str) -> str:
        self.redacciones.append((mensaje, resultado_formateado))
        if self.falla:
            raise self.falla
        return self.texto

    def disponible(self) -> bool:
        return self._disponible


def _perfil_normalizado(v: Any) -> Any:
    """«  p16 » -> «P16»; vacío -> `None`; otros tipos tal cual (los rechaza la validación)."""
    if isinstance(v, str):
        return v.strip().upper() or None
    return v


class _Salida(BaseModel):
    """Esquema de la salida estructurada; `intencion` es el enum cerrado y los rangos se validan."""

    intencion: Intencion = Field(description="Intención de la pregunta.")
    capacidad: float | None = Field(
        default=None, ge=0, le=1, description="Fracción entre 0 y 1; «25 %» es 0.25."
    )
    perfil: Annotated[str | None, BeforeValidator(_perfil_normalizado)] = Field(
        default=None, pattern=r"^P\d{2}$", description="Perfil, «P» y dos dígitos, por ejemplo P16."
    )
    escenario: str | None = Field(default=None, description="Identificador del escenario, por ejemplo 06.")


def _tiene_modelo(cuerpo: Any, modelo: str) -> bool:
    """¿Lista `/api/tags` el modelo? Sin etiqueta, Ollama lo guarda como `:latest`."""
    buscado = modelo if ":" in modelo else f"{modelo}:latest"
    modelos = cuerpo.get("models") if isinstance(cuerpo, dict) else None
    return isinstance(modelos, list) and any(
        isinstance(m, dict) and buscado in (m.get("name"), m.get("model")) for m in modelos
    )


def _sondear(url: str, modelo: str, resultado: list[bool]) -> None:
    """GET `/api/tags` sin seguir redirecciones; `True` si es 200 y el modelo está descargado."""
    partes = urlsplit(url)
    if partes.scheme not in ("http", "https") or not partes.hostname:
        return
    clase = http.client.HTTPSConnection if partes.scheme == "https" else http.client.HTTPConnection
    conexion = clase(partes.hostname, partes.port, timeout=SONDEO_SEGUNDOS)
    try:
        conexion.request("GET", f"{partes.path.rstrip('/')}/api/tags")
        respuesta = conexion.getresponse()
        if respuesta.status != 200:
            return
        cuerpo = json.loads(respuesta.read(_MAX_CUERPO_TAGS))
        resultado.append(_tiene_modelo(cuerpo, modelo))
    finally:
        conexion.close()


class ClienteOllama:
    """`ChatOllama` con salida estructurada para clasificar y texto libre para redactar.

    Cada modelo se construye en su primer uso (el constructor nunca lanza): un fallo de construcción
    sale como `ErrorLLM` al clasificar o redactar, y `disponible()` no lo toca. Clasificar y redactar
    usan modelos distintos para tener plazo (`timeout` de httpx: espera máxima de cada lectura) y tope de
    tokens (`num_predict`) propios.
    """

    def __init__(
        self, modelo: str, url: str, *, timeout_clasificar: float = 15.0, timeout_redactar: float = 30.0
    ) -> None:
        self._modelo = modelo
        self._url = url
        self._timeout_clasificar = timeout_clasificar
        self._timeout_redactar = timeout_redactar
        self._clasificador: Any = None
        self._redactor: Any = None

    def _chat(self, timeout: float, num_predict: int) -> Any:
        # reasoning=False: sin «pensar» (Qwen3), que en 0.6B solo suma segundos.
        return ChatOllama(
            model=self._modelo,
            base_url=self._url,
            temperature=0,
            reasoning=False,
            num_predict=num_predict,
            client_kwargs={"timeout": timeout},
        )

    def clasificar(self, mensaje: str) -> ClasificacionIntencion:
        try:
            if self._clasificador is None:
                self._clasificador = self._chat(
                    self._timeout_clasificar, NUM_PREDICT_CLASIFICAR
                ).with_structured_output(_Salida, method="json_schema")
            crudo = self._clasificador.invoke(
                [("system", PROMPT_CLASIFICADOR), ("human", mensaje[:MAX_MENSAJE])]
            )
            salida = _Salida.model_validate(crudo)  # instancia o dict; valor inválido lanza
        except (OutputParserException, ValidationError) as e:  # el modelo respondió algo inválido
            log.warning("clasificación con salida inválida: %s", type(e).__name__)
            return _FUERA
        except Exception as e:  # red, Ollama caído, modelo ausente: lo decide el orquestador
            log.warning("clasificación con LLM fallida: %s", type(e).__name__)
            raise ErrorLLM(type(e).__name__) from e
        parametros: dict[str, str | float] = {}
        if salida.capacidad is not None:
            parametros["capacidad"] = salida.capacidad
        if salida.perfil:
            parametros["perfil"] = salida.perfil
        if escenario := (salida.escenario or "").strip():
            parametros["escenario"] = escenario
        return ClasificacionIntencion(intencion=salida.intencion, parametros=parametros)

    def redactar(self, mensaje: str, resultado_formateado: str) -> str:
        """Texto acotado a `MAX_SALIDA`; «» si el modelo devolvió vacío. Cualquier fallo es `ErrorLLM`."""
        try:
            if self._redactor is None:
                self._redactor = self._chat(self._timeout_redactar, NUM_PREDICT_REDACTAR)
            respuesta = self._redactor.invoke(
                [
                    ("system", PROMPT_REDACTOR),
                    (
                        "human",
                        mensaje_redactor(mensaje[:MAX_MENSAJE], resultado_formateado[:MAX_RESULTADO]),
                    ),
                ]
            )
            if not isinstance(respuesta.content, str):
                raise TypeError("El modelo no devolvió texto.")
        except Exception as e:
            log.warning("redacción con LLM fallida: %s", type(e).__name__)
            raise ErrorLLM(type(e).__name__) from e
        return respuesta.content.strip()[:MAX_SALIDA]

    def disponible(self) -> bool:
        """¿Responde Ollama y tiene el modelo configurado descargado?

        Sondea `GET /api/tags` con tope total de `SONDEO_SEGUNDOS` (hilo con plazo); nunca lanza.
        """
        resultado: list[bool] = []

        def sondear() -> None:
            with contextlib.suppress(Exception):  # cualquier fallo es «no disponible»
                _sondear(self._url, self._modelo, resultado)

        hilo = threading.Thread(target=sondear, daemon=True)
        hilo.start()
        hilo.join(SONDEO_SEGUNDOS)
        return not hilo.is_alive() and resultado == [True]
