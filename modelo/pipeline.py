"""Reto 2: tasa de desembolso por perfil = forma relativa × nivel del mes.

Uso (desde la raíz del repo):
    .venv/bin/python modelo/pipeline.py validar            # tabla de MAE por mes
    .venv/bin/python modelo/pipeline.py enviar envios/envio-01.csv
    .venv/bin/python modelo/pipeline.py enviar envios/envio-02.csv 0.200   # nivel fijo
    .venv/bin/python modelo/pipeline.py validar 019                        # forma 019 (ficha R01)
    .venv/bin/python modelo/pipeline.py enviar envios/x.csv 0.200 019
    .venv/bin/python modelo/pipeline.py enviar envios/x.csv 0.200 019 0.90   # con contraste γ (ficha 011)
    .venv/bin/python modelo/pipeline.py regenerar envios/x.json             # rehace el CSV y compara el md5
    .venv/bin/python modelo/pipeline.py prueba                              # regla de perfiles contra el mapa

`enviar` deja junto al CSV un .json con el comando, el md5 del CSV, el commit, el sha256 de los datos y las versiones
(fila 341). `regenerar` lo lee, rehace el CSV en una carpeta temporal y sale con código 1 si el md5 no coincide (344).

Con contraste γ, la tasa es nivel · f^γ / media(f^γ), con la media ponderada por los clientes de prueba de cada
perfil: el nivel pasa a ser la tasa media de octubre, en las mismas unidades que el ABC de las fichas 011 y R01.
Sin γ, la tasa es nivel · f (unidades de envio-01 y envio-02).

Formas: "v1" (por defecto) = 0.5 LightGBM + 0.5 histórica. "019" = LightGBM entrenado sin julio y
0.5 LightGBM + 0.5 histórica corregida por composición (fichas 014 y R01).

La misma función `predecir` produce la validación y el envío.
"""

import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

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


def predecir(hist: pd.DataFrame, obj: pd.DataFrame, cats: list[str], forma_id: str = "v1") -> tuple[pd.Series, float]:
    """Devuelve (forma relativa por perfil para `obj`, nivel estimado). `obj` necesita la columna P."""
    assert forma_id in ("v1", "019"), f"forma desconocida: {forma_id}"
    nivel_mes = hist.groupby("FECHA").TARGET.mean()
    tasa = hist.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean")
    forma_hist = (tasa / nivel_mes).mean(axis=1)

    Xh, Xo = matriz(hist, cats), matriz(obj, cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    Xf, yf = Xh, hist.TARGET
    if forma_id == "019":  # LightGBM no aprende el nivel atípico de julio
        sin_julio = (hist.FECHA != JULIO).to_numpy()
        Xf, yf = Xh[sin_julio], hist.TARGET[sin_julio]
    modelos = [lgb.LGBMClassifier(**LGBM, random_state=s).fit(Xf, yf) for s in SEMILLAS]
    p = np.mean([m.predict_proba(Xo)[:, 1] for m in modelos], axis=0)
    forma_lgbm = pd.Series(p, index=obj.index).groupby(obj.P).mean() / p.mean()

    base = forma_hist
    if forma_id == "019":  # histórica × (composición predicha del objetivo / del mes fuente), por perfil
        ph = np.mean([m.predict_proba(Xh)[:, 1] for m in modelos], axis=0)
        d = pd.DataFrame({"p": ph, "P": hist.P.to_numpy(), "F": hist.FECHA.to_numpy()})
        comp_mes = d.pivot_table(index="P", columns="F", values="p", aggfunc="mean") / d.groupby("F").p.mean()
        base = ((tasa / nivel_mes) / comp_mes).mean(axis=1) * forma_lgbm
    forma = PESO_LGBM * forma_lgbm + (1 - PESO_LGBM) * base.reindex(forma_lgbm.index)
    nivel = nivel_mes.drop(JULIO, errors="ignore").mean()
    return forma, nivel


def cargar():
    tr = pd.read_csv(f"{DATOS}/entrenamiento.csv")
    te = pd.read_csv(f"{DATOS}/prueba.csv")
    cats = [c for c in te.columns
            if not pd.api.types.is_numeric_dtype(te[c]) and c not in ("ID_REGISTRO", "FECHA")]
    tr["P"] = perfil(tr)
    return tr.dropna(subset=["P"]), te, cats


def prueba() -> None:
    """Fila 343: la regla de perfiles (hallazgo 1) coincide con el mapa oficial en ≥ 99.99 % de la prueba."""
    _, te, _ = cargar()
    mapa = pd.read_csv(f"{DATOS}/mapa_perfiles_reto2.csv")
    te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one")
    acuerdo = (perfil(te) == te.ID_PERFIL).mean()
    assert acuerdo >= 0.9999, f"la regla de perfiles no coincide con el mapa ({acuerdo:.4%})"
    print(f"prueba OK: regla de perfiles = mapa en {acuerdo:.4%} de {len(te)} registros")


def validar(forma_id: str = "v1") -> None:
    tr, _, cats = cargar()
    meses = sorted(tr.FECHA.unique())
    filas = []
    for objetivo in [m for m in meses if m != JULIO]:
        fuente = tr[tr.FECHA != objetivo]
        obj = tr[tr.FECHA == objetivo]
        forma, nivel = predecir(fuente, obj, cats, forma_id)
        real = obj.groupby("P").TARGET.mean()
        filas.append(dict(objetivo=objetivo, nivel_real=obj.TARGET.mean(), nivel_est=nivel,
                          mae=(forma * nivel - real).abs().mean(),
                          mae_nivel_real=(forma * obj.TARGET.mean() - real).abs().mean(),
                          mae_linea_base=(fuente.groupby("P").TARGET.mean() - real).abs().mean()))
    print(pd.DataFrame(filas).round(4).to_string(index=False))


def enviar(ruta: str, nivel_fijo: float | None = None, forma_id: str = "v1", gamma: float | None = None) -> None:
    tr, te, cats = cargar()
    mapa = pd.read_csv(f"{DATOS}/mapa_perfiles_reto2.csv")
    te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
    assert te.P.notna().all(), "hay registros de prueba sin perfil en el mapa"
    acuerdo = (perfil(te) == te.P).mean()
    assert acuerdo > 0.999, f"la regla de perfiles no coincide con el mapa ({acuerdo:.4%})"

    forma, nivel = predecir(tr, te, cats, forma_id)
    if nivel_fijo is not None:
        nivel = nivel_fijo
    if gamma is not None:  # unidades del ABC: media ponderada por clientes de prueba = nivel
        fg = forma ** gamma
        forma = fg / fg.reindex(te.P).mean()
    tasa = (forma * nivel).clip(0, 1).reindex([f"P{i:02d}" for i in range(1, 21)])
    assert tasa.notna().all(), "falta algún perfil"
    out = pd.DataFrame({"ID_PERFIL": tasa.index, "TASA_ESTIMADA": tasa.map(lambda x: f"{x:.6f}")})
    out.to_csv(ruta, index=False)
    meta = metadatos(ruta, dict(nivel_fijo=nivel_fijo, forma=forma_id, gamma=gamma), nivel)
    if meta["commit"] is None or meta["sin_commitear"]:
        print("aviso: el .json no queda atado a un commit limpio (fuera de git o con cambios sin commitear)")
    Path(ruta).with_suffix(".json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(f"nivel {nivel:.4f} | coincidencia regla/mapa {acuerdo:.4%} | escrito {ruta} y su .json")
    print(out.to_string(index=False))


def _sha256(ruta: str) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def _git(*args: str) -> str | None:
    """Salida de git, o None si falla (por ejemplo, fuera de un repo): así el .json no dice "limpio" sin saberlo."""
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def metadatos(ruta: str, comando: dict, nivel: float) -> dict:
    """Todo lo que hace falta para rehacer el CSV y comprobar que es el mismo (regla 6 de AGENTS.md)."""
    estado = _git("status", "--porcelain", "--untracked-files=no")
    return dict(csv=os.path.basename(ruta), md5_csv=hashlib.md5(Path(ruta).read_bytes()).hexdigest(),
                comando=comando, nivel_usado=round(float(nivel), 6), semillas=list(SEMILLAS),
                commit=_git("rev-parse", "HEAD"), sin_commitear=None if estado is None else bool(estado),
                datos={f: _sha256(f"{DATOS}/{f}") for f in ("entrenamiento.csv", "prueba.csv", "mapa_perfiles_reto2.csv")},
                versiones=dict(python=platform.python_version(), lightgbm=lgb.__version__, pandas=pd.__version__,
                               numpy=np.__version__),
                fecha=datetime.now().astimezone().isoformat(timespec="seconds"))


def regenerar(ruta_json: str) -> bool:
    """Rehace el CSV descrito por un .json de `enviar` y compara su md5 con el registrado y con el CSV de al lado."""
    m = json.loads(Path(ruta_json).read_text())
    with tempfile.TemporaryDirectory() as tmp:
        nuevo = f"{tmp}/{m['csv']}"
        c = m["comando"]
        enviar(nuevo, c["nivel_fijo"], c["forma"], c["gamma"])
        actual = json.loads(Path(nuevo).with_suffix(".json").read_text())
    vecino = Path(ruta_json).with_suffix(".csv")
    esperados = {"registrado en el .json": m["md5_csv"]}
    if vecino.exists():
        esperados[str(vecino)] = hashlib.md5(vecino.read_bytes()).hexdigest()
    ok = all(v == actual["md5_csv"] for v in esperados.values())
    for k in ("datos", "versiones"):  # avisan por qué podría diferir; no deciden
        for nombre, v in m[k].items():
            if actual[k].get(nombre) != v:
                print(f"aviso: {k}.{nombre} cambió ({v} → {actual[k].get(nombre)})")
    print(f"md5 regenerado {actual['md5_csv']} | " + " | ".join(f"{k} {v}" for k, v in esperados.items()))
    print("REPRODUCIDO" if ok else "DISTINTO")
    return ok


if __name__ == "__main__":
    if sys.argv[1:2] == ["validar"] and len(sys.argv) in (2, 3):
        validar(*sys.argv[2:3])
    elif sys.argv[1:2] == ["enviar"] and len(sys.argv) in (3, 4, 5, 6):
        enviar(sys.argv[2], float(sys.argv[3]) if len(sys.argv) >= 4 else None, *sys.argv[4:5],
               *(float(x) for x in sys.argv[5:6]))
    elif sys.argv[1:] == ["prueba"]:
        prueba()
    elif sys.argv[1:2] == ["regenerar"] and len(sys.argv) == 3:
        sys.exit(0 if regenerar(sys.argv[2]) else 1)
    else:
        print(__doc__)
        sys.exit(2)
