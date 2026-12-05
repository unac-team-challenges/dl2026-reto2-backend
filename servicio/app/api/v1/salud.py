from fastapi import APIRouter
from pydantic import BaseModel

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
def obtener_salud() -> RespuestaSalud:
    """Siempre responde: no falla si faltan los datos o Ollama está apagado."""
    return RespuestaSalud(servicio="ok", datos=False, ollama=False)
