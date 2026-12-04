# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false, reportIndexIssue=false
"""Ficha 710 (encargo del revisor, que lo llamó 709): proyección por filas y columnas del desvío de D1 sobre 019.

Regla fijada antes de medir (vie 4 dic 2026, 13:35 PET, hora de `date`):
- Para cada par A→B (jun→ago, ago→jun y jul→ago como referencia): forma D1 del par (d1x.py, semillas 0–2) y
  desvío δ = D1 / 019 − 1, con 019 = LOMO del mes B (rev019.npz, semillas 0–2). δ es una matriz de 4 filas
  (avance) × 5 columnas (deuda en el banco); el perfil Pk está en la fila (k−1)//5 y la columna (k−1)%5.
- Proyecciones de δ: col = media por columna; fila = media por fila; fila+col = fila + col − media total.
  Formas nuevas: 019 × (1 + proyección), y col½ = 019 × (1 + 0.5·col). Se mide mae_nivel_real frente a 019.
- Pasa como «tal vez» si gana a 019 en jun→ago Y en ago→jun. La mejor es la de menor Δ medio en esos dos pares.
- Envío de la mejor: δ = D1_9 / 019 de 9 semillas (rev019.npz "envio") − 1, misma proyección, 019_9 × (1 + p)
  a nivel 0.200 → D1col.csv.

Uso: PYTHONPATH=. scripts/correr.sh investigador env DL_HILOS=2 OMP_NUM_THREADS=2 \
       /home/josue/dataleague/.venv/bin/python modelo/experimentos/proy710.py <carpeta con D1_9.csv>
"""
import sys

import numpy as np
import pandas as pd

from modelo.experimentos import d1x as X
from modelo.experimentos import revision_019 as R


def proyecciones(delta):
    m = delta.reshape(4, 5)
    col = np.tile(m.mean(0), 4)
    fila = np.repeat(m.mean(1), 5)
    return {"col": col, "fila": fila, "fila+col": fila + col - m.mean(), "col½": 0.5 * col}


def main(salida):
    filas = []
    for A, B in ((R.JUN, R.AGO), (R.AGO, R.JUN), (R.JUL, R.AGO)):
        h, o = X.mes(A), X.mes(B)
        f019 = R.variantes(X.C, "lomo_ago" if B == R.AGO else "lomo_jun", X.SEM)["019"]
        f1 = X.forma_de(X.ajustar(h, o, X.COLS["D1"])[0].mean(0), o)
        base = X.mae_real(f019, o)
        par = f"{A[5:7]}→{B[5:7]}"
        filas.append(dict(par=par, forma="D1 (entera)", delta=X.mae_real(f1, o) - base))
        for n, p in proyecciones(f1 / f019 - 1).items():
            filas.append(dict(par=par, forma=n, delta=X.mae_real(f019 * (1 + p), o) - base))
        print(f"{par} listo (019 {base:.5f})", flush=True)
    t = pd.DataFrame(filas).pivot(index="forma", columns="par", values="delta")
    t["media normales"] = t[["06→08", "08→06"]].mean(axis=1)
    t["tal vez"] = (t["06→08"] < 0) & (t["08→06"] < 0)
    print(t.round(5).to_string())
    cand = t.drop(index="D1 (entera)")
    mejor = cand.sort_values("media normales").index[0]
    print(f"mejor proyección: {mejor} ({'tal vez' if cand.loc[mejor, 'tal vez'] else 'no pasa'})")

    f019_9 = R.variantes(X.C, "envio", range(9))["019"]
    d1_9 = pd.read_csv(f"{salida}/D1_9.csv").set_index("ID_PERFIL").TASA_ESTIMADA.reindex(R.PERF).to_numpy() / X.NIVEL
    p = proyecciones(d1_9 / f019_9 - 1)[mejor]
    print("proyección de septiembre (%):", dict(zip(R.PERF, (100 * p).round(2))))
    tabla = []
    X.guardar(f019_9 * (1 + p), salida, "D1col", tabla)
    print(pd.DataFrame(tabla).round(5).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
