"""Ficha 603: dos ideas del catálogo 300 que nunca se corrieron y que cambian el modelo de cliente (LightGBM), medidas
sobre la forma 019 con 9 semillas, como la ficha 400.

  mono   (fila 305) restricciones monótonas en AVANCE_CUO_TOT y SOW_ENT. Signo = signo de la correlación con TARGET en
         los meses con los que se ajusta cada modelo (nunca el mes evaluado).
  delta  (fila 307) variables de cambio del panel m−1 → m: Δ SALDO_VIGENTE (saldo en la entidad), Δ SALCAP_TOT_RCC
         (saldo en el sistema), Δ NROENT_TOT_RCC, Δ SOW_ENT, Δ NRO_DESEMBOLSOS_ENT_ULT60M, Δ NROENT_DIR_CONSUMO_RCC_3M y
         ENLAZADO. Enlace de la ficha 018 (`panel_lag.py`): clave exacta con la antigüedad desplazada, solo claves
         únicas. Sin enlace o en mayo (no hay abril): NaN. No usa TARGET de ningún mes como variable.
  control  los mismos ajustes sin cambios: debe reproducir las probabilidades de la ficha 200 (metodos_externos.npz).

Mismos 5 modelos (A–E), mismas semillas 0..8 y misma forma 019 = 0.5 · fm + 0.5 · fm · ā que la ficha 400; solo
cambian las probabilidades p. La base es 019 con las p de la caché de la ficha 200 (mismas semillas).

REGLA FIJADA ANTES DE CORRER (3 dic, 21:11, hora de `date`):
  mono:  pasa si Δ5 ≤ −0.0003 con 9 semillas, gana ≥ 5 de 6 pliegues en cada trío (0-2, 3-5, 6-8) y Δ julio ≤ 0 (R11,
         criterio de la ficha 400). Candidata si Δ5 ≤ −0.0001 en los 3 tríos, gana ≥ 3 de 5 y Δ julio ≤ 0.
  delta: mayo no tiene deltas, así que lomo_may y adel_jun (modelo D, solo mayo) no la miden. Pasa si la media de Δ en
         {lomo_jun, lomo_ago, adel_ago_hueco} ≤ −0.0003 con 9 semillas, gana esos 3 pliegues en cada trío y Δ julio ≤ 0.
         Además, lomo_may y adel_jun no deben empeorar más de +0.0001 (no romper nada).
  Nada se elige mirando el mes evaluado: no hay rejilla ni selección. Si pasa, se propone al revisor con una prueba de
  septiembre (enlace sep ← ago) antes de cualquier envío.

Uso (cuota del investigador, 4 hilos; ~5–10 min por brazo):
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py entrenar control 0   # control
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py entrenar mono
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py entrenar delta
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py medir
Salidas: datos/cache/reent603_{brazo}.npz y datos/cache/reent603.csv
"""
import os
import sys
import time
from pathlib import Path
from typing import Any, cast

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banco400 as B4  # noqa: E402
import metodos_externos as M  # noqa: E402

P = M.P
CACHE = Path(P.DATOS) / "cache"
SEMILLAS = tuple(range(9))
DELTA = ["SALDO_VIGENTE", "SALCAP_TOT_RCC", "NROENT_TOT_RCC", "SOW_ENT", "NRO_DESEMBOLSOS_ENT_ULT60M",
         "NROENT_DIR_CONSUMO_RCC_3M"]
CLAVE = ["GENERO", "ESTADO_CIVIL", "NIVEL_EDUCATIVO", "INGRESO", "_ANT"]
PARAMS = {**cast(dict[str, Any], P.LGBM), "n_jobs": int(os.environ.get("DL_HILOS", 4))}
TRES = ["lomo_jun", "lomo_ago", "adel_ago_hueco"]  # pliegues que la regla de delta mide


def deltas(tr):
    """Columnas D_* y ENLAZADO por enlace m−1 → m (como panel_lag.enlazar, solo meses de entrenamiento)."""
    meses = sorted(tr.FECHA.unique())
    k = tr.FECHA.map({f: i for i, f in enumerate(meses)})
    d = tr.assign(_ANT=tr["ANTIGÜEDAD_SF"] - k, _k=k)
    out = pd.DataFrame(np.nan, index=tr.index, columns=[f"D_{c}" for c in DELTA])
    enl = pd.Series(0, index=tr.index)
    for i in range(1, len(meses)):
        a = d[d._k == i - 1].dropna(subset=CLAVE)
        b = d[d._k == i].dropna(subset=CLAVE)
        a = a[~a.duplicated(CLAVE, keep=False)]
        b = b[~b.duplicated(CLAVE, keep=False)]
        m = b.reset_index().merge(a[CLAVE + DELTA], on=CLAVE, suffixes=("", "_prev")).set_index("index")
        for c in DELTA:
            out.loc[m.index, f"D_{c}"] = m[c] - m[f"{c}_prev"]
        enl.loc[m.index] = 1
        print(f"enlace {meses[i]}: {len(m) / (d._k == i).sum():.3f}", flush=True)
    out["ENLAZADO"] = enl.where(k > 0)  # mayo: desconocido, no "sin enlace"
    return out


def entrenar(brazo, semillas=SEMILLAS):
    tr, _, cats = P.cargar()
    ref = np.load(M.CACHE)
    assert np.array_equal(tr.TARGET.to_numpy(np.int8), ref["tr_y"]), "el orden de filas no coincide con la ficha 200"
    X = P.matriz(tr, cats)
    if brazo == "delta":
        X = pd.concat([X, deltas(tr)], axis=1)
    out = {}
    for nombre, fit_meses in M.MODELOS.items():
        fit = tr.FECHA.isin(fit_meses).to_numpy()
        prm = dict(PARAMS)
        if brazo == "mono":
            signo = {c: int(np.sign(np.corrcoef(X.loc[fit, c].fillna(X.loc[fit, c].median()), tr.TARGET[fit])[0, 1]))
                     for c in ("AVANCE_CUO_TOT", "SOW_ENT")}
            prm["monotone_constraints"] = [signo.get(c, 0) for c in X.columns]
            print(f"modelo {nombre}: signos {signo}", flush=True)
        ps = []
        for s in semillas:
            t0 = time.time()
            m = lgb.LGBMClassifier(**prm, random_state=s).fit(cast(pd.DataFrame, X.loc[fit]), tr.TARGET[fit])
            ps.append(np.asarray(m.predict_proba(X))[:, 1].astype(np.float32))
            print(f"{brazo} modelo {nombre} semilla {s}: {time.time() - t0:.0f} s", flush=True)
        out[nombre] = np.stack(ps)
        if brazo == "control":
            dif = np.abs(out[nombre] - ref[f"{nombre}|p"][list(semillas)]).max()
            print(f"control {nombre}: máx |Δp| frente a la ficha 200 = {dif:.2e}", flush=True)
            assert dif < 1e-5, "el control no reproduce la ficha 200"
    np.savez_compressed(CACHE / f"reent603_{brazo}.npz", **out)


def mae_019(D, pl, p):
    _, S, T = B4.PLIEGUES[pl]  # como M.forma_019, pero con el pliegue julio de la ficha 400
    fm = D.gm(p, D.mes[T]) / p[D.mes[T]].mean()
    a = np.stack([(D.gm(D.y, D.mes[m]) / D.nivel[m]) / (D.gm(p, D.mes[m]) / p[D.mes[m]].mean()) for m in S], 1)
    return float(np.abs((0.5 * fm + 0.5 * fm * a.mean(1)) * D.nivel[T] - D.gm(D.y, D.mes[T])).mean())


def medir():
    filas = []
    for brazo in ("mono", "delta"):
        ruta = CACHE / f"reent603_{brazo}.npz"
        if not ruta.exists():
            print(f"falta {ruta.name}")
            continue
        C = np.load(ruta)
        for t in [*M.TRIOS, SEMILLAS]:
            D = M.Datos(t)
            for pl in B4.PLIEGUES:
                mod = B4.PLIEGUES[pl][0]
                base = mae_019(D, pl, D.p[mod])
                nuevo = mae_019(D, pl, C[mod][list(t)].mean(0).astype(float))
                filas.append(dict(brazo=brazo, semillas=f"{t[0]}-{t[-1]}", pliegue=pl, base=base, nuevo=nuevo,
                                  delta=nuevo - base))
    df = pd.DataFrame(filas)
    df.to_csv(CACHE / "reent603.csv", index=False)
    pd.set_option("display.width", 200)
    print(df.pivot_table(index=["brazo", "semillas"], columns="pliegue", values="delta").round(5).to_string())
    for brazo, g in df.groupby("brazo"):
        tab = g.pivot_table(index="semillas", columns="pliegue", values="delta")
        nueve, trios = tab.loc["0-8"], tab.drop(index="0-8")
        if brazo == "mono":
            d5 = nueve[M.DISTINTOS].mean()
            gana6 = (trios[list(M.PLIEGUES)] < 0).sum(axis=1)
            pasa = d5 <= -0.0003 and (gana6 >= 5).all() and nueve["julio"] <= 0
            cand = (trios[M.DISTINTOS].mean(axis=1) <= -0.0001).all() and (nueve[M.DISTINTOS] < 0).sum() >= 3 \
                and nueve["julio"] <= 0
            print(f"\nREGLA mono: Δ5 {d5:+.5f} · gana6 por trío {gana6.tolist()} · Δ julio {nueve['julio']:+.5f} → "
                  f"{'PASA' if pasa else 'candidata' if cand else 'NO PASA'}")
        else:
            d3 = nueve[TRES].mean()
            gana3 = (trios[TRES] < 0).sum(axis=1)
            sano = max(nueve["lomo_may"], nueve["adel_jun"]) <= 0.0001
            pasa = d3 <= -0.0003 and (gana3 == 3).all() and nueve["julio"] <= 0 and sano
            print(f"REGLA delta: Δ3 {d3:+.5f} · gana3 por trío {gana3.tolist()} · Δ julio {nueve['julio']:+.5f} · "
                  f"lomo_may {nueve['lomo_may']:+.5f} adel_jun {nueve['adel_jun']:+.5f} → {'PASA' if pasa else 'NO PASA'}")


if __name__ == "__main__":
    if sys.argv[1] == "entrenar":
        brazo = sys.argv[2]
        assert brazo in ("control", "mono", "delta")
        entrenar(brazo, tuple(int(s) for s in sys.argv[3:]) or SEMILLAS)
    elif sys.argv[1] == "medir":
        medir()
