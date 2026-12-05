"""Clientes del LLM local: Protocol, doble para pruebas y Ollama vía `langchain-ollama`.

Según la documentación oficial de `langchain-ollama` 1.2.0: `ChatOllama(model, base_url, temperature,
reasoning, client_kwargs)` y `with_structured_output(schema, method="json_schema")`, que devuelve una
instancia del esquema pydantic (o lanza si la salida no lo cumple).
"""

import logging
import urllib.error
import urllib.request
from typing import Protocol, runtime_checkable

from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

from app.chat.intenciones import ClasificacionIntencion, Intencion
from app.llm.prompts import PROMPT_CLASIFICADOR, PROMPT_REDACTOR, mensaje_redactor

log = logging.getLogger(__name__)

# El modelo no necesita más para clasificar o redactar; también acota tokens y tiempo en una laptop modesta.
MAX_MENSAJE = 500
SONDEO_SEGUNDOS = 1.5

__all__ = ["ClasificacionIntencion", "ClienteFalso", "ClienteLLM", "ClienteOllama", "MAX_MENSAJE"]

_FUERA = ClasificacionIntencion(intencion=Intencion.fuera_de_alcance)


@runtime_checkable
class ClienteLLM(Protocol):
    def clasificar(self, mensaje: str) -> ClasificacionIntencion:
        """Intención y parámetros. Nunca lanza: ante cualquier fallo, `fuera_de_alcance`."""
        ...

    def redactar(self, mensaje: str, resultado_formateado: str) -> str:
        """Texto en español del resultado ya formateado. Puede lanzar: el llamador usa la plantilla."""
        ...

    def disponible(self) -> bool:
        """¿Responde el modelo? Nunca lanza."""
        ...


class ClienteFalso:
    """Doble configurable para pruebas: devuelve lo que se le diga y guarda lo que recibe."""

    def __init__(
        self,
        clasificacion: ClasificacionIntencion = _FUERA,
        texto: str = "",
        disponible: bool = True,
        falla: Exception | None = None,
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


class _Salida(BaseModel):
    """Esquema de la salida estructurada; `intencion` es el enum cerrado."""

    intencion: Intencion = Field(description="Intención de la pregunta.")
    capacidad: float | None = Field(default=None, description="Fracción entre 0 y 1; «25 %» es 0.25.")
    perfil: str | None = Field(default=None, description="Perfil, por ejemplo P16.")
    escenario: str | None = Field(default=None, description="Identificador del escenario, por ejemplo 06.")


class ClienteOllama:
    """`ChatOllama` con salida estructurada para clasificar y texto libre para redactar."""

    def __init__(self, modelo: str, url: str, *, timeout: float = 60.0) -> None:
        self._url = url
        # reasoning=False: sin «pensar» (Qwen3), que en 0.6B solo suma segundos.
        self._llm = ChatOllama(
            model=modelo, base_url=url, temperature=0, reasoning=False, client_kwargs={"timeout": timeout}
        )
        self._clasificador = self._llm.with_structured_output(_Salida, method="json_schema")

    def clasificar(self, mensaje: str) -> ClasificacionIntencion:
        try:
            crudo = self._clasificador.invoke(
                [("system", PROMPT_CLASIFICADOR), ("human", mensaje[:MAX_MENSAJE])]
            )
            salida = _Salida.model_validate(crudo)  # instancia o dict; valor inválido lanza
        except Exception as e:  # cualquier fallo del modelo es «fuera de alcance»
            log.warning("clasificación con LLM fallida: %s", type(e).__name__)
            return _FUERA
        parametros: dict[str, str | float] = {}
        if salida.capacidad is not None:
            parametros["capacidad"] = salida.capacidad
        if perfil := (salida.perfil or "").strip().upper():
            parametros["perfil"] = perfil
        if escenario := (salida.escenario or "").strip():
            parametros["escenario"] = escenario
        return ClasificacionIntencion(intencion=salida.intencion, parametros=parametros)

    def redactar(self, mensaje: str, resultado_formateado: str) -> str:
        respuesta = self._llm.invoke(
            [
                ("system", PROMPT_REDACTOR),
                ("human", mensaje_redactor(mensaje[:MAX_MENSAJE], resultado_formateado)),
            ]
        )
        if not isinstance(respuesta.content, str):
            raise TypeError("El modelo no devolvió texto.")
        return respuesta.content.strip()

    def disponible(self) -> bool:
        """Sondea `GET /api/tags` con timeout corto; cualquier fallo es `False`."""
        if not self._url.startswith(("http://", "https://")):
            return False
        try:
            with urllib.request.urlopen(f"{self._url.rstrip('/')}/api/tags", timeout=SONDEO_SEGUNDOS) as r:
                return r.status == 200
        except (OSError, ValueError, urllib.error.URLError):
            return False
