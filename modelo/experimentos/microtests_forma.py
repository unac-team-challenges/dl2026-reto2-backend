"""Microtests de forma sin reentrenar, sobre datos/cache/oof_v1.npz (ver cache_oof.py). Fichas 004, 008 y 009.

Cada variante produce una forma por perfil para cada mes objetivo (mayo, junio, agosto) y se mide con
mae_nivel_real. La comparación contra v1 es pareada: bootstrap de clientes dentro de cada perfil del mes
objetivo (las predicciones quedan fijas: mide el ruido de evaluación, no el del entrenamiento).

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/microtests_forma.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

PERF = [f"P{i:02d}" for i in range(1, 21)]
OBJ = ["2025-05-31", "2025-06-30", "2025-08-31"]
C = np.load(f"{P.DATOS}/cache/oof_v1.npz")
tr = pd.read_csv(f"{P.DATOS}/entrenamiento.csv", usecols=["FECHA", "TARGET", "AVANCE_CUO_TOT", "SOW_ENT"])
tr["P"] = P.perfil(tr)
tr = tr.dropna(subset=["P"])
TASA = tr.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean").reindex(PERF)
CNT = tr.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="size").reindex(PERF)
NIVEL = tr.groupby("FECHA").TARGET.mean()
logit = lambda x: np.log(x / (1 - x))  # noqa: E731


def forma_lgbm(m, semillas):
    p = C[f"{m}_p"][list(semillas)].mean(0)
    s = pd.Series(p).groupby(C[f"{m}_P"]).mean().reindex(PERF)
    return s / p.mean()


def forma_hist(m, julio=True):
    cols = [c for c in TASA.columns if c != m and (julio or c != P.JULIO)]
    return (TASA[cols] / NIVEL[cols]).mean(axis=1)


def forma_hist_aditiva(m, julio=True, lam=None):
    """Logit(tasa) = mes + fila + columna (+ interacción encogida). lam=None: sin interacción; lam=k: encoge
    la interacción de cada perfil con peso n/(n+k) (n = clientes del perfil)."""
    cols = [c for c in TASA.columns if c != m and (julio or c != P.JULIO)]
    z = logit(TASA[cols]).sub(logit(NIVEL[cols]), axis=1).mean(axis=1)  # forma en logit, promediada
    idx = np.arange(20)
    fila, col = idx // 5, idx % 5
    w = CNT[cols].sum(axis=1).to_numpy()
    X = np.column_stack([np.ones(20)] + [(fila == i) * 1.0 for i in range(1, 4)] + [(col == j) * 1.0 for j in range(1, 5)])
    beta = np.linalg.lstsq(X * np.sqrt(w)[:, None], z.to_numpy() * np.sqrt(w), rcond=None)[0]
    ajuste = X @ beta
    if lam is not None:
        ajuste = ajuste + (z.to_numpy() - ajuste) * w / (w + lam)
    L = NIVEL[cols].mean()
    f = 1 / (1 + np.exp(-(ajuste + logit(L)))) / L
    return pd.Series(f, index=PERF)


def evaluar(forma_por_mes, B=400, semilla=0):
    """Devuelve MAE por mes (nivel real) y muestras bootstrap (B × meses)."""
    rng = np.random.default_rng(semilla)
    maes, boot = [], []
    for m in OBJ:
        y, Pm = C[f"{m}_y"], C[f"{m}_P"]
        nivel = y.mean()
        pred = (forma_por_mes[m] * nivel).reindex(PERF).to_numpy()
        grupos = [y[Pm == k] for k in PERF]
        real = np.array([g.mean() for g in grupos])
        maes.append(np.abs(pred - real).mean())
        bs = np.array([[rng.choice(g, g.size).mean() for g in grupos] for _ in range(B)])
        boot.append(np.abs(pred[None, :] - bs).mean(1))
    return np.array(maes), np.stack(boot, 1)


def variante(f_l, f_h, w=0.5):
    return {m: w * f_l[m] + (1 - w) * f_h[m] for m in OBJ}


if __name__ == "__main__":
    S3 = (0, 1, 2)
    fl = {k: {m: forma_lgbm(m, k) for m in OBJ} for k in [(0,), S3, tuple(range(6))]}
    fh = {m: forma_hist(m) for m in OBJ}
    fh_sj = {m: forma_hist(m, julio=False) for m in OBJ}
    variantes = {
        "v1 (0.5 lgbm3 + 0.5 hist)": variante(fl[S3], fh),
        "lgbm 1 semilla + hist": variante(fl[(0,)], fh),
        "lgbm 6 semillas + hist": variante(fl[tuple(range(6))], fh),
        "solo lgbm3": fl[S3],
        "solo hist": fh,
        "hist sin julio + lgbm3": variante(fl[S3], fh_sj),
    }
    for lam in [None, 2000, 10000, 30000]:
        fa = {m: forma_hist_aditiva(m, lam=lam) for m in OBJ}
        variantes[f"hist aditiva logit lam={lam} + lgbm3"] = variante(fl[S3], fa)
        variantes[f"hist aditiva logit lam={lam} sola"] = fa
    base_m, base_b = evaluar(variantes["v1 (0.5 lgbm3 + 0.5 hist)"])
    filas = []
    for nombre, f in variantes.items():
        m, b = evaluar(f)
        d = b - base_b  # pareado: misma muestra bootstrap (misma semilla de rng)
        dm = d.mean(1)
        filas.append(dict(variante=nombre, may=m[0], jun=m[1], ago=m[2], prom=m.mean(), delta=m.mean() - base_m.mean(),
                          ic90_lo=np.quantile(dm, 0.05), ic90_hi=np.quantile(dm, 0.95), p_mejor=(dm < 0).mean()))
    print(pd.DataFrame(filas).round(5).to_string(index=False))
    # dispersión entre semillas de la forma LightGBM (cuánto aporta promediar más semillas)
    for m in OBJ:
        per = np.stack([forma_lgbm(m, (s,)).to_numpy() for s in range(6)])
        print(m, "sd entre semillas de la forma lgbm (×nivel ≈ error en tasa):", round(float(per.std(0).mean() * NIVEL[m]), 5))
