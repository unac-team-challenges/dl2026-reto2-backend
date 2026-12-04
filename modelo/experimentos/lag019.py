# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false, reportIndexIssue=false
"""Ficha 709: 019 completa (varios meses, LightGBM sin julio) con el dato del mes anterior del cliente.

Regla fijada antes de medir (vie 4 dic 2026, 13:24 PET, hora de `date`):
- Motivo: la 708 mostró que LAG1 aporta (D1 frente a 019 del mismo mes: −0.00126 y −0.00069) y que lo caro es
  entrenar con un solo mes. Aquí LAG1 entra en la receta 019 completa. La 064 lo probó sobre v1 y la 604 probó
  los VALORES del mes anterior (`lag_valores`), no el TARGET.
- Variantes: L1 = variables + LAG1 + ENLAZADO; L0 = variables + ENLAZADO (sin el TARGET previo: no depende del
  nivel del mes). Mayo no tiene mes anterior: LAG1 y ENLAZADO van como NaN (desconocido).
- Receta 019 intacta: LightGBM sin julio (semillas 0–2), forma = 0.5·fm + 0.5·comp, comp con todos los meses
  fuente. Pliegues: lomo_jun y lomo_ago (en lomo_may el objetivo no tiene LAG1). Base: 019 de rev019.npz con
  semillas 0–2.
- Candidata para el revisor si mejora los 2 pliegues y el Δ medio es ≤ −0.0003. Si no, se descarta.
- Envío (solo si es candidata o como apuesta si el revisor lo pide): fuente may–ago, nivel 0.200.

Uso: PYTHONPATH=. scripts/correr.sh investigador env DL_HILOS=2 OMP_NUM_THREADS=2 \
       /home/josue/dataleague/.venv/bin/python modelo/experimentos/lag019.py <L1|L0> <pliegue|envio> <carpeta>
"""
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd

from modelo import pipeline as P
from modelo.experimentos import d1x as X
from modelo.experimentos import revision_019 as R

COLS = {"L1": ["LAG1", "ENLAZADO"], "L0": ["ENLAZADO"], "ctl": []}  # ctl: sin cambios, debe dar Δ ≈ 0 (control)
d = X.d.copy()
d.loc[d.FECHA == R.MAY, ["LAG1", "ENLAZADO"]] = np.nan  # mayo: sin mes anterior, desconocido


def forma(variante, h, o):
    quitar = [c for c in X.EXTRA if c not in COLS[variante]]
    Xh, Xo = P.matriz(h.drop(columns=quitar), X.cats), P.matriz(o.drop(columns=quitar), X.cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in X.cats})
    fit = (h.FECHA != R.JUL).to_numpy()
    po, ph = [], []
    for s in X.SEM:
        m = lgb.LGBMClassifier(**X.PRM, random_state=s).fit(Xh[fit], h.TARGET[fit])
        po.append(m.predict_proba(Xo)[:, 1])
        ph.append(m.predict_proba(Xh)[:, 1])
    fm = X.forma_de(np.mean(po, 0), o)
    return 0.5 * fm + 0.5 * X.comp(h, np.mean(ph, 0), fm)


def main(variante, que, salida):
    if que == "envio":
        f = forma(variante, d[d.FECHA != X.SEP], d[d.FECHA == X.SEP])
        tabla = []
        X.guardar(f, salida, f"L019_{variante}", tabla)
        print(pd.DataFrame(tabla).round(5).to_string(index=False))
        return
    fu, ob = R.PLIEGUES[que]
    h, o = d[d.FECHA.isin(fu)], d[d.FECHA == ob]
    f = forma(variante, h, o)
    a, b = X.mae_real(f, o), R.mae_nivel_real(X.C, que, R.variantes(X.C, que, X.SEM)["019"])
    print(f"RESULTADO {variante} {que}: mae_nivel_real {a:.5f} | 019 {b:.5f} | Δ {a - b:+.5f}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:4])
