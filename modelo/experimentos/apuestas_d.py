# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false, reportIndexIssue=false
"""Ficha 707: apuestas drásticas D1 (panel reciente) y D2 (cambio de población), por encargo del revisor (4 dic).

Regla fijada antes de medir (vie 4 dic 2026, 12:54 PET, hora de `date`). Son apuestas para envíos sueltos:
el listón para subir lo pone el revisor y para entrar a la terna manda su ABC. Aquí solo se mide y se entrega.
D1 · LightGBM (parámetros de 019, semillas 0–2) entrenado con UN corte, con LAG1 (TARGET del corte anterior
     del cliente enlazado por la clave de la ficha 018) y ENLAZADO, más las variables normales.
     Validación: entrena julio (LAG1 de junio) → predice agosto (LAG1 de julio); mae_nivel_real frente a 019
     en lomo_ago (semillas 0–2). Envío: entrena agosto (LAG1 de julio) → septiembre (LAG1 de agosto).
D2 · 019 con pesos adversariales por pliegue: clasificador (200 árboles, 31 hojas) fuente sin julio (0) frente
     al mes objetivo (1); w = p/(1−p) recortado entre su p1 y su p99, en el ajuste de LightGBM de 019.
     Misma mezcla 0.5·fm + 0.5·comp. Validación: lomo_may, lomo_jun, lomo_ago frente a 019 (semillas 0–2).
     Envío: fuente may–ago contra septiembre.
Envío de ambas: forma = media por perfil / media de todos los clientes de prueba, × 0.200; 6 decimales.

Uso: PYTHONPATH=. scripts/correr.sh investigador env DL_HILOS=2 OMP_NUM_THREADS=2 \
       /home/josue/dataleague/.venv/bin/python modelo/experimentos/apuestas_d.py d1|d2 <carpeta de salida>
"""
import os
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from modelo import pipeline as P
from modelo.experimentos import revision_019 as R

HILOS = int(os.environ.get("DL_HILOS", 2))
PRM = dict(P.LGBM, n_jobs=HILOS)
SEM = (0, 1, 2)
NIVEL = 0.200
CLAVE = ["GENERO", "ESTADO_CIVIL", "NIVEL_EDUCATIVO", "INGRESO", "_ANT"]
SEP = "2025-09-30"

tr, te, cats = P.cargar()
mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
te["FECHA"] = SEP
C = dict(np.load(R.CACHE))


def mae_real(forma, o):
    real = o.groupby("P").TARGET.mean().reindex(R.PERF).to_numpy()
    return float(np.abs(forma * o.TARGET.mean() - real).mean())


def forma_de(p, o):
    return (pd.Series(p).groupby(o.P.to_numpy()).mean().reindex(R.PERF) / p.mean()).to_numpy()


def guardar(forma, salida, nombre):
    out = pd.DataFrame({"ID_PERFIL": R.PERF, "TASA_ESTIMADA": np.round(forma * NIVEL, 6)})
    Path(salida).mkdir(parents=True, exist_ok=True)
    out.to_csv(f"{salida}/{nombre}.csv", index=False, float_format="%.6f")
    print(out.to_string(index=False))
    w = te.P.value_counts().reindex(R.PERF).to_numpy()
    print(f"media ponderada por clientes de prueba: {(out.TASA_ESTIMADA * w).sum() / w.sum():.6f}")


def d1(salida):
    d = pd.concat([tr, te], ignore_index=True)
    meses = sorted(d.FECHA.unique())
    d["_ANT"] = d["ANTIGÜEDAD_SF"] - d.FECHA.map({f: i for i, f in enumerate(meses)})
    d["LAG1"] = np.nan
    for k in range(1, len(meses)):
        a = d[d.FECHA == meses[k - 1]].dropna(subset=CLAVE)
        b = d[d.FECHA == meses[k]].dropna(subset=CLAVE)
        a, b = a[~a.duplicated(CLAVE, keep=False)], b[~b.duplicated(CLAVE, keep=False)]
        m = b[CLAVE].reset_index().merge(a[CLAVE + ["TARGET"]], on=CLAVE).set_index("index")
        d.loc[m.index, "LAG1"] = m.TARGET
    d["ENLAZADO"] = d.LAG1.notna().astype(int)
    d = d.drop(columns=["_ANT"])

    def prob(h, o):
        Xh, Xo = P.matriz(h, cats), P.matriz(o, cats)
        Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
        return np.mean([lgb.LGBMClassifier(**PRM, random_state=s).fit(Xh, h.TARGET).predict_proba(Xo)[:, 1]
                        for s in SEM], axis=0)

    h, o = d[d.FECHA == R.JUL], d[d.FECHA == R.AGO]
    f = forma_de(prob(h, o), o)
    f019 = R.variantes(C, "lomo_ago", SEM)["019"]
    a, b = mae_real(f, o), mae_real(f019, o)
    print(f"D1 validación julio→agosto: mae_nivel_real {a:.5f} | 019 lomo_ago {b:.5f} | Δ {a - b:+.5f} | "
          f"mezcla ½ D1 + ½ 019 {mae_real(0.5 * (f + f019), o) - b:+.5f} (informativo)")
    h, o = d[d.FECHA == R.AGO], d[d.FECHA == SEP]
    guardar(forma_de(prob(h, o), o), salida, "D1")


def agregados_w(h, o, semilla, w):
    """Como R.agregados(sin_julio=True), con pesos en el ajuste."""
    Xh, Xo = P.matriz(h, cats), P.matriz(o, cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    fit = (h.FECHA != R.JUL).to_numpy()
    m = lgb.LGBMClassifier(**PRM, random_state=semilla).fit(Xh[fit], h.TARGET[fit], sample_weight=w)
    po, ph = m.predict_proba(Xo)[:, 1], m.predict_proba(Xh)[:, 1]
    meses = sorted(h.FECHA.unique())
    po_k = pd.Series(po).groupby(o.P.to_numpy()).mean().reindex(R.PERF).to_numpy()
    dd = pd.DataFrame({"p": ph, "P": h.P.to_numpy(), "F": h.FECHA.to_numpy()})
    ph_km = dd.pivot_table(index="P", columns="F", values="p", aggfunc="mean").reindex(index=R.PERF, columns=meses)
    return po_k, po.mean(), ph_km.to_numpy(), dd.groupby("F").p.mean().reindex(meses).to_numpy()


def forma_d2(h, o):
    fit = h[h.FECHA != R.JUL]
    Xa = P.matriz(pd.concat([fit, o], ignore_index=True), cats)
    ya = np.r_[np.zeros(len(fit)), np.ones(len(o))]
    adv = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=31, n_jobs=HILOS, verbose=-1,
                             random_state=0).fit(Xa, ya)
    p = adv.predict_proba(Xa.iloc[: len(fit)])[:, 1]
    w = p / (1 - p)
    w = np.clip(w, *np.percentile(w, [1, 99]))
    print(f"  pesos: p1–p99 {w.min():.3f}–{w.max():.3f}, ESS/n {w.sum() ** 2 / (w ** 2).sum() / len(w):.3f}")
    meses = sorted(h.FECHA.unique())
    tasa = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean").reindex(index=R.PERF, columns=meses)
    sj = 1 if R.JUL in meses else 0
    D = {"x|r": (tasa / h.groupby("FECHA").TARGET.mean().reindex(meses)).to_numpy()}
    res = [agregados_w(h, o, s, w) for s in SEM]
    for i, n in enumerate(("po_k", "po", "ph_km", "ph_m")):
        D[f"x|sj{sj}|{n}"] = np.stack([r[i] for r in res])
    fm, _, comp = R.formas(D, "x", bool(sj), range(len(SEM)))
    return 0.5 * fm + 0.5 * comp


def d2(salida):
    deltas = {}
    for clave in ("lomo_may", "lomo_jun", "lomo_ago"):
        fu, ob = R.PLIEGUES[clave]
        h, o = tr[tr.FECHA.isin(fu)], tr[tr.FECHA == ob]
        f = forma_d2(h, o)
        a, b = mae_real(f, o), R.mae_nivel_real(C, clave, R.variantes(C, clave, SEM)["019"])
        deltas[clave] = a - b
        print(f"D2 {clave}: mae_nivel_real {a:.5f} | 019 {b:.5f} | Δ {a - b:+.5f}", flush=True)
    print(f"D2 Δ medio {np.mean(list(deltas.values())):+.5f}")
    guardar(forma_d2(tr, te), salida, "D2")


if __name__ == "__main__":
    {"d1": d1, "d2": d2}[sys.argv[1]](sys.argv[2])
