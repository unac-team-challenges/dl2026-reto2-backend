from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field

from app.api.deps import obtener_cliente_llm, obtener_datos
from app.errores import DatosNoDisponibles
from app.llm.cliente import ClienteLLM

router = APIRouter(tags=["salud"])


class RespuestaSalud(BaseModel):
    """Estado del servicio; nunca falla aunque falten los datos o el modelo."""

    servicio: str = Field(description="`ok` mientras el servicio responde.")
    datos: bool = Field(description="`true` si `datos.json` está cargado y es válido.")
    ollama: bool = Field(description="`true` si Ollama responde y tiene descargado el modelo configurado.")

    model_config = {"json_schema_extra": {"examples": [{"servicio": "ok", "datos": True, "ollama": False}]}}


@router.get(
    "/salud",
    response_model=RespuestaSalud,
    operation_id="obtener_salud",
    summary="Estado del servicio",
)
def obtener_salud(
    request: Request, cliente: Annotated[ClienteLLM, Depends(obtener_cliente_llm)]
) -> RespuestaSalud:
    """Siempre responde, aunque falten los datos u Ollama esté apagado.

    `datos`: `datos.json` está cargado y es válido. `ollama`: Ollama responde y tiene descargado el modelo
    configurado (se sondea con un tope de 1,5 s); si es `false`, el chat responde igual, por palabras clave
    y plantilla.
    """
    try:
        obtener_datos(request)
        datos = True
    except DatosNoDisponibles:
        datos = False
    try:
        ollama = cliente.disponible() is True
    except Exception:  # el contrato dice que no lanza; si lo hace, Ollama no está disponible
        ollama = False
    return RespuestaSalud(servicio="ok", datos=datos, ollama=ollama)
