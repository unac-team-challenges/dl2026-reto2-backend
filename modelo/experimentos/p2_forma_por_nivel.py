"""Experimento 003 (descartado): forma que depende del nivel. Ver docs/investigacion/experimentos/003-p2-forma-por-nivel.md

Uso (desde la raíz del repo): scripts/correr.sh <rol> .venv/bin/python modelo/experimentos/p2_forma_por_nivel.py
"""
import sys, itertools, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import pipeline as P
tr, te, cats = P.cargar()
M = sorted(tr.FECHA.unique()); J = P.JULIO
lg = lambda x: np.log(x/(1-x)); sg = lambda x: 1/(1+np.exp(-x))
subs = np.array(list(itertools.combinations(range(20), 6)))
def formas(h, o, L):
    """predicciones de tasa por perfil para el conjunto o con nivel L"""
    forma, _ = P.predecir(h, o, cats)                    # v1 (0.5 lgbm + 0.5 hist)
    lvl = h.groupby("FECHA").TARGET.mean(); t = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean")
    out = {"v1": forma*L}
    # P2 lineal: tasa_p = a_p + b_p * nivel (por perfil, con todos los meses de h)
    X = np.c_[np.ones(len(lvl)), lvl.values]; coef = np.linalg.lstsq(X, t[lvl.index].T.values, rcond=None)[0]
    out["p2_lineal"] = pd.Series(coef[0] + coef[1]*L, index=t.index).reindex(forma.index)
    Xl = np.c_[np.ones(len(lvl)), lg(lvl.values)]; cl = np.linalg.lstsq(Xl, lg(t[lvl.index]).T.values, rcond=None)[0]
    out["p2_logit"] = pd.Series(sg(cl[0] + cl[1]*lg(L)), index=t.index).reindex(forma.index)
    # P2 aplicado como corrección de v1: elasticidad del perfil respecto al nivel medio
    e = pd.Series(coef[1]*lvl.mean()/(coef[0]+coef[1]*lvl.mean()), index=t.index).reindex(forma.index)  # elasticidad
    out["v1_elastico"] = forma*lvl.mean()*(L/lvl.mean())**e   # escala cada perfil según su elasticidad
    out["mezcla_v1_p2"] = 0.5*out["v1"] + 0.5*out["p2_logit"]
    return out
rows, pares = [], []
for obj in M:   # incluye julio como objetivo: la prueba más dura del cambio de nivel
    h, o = tr[tr.FECHA != obj], tr[tr.FECHA == obj]; L = o.TARGET.mean()   # nivel real: aísla la calidad de la forma
    y = o.groupby("P").TARGET.mean(); F = formas(h, o, L)
    e = {k: np.abs(v - y.reindex(v.index)).values for k, v in F.items()}
    for k in F: rows.append(dict(objetivo=obj[:7], forma=k, mae=e[k].mean()))
    for k in F:
        if k == "v1": continue
        dpub = e[k][subs].mean(1) - e["v1"][subs].mean(1); dtot = e[k].mean() - e["v1"].mean()
        pares.append(dict(objetivo=obj[:7], vs_v1=k, dif_20=round(dtot,4), dif_pub_p10=round(np.percentile(dpub,10),4), dif_pub_p90=round(np.percentile(dpub,90),4), mismo_signo=round(np.mean(np.sign(dpub)==np.sign(dtot)),3)))
r = pd.DataFrame(rows).pivot(index="forma", columns="objetivo", values="mae")
r["prom_sin_jul"] = r.drop(columns="2025-07").mean(axis=1); print(r.round(4).to_string())
print(pd.DataFrame(pares).to_string(index=False))
# Octubre: cuánto cambia P2 frente a v1 con L=0.200
mp = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
tt = te.merge(mp, on="ID_REGISTRO").rename(columns={"ID_PERFIL":"P"})
F = formas(tr, tt, 0.200)
for k, v in F.items(): print(f"octubre {k}: |dif| media vs v1 = {np.abs(v-F['v1']).mean():.4f}  max = {np.abs(v-F['v1']).max():.4f}")
