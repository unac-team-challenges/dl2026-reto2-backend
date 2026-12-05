from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import Escenario, obtener_datos
from app.dominio import consulta
from app.dominio.datos import Datos
from app.errores import RESPUESTAS_ERROR
from app.schemas.consultas import ResultadoPlan

router = APIRouter(tags=["consultas"])


@router.get(
    "/plan",
    response_model=ResultadoPlan,
    operation_id="obtener_plan",
    summary="Plan de llamadas",
    responses=RESPUESTAS_ERROR,
)
def obtener_plan(
    d: Annotated[Datos, Depends(obtener_datos)],
    capacidad: Annotated[
        float, Query(description="Fracción de clientes que se puede llamar, de 0 a 1 (no un porcentaje).")
    ],
    escenario: Escenario = None,
) -> ResultadoPlan:
    """A quién llamar primero con la capacidad dada, ordenado por tasa de interés esperada."""
    return consulta.consultar_plan(d, capacidad, escenario)
