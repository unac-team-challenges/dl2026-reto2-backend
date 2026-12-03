"""Reto 2: tasa de desembolso por perfil = forma relativa × nivel del mes.

Uso (desde la raíz del repo):
    .venv/bin/python modelo/pipeline.py validar            # tabla de MAE por mes
    .venv/bin/python modelo/pipeline.py enviar envios/envio-01.csv
    .venv/bin/python modelo/pipeline.py enviar envios/envio-02.csv 0.200   # nivel fijo

La misma función `predecir` produce la validación y el envío.
"""

import os
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd

DATOS = "datos"
JULIO = "2025-07-31"  # corte atípico: 28 % frente a 18–19 % del resto
SEMILLAS = (0, 1, 2)
PESO_LGBM = 0.5  # mezcla de formas: 0.5 LightGBM + 0.5 histórica
LGBM = dict(objective="binary", learning_rate=0.05, n_estimators=400, num_leaves=63,
            min_child_samples=100, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
            n_jobs=int(os.environ.get("DL_HILOS", 6)), verbose=-1)  # hilos según el rol (scripts/correr.sh)


def perfil(df: pd.DataFrame) -> pd.Series:
    """Perfil P01..P20: filas = AVANCE_CUO_TOT (<25, 25–45, 45–65, ≥65), columnas = SOW_ENT."""
    fila = pd.cut(df.AVANCE_CUO_TOT, [-np.inf, 25, 45, 65, np.inf], right=False, labels=False)
    s = df.SOW_ENT
    col = np.select([s < 25, s < 50, s < 75, s < 100], [0, 1, 2, 3], 4)
    n = fila * 5 + col + 1
    return n.map(lambda x: f"P{int(x):02d}" if pd.notna(x) else None)


def matriz(df: pd.DataFrame, cats: list[str]) -> pd.DataFrame:
    X = df.drop(columns=[c for c in ("ID_REGISTRO", "FECHA", "TARGET", "P") if c in df])
    for c in cats:
        X[c] = pd.Categorical(X[c].astype("string"))
    return X


def predecir(hist: pd.DataFrame, obj: pd.DataFrame, cats: list[str]) -> tuple[pd.Series, float]:
    """Devuelve (forma relativa por perfil para `obj`, nivel estimado). `obj` necesita la columna P."""
    nivel_mes = hist.groupby("FECHA").TARGET.mean()
    tasa = hist.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean")
    forma_hist = (tasa / nivel_mes).mean(axis=1)

    Xh, Xo = matriz(hist, cats), matriz(obj, cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    p = np.mean([lgb.LGBMClassifier(**LGBM, random_state=s).fit(Xh, hist.TARGET).predict_proba(Xo)[:, 1]
                 for s in SEMILLAS], axis=0)
    forma_lgbm = pd.Series(p, index=obj.index).groupby(obj.P).mean() / p.mean()

    forma = PESO_LGBM * forma_lgbm + (1 - PESO_LGBM) * forma_hist.reindex(forma_lgbm.index)
    nivel = nivel_mes.drop(JULIO, errors="ignore").mean()
    return forma, nivel


def cargar():
    tr = pd.read_csv(f"{DATOS}/entrenamiento.csv")
    te = pd.read_csv(f"{DATOS}/prueba.csv")
    cats = [c for c in te.columns
            if not pd.api.types.is_numeric_dtype(te[c]) and c not in ("ID_REGISTRO", "FECHA")]
    tr["P"] = perfil(tr)
    return tr.dropna(subset=["P"]), te, cats


def validar() -> None:
    tr, _, cats = cargar()
    meses = sorted(tr.FECHA.unique())
    filas = []
    for objetivo in [m for m in meses if m != JULIO]:
        fuente = tr[tr.FECHA != objetivo]
        obj = tr[tr.FECHA == objetivo]
        forma, nivel = predecir(fuente, obj, cats)
        real = obj.groupby("P").TARGET.mean()
        filas.append(dict(objetivo=objetivo, nivel_real=obj.TARGET.mean(), nivel_est=nivel,
                          mae=(forma * nivel - real).abs().mean(),
                          mae_nivel_real=(forma * obj.TARGET.mean() - real).abs().mean(),
                          mae_linea_base=(fuente.groupby("P").TARGET.mean() - real).abs().mean()))
    print(pd.DataFrame(filas).round(4).to_string(index=False))


def enviar(ruta: str, nivel_fijo: float | None = None) -> None:
    tr, te, cats = cargar()
    mapa = pd.read_csv(f"{DATOS}/mapa_perfiles_reto2.csv")
    te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
    assert te.P.notna().all(), "hay registros de prueba sin perfil en el mapa"
    acuerdo = (perfil(te) == te.P).mean()
    assert acuerdo > 0.999, f"la regla de perfiles no coincide con el mapa ({acuerdo:.4%})"

    forma, nivel = predecir(tr, te, cats)
    if nivel_fijo is not None:
        nivel = nivel_fijo
    tasa = (forma * nivel).clip(0, 1).reindex([f"P{i:02d}" for i in range(1, 21)])
    assert tasa.notna().all(), "falta algún perfil"
    out = pd.DataFrame({"ID_PERFIL": tasa.index, "TASA_ESTIMADA": tasa.map(lambda x: f"{x:.6f}")})
    out.to_csv(ruta, index=False)
    print(f"nivel {nivel:.4f} | coincidencia regla/mapa {acuerdo:.4%} | escrito {ruta}")
    print(out.to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1:2] == ["validar"]:
        validar()
    elif sys.argv[1:2] == ["enviar"] and len(sys.argv) in (3, 4):
        enviar(sys.argv[2], float(sys.argv[3]) if len(sys.argv) == 4 else None)
    else:
        print(__doc__)
        sys.exit(2)
