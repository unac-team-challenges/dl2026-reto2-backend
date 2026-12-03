"""Revisión R02: ¿octubre se desvía por contraste γ o por la columna SOW_ENT = 100 % (ρ)? Diseño de envío-sondeo.

Dos modelos de la forma de octubre (forma 019 = f, media 1 ponderada por clientes de prueba):
  Mγ: p = T · g(f, γ) · e^η,  g = f^γ normalizada,                    γ ~ N(1, 0.10)
  Mρ: p = T · h(f, ρ) · e^η,  h = f · ρ en la columna 100, normalizada, log ρ ~ N(0, 0.08)
El prior de ρ sale de la razón tasa columna 100 / resto en may–ago (0.411, 0.457, 0.379, 0.414: sd log ≈ 0.08;
ver respuestas-revisor.md R9.3). Mismos priors de T y τ que revision_trio.py; mismas observaciones (SUBIDOS).

1. Comparación de modelos: con priors y EPS iguales, la razón de tasas de aceptación del ABC estima el factor de
   Bayes de Mρ frente a Mγ con los MAE públicos ya observados.
2. Diseño: para cada envío-sondeo candidato (forma 019, nivel L, ρ_env), se simula su MAE público bajo la mezcla
   de modelos (pesos = factor de Bayes), se fija la regla "tramo de MAE público → par que completa el trío con
   envio-03" (elegida en la mitad A de los sorteos) y se mide en la mitad B el E[MAE privado del mejor de 3].
   El sondeo se elige por ese número: así responde la pregunta y además es un buen final.

Uso: .venv/bin/python -u modelo/experimentos/revision_columna.py [semilla_mc]   (1 hilo)
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402
import revision_trio as T  # noqa: E402

COL100 = np.array([(i % 5) == 4 for i in range(20)])
SD_LOGRHO = 0.08


def h(f, rho):
    """Forma f con la columna 100 multiplicada por ρ (escalar o vector), media 1 ponderada por clientes de prueba."""
    x = np.where(COL100[None, :], f[None, :] * np.atleast_1d(rho)[:, None], f[None, :])
    return x / np.average(x, weights=T.N, axis=1)[:, None]


def posterior(f, modelo, semilla, lotes=200, n=200_000):
    """ABC con las observaciones de T.SUBIDOS. Devuelve sorteos aceptados y la tasa de aceptación."""
    rng = np.random.default_rng(semilla)
    acc = {k: [] for k in ("T", "par", "tau", "r", "S")}
    for _ in range(lotes):
        Tt = rng.uniform(0.17, 0.235, n)
        par = rng.normal(1, 0.10, n) if modelo == "gamma" else np.exp(rng.normal(0, SD_LOGRHO, n))
        tau = rng.uniform(0, 0.08, n)
        forma = T.g(f, par) if modelo == "gamma" else h(f, par)
        p = np.clip(Tt[:, None] * forma * np.exp(rng.normal(0, 1, (n, 20)) * tau[:, None]), 0, 1)
        r = rng.binomial(T.N[None, :], p) / T.N[None, :]
        S = np.argsort(rng.random((n, 20)), 1)[:, :6]
        rS = np.take_along_axis(r, S, 1)
        mae = np.stack([np.abs(s[S] - rS).mean(1) for s in T.SUB_OBS], 1)
        ok = (np.abs(mae - T.OBS) < T.EPS).all(1)
        for k, v in zip(acc, (Tt, par, tau, r, S)):
            acc[k].append(v[ok])
    out = {k: np.concatenate(v) for k, v in acc.items()}
    out["tasa"] = out["T"].size / (lotes * n)
    return out


if __name__ == "__main__":
    sem = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    C = dict(np.load(R.CACHE))
    f = R.variantes(C, "envio", (0, 1, 2))["019"]
    f = f / np.average(f, weights=T.N)
    pg, pr = posterior(f, "gamma", sem), posterior(f, "rho", sem + 100)
    bf = pr["tasa"] / pg["tasa"]
    q = lambda x: " ".join(f"{v:.3f}" for v in np.quantile(x, [.05, .5, .95]))  # noqa: E731
    print(f"[mc {sem}] aceptación Mγ {pg['tasa']:.2e} ({pg['T'].size}) · Mρ {pr['tasa']:.2e} ({pr['T'].size}) · "
          f"factor de Bayes ρ/γ = {bf:.2f}")
    print(f"  Mγ: T {q(pg['T'])} · γ {q(pg['par'])} · τ {q(pg['tau'])}")
    print(f"  Mρ: T {q(pr['T'])} · ρ {q(pr['par'])} · τ {q(pr['tau'])}")
    # mezcla de los dos posteriores con peso de modelo ∝ factor de Bayes (submuestreo, sin reemplazo)
    rng = np.random.default_rng(sem + 7)
    w_rho = bf / (1 + bf)
    k = min(pg["T"].size, pr["T"].size)
    ng, nr = int(round(k * (1 - w_rho))), int(round(k * w_rho))
    ig, ir = rng.choice(pg["T"].size, ng, replace=False), rng.choice(pr["T"].size, nr, replace=False)
    mix = {key: np.concatenate([pg[key][ig], pr[key][ir]]) for key in ("T", "r", "S")}
    es_rho = np.r_[np.zeros(ng, bool), np.ones(nr, bool)]
    print(f"  mezcla: {ng} sorteos Mγ + {nr} sorteos Mρ (peso Mρ {w_rho:.2f})")
    # candidatos para completar el trío: niveles × (γ o ρ) sobre la forma 019
    LG = np.round(np.arange(0.1875, 0.2151, 0.0025), 4)
    cand = [(L, "γ", G) for L in LG for G in (0.90, 0.95, 1.0, 1.05, 1.10)] + \
           [(L, "ρ", P) for L in LG for P in (0.85, 0.90, 0.95, 1.05, 1.10, 1.15)]
    subs = np.stack([L * (T.g(f, v)[0] if tipo == "γ" else h(f, v)[0]) for L, tipo, v in cand])
    mp = T.mae_priv(mix, subs)
    ult = T.mae_priv(mix, T.SUB_OBS[-1:])[:, 0]            # envio-03, ya subido
    A = np.arange(mp.shape[0]) % 2 == 0
    B = ~A
    top = np.argsort(mp[A].mean(0))[:30]
    v_sin = min(itertools.combinations(top, 2), key=lambda c: np.minimum(ult[A], mp[A][:, list(c)].min(1)).mean())
    base = np.minimum(ult[B], mp[B][:, list(v_sin)].min(1)).mean()
    print(f"  sin sondeo: envio-03 + {[cand[i] for i in v_sin]} → B {base:.5f}")
    for nombre, sel in (("solo sorteos Mγ", ~es_rho), ("solo sorteos Mρ", es_rho)):
        print(f"    ese par, medido en {nombre} (B): {np.minimum(ult[B & sel], mp[B & sel][:, list(v_sin)].min(1)).mean():.5f}")
    # sondeo: el envío 04 es uno de los candidatos; su MAE público se observa y se eligen 05 (y la terna final) después
    rS = lambda s: np.abs(s[mix["S"]] - np.take_along_axis(mix["r"], mix["S"], 1)).mean(1)  # noqa: E731
    filas = []
    for j in top[:20]:
        m4 = rS(subs[j])
        cortes = np.quantile(m4[A], [0, 0.25, 0.5, 0.75, 1])
        tramo = np.clip(np.searchsorted(cortes, m4, side="right") - 1, 0, 3)
        tot = 0.0
        for t in range(4):
            a, b = A & (tramo == t), B & (tramo == t)
            mejor = min(top, key=lambda i: np.minimum(np.minimum(ult[a], mp[a][:, j]), mp[a][:, i]).mean())
            tot += np.minimum(np.minimum(ult[b], mp[b][:, j]), mp[b][:, mejor]).sum()
        # cuánto separa el sondeo los dos modelos: diferencia de medianas del MAE público esperado
        sep = abs(np.median(m4[es_rho]) - np.median(m4[~es_rho])) / np.std(m4)
        filas.append((tot / B.sum(), cand[j], sep, cortes))
    filas.sort(key=lambda x: x[0])
    print("  mejores envíos-sondeo (E[MAE privado del mejor de 3] con regla, B) · separación γ/ρ (en sd):")
    for v, c, sep, cortes in filas[:6]:
        print(f"    {c}: {v:.5f} · separación {sep:.2f} · cuartiles de MAE público {np.round(cortes, 4).tolist()}")
