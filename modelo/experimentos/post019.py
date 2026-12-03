"""Ficha 101: banco de posprocesado de la forma 019 sobre la caché datos/cache/rev019.npz, sin reentrenar.

Reusa formas()/mae_nivel_real() de revision_019.py. Cada variante se mide con los tríos de semillas (0-2, 3-5, 6-8)
y con las 9 semillas; la base es 019 con el mismo conjunto de semillas. Lo que se aprende (λ, w) se elige anidado:
con los pliegues distintos cuyo mes objetivo es otro, nunca con el propio.

Notación (por perfil k y mes fuente m): fm = forma LightGBM sin julio, ρ_km = r_km / c_km (residuo del perfil),
019 = 0.5·fm + 0.5·comp, comp = fm·media_m(ρ_km). Las variantes cambian cómo se resume ρ o cómo se mezcla.
Los conteos n_km (clientes por perfil y mes fuente) y el nivel L_m salen de datos/entrenamiento.csv; los pesos del
mes objetivo salen de los perfiles de su caché (no usan TARGET).

Uso:
  OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/post019.py      # ~1 min
Salida: datos/cache/post019.csv (MAE por variante × semillas × pliegue) y resumen en pantalla.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402
import revision_019 as R  # noqa: E402

SALIDA = Path(P.DATOS) / "cache" / "post019.csv"
PL6 = list(R.PLIEGUES)
PL5 = [p for p in PL6 if p != "adel_ago"]  # adel_ago es el mismo pliegue que lomo_ago
OBJ = {k: o for k, (_, o) in R.PLIEGUES.items()}
CONJ = {"t0": (0, 1, 2), "t1": (3, 4, 5), "t2": (6, 7, 8), "s9": tuple(range(9))}
COL = np.arange(20) % 5  # columna SOW_ENT (4 = 100 %)
FIL = np.arange(20) // 5  # fila AVANCE_CUO_TOT
LAMS = [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5]
WS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]


def conteos():
    d = pd.read_csv(f"{P.DATOS}/entrenamiento.csv", usecols=["FECHA", "TARGET", "AVANCE_CUO_TOT", "SOW_ENT"])
    d["P"] = P.perfil(d)
    d = d.dropna(subset=["P"])
    n = d.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="size").reindex(R.PERF)
    return n, d.groupby("FECHA").TARGET.mean()


def partes(C, clave, s, N, L):
    meses = sorted(R.PLIEGUES[clave][0]) if clave != "envio" else sorted(N.columns)
    sj = f"{clave}|sj1|po" in C
    k1 = f"{clave}|sj{int(sj)}|"
    fm, fh, comp = R.formas(C, clave, sj, s)
    fm0, fh0, _ = R.formas(C, clave, False, s)
    c1 = C[k1 + "ph_km"][list(s)].mean(0) / C[k1 + "ph_m"][list(s)].mean(0)[None, :]
    c0 = C[f"{clave}|sj0|ph_km"][list(s)].mean(0) / C[f"{clave}|sj0|ph_m"][list(s)].mean(0)[None, :]
    r = C[f"{clave}|r"]
    Pt = C[f"{clave}|P"] if f"{clave}|P" in C else pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv").ID_PERFIL
    nt = pd.Series(Pt).value_counts().reindex(R.PERF).to_numpy()  # clientes del mes objetivo (sin TARGET)
    return dict(meses=meses, fm=fm, fh=fh, comp=comp, fm0=fm0, fh0=fh0, r=r, rho=r / c1, rho0=r / c0,
                n=N[meses].to_numpy(float), L=L[meses].to_numpy(), nt=nt,
                ph=C[k1 + "ph_km"][list(s)].mean(0), ph_m=C[k1 + "ph_m"][list(s)].mean(0), po_k=C[k1 + "po_k"][list(s)].mean(0),
                po=C[k1 + "po"][list(s)].mean())


def media_pond(f, nt):
    return (f * nt).sum() / nt.sum()


def variantes(p):
    fm, rho, meses = p["fm"], p["rho"], p["meses"]
    lr = np.log(rho)
    M = len(meses)
    base = 0.5 * fm + 0.5 * p["comp"]
    mez = lambda q: 0.5 * fm + 0.5 * fm * q  # noqa: E731  forma 019 con otro resumen q_k del residuo
    V = {"019": base, "019_norm": base / media_pond(base, p["nt"])}
    rb = rho.mean(1)
    for lam in LAMS:
        if lam != 1.0:
            V[f"lambda_{lam}"] = mez(rb ** lam)
    for w in (0.3, 0.4, 0.6, 0.7):
        V[f"w_fm_{w}"] = w * fm + (1 - w) * p["comp"]
    V["c_con_julio"] = mez(p["rho0"].mean(1))
    V["geo"] = mez(np.exp(lr.mean(1)))
    sin_j = [i for i, m in enumerate(meses) if m != R.JUL] or list(range(M))
    V["sin_julio_media"] = mez(rho[:, sin_j].mean(1))
    V["mediana"] = mez(np.median(rho, 1))
    norm = [i for i, m in enumerate(meses) if m in (R.MAY, R.AGO)] or list(range(M))
    V["solo_may_ago"] = mez(rho[:, norm].mean(1))
    V["pond_clientes"] = mez((rho * p["n"]).sum(1) / p["n"].sum(1))
    nk = p["n"].sum(1)
    for kap in (5000, 20000):
        V[f"fiab_k{kap}"] = mez(1 + nk / (nk + kap) * (rb - 1))
    V["recorte_0.9_1.1"] = mez(np.clip(rho, 0.9, 1.1).mean(1))
    rc, cc = p["r"] * p["n"], (p["r"] / rho) * p["n"]  # tasa relativa observada y predicha × clientes
    for nom, g in (("por_columna", COL), ("por_fila", FIL)):
        q = np.zeros(20)
        for j in np.unique(g):
            q[g == j] = (rc[g == j].sum(0) / cc[g == j].sum(0)).mean()
        V[nom] = mez(q)
    A = lr.mean(1).reshape(4, 5)
    V["aditivo_fila_col"] = mez(np.exp((A.mean(1, keepdims=True) + A.mean(0, keepdims=True) - A.mean())).ravel())
    mismo = (np.sign(lr) == np.sign(lr[:, :1])).all(1)
    V["solo_mismo_signo"] = mez(np.where(mismo, rb, 1.0))
    for kap in (0.97, 1.03, 1.05):
        f = base * np.where(COL == 4, kap, 1.0)
        V[f"col100_{kap}"] = f / media_pond(f, p["nt"])
    for g in (0.95, 1.05):
        f = base ** g
        V[f"gamma_{g}"] = f * media_pond(base, p["nt"]) / media_pond(f, p["nt"])
    v1 = 0.5 * p["fm0"] + 0.5 * p["fh0"]
    for a in (0.25, 0.5, 0.75):
        V[f"mix_v1_{a}"] = a * base + (1 - a) * v1
    V["tres_fm_comp_fh"] = (fm + p["comp"] + p["fh"]) / 3
    V["019_y_sjcomp"] = 0.5 * base + 0.5 * p["comp"]
    if M > 1:
        q = np.array([np.delete(rho[k], np.argmax(np.abs(lr[k]))).mean() for k in range(20)])
    else:
        q = rb
    V["sin_mes_extremo"] = mez(q)
    # residuo en logit relativo al nivel de cada mes (si no, el salto de nivel de julio entra como residuo)
    obs, pre, phm = p["r"] * p["L"][None, :], p["ph"], p["ph_m"][None, :]
    dl = ((logit(obs) - logit(p["L"][None, :])) - (logit(pre) - logit(phm))).mean(1)
    V["comp_logit"] = 0.5 * fm + 0.5 * expit(logit(p["po_k"]) + dl) / p["po"]
    wr = np.arange(1, M + 1, dtype=float)
    V["reciente"] = mez((rho * wr).sum(1) / wr.sum())
    return V


def anidado(tab, prefijo, grid, nombre_grid, conj):
    """MAE del parámetro elegido con los pliegues distintos de otro mes objetivo (mismo conjunto de semillas)."""
    out = {}
    for clave in PL6:
        otros = [q for q in PL5 if OBJ[q] != OBJ[clave]]
        mejor = min(grid, key=lambda g: np.mean([tab[(nombre_grid(g), conj, q)] for q in otros]))
        out[clave] = (tab[(nombre_grid(mejor), conj, clave)], mejor)
    return out


def main():
    C = dict(np.load(R.CACHE))
    N, L = conteos()
    tab, envio = {}, {}
    for conj, s in CONJ.items():
        for clave in PL6:
            p = partes(C, clave, s, N, L)
            V = variantes(p)
            # grillas completas para el anidado (λ y w)
            for lam in LAMS:
                V.setdefault(f"g_lam_{lam}", 0.5 * p["fm"] + 0.5 * p["fm"] * p["rho"].mean(1) ** lam)
            for w in WS:
                V.setdefault(f"g_w_{w}", w * p["fm"] + (1 - w) * p["comp"])
            for v, f in V.items():
                tab[(v, conj, clave)] = R.mae_nivel_real(C, clave, f)
        Ve = variantes(partes(C, "envio", s, N, L))
        envio[conj] = {v: np.abs(f - Ve["019"]).mean() * 0.2 for v, f in Ve.items()}
    elegidos = {}
    for conj in CONJ:
        for nom, pref, grid in (("lambda_anidado", "g_lam_", LAMS), ("w_anidado", "g_w_", WS)):
            res = anidado(tab, pref, grid, lambda g, pref=pref: f"{pref}{g}", conj)
            for clave, (m, g) in res.items():
                tab[(nom, conj, clave)] = m
                elegidos[(nom, conj, clave)] = g
    filas = [dict(variante=v, semillas=c, pliegue=k, mae=m) for (v, c, k), m in tab.items() if not v.startswith("g_")]
    df = pd.DataFrame(filas)
    df.to_csv(SALIDA, index=False)
    ancho = df.pivot_table(index=["variante", "semillas"], columns="pliegue", values="mae")[PL6]
    ancho["prom6"] = ancho[PL6].mean(1)
    b = ancho.xs("019", level="variante")
    ancho["d"] = ancho.prom6 - b.prom6.reindex(ancho.index.get_level_values(1)).to_numpy()
    ancho["gana5"] = [(ancho.loc[i, PL5] < b.loc[i[1], PL5] - 1e-12).sum() for i in ancho.index]
    res = []
    for v in ancho.index.get_level_values(0).unique():
        a = ancho.loc[v]
        dt = [a.loc[t, "d"] for t in ("t0", "t1", "t2")]
        d9, g9 = a.loc["s9", "d"], a.loc["s9", "gana5"]
        est = sum(x < 0 for x in dt)
        ver = ("microtest OK" if d9 < -0.0002 and g9 >= 4 and est == 3 else
               "candidata a mezcla" if d9 < 0 and g9 >= 3 else "descartada") if v != "019" else "base"
        res.append(dict(variante=v, **{k: a.loc["s9", k] for k in PL6}, prom6_s9=a.loc["s9", "prom6"], d_s9=d9,
                        gana5_s9=g9, d_t0=dt[0], d_t1=dt[1], d_t2=dt[2], trios_mejor=est,
                        gana5_trios="/".join(str(int(a.loc[t, "gana5"])) for t in ("t0", "t1", "t2")),
                        dif_envio=envio["s9"].get(v, np.nan), veredicto=ver))
    R_ = pd.DataFrame(res).sort_values("d_s9")
    R_.to_csv(SALIDA.with_name("post019_resumen.csv"), index=False)
    pd.set_option("display.width", 300)
    pd.set_option("display.max_rows", 200)
    print(R_.round(5).to_string(index=False))
    # R8.3: 9 semillas frente a 3 (019, MAE prom6)
    t = [ancho.loc[("019", c), "prom6"] for c in ("t0", "t1", "t2")]
    print(f"\n019 prom6 por trío {np.round(t, 5).tolist()} | media tríos {np.mean(t):.5f} | 9 semillas "
          f"{ancho.loc[('019', 's9'), 'prom6']:.5f}")
    for c in ("t0", "t1", "t2"):
        print(f"019 {c} por pliegue:", ancho.loc[("019", c), PL6].round(5).tolist())
    print("019 s9 por pliegue:", ancho.loc[("019", "s9"), PL6].round(5).tolist())
    Fe = {c: variantes(partes(C, "envio", s, N, L))["019"] for c, s in CONJ.items()}
    M3 = np.stack([Fe[c] for c in ("t0", "t1", "t2")])
    print(f"envío 019: sd entre tríos ×0.2 máx {M3.std(0).max() * 0.2:.6f} | media |trío − s9|×0.2 "
          f"{np.abs(M3 - Fe['s9']).mean() * 0.2:.6f}")
    print("\nparámetros elegidos anidados (s9):",
          {f"{n}|{k}": elegidos[(n, 's9', k)] for n in ("lambda_anidado", "w_anidado") for k in PL6})
    # Control: la base reproduce la cifra de la revisión (semillas 0-2, prom6 0.00684)
    assert abs(ancho.loc[("019", "t0"), "prom6"] - 0.00684) < 5e-6, ancho.loc[("019", "t0"), "prom6"]
    # Control: λ=1 y w=0.5 de la grilla son exactamente 019
    for c in CONJ:
        for k in PL6:
            assert abs(tab[("g_lam_1.0", c, k)] - tab[("019", c, k)]) < 1e-12
            assert abs(tab[("g_w_0.5", c, k)] - tab[("019", c, k)]) < 1e-12


if __name__ == "__main__":
    main()
