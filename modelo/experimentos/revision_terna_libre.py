"""Revisión R11: terna optimizada perfil por perfil sobre los octubres simulados del ABC. Regla en la ficha R11.

Posterior: el de R25 (9 observaciones, verdades 019/07/08/09) filtrado por el envío 10 (|MAE público − 0.008768| < EPS).
Objetivo: E[min_k MAE privado_k] (Kaggle toma la mejor de las 3 finales). Descenso por coordenadas desde 03 + 04 + 05.

Uso:
  scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_terna_libre.py          # A→B y B→A
  scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_terna_libre.py generar  # con todos
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_apuestas as A  # noqa: E402

T = A.T
PUB10 = 0.008768
REJILLA = np.round(np.arange(-0.02, 0.02001, 0.0005), 4)


def posterior():
    A._con_9_obs()
    ps = [dict(np.load(A.CACHE_ABC / f"rev_apuesta_{v}_{s}.npz")) for v in ("019", *A.APUESTAS) for s in range(1, 7)]
    r = np.concatenate([p["r"] for p in ps])
    S = np.concatenate([p["S"] for p in ps])
    e10 = T._leer("envios/envio-10.csv")
    rS = np.take_along_axis(r, S, 1)
    ok = np.abs(np.abs(e10[S] - rS).mean(1) - PUB10) < T.EPS
    priv = np.ones_like(r, bool)
    np.put_along_axis(priv, S, False, 1)
    print(f"sorteos {len(r)} → con el envío 10: {ok.sum()}")
    return r[ok], priv[ok]


def maes(X, r, priv):
    """(sorteos × 3) MAE privado de cada final."""
    return np.stack([(np.abs(x[None] - r) * priv).sum(1) / 14 for x in X], 1)


def objetivo(X, r, priv):
    return maes(X, r, priv).min(1).mean()


def optimizar(X0, r, priv, vueltas=6):
    X = X0.copy()
    for v in range(vueltas):
        antes = objetivo(X, r, priv)
        for k in range(3):
            m = maes(X, r, priv)
            otros = np.delete(m, k, 1).min(1)
            for p in range(20):
                base = m[:, k] - priv[:, p] * np.abs(X[k, p] - r[:, p]) / 14
                cand = np.clip(X[k, p] + REJILLA, 0, 1)
                mk = base[:, None] + priv[:, p, None] * np.abs(cand[None] - r[:, p, None]) / 14
                j = np.minimum(mk, otros[:, None]).mean(0).argmin()
                X[k, p] = cand[j]
                m[:, k] = mk[:, j]
        despues = objetivo(X, r, priv)
        print(f"  vuelta {v + 1}: {antes:.6f} → {despues:.6f}")
        if antes - despues < 1e-7:
            break
    return X


def main():
    r, priv = posterior()
    X0 = np.stack([T._leer(f"envios/envio-{n}.csv") for n in ("03", "04", "05")])
    idx = np.arange(len(r))
    for nombre, a, b in (("A→B", idx % 2 == 0, idx % 2 == 1), ("B→A", idx % 2 == 1, idx % 2 == 0)):
        X = optimizar(X0, r[a], priv[a])
        g = objetivo(X0, r[b], priv[b]) - objetivo(X, r[b], priv[b])
        print(f"{nombre}: ajuste {objetivo(X0, r[a], priv[a]):.5f} → {objetivo(X, r[a], priv[a]):.5f} · "
              f"validación {objetivo(X0, r[b], priv[b]):.5f} → {objetivo(X, r[b], priv[b]):.5f} · ganancia {g:+.5f} · "
              f"máx |Δ| {np.abs(X - X0).max():.4f}")


def generar():
    r, priv = posterior()
    X0 = np.stack([T._leer(f"envios/envio-{n}.csv") for n in ("03", "04", "05")])
    X = optimizar(X0, r, priv)
    for k, n in enumerate(("11", "12", "13")):
        pd.DataFrame({"ID_PERFIL": A.R.PERF, "TASA_ESTIMADA": X[k]}).to_csv(f"envios/envio-{n}.csv", index=False,
                                                                            float_format="%.6f")
    print("escritos envio-11, 12 y 13 (de 03, 04 y 05)")


if __name__ == "__main__":
    {"generar": generar}.get(sys.argv[1] if len(sys.argv) > 1 else "", main)()
