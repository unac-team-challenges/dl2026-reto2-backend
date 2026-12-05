"""Consultas por intención sobre `datos.json`, sin LLM ni E/S: de aquí sale toda cifra mostrada."""

import math

from app.dominio.calculo import plan, tasas
from app.dominio.datos import Datos
from app.errores import DatosNoDisponibles, NoEncontrado, ParametroInvalido
from app.schemas.consultas import (
    FilaPlan,
    ResultadoEscenario,
    ResultadoEvidencia,
    ResultadoHistoria,
    ResultadoPerfil,
    ResultadoPlan,
)

DECIMALES = 4


def _escenario(d: Datos, clave: str | None) -> tuple[str, list[float]]:
    clave = clave or d.por_defecto
    e = d.escenarios.get(clave)
    if e is None:
        raise NoEncontrado(f"El escenario {clave} no existe.")
    try:
        return clave, tasas(d.formas[e.forma], d.clientes, e.nivel, e.gamma)
    except ValueError:
        raise DatosNoDisponibles("Los datos cargados no permiten calcular el plan.") from None


def _indice(d: Datos, perfil: str) -> int:
    try:
        return d.perfiles.index(perfil)
    except ValueError:
        raise NoEncontrado(f"El perfil {perfil} no existe.") from None


def consultar_plan(d: Datos, capacidad: float, escenario: str | None) -> ResultadoPlan:
    """A quién llamar primero con `capacidad` (fracción de clientes, 0–1, como en el frontend)."""
    if not isinstance(capacidad, int | float) or not math.isfinite(capacidad) or not 0 <= capacidad <= 1:
        raise ParametroInvalido("La capacidad debe ser una fracción entre 0 y 1.")
    clave, t = _escenario(d, escenario)
    p = plan(t, d.clientes, capacidad)
    filas = [
        FilaPlan(
            paso=k + 1,
            perfil=d.perfiles[i],
            parte=round(parte, DECIMALES),
            tasa=round(t[i], DECIMALES),
            clientes_a_llamar=round(parte * d.clientes[i]),
        )
        for k, (i, parte) in enumerate(zip(p.perfiles, p.partes, strict=True))
    ]
    return ResultadoPlan(
        escenario=clave,
        capacidad=capacidad,
        captado=round(p.captado, DECIMALES),
        llamados=round(p.llamados, DECIMALES),
        no_molestados=round(p.no_molestados, 1),
        filas=filas,
    )


def consultar_perfil(d: Datos, perfil: str, escenario: str | None) -> ResultadoPerfil:
    i = _indice(d, perfil)
    clave, t = _escenario(d, escenario)
    orden = sorted(range(len(t)), key=lambda j: (-t[j], j))
    forma = d.formas[d.escenarios[clave].forma][i]
    return ResultadoPerfil(
        perfil=perfil,
        escenario=clave,
        tasa=round(t[i], DECIMALES),
        posicion=orden.index(i) + 1,
        total_perfiles=len(t),
        clientes=d.clientes[i],
        forma=round(forma, DECIMALES),
        historia={mes: v[i] for mes, v in sorted(d.historia.items())},
    )


def consultar_escenarios(d: Datos) -> list[ResultadoEscenario]:
    """Escenarios ordenados por error privado, de menor a mayor."""
    filas = [ResultadoEscenario(id=k, **e.model_dump()) for k, e in d.escenarios.items()]
    return sorted(filas, key=lambda e: (e.mae_privado, e.id))


def consultar_historia(d: Datos, perfil: str) -> ResultadoHistoria:
    i = _indice(d, perfil)
    return ResultadoHistoria(perfil=perfil, meses={mes: v[i] for mes, v in sorted(d.historia.items())})


def consultar_evidencia(d: Datos) -> ResultadoEvidencia:
    e = d.evidencia
    return ResultadoEvidencia(
        capacidad=e.capacidad, meses=e.meses, prediccion=e.prediccion,
        regla=e.regla, linea_base=e.linea_base, kaggle=d.kaggle,
    )
