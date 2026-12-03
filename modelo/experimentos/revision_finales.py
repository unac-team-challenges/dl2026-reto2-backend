"""Revisión R03: con todos los envíos subidos (SUBIDOS de revision_trio.py), ¿qué 3 marcar como finales?

Junta los sorteos aceptados de varias semillas de Monte Carlo (verdad centrada en la forma 019), da el posterior de
T, γ y τ, el E[MAE privado del mejor] de cada terna de envíos ya subidos y cuánto ganaría un envío más (forma 019,
nivel L, γ) que reemplace al peor de la mejor terna. La terna se elige en la mitad A de los sorteos y se mide en la B.

Uso (un proceso de 1 hilo por semilla; se pueden lanzar en paralelo):
  .venv/bin/python -u modelo/experimentos/revision_finales.py --guardar <semilla>      # ~6 min, guarda el posterior
  .venv/bin/python -u modelo/experimentos/revision_finales.py --juntar 1 2 3 4 5 6    # junta y decide
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402
import revision_trio as T  # noqa: E402

CACHE = Path(R.P.DATOS) / "cache"


def guardar(sem):
    C = dict(np.load(R.CACHE))
    f = R.variantes(C, "envio", (0, 1, 2))["019"]
    post = T.posterior(f, 1000 + sem, lotes=300)
    np.savez_compressed(CACHE / f"rev_finales_{sem}.npz", **post)
    print(f"semilla {sem}: aceptados {post['T'].size}", flush=True)


def juntar(semillas):
    ps = [dict(np.load(CACHE / f"rev_finales_{s}.npz")) for s in semillas]
    post = {k: np.concatenate([p[k] for p in ps]) for k in ps[0]}
    q = lambda x: " / ".join(f"{v:.4f}" for v in np.quantile(x, [.05, .25, .5, .75, .95]))  # noqa: E731
    print(f"sorteos aceptados {post['T'].size} ({len(SUB)} observaciones)")
    print(f"T p05/p25/med/p75/p95: {q(post['T'])} · γ: {q(post['gam'])} · τ: {q(post['tau'])}")
    ms = T.mae_priv(post, T.SUB_OBS)
    A = np.arange(ms.shape[0]) % 2 == 0
    B = ~A
    print("E[MAE privado] de cada envío solo (B):", {n: round(float(ms[B, i].mean()), 5) for i, n in enumerate(SUB)})
    ternas = sorted((ms[A][:, list(c)].min(1).mean(), c) for c in itertools.combinations(range(len(SUB)), 3))
    print("ternas de envíos subidos (elegidas por A, medidas en B):")
    for _, c in ternas[:5]:
        print(f"  {[SUB[i] for i in c]}: B {ms[B][:, list(c)].min(1).mean():.5f}")
    mejor = ternas[0][1]
    C = dict(np.load(R.CACHE))
    f = R.variantes(C, "envio", (0, 1, 2))["019"]
    cand = [(L, G) for L in np.round(np.arange(0.1925, 0.2101, 0.0025), 4) for G in (0.95, 1.0, 1.05, 1.10)]
    mp = T.mae_priv(post, np.stack([L * T.g(f, G)[0] for L, G in cand]))
    base = ms[B][:, list(mejor)].min(1).mean()
    res = []
    for k, c in enumerate(cand):  # envío nuevo que reemplaza a uno de la mejor terna (el que más convenga en A)
        opciones = [[j for j in mejor if j != quita] for quita in mejor]
        dos = min(opciones, key=lambda o: np.minimum(ms[A][:, o].min(1), mp[A][:, k]).mean())
        res.append((np.minimum(ms[B][:, dos].min(1), mp[B][:, k]).mean(), c, [SUB[j] for j in dos]))
    res.sort(key=lambda x: x[0])
    print(f"mejor terna actual en B: {base:.5f}; mejores envíos nuevos (reemplazan a uno):")
    for v, c, dos in res[:4]:
        print(f"  {c} + {dos}: B {v:.5f} (ganancia {base - v:+.5f})")


SUB = [Path(r).stem for r, _ in T.SUBIDOS]
if __name__ == "__main__":
    if sys.argv[1] == "--guardar":
        guardar(int(sys.argv[2]))
    elif sys.argv[1] == "--juntar":
        juntar([int(s) for s in sys.argv[2:]])
