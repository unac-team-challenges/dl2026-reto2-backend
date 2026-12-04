# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false
"""Ficha 705: CatBoost y XGBoost como familia de la forma 019 (solas y en mezcla con LightGBM).

Regla fijada antes de correr (vie 4 dic 2026, 11:57 PET, hora de `date`):
- Misma receta que 019 (forma = 0.5·fm + 0.5·comp; el modelo se entrena sin julio), cambiando solo el
  clasificador. Variantes: `cb` y `xgb` (019 con esa familia), `mix_cb`, `mix_xgb` y `mix_3`
  (media de las formas 019 de cada familia con la 019 de LightGBM).
- Pliegues de R11: lomo_may, lomo_jun, lomo_ago, adel_jun, adel_ago_hueco (Δ5) + adel_ago (= lomo_ago) y julio.
- Criba (semillas 0–2): pasa a 9 semillas si Δ5 ≤ −0.0001 y Δ julio ≤ 0.
- Pasa (R11): Δ5 ≤ −0.0003 con 9 semillas, gana ≥ 5 de 6 pliegues en los 3 tríos y Δ julio ≤ 0.
Base: 019 de LightGBM con las mismas semillas (rev019.npz; julio de lag_perfil_jul.npz).

Uso:
  ... familias705.py entrenar <familia> <pliegue> <semillas, p. ej. 0,1,2>   # un trabajo (en paralelo con xargs)
  ... familias705.py medir <semillas>
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from modelo import pipeline as P
from modelo.experimentos import revision_019 as R

DIR = Path(P.DATOS) / "cache" / "fam705"
HILOS = int(os.environ.get("DL_HILOS", 4))
PL = dict(R.PLIEGUES)
del PL["adel_ago"]  # mismo entrenamiento que lomo_ago
PL["lomo_jul"] = ([R.MAY, R.JUN, R.AGO], R.JUL)
DISTINTOS = ["lomo_may", "lomo_jun", "lomo_ago", "adel_jun", "adel_ago_hueco"]


def modelo(familia, semilla):
    if familia == "cb":
        from catboost import CatBoostClassifier  # pyright: ignore[reportMissingImports]
        return CatBoostClassifier(iterations=600, learning_rate=0.08, depth=6, l2_leaf_reg=3, random_seed=semilla,
                                  thread_count=HILOS, verbose=0, allow_writing_files=False)
    from xgboost import XGBClassifier  # pyright: ignore[reportMissingImports]
    return XGBClassifier(n_estimators=400, learning_rate=0.05, max_depth=6, min_child_weight=20, subsample=0.8,
                         colsample_bytree=0.8, tree_method="hist", enable_categorical=True, max_cat_to_onehot=1,
                         random_state=semilla, n_jobs=HILOS)


def preparar(df, cats, familia, categorias=None):
    X = P.matriz(df, cats)
    if familia == "cb":
        for c in cats:
            X[c] = X[c].astype("string").fillna("NA").astype(str)
    elif categorias is not None:
        X = X.astype({c: pd.CategoricalDtype(categorias[c]) for c in cats})
    return X


def entrenar(familia, clave, semillas):
    tr, _, cats = P.cargar()
    fu, ob = PL[clave]
    h, o = tr[tr.FECHA.isin(fu)], tr[tr.FECHA == ob]
    fit = (h.FECHA != R.JUL).to_numpy()  # 019: el modelo no ve julio
    Xh = preparar(h, cats, familia)
    cat_h = {c: Xh[c].cat.categories for c in cats} if familia == "xgb" else None
    Xo = preparar(o, cats, familia, cat_h)
    meses = sorted(h.FECHA.unique())
    out = {k: [] for k in ("po_k", "po", "ph_km", "ph_m")}
    for s in semillas:
        m = modelo(familia, s)
        m.fit(Xh[fit], h.TARGET[fit], **({"cat_features": cats} if familia == "cb" else {}))
        po, ph = m.predict_proba(Xo)[:, 1], m.predict_proba(Xh)[:, 1]
        out["po_k"].append(pd.Series(po).groupby(o.P.to_numpy()).mean().reindex(R.PERF).to_numpy())
        out["po"].append(po.mean())
        d = pd.DataFrame({"p": ph, "P": h.P.to_numpy(), "F": h.FECHA.to_numpy()})
        out["ph_km"].append(d.pivot_table(index="P", columns="F", values="p", aggfunc="mean")
                            .reindex(index=R.PERF, columns=meses).to_numpy())
        out["ph_m"].append(d.groupby("F").p.mean().reindex(meses).to_numpy())
    DIR.mkdir(parents=True, exist_ok=True)
    tag = "-".join(map(str, semillas))
    np.savez_compressed(DIR / f"{familia}_{clave}_{tag}.npz", **{k: np.stack(v) for k, v in out.items()})
    print(f"{familia} {clave} {tag} listo", flush=True)


def base_019(C, clave, sem):
    return R.variantes(C, clave, sem)["019"]


def forma_fam(C, clave, archivo):
    """019 con otra familia: el npz trae solo el ajuste sin julio; se arma como sj1 (o sj0 si no hay julio)."""
    z = dict(np.load(archivo))
    sj = 1 if R.JUL in PL[clave][0] else 0
    D = {f"{clave}|r": C[f"{clave}|r"]}
    for k, v in z.items():
        D[f"{clave}|sj{sj}|{k}"] = v
        D[f"{clave}|sj0|{k}"] = v  # variantes() pide sj0; con julio en la fuente solo se usa sj1 para 019
    fm, _, comp = R.formas(D, clave, bool(sj), range(z["po"].shape[0]))
    return 0.5 * fm + 0.5 * comp


def medir(semillas):
    C = dict(np.load(R.CACHE))
    C.update(dict(np.load(Path(P.DATOS) / "cache" / "lag_perfil_jul.npz")))
    tag = "-".join(map(str, semillas))
    filas = []
    for clave in PL:
        if clave == "lomo_jul" and semillas != [0, 1, 2]:
            sem = range(3)  # julio solo tiene 3 semillas de LightGBM
        else:
            sem = semillas
        f019 = base_019(C, clave, sem)
        f = {"019": f019}
        for fam in ("cb", "xgb"):
            a = DIR / f"{fam}_{clave}_{tag}.npz"
            if a.exists():
                f[fam] = forma_fam(C, clave, a)
                f[f"mix_{fam}"] = 0.5 * (f019 + f[fam])
        if "cb" in f and "xgb" in f:
            f["mix_3"] = (f019 + f["cb"] + f["xgb"]) / 3
        for n, v in f.items():
            filas.append(dict(pliegue=clave, forma=n, mae=R.mae_nivel_real(C, clave, v)))
    t = pd.DataFrame(filas).pivot(index="forma", columns="pliegue", values="mae")
    d = t - t.loc["019"]
    d["adel_ago"] = d["lomo_ago"]
    d["Δ5"] = d[DISTINTOS].mean(axis=1)
    d["gana6"] = (d[DISTINTOS + ["adel_ago"]] < 0).sum(axis=1)
    print("mae_nivel_real:\n" + t.round(5).to_string())
    print("\nΔ frente a 019 (negativo = mejor):\n" + d.round(5).sort_values("Δ5").to_string())


if __name__ == "__main__":
    if sys.argv[1] == "entrenar":
        entrenar(sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")])
    else:
        medir([int(x) for x in sys.argv[2].split(",")])
