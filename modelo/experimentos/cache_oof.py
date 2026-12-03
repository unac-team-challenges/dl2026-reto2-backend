"""Caché de predicciones de LightGBM (config v1) por mes objetivo y por semilla, para microtests baratos.

Para cada mes objetivo (mayo, junio, julio, agosto) entrena con los otros 3 meses; para la prueba
(septiembre) entrena con los 4. Guarda en datos/cache/oof_v1.npz (ignorado por git):
  <clave>_p: matriz (semillas × filas) de probabilidades · <clave>_P: perfil · <clave>_y: TARGET (no en prueba)
Las variantes de forma se evalúan después sin reentrenar (modelo/experimentos/microtests_forma.py).

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/cache_oof.py [n_semillas]
"""
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
tr, te, cats = P.cargar()
mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
out = {}
tareas = [(m, tr[tr.FECHA != m], tr[tr.FECHA == m]) for m in sorted(tr.FECHA.unique())] + [("prueba", tr, te)]
for clave, h, o in tareas:
    Xh, Xo = P.matriz(h, cats), P.matriz(o, cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    out[f"{clave}_p"] = np.stack([lgb.LGBMClassifier(**P.LGBM, random_state=s).fit(Xh, h.TARGET).predict_proba(Xo)[:, 1]
                                  for s in range(N)]).astype(np.float32)
    out[f"{clave}_P"] = o.P.to_numpy(dtype=str)
    if "TARGET" in o:
        out[f"{clave}_y"] = o.TARGET.to_numpy(np.int8)
    print(clave, "listo", flush=True)
Path(f"{P.DATOS}/cache").mkdir(exist_ok=True)
np.savez_compressed(f"{P.DATOS}/cache/oof_v1.npz", **out)
