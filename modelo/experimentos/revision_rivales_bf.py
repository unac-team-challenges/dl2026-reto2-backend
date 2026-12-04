"""Revisión R09 (paso 2). Factor de Bayes de formas tipo rival como «verdad» de octubre, con las 9 observaciones públicas (máquina de R25)."""
import sys; sys.path.insert(0, "modelo/experimentos")
import numpy as np, pandas as pd
import revision_apuestas as A, revision_trio as T, revision_019 as R
OUT = "datos/cache"
def forma(n):
    if n == "019": return A.verdad("019")
    return pd.read_csv(f"{OUT}/rev_rivales.csv", index_col=0)[n].reindex(R.PERF).to_numpy()
if __name__ == "__main__":
    n, s = sys.argv[1], int(sys.argv[2])
    if n.startswith("hist") and s > 2: sys.exit(print(n, s, "omitida (enmienda R09: hist_* con 2 semillas)"))
    A._con_9_obs()
    post = T.posterior(forma(n), 5000 + s, lotes=300)
    np.savez_compressed(f"{OUT}/rev_bf_{n}_{s}.npz", **post)
    print(n, s, "aceptados", post["T"].size, flush=True)
