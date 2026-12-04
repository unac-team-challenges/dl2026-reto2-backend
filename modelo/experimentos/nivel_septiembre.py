"""Ficha 701: ¿el corte de septiembre anuncia el nivel de octubre? (encargo del revisor, 4 dic).

Regla fijada antes de correr (vie 4 dic 2026, 11:45 PET, hora de `date`):
- Parte 1, deriva: media de cada variable numérica (y su tasa de nulos) por corte, mayo–septiembre.
  Distancia de julio y de septiembre a la media de mayo, junio y agosto, en desviaciones entre meses.
- Parte 2, nivel: para cada variable, recta nivel ~ a + b·media con 3 cortes y predicción del 4.º
  (dejar uno fuera, 4 pliegues). Error medio absoluto (EMA) contra la constante (media de los otros 3).
  Contra la búsqueda entre muchas variables: nulo por permutación de los 4 niveles (24 órdenes), con el
  mínimo EMA entre todas las variables. Pasa solo si p ≤ 0.05 Y la mejor variable baja el error de julio
  a menos de la mitad de la constante. Si pasa, el nivel de octubre se predice con la recta de 4 cortes.
- Parte 3, mapa: perfil() contra el mapa oficial en la prueba; reparto de perfiles sep contra may–ago.
"""
import itertools

import numpy as np
import pandas as pd

from modelo.pipeline import cargar, perfil

tr, te, cats = cargar()
num = [c for c in te.columns if pd.api.types.is_numeric_dtype(te[c])]
todo = pd.concat([tr[["FECHA"] + num], te[["FECHA"] + num]])
medias = todo.groupby("FECHA")[num].mean()
nulos = todo.set_index("FECHA")[num].isna().groupby(level=0).mean().add_suffix("__nulo")
M = pd.concat([medias, nulos.loc[:, nulos.std() > 0]], axis=1)
meses = sorted(tr.FECHA.unique())
sep = te.FECHA.iloc[0]
nivel = tr.groupby("FECHA").TARGET.mean().loc[meses].to_numpy()
print("nivel por corte:", dict(zip(meses, nivel.round(4))))

# Parte 1: deriva
normales = [m for m in meses if m != "2025-07-31"]
base, dis = M.loc[normales].mean(), M.loc[normales].std().replace(0, np.nan)
z = pd.DataFrame({"z_jul": (M.loc["2025-07-31"] - base) / dis, "z_sep": (M.loc[sep] - base) / dis}).dropna()
print("\nVariables donde julio se aparta más (|z_jul|) y dónde cae septiembre:")
print(z.reindex(z.z_jul.abs().sort_values(ascending=False).index).head(12).round(2).to_string())
print(f"\ncorr(z_jul, z_sep) entre variables: {z.z_jul.corr(z.z_sep):.3f}  "
      f"(si sep se pareciera a julio, sería alta y positiva)")

# Parte 2: nivel con dejar uno fuera
X = M.loc[meses].to_numpy()
X = X[:, np.nanstd(X, axis=0) > 0]


def ema_loo(y):
    """EMA por variable (dejar uno fuera, recta de 3 puntos) y errores por mes de la mejor."""
    errs = np.empty((X.shape[1], 4))
    for k in range(4):
        dentro = [i for i in range(4) if i != k]
        xs, ys = X[dentro], y[dentro]
        xm, ym = xs.mean(0), ys.mean()
        b = ((xs - xm) * (ys - ym)[:, None]).sum(0) / ((xs - xm) ** 2).sum(0)
        errs[:, k] = np.abs(ym + b * (X[k] - xm) - y[k])
    return errs


cte = np.array([abs(np.delete(nivel, k).mean() - nivel[k]) for k in range(4)])
errs = ema_loo(nivel)
ema = np.nanmean(errs, axis=1)
j = int(np.nanargmin(ema))
cols = [c for c in M.columns if np.nanstd(M.loc[meses, c].to_numpy()) > 0]
print(f"\nConstante: EMA {cte.mean():.4f}, por mes {cte.round(4)}")
print(f"Mejor variable: {cols[j]}  EMA {ema[j]:.4f}, por mes {errs[j].round(4)}")
nulo = [np.nanmin(np.nanmean(ema_loo(nivel[list(p)]), axis=1)) for p in itertools.permutations(range(4))]
p = np.mean(np.array(nulo) <= ema[j] + 1e-12)
print(f"Nulo por permutación (24): p = {p:.3f}")
pasa = p <= 0.05 and errs[j][meses.index("2025-07-31")] < 0.5 * cte[meses.index("2025-07-31")]
print("PASA" if pasa else "NO PASA")
xj = M.loc[meses, cols[j]].to_numpy()
b, a = np.polyfit(xj, nivel, 1)
print(f"(Solo informativo) recta de 4 cortes con {cols[j]}: octubre = {a + b * M.loc[sep, cols[j]]:.4f}")

# Parte 3: mapa contra perfil()
mapa = pd.read_csv("datos/mapa_perfiles_reto2.csv").set_index("ID_REGISTRO").ID_PERFIL
pte = pd.Series(perfil(te).to_numpy(), index=te.ID_REGISTRO)
iguales = (pte.reindex(mapa.index) == mapa)
print(f"\nperfil() = mapa en {iguales.mean():.6f} de {len(mapa)} registros; distintos: {int((~iguales).sum())}")
rep_tr = tr.groupby("FECHA").P.value_counts(normalize=True).unstack()
rep = rep_tr.T.assign(sep=mapa.value_counts(normalize=True))
rep["sep/media"] = rep.sep / rep_tr.drop("2025-07-31").mean()
print("Reparto de perfiles (sep frente a la media sin julio), los 6 más movidos:")
print(rep.reindex((rep["sep/media"] - 1).abs().sort_values(ascending=False).index).head(6).round(4).to_string())
