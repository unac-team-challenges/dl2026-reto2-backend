# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false, reportIndexIssue=false
"""Ficha 708: revisión exhaustiva de D1 (envío 11) y variantes D1a–D1e, por encargo del revisor (4 dic).

Regla fijada antes de medir (vie 4 dic 2026, 13:16 PET, hora de `date`). Es una revisión para elegir apuestas:
no hay umbral de "pasa". Se informa el Δ de mae_nivel_real frente a 019 en cada par y la decisión es del revisor.
Pares de validación (entrena un corte A con su LAG1 → predice un corte B con su LAG1):
  jul→ago (el de la 707), jun→ago y ago→jun (pares normales).
Referencias: 019 LOMO del mes B (rev019.npz, semillas 0–2: lo que de verdad enviamos) y "019 mismo par"
  (receta 019 con fuente = A: 0.5·LightGBM de A + 0.5·histórica de A corregida; no existe con A = julio).
Variantes (LightGBM con los parámetros de 019, semillas 0–2, nivel 0.200 en el envío):
  D1  = variables + LAG1 + ENLAZADO, entrena con un corte.
  D1a = sin LAG1 ni ENLAZADO (solo el corte reciente).
  D1b = junio y agosto apilados, cada uno con su LAG1 (sin julio). En validación coincide con D1 en los pares
        normales (el único otro mes normal con LAG1 es el objetivo), así que solo cambia el envío.
  D1c = 0.5·forma D1 + 0.5·histórica de A corregida por composición con el modelo D1.
  D1d = D1 + LAG2 + NDES (suma de LAG1 y LAG2). Solo validable en jul→ago (junio no tiene LAG2).
  D1e = ½ D1 + ½ 019 (validación con 019 LOMO; envío con envio-06).
Revisión de D1: sin fuga (LAG1 de septiembre sale solo del TARGET de agosto), enlace sep–ago (tasa y
  claves duplicadas) y estabilidad con 9 semillas.

Uso: PYTHONPATH=. scripts/correr.sh investigador env DL_HILOS=2 OMP_NUM_THREADS=2 \
       /home/josue/dataleague/.venv/bin/python modelo/experimentos/d1x.py validar|enviar <carpeta>
"""
import os
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

from modelo import pipeline as P
from modelo.experimentos import revision_019 as R

HILOS = int(os.environ.get("DL_HILOS", 2))
PRM = dict(P.LGBM, n_jobs=HILOS)
SEM = (0, 1, 2)
NIVEL = 0.200
SEP = "2025-09-30"
CLAVE = ["GENERO", "ESTADO_CIVIL", "NIVEL_EDUCATIVO", "INGRESO", "_ANT"]
EXTRA = ["LAG1", "ENLAZADO", "LAG2", "NDES", "_ANT"]
COLS = {"D1": ["LAG1", "ENLAZADO"], "D1a": [], "D1d": ["LAG1", "ENLAZADO", "LAG2", "NDES"]}
ENVIOS = Path("/home/josue/dataleague/envios")

tr, te, cats = P.cargar()
mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
te["FECHA"] = SEP
assert "TARGET" not in te, "la prueba no debe traer TARGET"
d = pd.concat([tr, te], ignore_index=True)
MESES = sorted(d.FECHA.unique())
d["_ANT"] = d["ANTIGÜEDAD_SF"] - d.FECHA.map({f: i for i, f in enumerate(MESES)})
d["LAG1"] = np.nan
d["LAG2"] = np.nan
for k in range(1, len(MESES)):
    a = d[d.FECHA == MESES[k - 1]].dropna(subset=CLAVE)
    b = d[d.FECHA == MESES[k]].dropna(subset=CLAVE)
    dup_a, dup_b = a.duplicated(CLAVE, keep=False).sum(), b.duplicated(CLAVE, keep=False).sum()
    a, b = a[~a.duplicated(CLAVE, keep=False)], b[~b.duplicated(CLAVE, keep=False)]
    m = b[CLAVE].reset_index().merge(a[CLAVE + ["TARGET", "LAG1"]].reset_index(), on=CLAVE, suffixes=("", "_a"))
    m = m.set_index("index")
    assert (d.loc[m.index_a, "FECHA"] == MESES[k - 1]).all()  # el enlace solo mira el corte anterior
    d.loc[m.index, "LAG1"] = m.TARGET.to_numpy()
    d.loc[m.index, "LAG2"] = m.LAG1.to_numpy()
    print(f"enlace {MESES[k - 1][:7]}→{MESES[k][:7]}: {len(m) / (d.FECHA == MESES[k]).sum():.3f} de los clientes; "
          f"claves duplicadas descartadas {dup_a} (antes) / {dup_b} (después)")
d["ENLAZADO"] = d.LAG1.notna().astype(int)
d["NDES"] = d[["LAG1", "LAG2"]].sum(axis=1, min_count=1)
s = d[d.FECHA == SEP]
assert s.TARGET.isna().all() and s.LAG1.dropna().isin([0, 1]).all()
print(f"septiembre: LAG1 = TARGET de agosto en {s.LAG1.notna().mean():.3f}; tasa LAG1 {s.LAG1.mean():.4f} "
      f"(agosto real {d[d.FECHA == R.AGO].TARGET.mean():.4f}); ningún dato de octubre existe en los archivos")
C = dict(np.load(R.CACHE))


def mes(f):
    return d[d.FECHA == f]


def ajustar(h, o, cols, semillas=SEM):
    """Probabilidades por semilla en o y en h (en muestra), con las variables normales + cols."""
    quitar = [c for c in EXTRA if c not in cols]
    Xh, Xo = P.matriz(h.drop(columns=quitar), cats), P.matriz(o.drop(columns=quitar), cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    po, ph = [], []
    for sd in semillas:
        m = lgb.LGBMClassifier(**PRM, random_state=sd).fit(Xh, h.TARGET)
        po.append(m.predict_proba(Xo)[:, 1])
        ph.append(m.predict_proba(Xh)[:, 1])
    return np.array(po), np.array(ph)


def forma_de(p, o):
    return (pd.Series(p).groupby(o.P.to_numpy()).mean().reindex(R.PERF) / p.mean()).to_numpy()


def comp(h, ph, fm):
    """Histórica de h corregida por la composición que ve el modelo (receta 019), media sobre los meses de h."""
    out = []
    for f in sorted(h.FECHA.unique()):
        hm, pm = h[h.FECHA == f], ph[(h.FECHA == f).to_numpy()]
        r = hm.groupby("P").TARGET.mean().reindex(R.PERF).to_numpy() / hm.TARGET.mean()
        out.append(r / forma_de(pm, hm))
    return np.mean(out, axis=0) * fm


def mae_real(f, o):
    real = o.groupby("P").TARGET.mean().reindex(R.PERF).to_numpy()
    return float(np.abs(f * o.TARGET.mean() - real).mean())


def validar(_):
    filas = []
    for A, B in ((R.JUL, R.AGO), (R.JUN, R.AGO), (R.AGO, R.JUN)):
        h, o = mes(A), mes(B)
        ref = R.variantes(C, "lomo_ago" if B == R.AGO else "lomo_jun", SEM)["019"]
        po, ph = ajustar(h, o, COLS["D1"])
        f1 = forma_de(po.mean(0), o)
        fa_po, fa_ph = ajustar(h, o, COLS["D1a"])
        fa = forma_de(fa_po.mean(0), o)
        formas = {"019 LOMO": ref, "D1": f1, "D1a": fa, "D1c": 0.5 * f1 + 0.5 * comp(h, ph.mean(0), f1),
                  "D1e": 0.5 * (f1 + ref)}
        if A != R.JUL:
            formas["019 mismo par"] = 0.5 * fa + 0.5 * comp(h, fa_ph.mean(0), fa)
        else:
            formas["D1d"] = forma_de(ajustar(h, o, COLS["D1d"])[0].mean(0), o)
        base = mae_real(ref, o)
        for n, f in formas.items():
            filas.append(dict(par=f"{A[5:7]}→{B[5:7]}", forma=n, mae=mae_real(f, o), delta=mae_real(f, o) - base))
        print(f"{A[5:7]}→{B[5:7]} listo", flush=True)
    t = pd.DataFrame(filas)
    print(t.pivot(index="forma", columns="par", values="delta").round(5).to_string())
    print(t.pivot(index="forma", columns="par", values="mae").round(5).to_string())


def guardar(forma, salida, nombre, tabla):
    tasa = np.round(forma * NIVEL, 6)
    pd.DataFrame({"ID_PERFIL": R.PERF, "TASA_ESTIMADA": tasa}).to_csv(f"{salida}/{nombre}.csv", index=False,
                                                                       float_format="%.6f")
    dist = {e: float(np.abs(tasa - pd.read_csv(ENVIOS / f"{e}.csv").set_index("ID_PERFIL").TASA_ESTIMADA
                            .reindex(R.PERF).to_numpy()).mean()) for e in ("envio-06", "envio-11")}
    tabla.append(dict(variante=nombre, **{f"dist_{k}": v for k, v in dist.items()}))


def enviar(salida):
    Path(salida).mkdir(parents=True, exist_ok=True)
    h, o = mes(R.AGO), mes(SEP)
    tabla = []
    po9, ph9 = ajustar(h, o, COLS["D1"], range(9))
    f_sem = np.array([forma_de(p, o) for p in po9])
    trios = np.array([f_sem[i:i + 3].mean(0) for i in (0, 3, 6)]) * NIVEL
    print(f"D1 estabilidad (9 semillas): desv. típica por perfil máx {f_sem.std(0).max() * NIVEL:.5f}, media "
          f"{f_sem.std(0).mean() * NIVEL:.5f}; máx |Δ| entre tríos {np.abs(trios[:, None] - trios[None]).max():.5f}")
    f1 = forma_de(po9[:3].mean(0), o)
    guardar(f1, salida, "D1x_D1", tabla)
    guardar(forma_de(ajustar(h, o, COLS["D1a"])[0].mean(0), o), salida, "D1a", tabla)
    hb = d[d.FECHA.isin([R.JUN, R.AGO])]
    guardar(forma_de(ajustar(hb, o, COLS["D1"])[0].mean(0), o), salida, "D1b", tabla)
    guardar(0.5 * f1 + 0.5 * comp(h, ph9[:3].mean(0), f1), salida, "D1c", tabla)
    guardar(forma_de(ajustar(h, o, COLS["D1d"])[0].mean(0), o), salida, "D1d", tabla)
    f06 = pd.read_csv(ENVIOS / "envio-06.csv").set_index("ID_PERFIL").TASA_ESTIMADA.reindex(R.PERF).to_numpy()
    guardar(0.5 * f1 + 0.5 * f06 / NIVEL, salida, "D1e", tabla)
    print(pd.DataFrame(tabla).round(5).to_string(index=False))


def enviar9(salida):
    """D1 con 9 semillas promediadas (D1_9), D1e9 = ½ D1_9 + ½ 019 de 9 semillas (rev019.npz) y la dispersión
    entre tríos de semillas por perfil frente a envio-11 (que es el trío 0–2)."""
    h, o = mes(R.AGO), mes(SEP)
    tabla = []
    f_sem = np.array([forma_de(p, o) for p in ajustar(h, o, COLS["D1"], range(9))[0]])
    d1_9 = f_sem.mean(0)
    guardar(d1_9, salida, "D1_9", tabla)
    f019_3, f019_9 = (R.variantes(C, "envio", s)["019"] for s in (range(3), range(9)))
    e06 = pd.read_csv(ENVIOS / "envio-06.csv").set_index("ID_PERFIL").TASA_ESTIMADA.reindex(R.PERF).to_numpy()
    print(f"control: 019 de la caché (semillas 0–2) frente a envio-06, máx |Δ| {np.abs(f019_3 * NIVEL - e06).max():.6f}")
    guardar(0.5 * (d1_9 + f019_9), salida, "D1e9", tabla)
    print(pd.DataFrame(tabla).round(5).to_string(index=False))
    e11 = pd.read_csv(ENVIOS / "envio-11.csv").set_index("ID_PERFIL").TASA_ESTIMADA.reindex(R.PERF).to_numpy()
    trios = np.array([f_sem[i:i + 3].mean(0) for i in (0, 3, 6)]) * NIVEL
    t = pd.DataFrame({"envio-11": e11, "trio_0-2": trios[0], "trio_3-5": trios[1], "trio_6-8": trios[2],
                      "D1_9": d1_9 * NIVEL, "D1_9-env11": d1_9 * NIVEL - e11,
                      "desv_trios": trios.std(0, ddof=1), "desv_semilla": f_sem.std(0, ddof=1) * NIVEL}, index=R.PERF)
    print(t.round(5).to_string())
    print(f"control: trío 0–2 frente a envio-11, máx |Δ| {np.abs(trios[0] - e11).max():.6f}")
    print(f"MAE D1_9 frente a envio-11: {np.abs(t['D1_9-env11']).mean():.5f}; máx {np.abs(t['D1_9-env11']).max():.5f}")


if __name__ == "__main__":
    {"validar": validar, "enviar": enviar, "enviar9": enviar9}[sys.argv[1]](sys.argv[2])
