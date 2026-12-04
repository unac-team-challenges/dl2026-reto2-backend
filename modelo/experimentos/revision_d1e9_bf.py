"""Ficha 711 (encargo del revisor): control de robustez de R15 con una verdad INTERMEDIA, D1e9 (envio-12).

Regla fijada antes de correr (vie 4 dic 2026, 13:50 PET, hora de `date`):
- Copia de la rama `v == "D1"` de revision_d1_bf.py (rama del revisor, 33c5ba8): la «verdad» de octubre es
  envios/envio-12.csv (D1e9 = ½ D1_9 + ½ 019). 12 observaciones públicas (las 9 de R25 + envíos 10, 11 y 12),
  EPS 0.0005, semillas 11–13 (semilla del sorteo 7000 + s), lotes 900, 2 trabajos × 1 hilo.
- Es un control que se reporta aparte: no cambia la regla de R15. Se entrega el número de aceptados por semilla;
  las ternas las calcula el revisor desde la caché rev_r15_D1e9_<s>.npz.
- Se corre desde /home/josue/dataleague (allí están envios/envio-10.csv a envio-12.csv).

Uso: cd /home/josue/dataleague && printf "11\n12\n13\n" | xargs -P 2 -n 1 scripts/correr.sh investigador \
       env DL_HILOS=1 OMP_NUM_THREADS=1 .venv/bin/python -u .worktrees/investigador/modelo/experimentos/revision_d1e9_bf.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_apuestas as A  # noqa: E402

T = A.T
EXTRA = {"10": 0.008768, "11": 0.008250, "12": 0.008264}


def con_12_obs():
    A._con_9_obs()
    T.SUB_OBS = np.vstack([T.SUB_OBS, *[T._leer(f"envios/envio-{n}.csv") for n in EXTRA]])
    T.OBS = np.r_[T.OBS, list(EXTRA.values())]


if __name__ == "__main__":
    s = int(sys.argv[1])
    con_12_obs()
    assert T.OBS.size == 12, T.OBS.size
    T.EPS = 0.0005
    post = T.posterior(T._leer("envios/envio-12.csv"), 7000 + s, lotes=900)
    np.savez_compressed(A.CACHE_ABC / f"rev_r15_D1e9_{s}.npz", **post)  # pyright: ignore[reportArgumentType]
    print("D1e9", s, "aceptados", post["T"].size, flush=True)
