"""Intenciones cerradas del chat, su clasificación y las plantillas fijas (respaldo sin LLM).

Las plantillas son la única fuente de texto cuando no hay LLM o el candado rechaza su redacción: solo
formatean cifras que ya están en el resultado, sin derivar ni inventar nada. En el dominio la capacidad,
la tasa y lo captado son fracciones 0–1; para personas se muestran como porcentaje («25 %»), con coma
decimal y sin «,0» sobrante.
"""

from collections.abc import Callable
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.consultas import (
    ResultadoEscenario,
    ResultadoEvidencia,
    ResultadoHistoria,
    ResultadoPerfil,
    ResultadoPlan,
)

FILAS_PLAN = 3
FILAS_ESCENARIOS = 5


class Intencion(StrEnum):
    """Lista cerrada: cualquier otra cosa es `fuera_de_alcance`. `exportar` queda fuera en P1."""

    plan = "plan"
    perfil = "perfil"
    escenarios = "escenarios"
    historia = "historia"
    evidencia = "evidencia"
    ayuda = "ayuda"
    fuera_de_alcance = "fuera_de_alcance"


class ClasificacionIntencion(BaseModel):
    """Salida del clasificador (LLM o palabras clave).

    `parametros` puede traer `capacidad` (fracción 0–1), `perfil` («P16») y `escenario`; todavía sin validar
    contra `datos.json`: eso lo hace el orquestador.
    """

    intencion: Intencion
    parametros: dict[str, str | float] = Field(default_factory=dict)


def _num(x: float, decimales: int) -> str:
    texto = f"{x:.{decimales}f}"
    if "." in texto:
        texto = texto.rstrip("0").rstrip(".")
    return texto.replace(".", ",")


def _pct(fraccion: float) -> str:
    return f"{_num(fraccion * 100, 1)} %"


def _plan(r: ResultadoPlan) -> str:
    llamados = [f for f in r.filas if f.clientes_a_llamar > 0][:FILAS_PLAN]
    primeros = "; ".join(
        f"{f.perfil} (tasa {_pct(f.tasa)}, {f.clientes_a_llamar} clientes)" for f in llamados
    )
    texto = (
        f"Con una capacidad de {_pct(r.capacidad)} (escenario {r.escenario}) llamas al {_pct(r.llamados)} "
        f"de los clientes y se espera captar el {_pct(r.captado)} de la demanda. "
        f"Se evita molestar a {_num(r.no_molestados, 1)} clientes sin interés esperado."
    )
    return f"{texto} Llama primero a: {primeros}." if primeros else texto


def _perfil(r: ResultadoPerfil) -> str:
    return (
        f"{r.perfil} está en el lugar {r.posicion} de {r.total_perfiles} al ordenar por tasa esperada "
        f"(escenario {r.escenario}): tasa de {_pct(r.tasa)}, con {r.clientes} clientes."
    )


def _escenarios(rs: list[ResultadoEscenario]) -> str:
    filas = "; ".join(
        f"{e.id}: {e.nombre} (error privado {_num(e.mae_privado, 4)})" for e in rs[:FILAS_ESCENARIOS]
    )
    return f"Escenarios ordenados por error privado, de menor a mayor: {filas}."


def _historia(r: ResultadoHistoria) -> str:
    meses = ", ".join(f"{mes}: {_pct(v)}" for mes, v in sorted(r.meses.items()))
    return f"Tasa real de {r.perfil} por mes de entrenamiento. {meses}."


def _evidencia(r: ResultadoEvidencia) -> str:
    meses = "; ".join(
        f"{mes}: el modelo capta {_pct(m.modelo)} y el orden perfecto {_pct(m.perfecto)} "
        f"(Spearman {_num(m.spearman, 3)})"
        for mes, m in sorted(r.meses.items())
    )
    return (
        f"Llamando a una capacidad de {_pct(r.capacidad)}, por mes de prueba, {meses}. "
        f"En Kaggle (privado) el mejor puntaje fue {_num(r.kaggle.privado_primero, 4)} y el corte "
        f"de clasificación {_num(r.kaggle.privado_decimo, 4)}."
    )


FRASE_FUERA_DE_ALCANCE = (
    "No puedo responder eso. Puedo ayudarte con: el plan de llamadas según tu capacidad, un perfil, "
    "la comparación de escenarios, la historia de un perfil por mes y la evidencia del modelo."
)

FRASE_AYUDA = (
    "Puedes preguntarme, por ejemplo: «plan al 25 %», «¿por qué P16 está primero?», «compara escenarios», "
    "«historia de P03» o «¿qué tan bien lo hace el modelo?»."
)

# Cada plantilla recibe el `Resultado*` de su consulta (`escenarios`: la lista). Ayuda y fuera de alcance
# no usan resultado.
PLANTILLAS: dict[Intencion, Callable[[Any], str]] = {
    Intencion.plan: _plan,
    Intencion.perfil: _perfil,
    Intencion.escenarios: _escenarios,
    Intencion.historia: _historia,
    Intencion.evidencia: _evidencia,
    Intencion.ayuda: lambda _resultado: FRASE_AYUDA,
    Intencion.fuera_de_alcance: lambda _resultado: FRASE_FUERA_DE_ALCANCE,
}
