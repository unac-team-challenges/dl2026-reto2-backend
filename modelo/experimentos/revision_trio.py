"""Revisión de las fichas 011, 013 y 017: trío de envíos finales con el ABC del investigador, auditado.

Cambios frente a nivel_contraste_abc.py (mismo modelo generativo):
  1. Unidades coherentes: todo envío candidato es L · g(f, γ), con g normalizada a media 1 ponderada por clientes
     de prueba. La forma enviada en envio-02 tiene media ponderada 1.0047, así que `pipeline.py enviar … L`
     NO produce el candidato L del ABC (produce 1.0047 · L). Los CSV se generan desde aquí, no desde el pipeline.
  2. Usa las tasas exactas de cada CSV subido (lista SUBIDOS), no nivel × forma aproximados.
  3. Varias semillas de Monte Carlo, para ver si el trío elegido es estable.
  4. La verdad de octubre puede centrarse en la forma v1 o en otra (p. ej. 019): p = T · g(f_verdad, γ) · e^η.
     Los MAE públicos observados siempre se simulan con lo que de verdad se subió (forma v1).

Uso: .venv/bin/python modelo/experimentos/revision_trio.py [semilla_mc ...]   (~1 min por semilla, 1 hilo)
Requiere datos/cache/rev019.npz (revision_019.py entrenar) para la forma 019.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402

EPS = 0.0004
# Envíos subidos y su MAE público (envios/registro.md). Agregar cada envío nuevo aquí: el ABC usa las tasas exactas
# de cada CSV, así que no importa con qué nivel o forma se generó.
SUBIDOS = [("envios/envio-01.csv", 0.015700), ("envios/envio-02.csv", 0.008941), ("envios/envio-03.csv", 0.009714),
           ("envios/envio-04.csv", 0.010141), ("envios/envio-05.csv", 0.009284)]
_leer = lambda ruta: pd.read_csv(ruta).set_index("ID_PERFIL").TASA_ESTIMADA.reindex(R.PERF).to_numpy()  # noqa: E731
SUB_OBS = np.stack([_leer(r) for r, _ in SUBIDOS])
OBS = np.array([m for _, m in SUBIDOS])
F_V1 = _leer("envios/envio-02.csv") / 0.200
N = pd.read_csv("datos/mapa_perfiles_reto2.csv").ID_PERFIL.value_counts().reindex(R.PERF).to_numpy()
LG = np.round(np.arange(0.1875, 0.2151, 0.0025), 4)
GG = np.array([0.85, 0.90, 0.95, 1.0, 1.05, 1.10])


def g(f, gam):
    """Forma f con contraste γ (escalar o vector), media 1 ponderada por clientes de prueba."""
    x = f[None, :] ** np.atleast_1d(gam)[:, None]
    return x / np.average(x, weights=N, axis=1)[:, None]


def posterior(f_verdad, semilla, lotes=200, n=200_000, sd_gam=0.10, tau_max=0.08):
    rng = np.random.default_rng(semilla)
    acc = {k: [] for k in ("T", "gam", "tau", "r", "S")}
    sub_obs = SUB_OBS                                             # lo que de verdad se subió
    for _ in range(lotes):
        T = rng.uniform(0.17, 0.235, n)
        gam = rng.normal(1, sd_gam, n)
        tau = rng.uniform(0, tau_max, n)
        p = np.clip(T[:, None] * g(f_verdad, gam) * np.exp(rng.normal(0, 1, (n, 20)) * tau[:, None]), 0, 1)
        r = rng.binomial(N[None, :], p) / N[None, :]
        S = np.argsort(rng.random((n, 20)), 1)[:, :6]
        rS = np.take_along_axis(r, S, 1)
        mae = np.stack([np.abs(s[S] - rS).mean(1) for s in sub_obs], 1)
        ok = (np.abs(mae - OBS) < EPS).all(1)
        for k, v in zip(acc, (T, gam, tau, r, S)):
            acc[k].append(v[ok])
    return {k: np.concatenate(v) for k, v in acc.items()}


def mae_priv(post, subs):
    """(sorteos × candidatos) MAE privado (14 perfiles fuera de S)."""
    priv = np.ones_like(post["r"], dtype=bool)
    np.put_along_axis(priv, post["S"], False, 1)
    return np.stack([(np.abs(s[None, :] - post["r"]) * priv).sum(1) / 14 for s in subs], 1)


def evaluar(post, f_env):
    """Mejor único, mejor trío de niveles (γ=1) y mejor trío nivel+γ: elegidos en A, medidos en B."""
    cand = [(L, G) for L in LG for G in GG]
    subs = np.stack([L * g(f_env, G)[0] for L, G in cand])
    mp = mae_priv(post, subs)
    A = np.arange(mp.shape[0]) % 2 == 0
    B = ~A
    i_ref = cand.index((0.2, 1.0))
    uno = int(np.argmin(mp[A].mean(0)))
    niv = [cand.index((L, 1.0)) for L in LG]
    t_niv = min(itertools.combinations(niv, 3), key=lambda c: mp[A][:, list(c)].min(1).mean())
    top = np.argsort(mp[A].mean(0))[:40]
    t_all = min(itertools.combinations(top, 3), key=lambda c: mp[A][:, list(c)].min(1).mean())
    fijo = [cand.index((L, 1.0)) for L in (0.1925, 0.2, 0.21)]
    # con envios ya subidos: el trío puede incluirlos (son finales elegibles); mejor par que acompaña al último
    ms = mae_priv(post, SUB_OBS)
    ult = ms[:, -1]
    par = min(itertools.combinations(top, 2), key=lambda c: np.minimum(ult[A], mp[A][:, list(c)].min(1)).mean())
    v_par = np.minimum(ult[B], mp[B][:, list(par)].min(1)).mean()
    return {"último subido solo B": ult[B].mean(), "último + mejor par": ([cand[i] for i in par], v_par),
            "(0.200,1) B": mp[B][:, i_ref].mean(), "mejor único": (cand[uno], mp[B][:, uno].mean()),
            "trío 011 fijo B": mp[B][:, fijo].min(1).mean(),
            "trío niveles": ([cand[i][0] for i in t_niv], mp[B][:, list(t_niv)].min(1).mean()),
            "trío nivel+γ": ([cand[i] for i in t_all], mp[B][:, list(t_all)].min(1).mean())}


if __name__ == "__main__":
    C = dict(np.load(R.CACHE))
    f019 = R.variantes(C, "envio", (0, 1, 2))["019"]
    fv1_rep = R.variantes(C, "envio", (0, 1, 2))["v1"]
    print(f"control: forma v1 reconstruida vs envio-02, máx |Δ| relativo {np.abs(fv1_rep / F_V1 - 1).max():.2e}")
    print(f"media ponderada: v1 {np.average(F_V1, weights=N):.4f} · 019 {np.average(f019, weights=N):.4f}")
    print("019/v1 − 1 por perfil:", np.round(f019 / F_V1 - 1, 4).tolist())
    formas = {"v1": F_V1, "019": f019}
    for sem in [int(s) for s in sys.argv[1:]] or [1, 2, 3]:
        for fv in formas:
            post = posterior(formas[fv], sem)
            q = lambda x: " ".join(f"{v:.3f}" for v in np.quantile(x, [.05, .5, .95]))  # noqa: E731
            print(f"\n[mc {sem}] verdad centrada en {fv}: aceptados {post['T'].size} | T {q(post['T'])} | "
                  f"γ {q(post['gam'])} | τ {q(post['tau'])}")
            for fe in formas:
                res = evaluar(post, formas[fe])
                print(f"  envíos con forma {fe}: " + " · ".join(
                    f"{k}: {v[0]} → {v[1]:.5f}" if isinstance(v, tuple) else f"{k}: {v:.5f}" for k, v in res.items()))
