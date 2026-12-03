"""Fila 322 · Predicción registrada del ranking privado para la terna 03 + 04 + 05, antes de que Kaggle lo revele.

Usa el posterior del ABC de R03 (datos/cache/rev_finales_{1..6}.npz, revision_finales.py --guardar) y las tasas
exactas de los CSV subidos. Da, con 5 observaciones públicas:
  - el MAE privado esperado de la terna (la nota es la mejor de las 3) y su rango p05–p95;
  - P(cada final es la mejor en privado), en total y según el escenario de octubre (T y γ por terciles).

Uso: .venv/bin/python modelo/experimentos/revision_prerregistro.py   (segundos)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_finales as F  # noqa: E402
import revision_trio as T  # noqa: E402

TERNA = ["envio-03", "envio-04", "envio-05"]


def main():
    ps = [dict(np.load(F.CACHE / f"rev_finales_{s}.npz")) for s in range(1, 7)]
    post = {k: np.concatenate([p[k] for p in ps]) for k in ps[0]}
    ms = T.mae_priv(post, T.SUB_OBS)[:, [F.SUB.index(n) for n in TERNA]]  # (sorteos, 3)
    mejor, gana = ms.min(1), ms.argmin(1)
    q = lambda x: " / ".join(f"{v:.4f}" for v in np.quantile(x, [0.05, 0.25, 0.5, 0.75, 0.95]))  # noqa: E731
    print(f"sorteos {ms.shape[0]}")
    print(f"MAE privado de la terna (p05/p25/med/p75/p95): {q(mejor)} · media {mejor.mean():.5f}")
    for i, n in enumerate(TERNA):
        print(f"  {n}: solo {ms[:, i].mean():.5f} · P(es la mejor) {(gana == i).mean():.2f}")
    for nombre, v in (("T", post["T"]), ("γ", post["gam"])):
        cortes = np.quantile(v, [1 / 3, 2 / 3])
        tramo = np.digitize(v, cortes)
        for t, etiqueta in enumerate(("bajo", "medio", "alto")):
            m = tramo == t
            rango = f"{v[m].min():.3f}–{v[m].max():.3f}"
            ps_ = " · ".join(f"{n} {(gana[m] == i).mean():.2f}" for i, n in enumerate(TERNA))
            print(f"{nombre} {etiqueta} ({rango}): P(mejor) {ps_} · MAE terna {mejor[m].mean():.5f}")


if __name__ == "__main__":
    main()
