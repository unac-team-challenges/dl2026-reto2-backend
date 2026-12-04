"""Revisión R13 (control extra): factor de Bayes de D1 frente a 019 como «verdad» de octubre, con las 11 observaciones públicas.

Uso: scripts/correr.sh revisor bash -c 'for v in 019 D1; do for s in 1 2 3; do echo $v $s; done; done |
       xargs -P 3 -n 2 .venv/bin/python -u modelo/experimentos/revision_d1_bf.py'
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_apuestas as A  # noqa: E402

T = A.T
EXTRA = {"10": 0.008768, "11": 0.008250, "12": 0.008264}


def con_11_obs():
    A._con_9_obs()
    T.SUB_OBS = np.vstack([T.SUB_OBS, *[T._leer(f"envios/envio-{n}.csv") for n in EXTRA]])
    T.OBS = np.r_[T.OBS, list(EXTRA.values())]


if __name__ == "__main__":
    v, s = sys.argv[1], int(sys.argv[2])
    con_11_obs()
    if len(sys.argv) > 3:  # R15: EPS más ancho y caché aparte
        T.EPS = float(sys.argv[3])
    f = A.verdad("019") if v == "019" else T._leer("envios/envio-11.csv")
    post = T.posterior(f, 7000 + s, lotes=900)
    np.savez_compressed(A.CACHE_ABC / (f"rev_d1bf_{v}_{s}.npz" if len(sys.argv) <= 3 else f"rev_r15_{v}_{s}.npz"), **post)  # pyright: ignore[reportArgumentType]
    print(v, s, "aceptados", post["T"].size, flush=True)
