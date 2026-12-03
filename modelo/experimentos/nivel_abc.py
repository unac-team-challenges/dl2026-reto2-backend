"""Ficha 010: posterior del nivel de octubre (ABC) con los MAE públicos y valor de un envío extra de nivel.

Modelo generativo de octubre: p_k = f_k · T · exp(η_k), η_k ~ N(0, τ²) (error relativo de forma, medido en la
validación); tasa real r_k = Binomial(n_k, p_k) / n_k con n_k = clientes de prueba del perfil; S = 6 perfiles
públicos al azar. Se aceptan los sorteos cuyos MAE públicos simulados caen a ±EPS de los observados.

Con el posterior: (1) T probable; (2) MAE privado esperado (14 perfiles fuera de S) para cada nivel L;
(3) cuánto bajaría ese MAE si se sube un envío más con nivel L3 y se elige L después de verlo.

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/nivel_abc.py [tau]
"""
import sys

import numpy as np
import pandas as pd

TAU = float(sys.argv[1]) if len(sys.argv) > 1 else None  # None: τ ~ U(0, 0.12) y se infiere
EPS = 0.0004
OBS = np.array([0.015700, 0.008941])  # MAE públicos de envio-01 y envio-02 (envios/registro.md)
LS = np.array([0.1858, 0.200])         # niveles con que se generaron
rng = np.random.default_rng(0)

f = pd.read_csv("envios/envio-02.csv").set_index("ID_PERFIL").TASA_ESTIMADA / 0.200  # forma enviada
n = pd.read_csv("datos/mapa_perfiles_reto2.csv").ID_PERFIL.value_counts().reindex(f.index).to_numpy()
f = f.to_numpy()

acept_T, acept_r, acept_S, acept_tau = [], [], [], []
for _ in range(40):
    N = 200_000
    T = rng.uniform(0.17, 0.235, N)
    tau = np.full(N, TAU) if TAU is not None else rng.uniform(0, 0.12, N)
    p = np.clip(f[None, :] * T[:, None] * np.exp(rng.normal(0, 1, (N, 20)) * tau[:, None]), 0, 1)
    r = rng.binomial(n[None, :], p) / n[None, :]
    S = np.argsort(rng.random((N, 20)), 1)[:, :6]
    rS = np.take_along_axis(r, S, 1)
    fS = f[S]
    mae = np.stack([np.abs(fS * L - rS).mean(1) for L in LS], 1)
    ok = (np.abs(mae - OBS) < EPS).all(1)
    acept_T.append(T[ok]); acept_r.append(r[ok]); acept_S.append(S[ok]); acept_tau.append(tau[ok])
T, r, S, tau = (np.concatenate(a) for a in (acept_T, acept_r, acept_S, acept_tau))
priv = np.ones_like(r, dtype=bool)
np.put_along_axis(priv, S, False, 1)
print(f"tau={TAU} | aceptados {T.size} de 8 000 000 | posterior de tau: p05 {np.quantile(tau, .05):.3f} mediana {np.median(tau):.3f} p95 {np.quantile(tau, .95):.3f}")
q = np.quantile(T, [0.05, 0.25, 0.5, 0.75, 0.95])
print("posterior de T: p05 {:.4f} p25 {:.4f} mediana {:.4f} p75 {:.4f} p95 {:.4f} | media {:.4f}".format(*q, T.mean()))

Lg = np.round(np.arange(0.190, 0.2151, 0.0025), 4)
mp = np.stack([(np.abs(f[None, :] * L - r) * priv).sum(1) / 14 for L in Lg], 1)  # MAE privado por sorteo y L
curva = mp.mean(0)
print("MAE privado esperado por nivel enviado:")
print("  " + " | ".join(f"{L:.4f}: {c:.5f}" for L, c in zip(Lg, curva)))
best = Lg[curva.argmin()]
print(f"mejor L sin más envíos: {best:.4f} (MAE {curva.min():.5f}); con 0.200: {curva[Lg == 0.2][0]:.5f}")
print(f"oráculo (L = mejor para cada sorteo): {mp.min(1).mean():.5f}")

# valor de información de un tercer envío de nivel L3: se observa su MAE público y se elige L
for L3 in [0.195, 0.205, 0.2075, 0.21, 0.215, 0.22]:
    m3 = np.abs(f[S] * L3 - np.take_along_axis(r, S, 1)).mean(1)
    bins = np.quantile(m3, np.linspace(0, 1, 21))
    b = np.clip(np.searchsorted(bins, m3, side="right") - 1, 0, 19)
    total = sum(mp[b == i].mean(0).min() * (b == i).sum() for i in range(20) if (b == i).any()) / b.size
    print(f"envío extra con L3={L3:.4f}: MAE privado esperado tras elegir {total:.5f} (ganancia {curva.min() - total:+.5f})")

# Tres envíos finales: Kaggle puntúa el mejor de los elegidos. Mejor trío de niveles para E[min MAE privado].
import itertools  # noqa: E402
Lf = np.round(np.arange(0.185, 0.2201, 0.0025), 4)
mf = np.stack([(np.abs(f[None, :] * L - r) * priv).sum(1) / 14 for L in Lf], 1)
trios = sorted(((mf[:, list(c)].min(1).mean(), tuple(Lf[list(c)])) for c in itertools.combinations(range(Lf.size), 3)))
print("mejores tríos de niveles (E[min MAE privado]):")
for v, c in trios[:5]:
    print(f"  {c}: {v:.5f}")
print(f"  referencia (0.200, 0.200, 0.200): {mf[:, list(Lf).index(0.2)].mean():.5f} | (0.200, 0.2025, 0.205): "
      f"{mf[:, [list(Lf).index(x) for x in (0.2, 0.2025, 0.205)]].min(1).mean():.5f}")
