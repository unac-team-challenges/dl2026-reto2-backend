"""Revisión R22: ¿la terna 03 + 04 + 05 depende del prior del ABC?

En R03 el posterior de τ (deriva propia de cada perfil en octubre) fue p05/med/p95 0.008 / 0.043 / 0.075 con prior
U(0, 0.08): casi el mismo prior (0.004 / 0.040 / 0.076). El ranking público apenas informa τ, y su p95 toca el tope.
Si octubre deriva más que lo que el prior permite, el reparto entre nivel, γ y τ cambia y la terna podría cambiar.

Escenarios (verdad centrada en 019, mismas 5 observaciones, EPS y semillas 1001..1006 que R03):
  base   τ ~ U(0, 0.08), γ ~ N(1, 0.10)   → cachés de R03 (rev_finales_{1..6}.npz), no se recalcula
  tau15  τ ~ U(0, 0.15), γ ~ N(1, 0.10)
  ancho  τ ~ U(0, 0.15), γ ~ N(1, 0.15)

REGLA FIJADA ANTES DE CORRER (3 dic, ≈ 20:59 PET):
  1. Si el posterior de τ en tau15 tiene p95 < 0.12, los datos sí acotan τ por arriba; si no, τ sigue sin informar.
  2. La terna 03 + 04 + 05 se mantiene si en cada escenario queda a ≤ 0.0001 (mitad B) de la mejor terna de envíos
     subidos elegida en la mitad A.
  3. Si no, se elige la terna con menor arrepentimiento máximo (B de la terna − B de la mejor del escenario) entre los
     3 escenarios, y se propone al humano solo si su arrepentimiento máximo es ≥ 0.0001 menor que el de 03 + 04 + 05.

Uso:
  scripts/correr.sh revisor bash -c 'for e in tau15 ancho; do for s in 1 2 3 4 5 6; do
      .venv/bin/python -u modelo/experimentos/revision_prior.py --guardar $e $s & done; done; wait'   # ~6–10 min
  scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_prior.py --juntar
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402
import revision_trio as T  # noqa: E402

CACHE = Path(R.P.DATOS) / "cache"
ESC = {"base": dict(sd_gam=0.10, tau_max=0.08), "tau15": dict(sd_gam=0.10, tau_max=0.15),
       "ancho": dict(sd_gam=0.15, tau_max=0.15)}
SUB = [Path(r).stem for r, _ in T.SUBIDOS]
TERNA = ("envio-03", "envio-04", "envio-05")


def ruta(esc, sem):
    return CACHE / (f"rev_finales_{sem}.npz" if esc == "base" else f"rev_prior_{esc}_{sem}.npz")


def guardar(esc, sem):
    f = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
    # mismo llamado que revision_finales.guardar, con el prior del escenario
    post = T.posterior(f, 1000 + sem, lotes=300, sd_gam=ESC[esc]["sd_gam"], tau_max=ESC[esc]["tau_max"])
    np.savez_compressed(ruta(esc, sem), **post)  # pyright: ignore[reportArgumentType]
    print(f"{esc} semilla {sem}: aceptados {post['T'].size}", flush=True)


def juntar():
    q = lambda x: " / ".join(f"{v:.4f}" for v in np.quantile(x, [.05, .5, .95]))  # noqa: E731
    combos = list(itertools.combinations(range(len(SUB)), 3))
    arrep = {}
    for esc in ESC:
        ps = [dict(np.load(ruta(esc, s))) for s in range(1, 7)]
        post = {k: np.concatenate([p[k] for p in ps]) for k in ps[0]}
        ms = T.mae_priv(post, T.SUB_OBS)
        A = np.arange(ms.shape[0]) % 2 == 0
        B = ~A
        print(f"\n{esc} {ESC[esc]}: aceptados {ms.shape[0]} · T {q(post['T'])} · γ {q(post['gam'])} · "
              f"τ {q(post['tau'])}")
        print("  E[MAE privado] solo (B):", {n: round(float(ms[B, i].mean()), 5) for i, n in enumerate(SUB)})
        a = {c: ms[A][:, list(c)].min(1).mean() for c in combos}
        b = {c: ms[B][:, list(c)].min(1).mean() for c in combos}
        elegida = min(combos, key=lambda c: a[c])
        for c in sorted(combos, key=lambda c: a[c])[:4]:
            print(f"  {[SUB[i] for i in c]}: A {a[c]:.5f} · B {b[c]:.5f}")
        nuestra = next(c for c in combos if [SUB[i] for i in c] == list(TERNA))
        print(f"  terna 03+04+05: B {b[nuestra]:.5f} · distancia a la elegida en A {b[nuestra] - b[elegida]:+.5f}")
        arrep[esc] = {c: b[c] - min(b.values()) for c in combos}
    peor = {c: max(arrep[e][c] for e in ESC) for c in combos}
    print("\narrepentimiento máximo entre escenarios (B):")
    for c in sorted(combos, key=lambda c: peor[c])[:5]:
        print(f"  {[SUB[i] for i in c]}: {peor[c]:.5f} · " + " · ".join(f"{e} {arrep[e][c]:.5f}" for e in ESC))


if __name__ == "__main__":
    if sys.argv[1] == "--guardar":
        guardar(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == "--juntar":
        juntar()
