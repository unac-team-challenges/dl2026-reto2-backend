"""Revisión R09 (paso 1). Formas tipo rival para septiembre→octubre, todas a nivel medio 0.200 (media ponderada por clientes de prueba)."""
import sys; sys.path.insert(0, "modelo")
import numpy as np, pandas as pd, lightgbm as lgb, pipeline as P
tr, te, cats = P.cargar()
mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
te = te.merge(mapa, on="ID_REGISTRO").rename(columns={"ID_PERFIL": "P"})
w = te.P.value_counts()
def a_nivel(f): f = f.reindex(w.index); return f / (f * w).sum() * w.sum() * 0.200
Xh, Xo = P.matriz(tr, cats), P.matriz(te, cats)
Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
out = {}
sj = (tr.FECHA != P.JULIO).to_numpy()
for nombre, m in (("lgbm_todos", np.ones(len(tr), bool)), ("lgbm_sin_jul", sj), ("lgbm_solo_ago", (tr.FECHA == "2025-08-31").to_numpy())):
    p = np.mean([lgb.LGBMClassifier(**P.LGBM, random_state=s).fit(Xh[m], tr.TARGET[m]).predict_proba(Xo)[:, 1] for s in P.SEMILLAS], 0)
    out[nombre] = a_nivel(pd.Series(p).groupby(te.P.to_numpy()).mean())
    print(nombre, "media cruda", round(p.mean(), 4), flush=True)
tasa = tr.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean")
out["hist_ago"] = a_nivel(tasa["2025-08-31"])
out["hist_sin_jul"] = a_nivel(tasa.drop(columns=P.JULIO).mean(axis=1))
out["hist_todos"] = a_nivel(tasa.mean(axis=1))
e06 = pd.read_csv("envios/envio-06.csv").set_index("ID_PERFIL").TASA_ESTIMADA
o = pd.DataFrame(out); o["e06"] = e06
o.to_csv("datos/cache/rev_rivales.csv")
print(o.round(4).to_string())
for c in out:
    d = (o[c] - e06).abs().sort_values(ascending=False)
    print(f"{c:14s} media|Δ| {d.mean():.4f}  cota top6 {d.head(6).mean():.4f}")
