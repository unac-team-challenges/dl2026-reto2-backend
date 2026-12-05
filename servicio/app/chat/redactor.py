"""Entrada del redactor y salvaguardas de su salida.

El LLM solo ve la pregunta (≤ 500 caracteres) y el resultado ya formateado por la plantilla de la
intención («25 %», «tasa 41,2 %»): ni `datos.json`, ni el historial. Su texto se descarta si falla, viene
vacío, es desmesurado o trae marcado o enlaces; el orquestador además lo pasa por el candado de cifras.
"""

import logging

from pydantic import BaseModel

from app.chat.intenciones import PLANTILLAS, Intencion
from app.llm.cliente import ClienteLLM, ErrorLLM

log = logging.getLogger(__name__)

# Una a tres frases cortas: más que esto no es una respuesta del modelo sino un desvío.
MAX_RESPUESTA = 600
# El frontend muestra texto plano: nada que parezca HTML, Markdown o un enlace.
_PROHIBIDO = ("<", "http", "[", "]", "`")


def formatear(intencion: Intencion, resultado: BaseModel | list[BaseModel]) -> str:
    """Resultado ya formateado para personas: lo que ve el redactor y lo que sale si cae a plantilla."""
    return PLANTILLAS[intencion](resultado)


def redactar(
    cliente: ClienteLLM, mensaje: str, intencion: Intencion, resultado: BaseModel | list[BaseModel]
) -> str | None:
    """Texto del LLM, o `None` (usar la plantilla) si lanzó, vino vacío, demasiado largo o con marcado."""
    try:
        texto = cliente.redactar(mensaje, formatear(intencion, resultado))
    except ErrorLLM:  # Ollama caído, sin modelo o sin respuesta a tiempo
        log.warning("el LLM no respondió al redactar: se usa la plantilla")
        return None
    except Exception as e:  # último recurso; solo el tipo, nunca el texto de la excepción
        log.error("error inesperado del LLM al redactar: %s", type(e).__name__)
        return None
    if not isinstance(texto, str):
        return None
    texto = texto.strip()
    if not 0 < len(texto) <= MAX_RESPUESTA or any(p in texto.casefold() for p in _PROHIBIDO):
        return None
    return texto
