"""Banco 400 (ficha 400): más de 200 variantes de forma sobre 019, medidas con 9 semillas, 5 pliegues distintos y julio.

Orientación (envíos 02–05 y R9–R16): la forma 019 = 0.5 · fm + 0.5 · fm · ā, con fm la forma de LightGBM sin julio y
ā el residuo histórico por perfil (r/c) promediado entre meses fuente. El error que queda es episódico (junio γ 0.87,
julio γ 1.10; columna 100 y fila ≥ 65 %). Las familias tocan justo eso: cuánto residuo usar, cómo promediarlo entre
meses, qué contraste dar, y en qué filas o columnas.

CRITERIOS FIJADOS ANTES DE CORRER (3 dic, 11:45):
  pasa (R11/R16): Δ5 ≤ −0.0003 contra 019 con 9 semillas, gana ≥ 5 de 6 pliegues en los 3 tríos, Δ julio ≤ 0.
  candidata: Δ5 ≤ −0.0001 en los 3 tríos, gana ≥ 3 de 5 con 9 semillas y Δ julio ≤ 0.
  Selección (R13/R14): (1) anidada por mes: para cada mes X ∈ {may, jun, ago} se elige la mejor variante con los
  pliegues que NO tienen a X como objetivo y se mide en los que sí; (2) las 10 mejores por Δ5 se congelan y solo
  entonces se mira julio; su Δ julio se compara con el nulo de todas las variantes (percentil).
Ningún parámetro se elige mirando el mes evaluado: toda la rejilla se reporta.

Uso: scripts/correr.sh investigador .venv/bin/python modelo/experimentos/banco400.py
Salida: datos/cache/banco400.csv (variante × pliegue × semillas) y datos/cache/banco400_resumen.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodos_externos as M  # noqa: E402

PLIEGUES = {**M.PLIEGUES, "julio": ("E", [M.MAY, M.JUN, M.AGO], M.JUL)}
OBJ = {"lomo_may": "may", "lomo_jun": "jun", "lomo_ago": "ago", "adel_jun": "jun", "adel_ago_hueco": "ago"}
FILA = np.arange(20) // 5  # 0: avance < 25 … 3: avance ≥ 65
COL = np.arange(20) % 5    # 4: SOW_ENT = 100 %
IDX = {"may": 0, "jun": 1, "jul": 2, "ago": 3}


def _gammas(lr):
    if len(lr) == 1:
        return np.ones(1)
    return np.array([np.polyfit(np.mean([x for j, x in enumerate(lr) if j != i], 0), lr[i], 1)[0]
                     for i in range(len(lr))])


def _renorm(f, n):
    return f / ((f * n).sum() / n.sum())


def _gamma(f, g, n):
    return _renorm(f ** g, n) * ((f * n).sum() / n.sum())


def _huber(x, d, it=50):
    """Media de Huber por fila (perfil) de x (20 × S), umbral d en escala log."""
    m = np.median(x, 1)
    for _ in range(it):
        r = x - m[:, None]
        w = np.where(np.abs(r) <= d, 1.0, d / np.maximum(np.abs(r), 1e-12))
        m = (w * x).sum(1) / w.sum(1)
    return m


def variantes(D, pl):
    mod, S, T = PLIEGUES[pl]
    p, q = D.p[mod], D.q[mod]
    tm = D.mes[T]
    nT = np.bincount(D.k[tm], minlength=20).astype(float)
    fm = D.gm(p, tm) / p[tm].mean()
    fmq = D.gm(q, tm) / q[tm].mean()
    r = np.stack([D.gm(D.y, D.mes[m]) / D.nivel[m] for m in S], 1)
    c = np.stack([D.gm(p, D.mes[m]) / p[D.mes[m]].mean() for m in S], 1)
    cq = np.stack([D.gm(q, D.mes[m]) / q[D.mes[m]].mean() for m in S], 1)
    n = np.stack([np.bincount(D.k[D.mes[m]], minlength=20) for m in S], 1).astype(float)
    a = r / c
    la = np.log(a)
    g = _gammas([np.log(r[:, i]) for i in range(len(S))])
    t_idx = np.array([IDX[{"05": "may", "06": "jun", "07": "jul", "08": "ago"}[m[5:7]]] for m in S])
    t_obj = IDX[{"05": "may", "06": "jun", "07": "jul", "08": "ago"}[T[5:7]]]
    ab = a.mean(1)
    rb = r.mean(1)

    def mix(abar, w=0.5, lam=1.0):
        return w * fm + (1 - w) * fm * abar ** lam

    def wmean(x, w):
        w = np.broadcast_to(w, x.shape)
        return (x * w).sum(1) / w.sum(1)

    V = {"019": mix(ab)}
    # F1 peso de LightGBM frente a comp
    for w in np.round(np.arange(0, 1.01, 0.1), 1):
        if w != 0.5:
            V[f"F01_w{w}"] = mix(ab, w)
    # F2 exponente del residuo
    for lam in (0, 0.25, 0.5, 0.75, 1.25, 1.5, 2):
        V[f"F02_lam{lam}"] = mix(ab, lam=lam)
    # F3 cómo resumir el residuo entre meses
    V["F03_mediana"] = mix(np.median(a, 1))
    V["F03_geometrica"] = mix(np.exp(la.mean(1)))
    V["F03_armonica"] = mix(1 / (1 / a).mean(1))
    V["F03_recorte_extremos"] = mix((a.sum(1) - a.max(1) - a.min(1)) / (len(S) - 2) if len(S) >= 3 else ab)
    V["F03_recencia_123"] = mix(wmean(a, np.argsort(np.argsort(t_idx)) + 1.0))
    V["F03_por_clientes"] = mix(wmean(a, n))
    sj = t_idx != IDX["jul"]
    V["F03_sin_julio"] = mix(a[:, sj].mean(1) if sj.any() else ab)
    V["F03_varianza_binomial"] = mix(wmean(a, n * c ** 2 / np.maximum(r * (1 - np.clip(r * 0.2, 0, 0.99)), 1e-9)))
    # F4 meses fuente por normalidad (306 y su familia)
    def w306(eps=0.01, pw=2):
        return 1 / (np.abs(g - 1) ** pw + eps)
    V["F04_306_eps0.01"] = mix(wmean(a, w306()))
    for eps in (0.001, 0.003, 0.03, 0.1, 0.3, 1.0):
        V[f"F04_eps{eps}"] = mix(wmean(a, w306(eps)))
    for pw in (1, 4):
        V[f"F04_pot{pw}"] = mix(wmean(a, w306(0.01 if pw == 1 else 1e-4, pw)))
    for s in (0.02, 0.05, 0.1, 0.2):
        V[f"F04_nucleo_exp{s}"] = mix(wmean(a, np.exp(-np.abs(g - 1) / s)))
    for t in (0.05, 0.08, 0.1, 0.15):
        keep = np.abs(g - 1) <= t
        V[f"F04_corte{t}"] = mix(a[:, keep].mean(1) if keep.any() else ab)
    a306 = wmean(a, w306())
    # F5 306 combinada con λ y w
    for lam in (0.5, 1.5):
        V[f"F05_306_lam{lam}"] = mix(a306, lam=lam)
    for w in (0.3, 0.7):
        V[f"F05_306_w{w}"] = mix(a306, w)
    # F6 histórica simple (estilo v1, sin comp)
    r306 = wmean(r, w306())
    for w in (0.3, 0.5, 0.7):
        V[f"F06_v1hist_w{w}"] = w * fm + (1 - w) * rb
        V[f"F06_v1hist306_w{w}"] = w * fm + (1 - w) * r306
    # F7 contraste global (rejilla completa, no se elige)
    for gg in (0.85, 0.9, 0.95, 1.05, 1.1, 1.15):
        V[f"F07_gamma{gg}"] = _gamma(V["019"], gg, nT)
    # F8 contraste igualado al de las fuentes
    V["F08_gamma_media_fuentes"] = _gamma(V["019"], 1 / g.mean(), nT)
    V["F08_gamma_mediana_fuentes"] = _gamma(V["019"], 1 / np.median(g), nT)
    V["F08_gamma_fuente_reciente"] = _gamma(V["019"], 1 / g[np.argmax(t_idx)], nT)
    V["F08_gamma_media_fuentes_inv"] = _gamma(V["019"], g.mean(), nT)
    # F9 des-contraste parcial de cada fuente
    for s in (0.25, 0.5, 0.75):
        rr = np.stack([np.exp(np.log(r[:, i]) / g[i] ** s) for i in range(len(S))], 1)
        V[f"F09_descontraste{s}"] = mix((rr / c).mean(1))
    # F10 encogimiento por perfil n/(n+κ)
    ntot = n.sum(1)
    for kap in (1e3, 3e3, 1e4, 3e4, 1e5):
        V[f"F10_kappa{int(kap)}"] = mix(1 + ntot / (ntot + kap) * (ab - 1))
    # F11 recorte del residuo
    for cc in (0.03, 0.05, 0.1, 0.2):
        V[f"F11_recorte{cc}"] = mix(np.clip(ab, 1 - cc, 1 + cc))
    # F12 exponente por columna o fila
    for nombre, sel in (("col100", COL == 4), ("resto_col", COL != 4), ("fila_ge65", FILA == 3), ("fila_lt25", FILA == 0)):
        for lam in (0, 0.5, 1.5, 2):
            V[f"F12_{nombre}_lam{lam}"] = 0.5 * fm + 0.5 * fm * ab ** np.where(sel, lam, 1.0)
    # F13 estructura del log-residuo (4 × 5)
    L = np.log(ab).reshape(4, 5)
    mu = L.mean()
    V["F13_solo_fila"] = mix(np.exp(np.repeat(L.mean(1), 5)))
    V["F13_solo_columna"] = mix(np.exp(np.tile(L.mean(0), 4)))
    V["F13_fila_mas_columna"] = mix(np.exp((L.mean(1)[:, None] + L.mean(0)[None, :] - mu).ravel()))
    u, sv, vt = np.linalg.svd(L)
    V["F13_rango1"] = mix(np.exp(sv[0] * np.outer(u[:, 0], vt[0])).ravel())
    V["F13_solo_col100"] = mix(np.where(COL == 4, ab, 1.0))
    V["F13_sin_col100"] = mix(np.where(COL == 4, 1.0, ab))
    # F14 tendencia del residuo entre meses
    if len(S) >= 2:
        b1 = np.polyfit(t_idx, la.T, 1)
        ext = np.exp(b1[0] * t_obj + b1[1])
        V["F14_tendencia"] = mix(ext)
        V["F14_tendencia_amort0.5"] = mix(np.exp(0.5 * np.log(ext) + 0.5 * la.mean(1)))
    else:
        V["F14_tendencia"] = V["F14_tendencia_amort0.5"] = V["019"]
    # F15 clasificador cruzado
    V["F15_fm_cruzado"] = 0.5 * fmq + 0.5 * fmq * (r / cq).mean(1)
    V["F15_fm_media_completo_cruzado"] = 0.5 * (V["019"] + V["F15_fm_cruzado"])
    V["F15_comp_con_c_cruzado"] = 0.5 * fm + 0.5 * fm * (r / cq).mean(1)
    # F16 renormalizar
    V["F16_renorm_clientes"] = _renorm(V["019"], nT)
    V["F16_renorm_simple"] = V["019"] / V["019"].mean()
    # F17 mezcla en log
    for w in (0.3, 0.5, 0.7):
        V[f"F17_log_w{w}"] = np.exp(w * np.log(fm) + (1 - w) * np.log(fm * ab))
    # F18 media de Huber del log-residuo
    for d in (0.02, 0.05, 0.1):
        V[f"F18_huber{d}"] = mix(np.exp(_huber(la, d)) if len(S) >= 2 else ab)
    # F19 fuente más conservadora o más extrema por perfil
    V["F19_min_abs"] = mix(np.exp(la[np.arange(20), np.argmin(np.abs(la), 1)]))
    V["F19_max_abs"] = mix(np.exp(la[np.arange(20), np.argmax(np.abs(la), 1)]))
    # F20 306 combinada
    V["F20_306_col100_lam0.5"] = 0.5 * fm + 0.5 * fm * a306 ** np.where(COL == 4, 0.5, 1.0)
    V["F20_306_kappa1e4"] = mix(1 + ntot / (ntot + 1e4) * (a306 - 1))
    V["F20_306_recorte0.1"] = mix(np.clip(a306, 0.9, 1.1))
    V["F20_306_y_mediana"] = mix(0.5 * a306 + 0.5 * np.median(a, 1))
    # F21 robusto por celda: pesos por distancia a la mediana del perfil
    med = np.median(la, 1, keepdims=True)
    for eps in (1e-4, 1e-3, 1e-2):
        V[f"F21_celda_eps{eps}"] = mix(np.exp(wmean(la, 1 / ((la - med) ** 2 + eps))))
    # F22–F25
    V["F22_celda_por_clientes"] = mix(np.exp(wmean(la, n)))
    V["F23_tres_partes_306"] = (fm + fm * a306 + r306) / 3
    for gg in (0.9, 1.1):
        V[f"F24_contraste_solo_fm{gg}"] = 0.5 * _gamma(fm, gg, nT) + 0.5 * _gamma(fm, gg, nT) * ab
    jul = t_idx == IDX["jul"]
    if jul.any():
        rj = r.copy()
        rj[:, jul] = np.exp(np.log(r[:, jul]) / g[jul])
        V["F25_julio_descontrastado"] = mix((rj / c).mean(1))
    else:
        V["F25_julio_descontrastado"] = V["019"]
    # F26 rejilla w × λ
    for w in (0.3, 0.4, 0.6, 0.7):
        for lam in (0.5, 1.5):
            V[f"F26_w{w}_lam{lam}"] = mix(ab, w, lam)
    # F27 306 con otros resúmenes
    V["F27_306_mediana_ponderada"] = mix(np.exp(np.array([np.average(la[k], weights=w306()) for k in range(20)])))
    V["F27_306_geometrica"] = mix(np.exp(wmean(la, w306())))
    # F28, F29 peso w por columna o fila
    for nombre, sel in (("col100", COL == 4), ("resto_col", COL != 4), ("fila_ge65", FILA == 3), ("fila_lt25", FILA == 0)):
        for w in (0.2, 0.35, 0.65, 0.8):
            ww = np.where(sel, w, 0.5)
            V[f"F28_{nombre}_w{w}"] = ww * fm + (1 - ww) * fm * ab
    # F31, F32 multiplicador de columna o fila, renormalizado
    for nombre, sel in (("col100", COL == 4), ("fila_ge65", FILA == 3), ("fila_lt25", FILA == 0)):
        for kap in (0.95, 0.97, 1.03, 1.05):
            V[f"F31_{nombre}_x{kap}"] = _renorm(V["019"] * np.where(sel, kap, 1.0), nT) * \
                ((V["019"] * nT).sum() / nT.sum())
    # F33 quitar la fuente más o menos atípica
    if len(S) >= 2:
        V["F33_sin_fuente_mas_atipica"] = mix(np.delete(a, np.argmax(np.abs(g - 1)), 1).mean(1))
        V["F33_sin_fuente_mas_normal"] = mix(np.delete(a, np.argmin(np.abs(g - 1)), 1).mean(1))
    else:
        V["F33_sin_fuente_mas_atipica"] = V["F33_sin_fuente_mas_normal"] = V["019"]
    # F34 recencia combinada con 306
    rec = np.argsort(np.argsort(t_idx)) + 1.0
    V["F34_306_por_recencia"] = mix(wmean(a, w306() * rec))
    V["F34_recencia_cuadrada"] = mix(wmean(a, rec ** 2))
    # F38 306 con λ por columna 100
    for lam in (0, 1.5):
        V[f"F38_306_col100_lam{lam}"] = 0.5 * fm + 0.5 * fm * a306 ** np.where(COL == 4, lam, 1.0)
    # F39 Fay-Herriot con A escalado
    Dk = (r * (1 - np.clip(r * 0.2, 0, 0.99)) / n / c ** 2).mean(1) / len(S)
    A = max(1e-9, np.mean((ab - 1) ** 2 - Dk))
    for sA in (0.5, 1.0, 2.0):
        V[f"F39_fay_herriot_A{sA}"] = fm * (1 + sA * A / (sA * A + Dk) * (ab - 1))
    # F40, F41 mezclas de formas
    V["F41_geo_019_306"] = np.sqrt(V["019"] * V["F04_306_eps0.01"])
    V["F41_geo_019_mediana"] = np.sqrt(V["019"] * V["F03_mediana"])
    V["F41_media_019_mediana_306"] = (V["019"] + V["F03_mediana"] + V["F04_306_eps0.01"]) / 3
    # F44 λ distinto para residuos positivos y negativos
    for lp, ln in ((0.5, 1.0), (1.5, 1.0), (1.0, 0.5), (1.0, 1.5)):
        V[f"F44_pos{lp}_neg{ln}"] = 0.5 * fm + 0.5 * fm * ab ** np.where(ab >= 1, lp, ln)
    # F45 contraste distinto en modelo y residuo
    V["F45_fm1.05_res0.8"] = 0.5 * _gamma(fm, 1.05, nT) + 0.5 * _gamma(fm, 1.05, nT) * ab ** 0.8
    V["F45_fm0.95_res1.2"] = 0.5 * _gamma(fm, 0.95, nT) + 0.5 * _gamma(fm, 0.95, nT) * ab ** 1.2
    # F46 residuo por columna 100 desde 306, resto desde la media
    V["F46_col100_306_resto_media"] = mix(np.where(COL == 4, a306, ab))
    V["F46_col100_media_resto_306"] = mix(np.where(COL == 4, ab, a306))
    # F47 fila ≥ 65 % desde 306, resto media (orientación 151: junio abre la fila ≥ 65)
    V["F47_fila65_306_resto_media"] = mix(np.where(FILA == 3, a306, ab))
    V["F47_fila65_mediana_resto_media"] = mix(np.where(FILA == 3, np.median(a, 1), ab))
    # F48 encogimiento del residuo hacia su columna
    colm = np.array([ab[COL == cc].mean() for cc in range(5)])[COL]
    film = np.array([ab[FILA == ff].mean() for ff in range(4)])[FILA]
    for s in (0.25, 0.5):
        V[f"F48_hacia_columna{s}"] = mix((1 - s) * ab + s * colm)
        V[f"F48_hacia_fila{s}"] = mix((1 - s) * ab + s * film)
    # F49 residuo mayor de lo que el binomial explica, por z (encoger solo lo que es ruido)
    se = np.sqrt((r * (1 - np.clip(r * 0.2, 0, 0.99)) / n / c ** 2).mean(1) / len(S)) / np.maximum(ab, 1e-9)
    z = np.log(ab) / np.maximum(se, 1e-9)
    for zc in (1, 2, 3):
        V[f"F49_umbral_z{zc}"] = mix(np.where(np.abs(z) >= zc, ab, 1.0))
    for zc in (1, 2):
        V[f"F49_suave_z{zc}"] = mix(np.exp(np.log(ab) * np.clip(np.abs(z) / zc, 0, 1)))
    # F50 media winsorizada del log-residuo
    for qq in (0.1, 0.2):
        lo, hi = np.quantile(la, qq, axis=1, keepdims=True), np.quantile(la, 1 - qq, axis=1, keepdims=True)
        V[f"F50_winsor{qq}"] = mix(np.exp(np.clip(la, lo, hi).mean(1)))
    # F51 peso de LightGBM según cuánto discrepan las fuentes (más dispersión → más modelo)
    disp = la.std(1) if len(S) >= 2 else np.zeros(20)
    for s in (0.05, 0.1):
        wk = 0.5 + 0.5 * (1 - np.exp(-disp / s))
        V[f"F51_w_por_dispersion{s}"] = wk * fm + (1 - wk) * fm * ab
    # F52 residuo sin la fuente con el γ más lejano a 1, solo en la columna 100
    if len(S) >= 2:
        sin = np.delete(a, np.argmax(np.abs(g - 1)), 1).mean(1)
        V["F52_col100_sin_atipica"] = mix(np.where(COL == 4, sin, ab))
        V["F52_fila65_sin_atipica"] = mix(np.where(FILA == 3, sin, ab))
    else:
        V["F52_col100_sin_atipica"] = V["F52_fila65_sin_atipica"] = V["019"]
    # F53 mezclas de 019 con v1-hist y con 306
    for w in (0.25, 0.75):
        V[f"F53_019_y_v1hist{w}"] = w * V["019"] + (1 - w) * V["F06_v1hist_w0.5"]
        V[f"F53_019_y_306_{w}"] = w * V["019"] + (1 - w) * V["F04_306_eps0.01"]
    # F54 fm con más o menos contraste según el γ medio de las fuentes
    V["F54_fm_gamma_fuentes"] = 0.5 * _gamma(fm, 1 / g.mean(), nT) + 0.5 * _gamma(fm, 1 / g.mean(), nT) * ab
    # F55 residuo de cada fuente llevado a γ = 1 respecto al promedio y sumado como 306
    rr = np.stack([np.exp(np.log(r[:, i]) / g[i]) for i in range(len(S))], 1)
    V["F55_descontraste_y_306"] = mix(wmean(rr / c, w306()))
    # F56 doble 306: también en la parte del modelo (c ponderado) — equivale a cambiar solo ā
    V["F56_306_eps0.01_log"] = mix(np.exp(wmean(la, w306())))
    # F57 λ por sign of z (crece con evidencia)
    V["F57_lam_por_z"] = 0.5 * fm + 0.5 * fm * ab ** np.clip(np.abs(z) / 2, 0.5, 1.5)
    # F58 residuos solo de meses con γ < 1 o > 1 (de qué lado está octubre)
    lo_, hi_ = g < 1, g >= 1
    V["F58_fuentes_gamma_bajo"] = mix(a[:, lo_].mean(1) if lo_.any() else ab)
    V["F58_fuentes_gamma_alto"] = mix(a[:, hi_].mean(1) if hi_.any() else ab)
    return V


def medir(D):
    filas = []
    for pl in PLIEGUES:
        T = PLIEGUES[pl][2]
        real = D.gm(D.y, D.mes[T])
        for k, f in variantes(D, pl).items():
            filas.append(dict(pliegue=pl, variante=k, mae=float(np.abs(f * D.nivel[T] - real).mean())))
    return pd.DataFrame(filas)


def resumen(df):
    tab = df.pivot_table(index="variante", columns="pliegue", values="mae")
    b = tab.loc["019"]
    out = pd.DataFrame({"delta5": tab[M.DISTINTOS].mean(axis=1) - b[M.DISTINTOS].mean(),
                        "gana5": (tab[M.DISTINTOS] < b[M.DISTINTOS] - 1e-12).sum(axis=1),
                        "gana6": (tab[list(M.PLIEGUES)] < b[list(M.PLIEGUES)] - 1e-12).sum(axis=1),
                        "d_jun": tab[["lomo_jun", "adel_jun"]].mean(axis=1) - b[["lomo_jun", "adel_jun"]].mean(),
                        "d_julio": tab["julio"] - b["julio"]})
    return out, tab


def anidada(tab):
    """Para cada mes X: elige la mejor variante (menor media) en los pliegues que no tienen a X como objetivo;
    mide su Δ frente a 019 en los pliegues de X."""
    filas = []
    for X in ("may", "jun", "ago"):
        dentro = [pl for pl, o in OBJ.items() if o == X]
        fuera = [pl for pl, o in OBJ.items() if o != X]
        elegida = tab[fuera].mean(axis=1).idxmin()
        filas.append(dict(mes=X, elegida=elegida,
                          delta=float(tab.loc[elegida, dentro].mean() - tab.loc["019", dentro].mean())))
    return pd.DataFrame(filas)


def main():
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 400)
    todo, res = [], {}
    for t in [*M.TRIOS, tuple(range(9))]:
        etiqueta = f"{t[0]}-{t[-1]}"
        df = medir(M.Datos(t)).assign(semillas=etiqueta)
        todo.append(df)
        res[etiqueta] = resumen(df)
    pd.concat(todo).to_csv(Path(M.P.DATOS) / "cache" / "banco400.csv", index=False)
    r9, tab9 = res["0-8"]
    for e in ("0-2", "3-5", "6-8"):
        r9[f"delta5_{e}"] = res[e][0]["delta5"]
        r9[f"gana6_{e}"] = res[e][0]["gana6"]
    trios = r9[[f"delta5_{e}" for e in ("0-2", "3-5", "6-8")]]
    r9["delta5_peor_trio"] = trios.max(axis=1)
    r9["gana6_min_trio"] = r9[[f"gana6_{e}" for e in ("0-2", "3-5", "6-8")]].min(axis=1)
    r9["pasa_R11"] = (r9.delta5 <= -0.0003) & (r9.gana6_min_trio >= 5) & (r9.d_julio <= 0)
    r9["candidata"] = (r9.delta5_peor_trio <= -0.0001) & (r9.gana5 >= 3) & (r9.d_julio <= 0)
    r9["pct_julio"] = r9.d_julio.rank(pct=True)
    r9 = r9.sort_values("delta5")
    r9.to_csv(Path(M.P.DATOS) / "cache" / "banco400_resumen.csv")
    print(f"variantes: {len(r9) - 1} (más 019)")
    cols = ["delta5", "delta5_peor_trio", "gana5", "gana6_min_trio", "d_jun", "d_julio", "pct_julio", "pasa_R11",
            "candidata"]
    print(r9[cols].round(5).to_string())
    print("\nSelección anidada por mes (9 semillas):")
    print(anidada(tab9).round(5).to_string())
    top = r9.drop(index="019").head(10)
    print("\nTop 10 por Δ5, congeladas; julio después:")
    print(top[["delta5", "d_julio", "pct_julio"]].round(5).to_string())
    print("\nNulo de julio (todas las variantes): p05 %.5f  mediana %.5f  p95 %.5f" %
          tuple(np.quantile(r9.d_julio.drop("019"), [0.05, 0.5, 0.95])))


if __name__ == "__main__":
    main()
