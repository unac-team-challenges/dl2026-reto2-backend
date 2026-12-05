from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import obtener_datos
from app.dominio import consulta
from app.dominio.datos import Datos
from app.errores import RESPUESTAS_ERROR
from app.schemas.consultas import ResultadoHistoria

router = APIRouter(tags=["consultas"])


@router.get(
    "/historia/{perfil}",
    response_model=ResultadoHistoria,
    operation_id="obtener_historia",
    summary="Historia mensual de un perfil",
    responses=RESPUESTAS_ERROR,
)
def obtener_historia(perfil: str, d: Annotated[Datos, Depends(obtener_datos)]) -> ResultadoHistoria:
    """Tasa real del perfil en cada mes de entrenamiento."""
    return consulta.consultar_historia(d, perfil)
