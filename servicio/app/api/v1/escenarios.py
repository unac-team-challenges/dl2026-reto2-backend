from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import obtener_datos
from app.dominio import consulta
from app.dominio.datos import Datos
from app.errores import RESPUESTAS_ERROR
from app.schemas.consultas import ResultadoEscenario

router = APIRouter(tags=["consultas"])


@router.get(
    "/escenarios",
    response_model=list[ResultadoEscenario],
    operation_id="listar_escenarios",
    summary="Escenarios disponibles",
    responses=RESPUESTAS_ERROR,
)
def listar_escenarios(d: Annotated[Datos, Depends(obtener_datos)]) -> list[ResultadoEscenario]:
    """Escenarios con su error público y privado, ordenados del menor al mayor error privado."""
    return consulta.consultar_escenarios(d)
