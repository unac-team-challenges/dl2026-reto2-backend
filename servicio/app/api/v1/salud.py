from fastapi import APIRouter, Request
from pydantic import BaseModel

from app.api.deps import obtener_datos
from app.errores import DatosNoDisponibles

router = APIRouter(tags=["salud"])


class RespuestaSalud(BaseModel):
    servicio: str
    datos: bool
    ollama: bool

    model_config = {"json_schema_extra": {"examples": [{"servicio": "ok", "datos": True, "ollama": False}]}}


@router.get(
    "/salud",
    response_model=RespuestaSalud,
    operation_id="obtener_salud",
    summary="Estado del servicio",
)
def obtener_salud(request: Request) -> RespuestaSalud:
    """Siempre responde: no falla si faltan los datos o Ollama está apagado. `ollama` se conecta después."""
    try:
        obtener_datos(request)
        datos = True
    except DatosNoDisponibles:
        datos = False
    return RespuestaSalud(servicio="ok", datos=datos, ollama=False)
