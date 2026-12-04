"""Ficha 604: banco de variables nuevas y manipulaciones de los datos de entrenamiento, sobre la forma 019.

Ninguna está en las fichas 014, 240, 400 ni 018 (allí: hiperparámetros, familias, `fe` con razones y nulos, antigüedad
relativa, sin deriva adversarial, solo _RCC, te_perfil, pesos por mes o perfil, modelos por fila o columna, offsets,
LAG1 y deltas de 9 variables sobre v1 con 1 semilla). Mismo arnés que la ficha 603: 5 modelos (A–E), forma 019 con
las p nuevas, pliegues de la ficha 400 y julio como prueba limpia.

  rank_mes        variables numéricas → percentil dentro de su mes (quita la deriva de escala entre meses)
  rel_perfil      + 8 variables clave menos su mediana en el perfil y mes del cliente
  lag_valores     + valores del mes anterior del mismo cliente (enlace de la ficha 018) y ENLAZADO
  perfil_prev     + fila y columna del mes anterior, cambió de fila o de columna, meses seguidos en el panel
  tray2           + cambios en 2 meses (m−2 → m) de las variables de la 603
  peso_cliente    cada cadena de enlace (un cliente) pesa 1 en total, aunque aparezca en varios meses
  por_mes         un LightGBM por mes de ajuste; se promedian sus probabilidades
  sin_inestables  quita las 5 variables cuya tasa por decil (relativa al mes) varía más entre los meses de ajuste
                  (se calcula solo con los meses de ajuste del modelo; el modelo D, de un mes, queda igual)
  fases           ajuste con todos los meses y luego 100 árboles más (lr 0.02) solo con el mes de ajuste más reciente

En mayo no hay mes anterior: las variables del panel quedan NaN (igual en lomo_may; la regla lo tiene en cuenta).

REGLA FIJADA ANTES DE CORRER (3 dic, 21:15, hora de `date`):
  1. Criba con la semilla 0 frente a 019 con la semilla 0. Pasa a 9 semillas si Δ5 ≤ −0.0001 y Δ julio ≤ +0.0002.
     Para las variantes del panel (lag_valores, perfil_prev, tray2, peso_cliente), Δ5 se reemplaza por la media de
     {lomo_jun, lomo_ago, adel_ago_hueco}, como en la 603.
  2. Con 9 semillas: pasa (R11) si Δ5 ≤ −0.0003, gana ≥ 5 de 6 pliegues en cada trío y Δ julio ≤ 0 (en las del
     panel: los 3 pliegues medibles en cada trío y lomo_may, adel_jun ≤ +0.0001). Candidata a mezcla si
     Δ ≤ −0.0001 en los 3 tríos y Δ julio ≤ 0.
ENMIENDA DEL REVISOR ANTES DE ENTRENAR (R26/R28, 3 dic, 22:06, hora de `date`): en las variantes del panel, la
  regla 2 ya no exige lomo_may ni adel_jun ≤ +0.0001: mayo no tiene mes anterior (variables NaN) y septiembre sí, así
  que esa condición castigaba un artefacto que el envío no tiene. Se reportan sin decidir.
  3. Selección: con 9 variantes (más 603) la ganadora de la criba está sesgada. Toda finalista se reporta con la
     selección anidada por mes de la ficha 400 y con su percentil de julio frente a las demás.

Uso:
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/banco604.py entrenar <variante> [semillas]
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/banco604.py criba
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/banco604.py medir <variante>
Salidas: datos/cache/b604_<variante>_s<semillas>.npz y datos/cache/b604_criba.csv
"""
import sys
import time
from pathlib import Path
from typing import cast

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banco400 as B4  # noqa: E402
import metodos_externos as M  # noqa: E402
import reentrenar603 as R  # noqa: E402

P = M.P
VARIANTES = ("rank_mes", "rel_perfil", "lag_valores", "perfil_prev", "tray2", "peso_cliente", "por_mes",
             "sin_inestables", "fases")
PANEL = {"lag_valores", "perfil_prev", "tray2", "peso_cliente", "delta"}
CLAVE_VARS = ["SALCAP_TOT_RCC", "SALDO_VIGENTE", "INGRESO", "NROENT_TOT_RCC", "MTOUSO_TARJETA_RCC",
              "SALDO_CONSUMO_PROM_RCC_ULT3M", "ANTIGÜEDAD_SF", "MESES_VIG_CREORI_MIN"]
LAG_VARS = R.DELTA + ["AVANCE_CUO_TOT", "MTOUSO_TARJETA_RCC", "SALDO_CONSUMO_PROM_RCC_ULT3M"]


def cargar():
    tr, _, cats = P.cargar()
    tr = tr.reset_index(drop=True)
    assert np.array_equal(tr.TARGET.to_numpy(np.int8), np.load(M.CACHE)["tr_y"]), "orden distinto a la ficha 200"
    meses = sorted(tr.FECHA.unique())
    k = tr.FECHA.map({f: i for i, f in enumerate(meses)}).to_numpy()
    return tr, P.matriz(tr, cats), cats, k


def enlace(tr, k):
    """prev[i] = fila del mismo cliente en el mes anterior (−1 si no hay). Clave de la ficha 018."""
    d = tr.assign(_ANT=tr["ANTIGÜEDAD_SF"] - k, _k=k)
    prev = np.full(len(tr), -1)
    for i in range(1, k.max() + 1):
        a = d[d._k == i - 1].dropna(subset=R.CLAVE)
        b = d[d._k == i].dropna(subset=R.CLAVE)
        a = a[~a.duplicated(R.CLAVE, keep=False)]
        b = b[~b.duplicated(R.CLAVE, keep=False)]
        m = b.reset_index().merge(a.reset_index()[R.CLAVE + ["index"]], on=R.CLAVE, suffixes=("", "_prev"))
        prev[m["index"].to_numpy()] = m["index_prev"].to_numpy()
    return prev


def _desde(v, idx):
    """v[idx] con NaN donde idx < 0."""
    out = np.full(len(idx), np.nan)
    ok = idx >= 0
    out[ok] = np.asarray(v, float)[idx[ok]]
    return out


def preparar(variante, tr, X, k):
    """Devuelve (X nueva, peso por fila o None)."""
    X = X.copy()
    num = [c for c in X.columns if pd.api.types.is_numeric_dtype(X[c])]
    mes = pd.Series(k)
    if variante == "rank_mes":
        for c in num:
            X[c] = X[c].groupby(mes).rank(pct=True)
    elif variante == "rel_perfil":
        g = [mes, tr.P]
        for c in CLAVE_VARS:
            X[f"R_{c}"] = X[c] - X[c].groupby(g).transform("median")
    elif variante in PANEL - {"delta"}:
        prev = enlace(tr, k)
        if variante == "lag_valores":
            for c in LAG_VARS:
                X[f"L_{c}"] = _desde(X[c], prev)
            X["ENLAZADO"] = np.where(k > 0, (prev >= 0).astype(float), np.nan)
        elif variante == "perfil_prev":
            n = tr.P.str[1:].astype(int).to_numpy() - 1
            fp, cp = _desde(n // 5, prev), _desde(n % 5, prev)
            X["FILA_PREV"], X["COL_PREV"] = fp, cp
            X["CAMBIO_FILA"], X["CAMBIO_COL"] = fp - n // 5, cp - n % 5
            ten = np.zeros(len(tr))
            for i in np.argsort(k, kind="stable"):  # meses en orden: la cadena se arma hacia adelante
                ten[i] = ten[prev[i]] + 1 if prev[i] >= 0 else 0
            X["TENENCIA"] = np.where(k > 0, ten, np.nan)
        elif variante == "tray2":
            pp = np.where(prev >= 0, prev[np.maximum(prev, 0)], -1)
            for c in R.DELTA:
                X[f"D2_{c}"] = X[c].to_numpy(float) - _desde(X[c], pp)
        elif variante == "peso_cliente":
            cid = np.arange(len(tr))
            for i in np.argsort(k, kind="stable"):
                if prev[i] >= 0:
                    cid[i] = cid[prev[i]]
            return X, cid  # el peso se calcula con las filas de ajuste de cada modelo
    return X, None


def inestables(X, y, fit, k, top=5):
    meses = np.unique(k[fit])
    if len(meses) < 2:
        return []
    puntaje = {}
    for c in [c for c in X.columns if pd.api.types.is_numeric_dtype(X[c])]:
        v = X.loc[fit, c]
        if v.nunique() < 5:
            continue
        b = pd.qcut(v.rank(method="first"), 10, labels=False)
        t = pd.DataFrame({"b": np.asarray(b), "k": k[fit], "y": y[fit]})
        tasa = t.groupby(["k", "b"]).y.mean().unstack() / t.groupby("k").y.mean().to_numpy()[:, None]
        puntaje[c] = float(tasa.std(axis=0).mean())
    return sorted(puntaje, key=lambda c: puntaje[c], reverse=True)[:top]


def entrenar(variante, semillas):
    tr, X0, _, k = cargar()
    y = tr.TARGET.to_numpy(int)
    X, cid = preparar(variante, tr, X0, k)
    out = {}
    for nombre, fit_meses in M.MODELOS.items():
        fit = tr.FECHA.isin(fit_meses).to_numpy()
        Xm = X
        if variante == "sin_inestables":
            fuera = inestables(X, y, fit, k)
            print(f"modelo {nombre}: quita {fuera}", flush=True)
            Xm = X.drop(columns=fuera)
        w = None
        if cid is not None:
            cnt = pd.Series(cid[fit]).map(pd.Series(cid[fit]).value_counts()).to_numpy()
            w = 1.0 / cnt
        ps = []
        for s in semillas:
            t0 = time.time()
            prm = dict(R.PARAMS, random_state=s)
            if variante == "por_mes":
                p = np.zeros(len(tr))
                for f in fit_meses:
                    mf = (tr.FECHA == f).to_numpy()
                    m = lgb.LGBMClassifier(**prm).fit(cast(pd.DataFrame, Xm.loc[mf]), y[mf])
                    p += np.asarray(m.predict_proba(Xm))[:, 1] / len(fit_meses)
            else:
                m = lgb.LGBMClassifier(**prm).fit(cast(pd.DataFrame, Xm.loc[fit]), y[fit], sample_weight=w)
                if variante == "fases" and len(fit_meses) > 1:
                    ult = (tr.FECHA == max(fit_meses)).to_numpy()
                    m = lgb.LGBMClassifier(**{**prm, "n_estimators": 100, "learning_rate": 0.02}).fit(
                        cast(pd.DataFrame, Xm.loc[ult]), y[ult], init_model=m.booster_)
                p = np.asarray(m.predict_proba(Xm))[:, 1]
            ps.append(p.astype(np.float32))
            print(f"{variante} modelo {nombre} semilla {s}: {time.time() - t0:.0f} s", flush=True)
        out[nombre] = np.stack(ps)
    np.savez_compressed(ruta(variante, semillas), **out)


def ruta(variante, semillas):
    s = f"{semillas[0]}-{semillas[-1]}" if len(semillas) > 1 else str(semillas[0])
    if variante in ("mono", "delta"):
        return R.CACHE / f"reent603_{variante}.npz"  # 9 semillas de la ficha 603
    return R.CACHE / f"b604_{variante}_s{s}.npz"


def deltas_por_pliegue(C, semillas):
    D = M.Datos(semillas)
    out = {}
    for pl in B4.PLIEGUES:
        mod = B4.PLIEGUES[pl][0]
        idx = list(range(len(semillas))) if C[mod].shape[0] == len(semillas) else list(semillas)
        out[pl] = R.mae_019(D, pl, C[mod][idx].mean(0).astype(float)) - R.mae_019(D, pl, D.p[mod])
    return pd.Series(out)


def criba():
    filas = {}
    for v in (*VARIANTES, "mono", "delta"):
        r = ruta(v, (0,))
        if not r.exists():
            print(f"falta {r.name}")
            continue
        filas[v] = deltas_por_pliegue(np.load(r), (0,))
    tab = pd.DataFrame(filas).T
    tab["d5"] = tab[M.DISTINTOS].mean(axis=1)
    tab["d3"] = tab[R.TRES].mean(axis=1)
    tab["gana6"] = (tab[list(M.PLIEGUES)] < 0).sum(axis=1)
    tab["criterio"] = [tab.loc[v, "d3" if v in PANEL else "d5"] for v in tab.index]
    tab["a_9_semillas"] = (tab.criterio <= -0.0001) & (tab.julio <= 0.0002)
    tab = tab.sort_values("criterio")
    tab.to_csv(R.CACHE / "b604_criba.csv")
    pd.set_option("display.width", 250)
    print(tab.round(5).to_string())


def medir(variante):
    C = np.load(ruta(variante, tuple(range(9))))
    res = {f"{t[0]}-{t[-1]}": deltas_por_pliegue(C, t) for t in [*M.TRIOS, tuple(range(9))]}
    tab = pd.DataFrame(res).T
    print(tab.round(5).to_string())
    nueve, trios = tab.loc["0-8"], tab.drop(index="0-8")
    if variante in PANEL:
        d = nueve[R.TRES].mean()
        gana = (trios[R.TRES] < 0).sum(axis=1)
        pasa = d <= -0.0003 and (gana == 3).all() and nueve.julio <= 0  # lomo_may y adel_jun solo se reportan (R28)
        cand = (trios[R.TRES].mean(axis=1) <= -0.0001).all() and nueve.julio <= 0
    else:
        d = nueve[M.DISTINTOS].mean()
        gana = (trios[list(M.PLIEGUES)] < 0).sum(axis=1)
        pasa = d <= -0.0003 and (gana >= 5).all() and nueve.julio <= 0
        cand = (trios[M.DISTINTOS].mean(axis=1) <= -0.0001).all() and nueve.julio <= 0
    print(f"REGLA {variante}: Δ {d:+.5f} · gana por trío {gana.tolist()} · Δ julio {nueve.julio:+.5f} → "
          f"{'PASA' if pasa else 'candidata a mezcla' if cand else 'NO PASA'}")


if __name__ == "__main__":
    if sys.argv[1] == "entrenar":
        assert sys.argv[2] in VARIANTES
        entrenar(sys.argv[2], tuple(int(s) for s in sys.argv[3:]) or (0,))
    elif sys.argv[1] == "criba":
        criba()
    elif sys.argv[1] == "medir":
        medir(sys.argv[2])
