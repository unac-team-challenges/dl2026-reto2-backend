from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import obtener_cliente_llm, obtener_datos, obtener_puerta_llm
from app.chat.orquestador import PuertaLLM, responder
from app.dominio.datos import Datos
from app.errores import RESPUESTAS_ERROR
from app.llm.cliente import ClienteLLM
from app.schemas.chat import PeticionChat, RespuestaChat

router = APIRouter(tags=["chat"])

_RESPUESTAS = {
    422: {
        **RESPUESTAS_ERROR[422],
        "description": (
            "Mensaje vacío o de más de 500 caracteres, historial de más de 4 turnos o controles inválidos."
        ),
    },
    503: RESPUESTAS_ERROR[503],
}


@router.post(
    "/chat",
    response_model=RespuestaChat,
    operation_id="enviar_chat",
    summary="Preguntar al asistente",
    responses=_RESPUESTAS,
)
def enviar_chat(
    peticion: PeticionChat,
    d: Annotated[Datos, Depends(obtener_datos)],
    cliente: Annotated[ClienteLLM, Depends(obtener_cliente_llm)],
    puerta: Annotated[PuertaLLM, Depends(obtener_puerta_llm)],
) -> RespuestaChat:
    """Responde una pregunta sobre el plan de llamadas con cifras que salen solo de `datos.json`.

        Un modelo local clasifica la pregunta y redacta; el código valida los parámetros, hace la consulta y
        verifica que cada cifra del texto esté en el resultado. Si el modelo no está, falla o inventa una
        cifra, la respuesta es una plantilla fija (`fuente: "plantilla"`). Fuera de alcance o sin parámetros
        suficientes, responde una frase fija con código 200. Si ya hay demasiadas preguntas usando el modelo,
    responde sin él. `historial` se acepta y valida pero hoy no se usa. `respuesta` es texto plano.
    """
    return responder(peticion, d, cliente, puerta)
