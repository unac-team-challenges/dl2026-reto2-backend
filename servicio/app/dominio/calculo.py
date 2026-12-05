"""Cálculo del plan de llamadas: mismas fórmulas que `frontend/src/nucleo.ts`."""

import math
from collections.abc import Sequence

from pydantic import BaseModel


class Plan(BaseModel):
    """El plan en columnas: la posición k es el paso k + 1 (de mayor a menor tasa)."""

    perfiles: list[int]
    partes: list[float]
    acum_clientes: list[float]
    acum_demanda: list[float]
    demanda: float
    captado: float
    llamados: float
    no_molestados: float


def _exigir_mismo_largo(a: Sequence[float], b: Sequence[float], que: str) -> None:
    if len(a) != len(b):
        raise ValueError(f"{que} deben tener un valor por perfil ({len(a)} frente a {len(b)}).")


def _acotar(x: float, bajo: float = 0.0, alto: float = 1.0) -> float:
    return min(alto, max(bajo, x))


def tasas(forma: Sequence[float], clientes: Sequence[int], nivel: float, gamma: float) -> list[float]:
    """Tasa por perfil: `nivel · forma^γ`, con media 1 ponderada por clientes y recortada a [0, 1]."""
    _exigir_mismo_largo(forma, clientes, "forma y clientes")
    if not all(math.isfinite(v) for v in (nivel, gamma, *forma)):
        raise ValueError("Nivel, γ y forma deben ser números finitos.")
    total = sum(clientes)
    try:
        x = [f**gamma for f in forma]
        if not total > 0 or any(isinstance(v, complex) for v in x):
            raise ValueError
        media = sum(v * c for v, c in zip(x, clientes, strict=True)) / total
        if not media > 0:
            raise ValueError
        t = [_acotar(nivel * v / media) for v in x]
    except (ValueError, OverflowError, ZeroDivisionError, TypeError):
        raise ValueError("No hay clientes con forma positiva: no se puede calcular la tasa.") from None
    if not all(math.isfinite(v) for v in t):
        raise ValueError("No hay clientes con forma positiva: no se puede calcular la tasa.")
    return t


def plan(tasas: Sequence[float], clientes: Sequence[int], capacidad: float) -> Plan:
    """A quién llamar primero si se puede llamar a la fracción `capacidad` (0–1) de los clientes."""
    _exigir_mismo_largo(tasas, clientes, "tasas y clientes")
    if not all(math.isfinite(v) for v in tasas) or not math.isfinite(capacidad):
        raise ValueError("Las tasas y la capacidad deben ser números finitos.")
    try:
        return _plan(tasas, clientes, capacidad)
    except OverflowError:
        raise ValueError("Los conteos de clientes son demasiado grandes.") from None


def _plan(tasas: Sequence[float], clientes: Sequence[int], capacidad: float) -> Plan:
    total = sum(clientes)
    demanda = sum(t * c for t, c in zip(tasas, clientes, strict=True))
    orden = sorted(range(len(clientes)), key=lambda i: (-tasas[i], i))

    resta = _acotar(capacidad) * total
    llamados = captados = no_molestados = 0.0
    salida = Plan(
        perfiles=[], partes=[], acum_clientes=[], acum_demanda=[],
        demanda=demanda, captado=0, llamados=0, no_molestados=0,
    )
    for i in orden:
        n = clientes[i]
        parte = _acotar(resta / n) if n > 0 else 0.0
        resta -= parte * n
        llamados += parte * n
        captados += parte * n * tasas[i]
        no_molestados += (1 - parte) * n * (1 - tasas[i])
        salida.perfiles.append(i)
        salida.partes.append(parte)
        salida.acum_clientes.append(llamados / total if total else 0.0)
        salida.acum_demanda.append(captados / demanda if demanda else 0.0)
    salida.captado = captados / demanda if demanda else 0.0
    salida.llamados = llamados / total if total else 0.0
    salida.no_molestados = no_molestados
    return salida
