from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import Escenario, obtener_datos
from app.dominio import consulta
from app.dominio.datos import Datos
from app.errores import RESPUESTAS_ERROR
from app.schemas.consultas import ResultadoPerfil

router = APIRouter(tags=["consultas"])


@router.get(
    "/perfiles/{perfil}",
    response_model=ResultadoPerfil,
    operation_id="obtener_perfil",
    summary="Detalle de un perfil",
    responses=RESPUESTAS_ERROR,
)
def obtener_perfil(
    perfil: str,
    d: Annotated[Datos, Depends(obtener_datos)],
    escenario: Escenario = None,
) -> ResultadoPerfil:
    """Tasa esperada, posición en el plan, clientes e historia mensual de un perfil (p. ej. P16)."""
    return consulta.consultar_perfil(d, perfil, escenario)
