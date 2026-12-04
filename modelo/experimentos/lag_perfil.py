# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false
"""Ficha 702: ¿la tasa del mes anterior de los enlazados (LAG1), por perfil, anuncia el residuo de la forma 019?

Encargo del revisor (4 dic). Regla fijada antes de correr (vie 4 dic 2026, 11:50 PET, hora de `date`):
(a) Para m en jun, jul, ago: s_mp = tasa LAG1 del perfil p entre los enlazados en m / tasa LAG1 de todos los
    enlazados en m (forma del mes anterior, sin nivel). dev_mp = s_mp / media(s_m'p, m' ≠ m) − 1.
(b) res_mp = real_mp / (f019_mp · nivel_real_m) − 1, con f019 fuera de muestra (LOMO, 3 semillas 0–2).
    Pendiente única por el origen b = Σ dev·res / Σ dev², ajustada con los otros 2 meses (40 puntos).
    Encogida: b · max(0, 1 − ee²/b²). Forma nueva: f019 · (1 + b_enc · dev_m).
(c) Pasa solo si mae_nivel_real mejora en jun, jul y ago, con Δ medio ≤ −0.0003.
Si pasa: factores 1 + b·dev_sep (b con los 3 meses; dev_sep con LAG1 = TARGET de agosto enlazado a septiembre).

Uso: PYTHONPATH=. scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/lag_perfil.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from modelo import pipeline as P
from modelo.experimentos import revision_019 as R

PERF = R.PERF
CACHE = Path(P.DATOS) / "cache" / "lag_perfil_jul.npz"

tr, te, cats = P.cargar()
mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})

# Pliegue de julio (no está en rev019.npz): fuente may, jun, ago; sin julio en la fuente, 019 = 0.5·fm + 0.5·comp
C = dict(np.load(R.CACHE))
if not CACHE.exists():
    h, o = tr[tr.FECHA.isin([R.MAY, R.JUN, R.AGO])], tr[tr.FECHA == R.JUL]
    meses = sorted(h.FECHA.unique())
    tasa = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean").reindex(index=PERF, columns=meses)
    res = [R.agregados(h, o, cats, False, s) for s in (0, 1, 2)]
    out = {"lomo_jul|r": (tasa / h.groupby("FECHA").TARGET.mean().reindex(meses)).to_numpy(),
           "lomo_jul|y": o.TARGET.to_numpy(np.int8), "lomo_jul|P": o.P.to_numpy(dtype=str)}
    for i, n in enumerate(("po_k", "po", "ph_km", "ph_m")):
        out[f"lomo_jul|sj0|{n}"] = np.stack([r[i] for r in res])
    np.savez_compressed(CACHE, **out)
C.update(dict(np.load(CACHE)))
F019 = {m: R.variantes(C, f"lomo_{m}", (0, 1, 2))["019"] for m in ("jun", "jul", "ago")}

# Panel: misma clave que la ficha 018 (panel_lag.py)
CLAVE = ["GENERO", "ESTADO_CIVIL", "NIVEL_EDUCATIVO", "INGRESO", "_ANT"]
d = pd.concat([tr, te.assign(FECHA="2025-09-30")], ignore_index=True)
MESES = sorted(d.FECHA.unique())
d["_ANT"] = d["ANTIGÜEDAD_SF"] - d.FECHA.map({f: i for i, f in enumerate(MESES)})


def s_lag(k):
    """Forma LAG1 por perfil en el mes k (enlazados con k−1): tasa del perfil / tasa de todos los enlazados."""
    a = d[d.FECHA == MESES[k - 1]].dropna(subset=CLAVE)
    b = d[d.FECHA == MESES[k]].dropna(subset=CLAVE)
    a, b = a[~a.duplicated(CLAVE, keep=False)], b[~b.duplicated(CLAVE, keep=False)]
    m = b[CLAVE + ["P"]].merge(a[CLAVE + ["TARGET"]], on=CLAVE)
    return (m.groupby("P").TARGET.mean() / m.TARGET.mean()).reindex(PERF).to_numpy(), len(m) / len(b)


S = {}
for k, nombre in zip(range(1, 5), ("jun", "jul", "ago", "sep")):
    S[nombre], enl = s_lag(k)
    print(f"{nombre}: enlazados {enl:.3f}")
VAL = ("jun", "jul", "ago")
dev = {m: S[m] / np.mean([S[x] for x in VAL if x != m], axis=0) - 1 for m in VAL}
res, mae0 = {}, {}
for m in VAL:
    y, Pk = C[f"lomo_{m}|y"], C[f"lomo_{m}|P"]
    real = pd.Series(y).groupby(Pk).mean().reindex(PERF).to_numpy()
    res[m] = real / (F019[m] * y.mean()) - 1
    mae0[m] = (real, y.mean())


def pendiente(meses):
    x, r = np.concatenate([dev[m] for m in meses]), np.concatenate([res[m] for m in meses])
    b = (x * r).sum() / (x * x).sum()
    ee2 = ((r - b * x) ** 2).sum() / (len(x) - 1) / (x * x).sum()
    return b, b * max(0.0, 1 - ee2 / b**2), np.corrcoef(x, r)[0, 1]


filas = []
for m in VAL:
    b, be, rho = pendiente([x for x in VAL if x != m])
    real, niv = mae0[m]
    base = np.abs(F019[m] * niv - real).mean()
    nueva = np.abs(F019[m] * (1 + be * dev[m]) * niv - real).mean()
    filas.append(dict(mes=m, b=b, b_enc=be, corr_fuera=rho, corr_mes=np.corrcoef(dev[m], res[m])[0, 1],
                      mae_019=base, mae_lag=nueva, delta=nueva - base))
t = pd.DataFrame(filas)
print(t.round(5).to_string(index=False))
pasa = (t.delta < 0).all() and t.delta.mean() <= -0.0003
print(f"Δ medio {t.delta.mean():+.5f} → {'PASA' if pasa else 'NO PASA'}")
b, be, _ = pendiente(VAL)
dev_sep = S["sep"] / np.mean([S[x] for x in VAL], axis=0) - 1
print(f"b (3 meses) {b:+.4f}, encogida {be:+.4f}")
print("dev_sep:", dict(zip(PERF, dev_sep.round(3))))
if pasa:
    print("factores sep→oct:", dict(zip(PERF, (1 + be * dev_sep).round(4))))
