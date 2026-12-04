"""Revisión R15: ternas finales bajo octubres «tipo 019» y «tipo D1» (ABC con 12 observaciones). Regla en la ficha R15.

Lee datos/cache/rev_r15_{019,D1}_{11..16}.npz (revision_d1_bf.py con EPS 0.0005).
Uso: scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_terna_d1.py
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_apuestas as A  # noqa: E402

T = A.T
NOM = ["03", "04", "05", "06", "10", "11", "12"]
BASE = (0, 1, 2)


def main():
    post = {v: [dict(np.load(f)) for f in sorted(A.CACHE_ABC.glob(f"rev_r15_{v}_*.npz"))] for v in ("019", "D1")}
    subs = np.stack([T._leer(f"envios/envio-{n}.csv") for n in NOM])
    M = {}
    for v, ps in post.items():
        r = np.concatenate([p["r"] for p in ps])
        S = np.concatenate([p["S"] for p in ps])
        M[v] = T.mae_priv({"r": r, "S": S}, subs)
        print(f"verdad {v}: {len(r)} sorteos de {len(ps)} semillas")
    print(f"factor de Bayes D1/019: {len(M['D1']) / len(M['019']):.2f}")
    ternas = list(itertools.combinations(range(len(NOM)), 3))

    def tabla(mitad):
        out = {}
        for c in ternas:
            vals = []
            for v in ("019", "D1"):
                m = M[v]
                sel = np.arange(len(m)) % 2 == (0 if mitad == "A" else 1)
                vals.append(m[sel][:, list(c)].min(1).mean())
            out[c] = vals
        return out

    tA, tB = tabla("A"), tabla("B")
    # T*: mínimo arrepentimiento máximo entre las dos verdades, elegido en A
    mejor = {v: min(x[i] for x in tA.values()) for i, v in enumerate(("019", "D1"))}
    reg = {c: max(tA[c][0] - mejor["019"], tA[c][1] - mejor["D1"]) for c in ternas}
    estrella = min(reg, key=lambda c: reg[c])
    nombre = lambda c: "+".join(NOM[i] for i in c)  # noqa: E731
    print(f"T* (minimax en A): {nombre(estrella)}")
    print("terna        | A: 019 · D1        | B: 019 · D1        | p* (equilibrio, A y B)")
    for c in sorted(ternas, key=lambda c: reg[c])[:6] + [BASE]:
        pe = []
        for t in (tA, tB):
            perdida, ganancia = t[c][0] - t[BASE][0], t[BASE][1] - t[c][1]
            pe.append(perdida / (perdida + ganancia) if ganancia > 0 and perdida > 0 else (0.0 if perdida <= 0 else 1.0))
        print(f"{nombre(c):12s} | {tA[c][0]:.5f} · {tA[c][1]:.5f} | {tB[c][0]:.5f} · {tB[c][1]:.5f} | {pe[0]:.2f} · {pe[1]:.2f}")
    n_ok = min(len(M["019"]), len(M["D1"])) >= 100
    c = estrella
    cond = [n_ok]
    for t in (tA, tB):
        cond += [t[c][0] - t[BASE][0] <= 0.0002, t[BASE][1] - t[c][1] >= 0.0004]
    p_ok = all((t[c][0] - t[BASE][0]) / max((t[c][0] - t[BASE][0]) + (t[BASE][1] - t[c][1]), 1e-12) <= 0.25 for t in (tA, tB))
    cond.append(p_ok)
    print(f"condiciones (n≥100, A pérdida, A ganancia, B pérdida, B ganancia, p*≤0.25): {cond}")
    print("CAMBIAR FINALES a " + nombre(c) if all(cond) else "los finales NO cambian")



def tres():
    """Control 711: ternas bajo las verdades 019, D1e9 (intermedia) y D1, cada una por separado (no cambia la regla)."""
    M = {}
    subs = np.stack([T._leer(f"envios/envio-{n}.csv") for n in NOM])
    for v in ("019", "D1e9", "D1"):
        ps = [dict(np.load(f)) for f in sorted(A.CACHE_ABC.glob(f"rev_r15_{v}_*.npz"))]
        if not ps:
            continue
        r = np.concatenate([p["r"] for p in ps])
        S = np.concatenate([p["S"] for p in ps])
        M[v] = T.mae_priv({"r": r, "S": S}, subs)
    print("sorteos por verdad:", {v: len(m) for v, m in M.items()})
    for c in ("03+04+05", "03+05+11", "04+05+11", "05+06+11", "03+05+12"):
        idx = [NOM.index(k) for k in c.split("+")]
        print(f"  {c}: " + " · ".join(f"{v} {m[:, idx].min(1).mean():.5f}" for v, m in M.items()))


if __name__ == "__main__":
    (tres if sys.argv[1:] == ["tres"] else main)()
