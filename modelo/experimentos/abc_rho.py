"""Fichas 150-159: modelo de octubre "ρ" (columna SOW_ENT = 100 % × κ) frente al contraste γ, con el ABC de
revision_trio.py (tasas EXACTAS de los envíos subidos, unidades L · g con media 1 ponderada por clientes de prueba).

Modelos de la verdad de octubre (todos con T ~ U(0.17, 0.235), τ ~ U(0, 0.08), η_k ~ N(0, τ²)):
  p_k = T · h_k(γ, κ, w) · e^η_k,  h = [(1 − w) · f019 + w · fv1]^γ con la columna 100 (P05, P10, P15, P20) × κ,
  renormalizada a media 1 ponderada por clientes de prueba.
  nulo: γ = κ = 1 · γ: γ ~ N(1, 0.10) · κ: κ ~ N(1, 0.08) · γκ: los dos · variantes de sensibilidad (sd de κ,
  verdad v1 o mezcla w ~ U(0, 1), τ propio de la columna 100).
Los modelos comparten los números aleatorios (T, τ, η, S, ruido binomial): la razón de tasas de aceptación
(≈ factor de Bayes) tiene poca varianza de Monte Carlo. Ruido binomial con aproximación normal redondeada a k/n
(shortcut: n ≥ 1498 y p ≈ 0.1-0.3; `--exacto` usa rng.binomial, sin números comunes, para comprobarlo).

Salidas: datos/cache/abc_rho.csv (formato largo: seccion, modelo, semilla, clave, valor, detalle).
Estado: cerrado por el revisor (3 dic) antes de la corrida larga; datos/cache/abc_rho_humo.csv es solo la prueba
de humo (3 lotes, ~150 aceptados por modelo: no concluyente). Lo medido de verdad es `calibrar`:
  .venv/bin/python modelo/experimentos/abc_rho.py calibrar   → datos/cache/abc_rho.csv (segundos)
  κ real por pliegue (ρ real / ρ implícito de 019) y valor del oráculo de γ, de κ y de ambos con nivel real.
Uso: OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/abc_rho.py [lotes] [semilla ...] [--exacto]
     (por defecto 60 lotes de 200 000 sorteos y semillas 1 2 3; ~6 min por semilla, 1 hilo)
"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402
import revision_trio as RT  # noqa: E402  (SUB_OBS, OBS, F_V1, N, EPS, LG)

N, OBS, SUB, EPS = RT.N, RT.OBS[:3], RT.SUB_OBS[:3], RT.EPS  # los 3 envíos de la ficha 150 (01–03)
COL = np.array([4, 9, 14, 19])  # P05, P10, P15, P20: SOW_ENT = 100 %
# modelo: (sd γ, sd κ, w de la mezcla v1: número o "U", τ máx extra de la columna 100)
MODELOS = {"nulo": (0, 0, 0, 0), "γ": (0.10, 0, 0, 0), "κ": (0, 0.08, 0, 0), "γκ": (0.10, 0.08, 0, 0),
           "κ04": (0, 0.04, 0, 0), "κ12": (0, 0.12, 0, 0), "κ_v1": (0, 0.08, 1, 0), "γ_v1": (0.10, 0, 1, 0),
           "κ_mix": (0, 0.08, "U", 0), "κ_τ100": (0, 0.08, 0, 0.10)}
GG = np.array([0.85, 0.90, 0.95, 1.0, 1.05, 1.10])
KG = np.array([0.85, 0.90, 0.95, 1.0, 1.05, 1.10, 1.15, 1.20])


def h(f, gam, kap):
    """Forma (sorteos × 20): f (20,) o (n, 20) elevada a γ, columna 100 × κ, media 1 ponderada por N."""
    x = np.atleast_2d(f) ** np.atleast_1d(gam)[:, None]
    x = x * np.where(np.isin(np.arange(20), COL), np.atleast_1d(kap)[:, None], 1.0)
    return x / np.average(x, weights=N, axis=1)[:, None]


def posterior(f019, semilla, lotes, n=200_000, exacto=False):
    """Sorteos aceptados por modelo (|MAE público simulado − observado| < EPS en los 3 envíos) y nº total."""
    rng = np.random.default_rng(semilla)
    acc = {m: [] for m in MODELOS}
    for _ in range(lotes):
        T = rng.uniform(0.17, 0.235, n)
        tau = rng.uniform(0, 0.08, n)
        zg, zk, w_u, t100 = rng.normal(size=n), rng.normal(size=n), rng.random(n), rng.random(n)
        ze = rng.normal(size=(n, 20))
        zb = rng.normal(size=(n, 20)) if not exacto else None
        S = np.argsort(rng.random((n, 20)), 1)[:, :6]
        tk = lambda x: np.take_along_axis(x, S, 1)  # noqa: E731
        zeS, NS, colS = tk(ze), N[S], np.isin(S, COL)
        zbS = tk(zb) if not exacto else None
        es100 = np.isin(np.arange(20), COL)

        def tasa(p, z, nn):  # ruido binomial: normal redondeada a k/n o exacto
            if exacto:
                return rng.binomial(nn, p) / nn
            return np.round(np.clip(p + np.sqrt(p * (1 - p) / nn) * z, 0, 1) * nn) / nn

        for m, (sg, sk, wm, t1) in MODELOS.items():
            gam, kap = 1 + sg * zg, 1 + sk * zk
            w = w_u if wm == "U" else np.full(n, float(wm))
            f = f019 if wm == 0 else (1 - w)[:, None] * f019 + w[:, None] * RT.F_V1
            hh = h(f, gam, kap)
            pS = np.clip(T[:, None] * tk(hh) * np.exp(zeS * (tau[:, None] + t1 * t100[:, None] * colS)), 1e-6, 1 - 1e-6)
            rS = tasa(pS, zbS, NS)
            dev = np.stack([np.abs(s[S] - rS).mean(1) for s in SUB], 1) - OBS
            ok = (np.abs(dev) < EPS).all(1)
            # los 14 perfiles privados solo para los aceptados (η y ruido son independientes entre perfiles)
            p = np.clip(T[ok, None] * hh[ok] * np.exp(ze[ok] * (tau[ok, None] + t1 * t100[ok, None] * es100)),
                        1e-6, 1 - 1e-6)
            r = tasa(p, None if exacto else zb[ok], N[None, :])
            np.put_along_axis(r, S[ok], rS[ok], 1)
            acc[m].append(dict(T=T[ok], gam=gam[ok], kap=kap[ok], tau=tau[ok], w=w[ok], r=r, S=S[ok],
                               dmax=np.abs(dev[ok]).max(1)))
    return {m: {k: np.concatenate([a[k] for a in v]) for k in v[0]} for m, v in acc.items()}, lotes * n


def mae_priv(post, subs):
    priv = np.ones_like(post["r"], dtype=bool)
    np.put_along_axis(priv, post["S"], False, 1)
    return np.stack([(np.abs(s[None, :] - post["r"]) * priv).sum(1) / 14 for s in subs], 1)


def candidatos(f019):
    """Pool: L · h(f019, γ, κ) en la rejilla + los 3 envíos subidos (elegibles como finales)."""
    cand = [(L, G, K) for L in RT.LG for G in GG for K in KG]
    subs = [L * h(f019, G, K)[0] for L, G, K in cand]
    return cand + ["envio-01", "envio-02", "envio-03"], np.stack(subs + list(SUB))


def mejor_trio(mA, idx, fijo=None, top=40):
    """Mejor trío (o par que acompaña a `fijo`) dentro de idx, elegido por E[min] en las filas mA."""
    idx = np.asarray(idx)
    idx = idx[np.argsort(mA[:, idx].mean(0))[:top]]
    base = mA[:, fijo] if fijo is not None else np.full(mA.shape[0], np.inf)
    k = 2 if fijo is not None else 3
    return min(itertools.combinations(idx, k), key=lambda c: np.minimum(base, mA[:, list(c)].min(1)).mean())


def estrategias(cand, mA, mB):
    """E[MAE privado] en B de cada estrategia elegida en A. Devuelve {nombre: (elección, valor)}."""
    nC = len(cand) - 3
    sel = lambda cond: [i for i in range(nC) if cond(cand[i])]  # noqa: E731
    e3 = len(cand) - 1
    out = {"envio-03 solo": (("envio-03",), mB[:, e3].mean()), "envio-02 solo": (("envio-02",), mB[:, e3 - 1].mean())}
    i1 = int(np.argmin(mA.mean(0)))
    out["a único"] = ((cand[i1],), mB[:, i1].mean())
    for nom, idx in [("b trío niveles", sel(lambda c: c[1] == 1 and c[2] == 1)),
                     ("c trío nivel+γ", sel(lambda c: c[2] == 1)), ("d trío nivel+κ", sel(lambda c: c[1] == 1)),
                     ("e trío mixto", list(range(len(cand))))]:
        t = mejor_trio(mA, idx)
        out[nom] = (tuple(cand[i] for i in t), mB[:, list(t)].min(1).mean())
    for nom, idx in [("f envio-03 + par mixto", list(range(len(cand) - 1))),
                     ("g envio-03 + par niveles", sel(lambda c: c[1] == 1 and c[2] == 1)),
                     ("h envio-03 + par nivel+κ", sel(lambda c: c[1] == 1))]:
        p = mejor_trio(mA, idx, fijo=e3)
        out[nom] = (("envio-03",) + tuple(cand[i] for i in p), np.minimum(mB[:, e3], mB[:, list(p)].min(1)).mean())
    out["oráculo de candidato"] = (("—",), mB.min(1).mean())
    return out


def voi(post, f019, cand, mp, bins=10):
    """Valor de un envío extra de sondeo: se observa su MAE público, se elige después (dentro del bin)."""
    out = []
    e3 = len(cand) - 1
    A = np.arange(mp.shape[0]) % 2 == 0
    rS = np.take_along_axis(post["r"], post["S"], 1)
    sondas = {"κ 1.10": (0.2, 1, 1.10), "κ 0.90": (0.2, 1, 0.90), "κ 1.20": (0.2, 1, 1.20),
              "nivel 0.210": (0.21, 1, 1), "nivel 0.190": (0.19, 1, 1), "γ 1.10": (0.2, 1.10, 1)}
    base1 = mp[~A][:, int(np.argmin(mp[A].mean(0)))].mean()
    pA = mejor_trio(mp[A], range(len(cand) - 1), fijo=e3, top=30)
    base3 = np.minimum(mp[~A][:, e3], mp[~A][:, list(pA)].min(1)).mean()
    for nom, (L, G, K) in sondas.items():
        s = L * h(f019, G, K)[0]
        m = np.abs(s[post["S"]] - rS).mean(1)
        msp = np.concatenate([mp, mae_priv(post, [s])], 1)  # la sonda también es elegible como final
        b = np.clip(np.searchsorted(np.quantile(m, np.linspace(0, 1, bins + 1)), m, side="right") - 1, 0, bins - 1)
        t1 = t3 = o1 = 0.0
        for i in range(bins):
            Ai, Bi = (b == i) & A, (b == i) & ~A
            t1 += msp[Bi][:, int(np.argmin(msp[Ai].mean(0)))].sum()
            o1 += msp[Bi].mean(0).min() * Bi.sum()  # cota optimista: elegir en las mismas filas
            p = mejor_trio(msp[Ai], range(msp.shape[1]), fijo=e3, top=30)
            t3 += np.minimum(msp[Bi][:, e3], msp[Bi][:, list(p)].min(1)).sum()
        nB = (~A).sum()
        o1 = mp[~A].mean(0).min() - o1 / nB
        sd_kb = np.sqrt(np.mean([post["kap"][b == i].var() for i in range(bins)]))
        out.append((nom, base1 - t1 / nB, o1, base3 - t3 / nB, np.corrcoef(m, post["kap"])[0, 1] if post["kap"].std() > 0
                    else np.nan, post["kap"].std(), sd_kb,
                    np.corrcoef(m, post["T"])[0, 1]))
    return out


def fmt(e):
    return " ".join(x if isinstance(x, str) else "(" + ",".join(f"{v:g}" for v in x) + ")" for x in e)


def calibrar():
    """κ real de cada pliegue y MAE con oráculo de γ / κ / ambos (nivel real), forma 019, 3 tríos de semillas."""
    C = dict(np.load(R.CACHE))
    c = np.isin(np.arange(20), COL)
    G = np.round(np.arange(0.70, 1.305, 0.01), 2)
    filas = []
    for pl in ("lomo_may", "lomo_jun", "lomo_ago", "adel_jun", "adel_ago_hueco"):
        y, Pk = C[pl + "|y"], C[pl + "|P"]
        g = pd.Series(y).groupby(Pk)
        real, n, L = g.mean().reindex(R.PERF).to_numpy(), g.size().reindex(R.PERF).to_numpy(), y.mean()
        rho = lambda f: np.average(f[c], weights=n[c]) / np.average(f[~c], weights=n[~c])  # noqa: E731
        for tr in R.TRIOS:
            f = R.variantes(C, pl, tr)["019"]
            x = lambda gam, kap: f ** gam * np.where(c, kap, 1)  # noqa: E731
            mae = lambda gam, kap: np.abs(L * x(gam, kap) / np.average(x(gam, kap), weights=n) - real).mean()  # noqa: E731
            filas += [(pl, tr[0], "kappa_real", rho(real) / rho(f)), (pl, tr[0], "mae_019", mae(1, 1)),
                      (pl, tr[0], "mae_oraculo_gamma", min(mae(a, 1) for a in G)),
                      (pl, tr[0], "mae_oraculo_kappa", min(mae(1, k) for k in G)),
                      (pl, tr[0], "mae_oraculo_ambos", min(mae(a, k) for a in G[::3] for k in G[::3]))]
    d = pd.DataFrame(filas, columns=["pliegue", "trio", "clave", "valor"])
    d.to_csv("datos/cache/abc_rho.csv", index=False)
    print(d.pivot_table(index="pliegue", columns="clave", values="valor").round(5).to_string())


if __name__ == "__main__" and sys.argv[1:2] == ["calibrar"]:
    calibrar()
elif __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    exacto = "--exacto" in sys.argv
    lotes = int(args[0]) if args else 60
    semillas = [int(s) for s in args[1:]] or [1, 2, 3]
    C = dict(np.load(R.CACHE))
    f019 = R.variantes(C, "envio", (0, 1, 2))["019"]
    assert np.allclose(SUB[2], 0.2 * h(f019, 0.9, 1)[0], rtol=1e-4), "envio-03 ≠ 0.200 · g(019, 0.90)"
    cand, subs = candidatos(f019)
    filas, posts = [], []
    salida = Path("datos/cache/abc_rho" + ("_exacto" if exacto else "") + ".csv")
    for sem in semillas:
        post, tot = posterior(f019, sem, lotes, exacto=exacto)
        q = lambda x: " ".join(f"{v:.3f}" for v in np.quantile(x, [.05, .5, .95]))  # noqa: E731
        print(f"\n[mc {sem}] sorteos {tot:,}")
        for m, P in post.items():
            na, na2 = P["T"].size, int((P["dmax"] < EPS / 2).sum())
            filas += [("aceptacion", m, sem, "aceptados", na, ""), ("aceptacion", m, sem, "aceptados_eps0.0002", na2, ""),
                      ("aceptacion", m, sem, "BF_vs_γ", na / max(post["γ"]["T"].size, 1), ""),
                      ("aceptacion", m, sem, "BF_vs_γ_eps0.0002", na2 / max(int((post["γ"]["dmax"] < EPS / 2).sum()), 1), "")]
            filas += [("posterior", m, sem, k + "_" + s, v, "") for k in ("T", "gam", "kap", "tau", "w")
                      for s, v in zip(("p05", "p50", "p95"), np.quantile(P[k], [.05, .5, .95]))]
            print(f"  {m:7s} aceptados {na:6d} (eps/2 {na2:5d}) · T {q(P['T'])} · γ {q(P['gam'])} · κ {q(P['kap'])}"
                  f" · τ {q(P['tau'])} · w {q(P['w'])}")
        if exacto:
            continue
        for m in ("γ", "κ", "γκ", "nulo", "κ_v1", "κ_mix", "κ04", "κ12", "κ_τ100", "γ_v1"):
            P = post[m]
            mp = mae_priv(P, subs)
            A = np.arange(mp.shape[0]) % 2 == 0
            res = estrategias(cand, mp[A], mp[~A])
            print(f"  [{m}] n={mp.shape[0]} " + " · ".join(f"{k}: {fmt(e)} → {v:.5f}" for k, (e, v) in res.items()))
            filas += [("estrategia", m, sem, k, v, fmt(e)) for k, (e, v) in res.items()]
        posts.append(post)
        pd.DataFrame(filas, columns=["seccion", "modelo", "semilla", "clave", "valor", "detalle"]).to_csv(salida, index=False)
    if not exacto:  # con todas las semillas juntas: más filas por bin para el VOI y el cruce
        pool = {m: {k: np.concatenate([P[m][k] for P in posts]) for k in posts[0][m]} for m in MODELOS}
        for m in ("γ", "κ", "γκ", "κ_v1"):
            mp = mae_priv(pool[m], subs)
            A = np.arange(mp.shape[0]) % 2 == 0
            res = estrategias(cand, mp[A], mp[~A])
            print(f"  [{m} todas] n={mp.shape[0]} " + " · ".join(f"{k}: {fmt(e)} → {v:.5f}" for k, (e, v) in res.items()))
            filas += [("estrategia", m, "todas", k, v, fmt(e)) for k, (e, v) in res.items()]
            for nom, g1, o1, g3, ck, sk, skb, cT in voi(pool[m], f019, cand, mp):
                print(f"    VOI sonda {nom}: único {g1:+.5f} (cota optimista {o1:+.5f}) · env03+par {g3:+.5f} · "
                      f"corr(MAE, κ) {ck:+.2f} sd κ {sk:.3f}→{skb:.3f} · corr(MAE, T) {cT:+.2f}")
                filas += [("voi", m, "todas", nom + " | ganancia único", g1, ""),
                          ("voi", m, "todas", nom + " | ganancia único optimista", o1, ""),
                          ("voi", m, "todas", nom + " | ganancia env03+par", g3, ""),
                          ("voi", m, "todas", nom + " | corr MAE-κ", ck, ""),
                          ("voi", m, "todas", nom + " | sd κ post→bin", skb, f"{sk:.4f}"),
                          ("voi", m, "todas", nom + " | corr MAE-T", cT, "")]
        # robustez: par que completa envio-03 elegido bajo un modelo (mitad A), medido bajo otro (mitad B)
        mps = {m: mae_priv(pool[m], subs) for m in ("γ", "κ", "γκ", "κ_v1")}
        e3 = len(cand) - 1
        for me, mpe in mps.items():
            A = np.arange(mpe.shape[0]) % 2 == 0
            p = mejor_trio(mpe[A], range(len(cand) - 1), fijo=e3)
            for mv, mpv in mps.items():
                Bv = np.arange(mpv.shape[0]) % 2 == 1
                v = np.minimum(mpv[Bv][:, e3], mpv[Bv][:, list(p)].min(1)).mean()
                filas.append(("cruce", mv, "todas", "par elegido bajo " + me, v, fmt([cand[i] for i in p])))
                print(f"    cruce: par de {me} {fmt([cand[i] for i in p])} medido en {mv}: {v:.5f}")
    pd.DataFrame(filas, columns=["seccion", "modelo", "semilla", "clave", "valor", "detalle"]).to_csv(salida, index=False)
    print("guardado", salida)
