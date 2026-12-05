"""Esquemas de `POST /api/v1/chat`."""

from typing import Any, Literal

from pydantic import BaseModel, Field, StrictFloat, field_validator

from app.chat.intenciones import Intencion

MAX_MENSAJE = 500
MAX_TURNOS = 4


class Turno(BaseModel):
    rol: Literal["usuario", "asistente"]
    texto: str = Field(max_length=MAX_MENSAJE)


class Controles(BaseModel):
    """Valores de los controles de la pantalla; se usan si el mensaje no dice capacidad o escenario."""

    # Estricto: `true` o `"0.5"` son 422 (no 1.0 ni 0.5); los enteros 0 y 1 sí valen.
    capacidad: StrictFloat | None = Field(
        default=None, ge=0, le=1, description="Fracción de clientes que se puede llamar, de 0 a 1."
    )
    escenario: str | None = Field(
        default=None,
        max_length=50,
        description="Escenario elegido. Acepta el número («06») o el id real («envio-06»).",
    )


class PeticionChat(BaseModel):
    mensaje: str = Field(min_length=1, max_length=MAX_MENSAJE, description="Pregunta de la persona.")
    historial: list[Turno] = Field(
        default_factory=list,
        max_length=MAX_TURNOS,
        description="Últimos turnos. Se acepta y valida pero hoy no se usa: nunca decide una cifra.",
    )
    controles: Controles | None = None

    @field_validator("mensaje")
    @classmethod
    def _no_solo_espacios(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("El mensaje no puede estar vacío.")
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "mensaje": "¿A quién llamo primero con el 25 %?",
                    "historial": [{"rol": "usuario", "texto": "hola"}],
                    "controles": {"capacidad": 0.25, "escenario": "envio-06"},
                }
            ]
        }
    }


class RespuestaChat(BaseModel):
    respuesta: str = Field(
        description="Texto para la persona, en español. El frontend debe mostrarlo como texto plano, nunca "
        "como HTML ni Markdown."
    )
    intencion: Intencion
    fuente: Literal["llm", "plantilla"] = Field(
        description="`llm` si el texto lo redactó el modelo y pasó el candado de cifras; si no, `plantilla`."
    )
    resultado: dict[str, Any] | None = Field(
        default=None, description="Resultado de la consulta que respalda las cifras; `null` sin consulta."
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    # Lo que da `consulta.consultar_plan` y su plantilla (cifras inventadas pero coherentes).
                    "respuesta": "Con una capacidad de 25 % (escenario envio-06) llamas al 25 % de los "
                    "clientes y se espera captar el 49,1 % de la demanda. Se evita molestar a 521,6 clientes "
                    "sin interés esperado. Llama primero a: P16 (tasa 41 %, 120 clientes); P07 (tasa 33 %, "
                    "80 clientes).",
                    "intencion": "plan",
                    "fuente": "plantilla",
                    "resultado": {
                        "escenario": "envio-06",
                        "capacidad": 0.25,
                        "captado": 0.4909,
                        "llamados": 0.25,
                        "no_molestados": 521.6,
                        "filas": [
                            {
                                "paso": 1,
                                "perfil": "P16",
                                "parte": 1.0,
                                "tasa": 0.41,
                                "clientes_a_llamar": 120,
                            },
                            {"paso": 2, "perfil": "P07", "parte": 0.5, "tasa": 0.33, "clientes_a_llamar": 80},
                            {"paso": 3, "perfil": "P03", "parte": 0.0, "tasa": 0.1, "clientes_a_llamar": 0},
                        ],
                    },
                }
            ]
        }
    }
