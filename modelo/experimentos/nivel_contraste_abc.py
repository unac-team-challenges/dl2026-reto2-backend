"""Ficha 011: posterior conjunto de nivel T y contraste γ de octubre (ABC) y elección del trío de envíos finales.

Octubre: p_k = T · g_k(γ) · exp(η_k), con g_k(γ) = f_k^γ normalizada a media 1 (ponderada por clientes de prueba),
η_k ~ N(0, τ²). Priors: T ~ U(0.17, 0.235); γ ~ N(1, 0.10) (mayo 1.01, junio 0.87, julio 1.10, agosto 1.01);
τ ~ U(0, 0.08). Tasa real = Binomial(n_k, p_k)/n_k; S = 6 perfiles públicos al azar.
Envíos candidatos: L · g(γ_env) para una rejilla de (L, γ_env). Kaggle puntúa el mejor de los finales elegidos.

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/nivel_contraste_abc.py
"""
import itertools
import sys

import numpy as np
import pandas as pd

EPS = 0.0004
OBS = np.array([0.015700, 0.008941])  # envio-01 y envio-02 (envios/registro.md), ambos con γ_env = 1
LS = np.array([0.1858, 0.200])
rng = np.random.default_rng(1)
SD_GAM = float(sys.argv[1]) if len(sys.argv) > 1 else 0.10  # sensibilidad al prior de γ
TAU_MAX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.08

f = pd.read_csv("envios/envio-02.csv").set_index("ID_PERFIL").TASA_ESTIMADA / 0.200
n = pd.read_csv("datos/mapa_perfiles_reto2.csv").ID_PERFIL.value_counts().reindex(f.index).to_numpy()
f = f.to_numpy()
print(f"media ponderada de la forma enviada: {np.average(f, weights=n):.4f}")


def g(gam):
    """Forma con contraste γ (escalar o vector de sorteos), media 1 ponderada por n."""
    gam = np.atleast_1d(gam)[:, None]
    x = f[None, :] ** gam
    return x / np.average(x, weights=n, axis=1)[:, None]


acc = {k: [] for k in "T gam tau r S".split()}
for _ in range(60):
    N = 200_000
    T = rng.uniform(0.17, 0.235, N)
    gam = rng.normal(1, SD_GAM, N)
    tau = rng.uniform(0, TAU_MAX, N)
    p = np.clip(T[:, None] * g(gam) * np.exp(rng.normal(0, 1, (N, 20)) * tau[:, None]), 0, 1)
    r = rng.binomial(n[None, :], p) / n[None, :]
    S = np.argsort(rng.random((N, 20)), 1)[:, :6]
    rS, fS = np.take_along_axis(r, S, 1), f[S]
    mae = np.stack([np.abs(fS * L - rS).mean(1) for L in LS], 1)
    ok = (np.abs(mae - OBS) < EPS).all(1)
    for k, v in zip("T gam tau r S".split(), (T, gam, tau, r, S)):
        acc[k].append(v[ok])
T, gam, tau, r, S = (np.concatenate(acc[k]) for k in "T gam tau r S".split())
priv = np.ones_like(r, dtype=bool)
np.put_along_axis(priv, S, False, 1)
cuant = lambda x: " ".join(f"{q:.3f}" for q in np.quantile(x, [0.05, 0.5, 0.95]))  # noqa: E731
print(f"aceptados {T.size} | T p05/med/p95 {cuant(T)} | γ {cuant(gam)} | τ {cuant(tau)}")

Lg = np.round(np.arange(0.1875, 0.2151, 0.0025), 4)
Gg = np.array([0.85, 0.90, 0.95, 1.0, 1.05, 1.10])
cand = [(L, G) for L in Lg for G in Gg]
sub = np.stack([L * g(G)[0] for L, G in cand])                               # (candidatos × 20)
mp = np.stack([(np.abs(s[None, :] - r) * priv).sum(1) / 14 for s in sub], 1)  # (sorteos × candidatos)
cur = mp.mean(0)
orden = np.argsort(cur)
print("mejores envíos individuales (L, γ_env): " + " | ".join(f"{cand[i]}: {cur[i]:.5f}" for i in orden[:5]))
i1 = cand.index((0.2, 1.0))
print(f"referencia (0.200, 1.0): {cur[i1]:.5f}")

# tríos: buscar entre los 40 mejores individuales para acotar el costo
top = orden[:40]
trios = sorted((mp[:, list(c)].min(1).mean(), [cand[i] for i in c]) for c in itertools.combinations(top, 3))
print("mejores tríos (E[min MAE privado]):")
for v, c in trios[:5]:
    print(f"  {c}: {v:.5f}")
solo_L = [cand.index((L, 1.0)) for L in (0.1925, 0.2, 0.21)]
print(f"  trío solo de nivel (0.1925, 0.200, 0.21) con γ=1: {mp[:, solo_L].min(1).mean():.5f}")

# valor de un envío de sondeo de contraste (nivel 0.200): se observa su MAE público y se elige el mejor individual
for G3 in [0.85, 0.90, 1.10, 1.15]:
    s3 = 0.2 * g(G3)[0]
    m3 = np.abs(s3[S] - np.take_along_axis(r, S, 1)).mean(1)
    b = np.clip(np.searchsorted(np.quantile(m3, np.linspace(0, 1, 21)), m3, side="right") - 1, 0, 19)
    tot = sum(mp[b == i].mean(0).min() * (b == i).sum() for i in range(20) if (b == i).any()) / b.size
    print(f"sondeo γ_env={G3}: mejor individual tras verlo {tot:.5f} (ganancia {cur.min() - tot:+.5f})")

# control de optimismo: elegir con la mitad A de los sorteos y medir en la mitad B
A = np.arange(T.size) % 2 == 0
topA = np.argsort(mp[A].mean(0))[:40]
vA, cA = min((mp[A][:, list(c)].min(1).mean(), c) for c in itertools.combinations(topA, 3))
print(f"control A/B: trío elegido en A {[cand[i] for i in cA]} -> A {vA:.5f} | B {mp[~A][:, list(cA)].min(1).mean():.5f} "
      f"| (0.200, 1.0) en B {mp[~A][:, i1].mean():.5f} | trío solo de nivel en B {mp[~A][:, solo_L].min(1).mean():.5f}")

# Ficha 013: regla de decisión del sondeo (0.200, γ_env 0.90), fijada ANTES de subirlo.
# Por tramo del MAE público observado: el trío a elegir (elegido en A) y su E[min MAE privado] (medido en B).
s3 = 0.2 * g(0.90)[0]
print(f"cota triangular |ΔMAE público| ≤ {np.sort(np.abs(s3 - 0.2 * f))[-6:].mean():.5f}")
m3 = np.abs(s3[S] - np.take_along_axis(r, S, 1)).mean(1)
cortes = np.quantile(m3, [0, 0.2, 0.4, 0.6, 0.8, 1])
tot = 0.0
for i in range(5):
    sel = (m3 >= cortes[i]) & (m3 <= cortes[i + 1])
    a, b = sel & A, sel & ~A
    topA = np.argsort(mp[a].mean(0))[:25]
    v, c = min((mp[a][:, list(t)].min(1).mean(), t) for t in itertools.combinations(topA, 3))
    vb = mp[b][:, list(c)].min(1).mean()
    tot += vb * b.sum()
    print(f"MAE público {cortes[i]:.4f}–{cortes[i + 1]:.4f} | γ mediana {np.median(gam[sel]):.2f} | trío "
          f"{[(float(L), float(G)) for L, G in (cand[j] for j in c)]} | B {vb:.5f}")
print(f"E[min MAE privado] con sondeo y regla: {tot / (~A).sum():.5f} (sin sondeo, trío fijo en B: {mp[~A][:, list(cA)].min(1).mean():.5f})")
np.savez_compressed("datos/cache/abc.npz", T=T, gam=gam, tau=tau, r=r, S=S, f=f, n=n)  # para abc_estrategias.py
