"""Ficha 016: microtests de posprocesado de la forma, sin reentrenar (caché oof_v1.npz, 3 semillas).

Vara: LOMO (mayo, junio, agosto) con bootstrap pareado de clientes (400 réplicas) contra v1. Las variantes que
aprenden algo (peso, pendiente, sesgo) lo hacen ANIDADO: con los otros dos meses objetivo, nunca con el propio.

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/banco_post.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import microtests_forma as M  # noqa: E402

S3, OBJ, J = (0, 1, 2), M.OBJ, "2025-07-31"
lg = lambda x: np.log(x / (1 - x))  # noqa: E731
sg = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731
FL = {m: M.forma_lgbm(m, S3) for m in OBJ}
FH = {m: M.forma_hist(m) for m in OBJ}
REAL = {m: pd.Series(M.C[f"{m}_y"]).groupby(M.C[f"{m}_P"]).mean().reindex(M.PERF) / M.C[f"{m}_y"].mean() for m in OBJ}


def cols(m):
    return [c for c in M.TASA.columns if c != m]


def ratio(m):
    return (M.TASA[cols(m)] / M.NIVEL[cols(m)])


def potencia(f, g):  # contraste γ con media 1 ponderada por clientes del perfil
    w = M.CNT.sum(axis=1)
    x = f ** g
    return x / np.average(x, weights=w)


def gamma_mes(m, ref):
    x, y = np.log(ref), np.log(ratio_all()[m])
    return np.polyfit(x, y, 1, w=np.sqrt(M.CNT[m]))[0]


def ratio_all():
    return M.TASA / M.NIVEL


def anidado(fn_param, grid, construir):
    """Elige el parámetro con los otros 2 meses objetivo y lo aplica al tercero."""
    out = {}
    for m in OBJ:
        otros = [k for k in OBJ if k != m]
        err = [np.mean([(construir(k, g) - REAL[k]).abs().mean() for k in otros]) for g in grid]
        out[m] = construir(m, grid[int(np.argmin(err))])
    return out


V = {}
V["v1"] = {m: 0.5 * FL[m] + 0.5 * FH[m] for m in OBJ}
V["mezcla_en_logit"] = {m: sg(0.5 * lg(FL[m] * 0.2) + 0.5 * lg(FH[m] * 0.2)) / 0.2 for m in OBJ}
V["mezcla_geometrica"] = {m: np.sqrt(FL[m] * FH[m]) for m in OBJ}
V["hist_mediana_meses"] = {m: 0.5 * FL[m] + 0.5 * ratio(m).median(axis=1) for m in OBJ}
V["hist_pond_clientes"] = {m: 0.5 * FL[m] + 0.5 * (ratio(m) * M.CNT[cols(m)]).sum(axis=1) / M.CNT[cols(m)].sum(axis=1)
                           for m in OBJ}
V["hist_logit_medio"] = {m: 0.5 * FL[m] + 0.5 * sg((lg(M.TASA[cols(m)]) - lg(M.NIVEL[cols(m)])).mean(axis=1)
                                                    + lg(0.2)) / 0.2 for m in OBJ}
V["hist_sin_mes_extremo"] = {m: 0.5 * FL[m] + 0.5 * ratio(m).apply(
    lambda r: r.drop((r - r.median()).abs().idxmax()).mean(), axis=1) for m in OBJ}


def hist_julio_corregido(m):
    r = ratio(m).copy()
    if J in r:
        ref = r.drop(columns=J).mean(axis=1)
        gj = np.polyfit(np.log(ref), np.log(r[J]), 1, w=np.sqrt(M.CNT[J]))[0]
        r[J] = potencia(r[J], 1 / gj)  # devuelve julio al contraste medio
    return r.mean(axis=1)


V["hist_julio_contraste_corregido"] = {m: 0.5 * FL[m] + 0.5 * hist_julio_corregido(m) for m in OBJ}
for g in (0.9, 0.95, 1.05, 1.1):
    V[f"contraste_{g}"] = {m: potencia(V["v1"][m], g) for m in OBJ}
V["contraste_anidado"] = anidado(None, [0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15],
                                 lambda m, g: potencia(V["v1"][m], g))
V["peso_lgbm_anidado"] = anidado(None, [0, 0.25, 0.5, 0.75, 1.0], lambda m, w: w * FL[m] + (1 - w) * FH[m])
for k in (5000, 20000, 60000):  # bayesiano: la histórica pesa por clientes; LightGBM es el prior con κ clientes
    V[f"bayes_kappa_{k}"] = {m: (M.CNT[cols(m)].sum(axis=1) * FH[m] + k * FL[m]) / (M.CNT[cols(m)].sum(axis=1) + k)
                             for m in OBJ}
V["peso_inverso_varianza"] = {}
for m in OBJ:
    vh = ratio(m).var(axis=1) / len(cols(m))  # incertidumbre de la histórica (entre meses)
    vl = ((FL[m] - FH[m]) ** 2).median()       # escala típica del desacuerdo, como varianza del LightGBM
    w = vh / (vh + vl)
    V["peso_inverso_varianza"][m] = w * FL[m] + (1 - w) * FH[m]
V["columna_100_solo_hist"] = {m: V["v1"][m].where(~V["v1"][m].index.isin(["P05", "P10", "P15", "P20"]), FH[m])
                              for m in OBJ}
V["sesgo_perfil_anidado (trampa)"] = {}
for m in OBJ:
    otros = [k for k in OBJ if k != m]
    sesgo = np.mean([REAL[k] / V["v1"][k] for k in otros], axis=0)
    V["sesgo_perfil_anidado (trampa)"][m] = V["v1"][m] * sesgo
V["pendiente_lgbm_anidada"] = anidado(None, [0.8, 0.9, 1.0, 1.1, 1.2],
                                      lambda m, b: 0.5 * potencia(FL[m], b) + 0.5 * FH[m])
V["recorte_rango_hist"] = {m: V["v1"][m].clip(ratio(m).min(axis=1), ratio(m).max(axis=1)) for m in OBJ}

if __name__ == "__main__":
    base_m, base_b = M.evaluar(V["v1"])
    filas = []
    for nombre, f in V.items():
        m, b = M.evaluar(f)
        dm = (b - base_b).mean(1)
        filas.append(dict(variante=nombre, may=m[0], jun=m[1], ago=m[2], prom=m.mean(), delta=m.mean() - base_m.mean(),
                          meses_mejor=int((m < base_m - 1e-9).sum()), ic90_lo=np.quantile(dm, 0.05),
                          ic90_hi=np.quantile(dm, 0.95), p_mejor=(dm < 0).mean()))
    r = pd.DataFrame(filas).sort_values("prom").round(5)
    r.to_csv(f"{M.P.DATOS}/cache/banco_post.csv", index=False)
    print(r.to_string(index=False))
