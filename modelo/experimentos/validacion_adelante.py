"""Ficha 012: validación hacia adelante (solo meses pasados) como segunda vara para la forma.

Pliegues: {may}→jun · {may, jun}→ago (hueco de 1 mes, como sep→oct) · {may, jun, jul}→ago.
Variantes: peso LightGBM w ∈ {0, 0.5, 1}; forma histórica con o sin julio; histórica con pesos por recencia.
Métrica: mae_nivel_real (forma × nivel real del mes objetivo).

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/validacion_adelante.py
"""
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

tr, _, cats = P.cargar()
MAY, JUN, JUL, AGO = sorted(tr.FECHA.unique())
PLIEGUES = {"may→jun": ([MAY], JUN), "may,jun→ago (hueco)": ([MAY, JUN], AGO), "may–jul→ago": ([MAY, JUN, JUL], AGO)}
filas = []
for nombre, (fuentes, obj) in PLIEGUES.items():
    h, o = tr[tr.FECHA.isin(fuentes)], tr[tr.FECHA == obj]
    Xh, Xo = P.matriz(h, cats), P.matriz(o, cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    p = np.mean([lgb.LGBMClassifier(**P.LGBM, random_state=s).fit(Xh, h.TARGET).predict_proba(Xo)[:, 1]
                 for s in P.SEMILLAS], axis=0)
    fl = pd.Series(p, index=o.index).groupby(o.P).mean() / p.mean()
    nivel = h.groupby("FECHA").TARGET.mean()
    ratio = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean") / nivel
    sinj = [c for c in ratio.columns if c != JUL]
    edad = np.arange(len(ratio.columns))[::-1]  # 0 = mes más reciente
    hist = {"hist": ratio.mean(axis=1), "hist sin julio": ratio[sinj].mean(axis=1),
            "hist recencia (0.5^edad)": (ratio * 0.5 ** edad).sum(axis=1) / (0.5 ** edad).sum()}
    real, L = o.groupby("P").TARGET.mean(), o.TARGET.mean()
    for hn, fh in hist.items():
        for w in (0, 0.5, 1):
            if w == 1 and hn != "hist":
                continue
            forma = w * fl + (1 - w) * fh.reindex(fl.index)
            filas.append(dict(pliegue=nombre, variante=f"w={w} {hn if w < 1 else 'solo lgbm'}",
                              mae=(forma * L - real).abs().mean()))
r = pd.DataFrame(filas).pivot(index="variante", columns="pliegue", values="mae")
r["prom"] = r.mean(axis=1)
base = r.loc["w=0.5 hist"]
r["Δ vs v1"] = r.prom - base.prom
r["gana en"] = (r[list(PLIEGUES)] < base[list(PLIEGUES)].to_numpy() - 1e-9).sum(axis=1)
print(r.sort_values("prom").round(5).to_string())
