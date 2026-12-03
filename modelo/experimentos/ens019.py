"""Ficha 241: ensambles de formas 019 entre familias y variantes, con pesos iguales fijados ANTES de medir.

Lee datos/cache/formas019/<variante>.npz (banco019.py guarda la forma comp_mezcla por pliegue, 1 semilla).
Los ensambles están pre-registrados abajo (no se eligen mirando la validación). Métrica: mae_nivel_real en
6 pliegues (5 distintos: lomo_ago = adel_ago); base v019.

Uso: .venv/bin/python modelo/experimentos/ens019.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

D = Path("datos/cache/formas019")
F = {p.stem: dict(np.load(p)) for p in sorted(D.glob("*.npz"))}
PL = ["lomo_may", "lomo_jun", "lomo_ago", "adel_jun", "adel_ago_hueco", "adel_ago"]
OTRAS = [v for v in F if v != "v019"]
ENS = {f"v019 + {x}": ["v019", x] for x in OTRAS}
ENS |= {"todas (media)": list(F), "familias: v019 + hgb + logistica": ["v019", "hgb", "logistica"],
        "variables: v019 + sin_vars_de_perfil + solo_rcc_y_perfil + sin_demograficas":
            ["v019", "sin_vars_de_perfil", "solo_rcc_y_perfil", "sin_demograficas"],
        "azar LightGBM: v019 + extra_trees + goss + colsample_0.5": ["v019", "extra_trees", "goss", "colsample_0.5"]}


def mae(forma, pl):
    v = F["v019"]
    return float(np.abs(forma * v[f"{pl}|L"] - v[f"{pl}|real"]).mean())


filas = []
base = np.array([mae(F["v019"][f"{pl}|forma"], pl) for pl in PL])
for nombre, miembros in ENS.items():
    if not all(m in F for m in miembros):
        continue
    for agg in ("media", "geometrica") if nombre == "todas (media)" else ("media",):
        st = lambda pl: np.stack([F[m][f"{pl}|forma"] for m in miembros])  # noqa: E731
        e = np.array([mae(st(pl).mean(0) if agg == "media" else np.exp(np.log(st(pl)).mean(0)), pl) for pl in PL])
        filas.append(dict(ensamble=nombre + ("" if agg == "media" else " geométrica"), **dict(zip(PL, e)),
                          prom6=e.mean(), delta=e.mean() - base.mean(), gana=int((e < base - 1e-9).sum()),
                          junio=float(e[[1, 3]].mean() - base[[1, 3]].mean())))
r = pd.DataFrame(filas).sort_values("delta").round(5)
r.to_csv("datos/cache/ens019.csv", index=False)
print(r.to_string(index=False))
