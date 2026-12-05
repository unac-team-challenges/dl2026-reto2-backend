from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import obtener_datos
from app.dominio import consulta
from app.dominio.datos import Datos
from app.errores import RESPUESTAS_ERROR
from app.schemas.consultas import ResultadoEvidencia

router = APIRouter(tags=["consultas"])


@router.get(
    "/evidencia",
    response_model=ResultadoEvidencia,
    operation_id="obtener_evidencia",
    summary="Evidencia de validación",
    responses=RESPUESTAS_ERROR,
)
def obtener_evidencia(d: Annotated[Datos, Depends(obtener_datos)]) -> ResultadoEvidencia:
    """Resultados de la validación por mes, la regla de decisión y la línea base."""
    return consulta.consultar_evidencia(d)
