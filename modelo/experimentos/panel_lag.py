"""Ficha 018: los meses son el mismo panel de clientes con ID nuevo. Enlace y TARGET del mes anterior como variable.

Enlace mes m-1 → m por clave exacta (GENERO, ESTADO_CIVIL, NIVEL_EDUCATIVO, INGRESO, ANTIGÜEDAD_SF − índice de mes),
solo claves únicas en ambos meses. Control: misma clave sin desplazar la antigüedad.
Variables nuevas: LAG1 = TARGET del registro enlazado del mes anterior (NaN si no hay enlace o es mayo);
ENLAZADO = 1 si hay enlace. Para septiembre, LAG1 sale del TARGET de agosto (conocido).

Mide: (1) tasa de enlace por par de meses; (2) P(TARGET | LAG1); (3) mae_nivel_real de v1 vs v1 + LAG1 en pliegues
con lag disponible: LOMO {jun, jul, ago} y hacia adelante {jun}→jul, {jun, jul}→ago; (4) si el modelo con LAG1
anticipa el nivel del mes; (5) tasa de LAG1 por perfil en agosto vs septiembre (cambio de composición dinámico).

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/panel_lag.py
"""
import os
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

tr, te, cats = P.cargar()
mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
te = te.merge(mapa, on="ID_REGISTRO").rename(columns={"ID_PERFIL": "P"})
te["FECHA"] = "2025-09-30"
d = pd.concat([tr, te], ignore_index=True)
MESES = sorted(d.FECHA.unique())
d["k"] = d.FECHA.map({f: i for i, f in enumerate(MESES)})
DELTA = ["SALCAP_TOT_RCC", "NROENT_TOT_RCC", "SOW_ENT", "AVANCE_CUO_TOT", "MTOUSO_TARJETA_RCC",
         "SALDO_VIGENTE", "NRO_CREDITOS_ACTUAL_ENT", "SALDO_CONSUMO_PROM_RCC_ULT3M", "NROENT_DIR_CONSUMO_RCC_3M"]
CLAVE = ["GENERO", "ESTADO_CIVIL", "NIVEL_EDUCATIVO", "INGRESO", "_ANT"]


def enlazar(desplazar=True):
    d["_ANT"] = d["ANTIGÜEDAD_SF"] - (d.k if desplazar else 0)
    lag = pd.Series(np.nan, index=d.index)
    tasas = {}
    for k in range(1, len(MESES)):
        a = d[(d.k == k - 1)].dropna(subset=CLAVE)
        b = d[(d.k == k)].dropna(subset=CLAVE)
        a = a[~a.duplicated(CLAVE, keep=False)]
        b = b[~b.duplicated(CLAVE, keep=False)]
        m = b.reset_index().merge(a[CLAVE + ["TARGET"] + DELTA], on=CLAVE, suffixes=("", "_prev")).set_index("index")
        lag.loc[m.index] = m.TARGET_prev
        if desplazar:
            for c in DELTA:
                d.loc[m.index, f"D_{c}"] = m[c] - m[f"{c}_prev"]
        tasas[MESES[k]] = len(m) / (d.k == k).sum()
    return lag, tasas


_, t0 = enlazar(False)
d["LAG1"], t1 = enlazar(True)
d["ENLAZADO"] = d.LAG1.notna().astype(int)
print("tasa de enlace (con desplazamiento):", {k: round(v, 3) for k, v in t1.items()})
print("control sin desplazar:", {k: round(v, 3) for k, v in t0.items()})
e = d[d.TARGET.notna() & d.LAG1.notna()]
print("P(TARGET | LAG1) por mes:")
print(e.groupby(["FECHA", "LAG1"]).TARGET.mean().unstack().round(3).to_string())
print("tasa sin enlace:", d[d.TARGET.notna() & d.LAG1.isna() & (d.k > 0)].groupby("FECHA").TARGET.mean().round(3).to_dict())

H = int(os.environ.get("DL_HILOS", 4))
prm = dict(P.LGBM, n_jobs=H)
d = d.drop(columns=["_ANT", "k"])
JUN, JUL, AGO = MESES[1], MESES[2], MESES[3]
PL = [("lomo_jun", [JUL, AGO], JUN), ("lomo_jul", [JUN, AGO], JUL), ("lomo_ago", [JUN, JUL], AGO),
      ("adel_jul", [JUN], JUL), ("adel_ago", [JUN, JUL], AGO)]
filas = []
for nombre, fu, ob in PL:
    h, o = d[d.FECHA.isin(fu)], d[d.FECHA == ob]
    nivel = h.groupby("FECHA").TARGET.mean()
    fh = (h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean") / nivel).mean(axis=1)
    real, L = o.groupby("P").TARGET.mean(), o.TARGET.mean()
    res = dict(pliegue=nombre)
    DCOLS = [f"D_{c}" for c in DELTA]
    for var, drop in (("v1", ["LAG1", "ENLAZADO"] + DCOLS), ("lag", DCOLS), ("delta", ["LAG1"])):
        Xh, Xo = P.matriz(h.drop(columns=drop), cats), P.matriz(o.drop(columns=drop), cats)
        Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
        p = lgb.LGBMClassifier(**prm, random_state=0).fit(Xh, h.TARGET.astype(int)).predict_proba(Xo)[:, 1]
        fl = pd.Series(p, index=o.index).groupby(o.P).mean() / p.mean()
        for tipo, f in (("mezcla", 0.5 * fl + 0.5 * fh.reindex(fl.index)), ("solo", fl)):
            res[f"{var}_{tipo}"] = (f * L - real.reindex(f.index)).abs().mean()
        res[f"{var}_nivel_pred"] = p.mean()
    res["nivel_real"] = L
    filas.append(res)
r = pd.DataFrame(filas).set_index("pliegue")
print(r.round(5).to_string())
print("promedios:", r.mean().round(5).to_dict())
# composición dinámica: tasa de LAG1 por perfil (agosto usa julio pico; septiembre usa agosto)
comp = d[d.LAG1.notna()].groupby(["P", "FECHA"]).LAG1.mean().unstack()
print("media de LAG1 por mes:", d.groupby("FECHA").LAG1.mean().round(3).to_dict())
print("corr. entre perfiles de LAG1 (ago, sep) normalizado:", round(float((comp[AGO] / comp[AGO].mean()).corr(comp[MESES[4]] / comp[MESES[4]].mean())), 3))
