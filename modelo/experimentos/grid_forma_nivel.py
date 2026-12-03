"""Experimento 001: 60 variantes (peso LightGBM, julio en la forma, escala mult/logit, regla de nivel). Ver docs/investigacion/experimentos/001-forma-x-nivel-v1.md

Uso (desde la raíz del repo): scripts/correr.sh <rol> .venv/bin/python modelo/experimentos/grid_forma_nivel.py
"""
import sys, itertools, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import pipeline as P
import lightgbm as lgb
tr, te, cats = P.cargar()
M = sorted(tr.FECHA.unique()); J = P.JULIO
lvl = tr.groupby("FECHA").TARGET.mean()
cache = {}
for obj in [m for m in M if m != J]:
    h, o = tr[tr.FECHA != obj], tr[tr.FECHA == obj]
    Xh, Xo = P.matriz(h, cats), P.matriz(o, cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    p = np.mean([lgb.LGBMClassifier(**P.LGBM, random_state=s).fit(Xh, h.TARGET).predict_proba(Xo)[:,1] for s in P.SEMILLAS], axis=0)
    cache[obj] = (h, o, p)
def logit(x): return np.log(x/(1-x))
def sig(x): return 1/(1+np.exp(-x))
res = []
for w, hj, esc, niv in itertools.product([0,0.25,0.5,0.75,1], ["con_jul","sin_jul"], ["mult","logit"], ["media_sin_jul","pond_reciente","real"]):
    maes = []
    for obj,(h,o,p) in cache.items():
        lv = h.groupby("FECHA").TARGET.mean(); tasa = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean")
        cols = [c for c in tasa.columns if hj=="con_jul" or c != J]
        nj = lv.drop(J, errors="ignore")
        L = {"media_sin_jul": nj.mean(), "pond_reciente": np.average(nj, weights=np.arange(1,len(nj)+1)), "real": o.TARGET.mean()}[niv]
        real = o.groupby("P").TARGET.mean()
        pl = pd.Series(p, index=o.index).groupby(o.P).mean()
        if esc == "mult":
            fh = (tasa[cols]/lv[cols]).mean(axis=1); fl = pl/p.mean()
            pred = (w*fl + (1-w)*fh.reindex(fl.index)) * L
        else:  # desplazamiento en logit hacia el nivel L
            fh = (logit(tasa[cols]) - logit(lv[cols])).mean(axis=1); fl = logit(pl) - logit(p.mean())
            pred = sig(w*fl + (1-w)*fh.reindex(fl.index) + logit(L))
        maes.append((pred - real).abs().mean())
    res.append(dict(peso_lgbm=w, hist=hj, escala=esc, nivel=niv, mae_prom=np.mean(maes), may=maes[0], jun=maes[1], ago=maes[2]))
r = pd.DataFrame(res).round(4)
print(r[r.nivel!="real"].sort_values("mae_prom").head(12).to_string(index=False))
print("--- techo (nivel real), mejores formas"); print(r[r.nivel=="real"].sort_values("mae_prom").head(6).to_string(index=False))
print("--- v1:"); print(r[(r.peso_lgbm==0.5)&(r.hist=="sin_jul")&(r.escala=="mult")&(r.nivel=="media_sin_jul")].to_string(index=False))
# piso de ruido: error esperado aunque se conociera la probabilidad real de cada cliente
n = te.merge(pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv"), on="ID_REGISTRO").ID_PERFIL.value_counts()
pp = tr.groupby("P").TARGET.mean().reindex(n.index) * 0.1858/tr.TARGET.mean()
print("piso de ruido Bernoulli (MAE esperado):", round(float((np.sqrt(2/np.pi)*np.sqrt(pp*(1-pp)/n)).mean()),4))
