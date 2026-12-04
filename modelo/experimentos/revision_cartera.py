"""Revisión R21: ¿algún envío nuevo, con forma 019, v1 o mezcla, mejora la terna 03 + 04 + 05?

R03 solo probó reemplazos con la forma 019 (ganancia ≤ 0.00002). La ficha 600 mostró que el ranking no distingue
v1 de 019 (factor de Bayes 0.90). Falta medir si diversificar la FORMA dentro de la terna baja la mejor de 3.

Sorteos: los 5 883 aceptados del ABC de R03 con la verdad centrada en 019, v1 y mezcla (6 semillas cada una),
juntados como en la ficha 600 (cada sorteo aceptado vale lo mismo = mezcla pesada por el factor de Bayes).
Candidatos: L · g(f, γ) con f ∈ {019, v1, mezcla}, L 0.1900–0.2125 (paso 0.0025), γ 0.85–1.15 (paso 0.05).

REGLA FIJADA ANTES DE CORRER (3 dic, ≈ 20:49 PET; hora corregida en R22, decía 21:00):
  - Se elige en la mitad A de los sorteos y se mide en la B.
  - Se propone subir envíos nuevos solo si la mejor cartera (1, 2 o 3 envíos nuevos + los subidos que queden)
    gana ≥ 0.0001 en B frente a 03 + 04 + 05, con error estándar pareado de la ganancia < la mitad de la ganancia,
    y no pierde en la B de ninguna de las 3 verdades por separado.
  - Si no se cumple, la terna queda cerrada y no se suben más envíos para el modelo.

Parte 2 (lectura de la tabla pública, 3 dic 20:50 PET; el 1.º tiene 0.007587 con 10 envíos): con los mismos
sorteos, ¿qué MAE público lograría nuestra forma eligiendo el mejor (L, γ) de una malla en cada sorteo? Es una cota
optimista (afinar nivel y γ a la perfección con el ranking). Si P(≤ 0.007587) es baja, el 1.º tiene otra forma o
sondeó perfiles públicos; no hay cómo distinguirlo con el ranking.

Uso: scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_cartera.py   (segundos)
Requiere datos/cache/rev019.npz, rev_finales_{1..6}.npz y las cachés fin_verdad_{v1,mezcla}_{1..6}.npz de la
ficha 600 (worktree del investigador, solo lectura).
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402
import revision_trio as T  # noqa: E402

CACHE = Path(R.P.DATOS) / "cache"
CACHE_INV = Path(__file__).resolve().parents[2] / ".worktrees/investigador/datos/cache"
SUB = [Path(r).stem for r, _ in T.SUBIDOS]
TERNA = [SUB.index(n) for n in ("envio-03", "envio-04", "envio-05")]


def cargar():
    out = {}
    for v in ("019", "v1", "mezcla"):
        rutas = [CACHE / f"rev_finales_{s}.npz" if v == "019" else CACHE_INV / f"fin_verdad_{v}_{s}.npz"
                 for s in range(1, 7)]
        ps = [dict(np.load(r)) for r in rutas]
        out[v] = {k: np.concatenate([p[k] for p in ps]) for k in ps[0]}
    return out


def main():
    f019 = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
    formas = {"019": f019, "v1": T.F_V1, "mezcla": 0.5 * T.F_V1 + 0.5 * f019}
    cand = [(fn, L, G) for fn in formas for L in np.round(np.arange(0.19, 0.2126, 0.0025), 4)
            for G in (0.85, 0.90, 0.95, 1.0, 1.05, 1.10, 1.15)]
    subs = np.stack([L * T.g(formas[fn], G)[0] for fn, L, G in cand])
    # control: el candidato (019, 0.200, 0.90) debe ser envio-03 salvo redondeo a 6 decimales
    i03 = cand.index(("019", 0.2, 0.9))
    print(f"control envio-03 vs candidato: máx |Δ| {np.abs(subs[i03] - T.SUB_OBS[2]).max():.2e}")
    posts = cargar()
    verdad = np.concatenate([np.full(p["T"].size, v) for v, p in posts.items()])
    post = {k: np.concatenate([p[k] for p in posts.values()]) for k in ("r", "S")}
    ms = T.mae_priv(post, T.SUB_OBS)
    mc = T.mae_priv(post, subs)
    A = np.arange(ms.shape[0]) % 2 == 0
    B = ~A
    base = ms[:, TERNA].min(1)
    print(f"sorteos {ms.shape[0]} · terna 03+04+05: A {base[A].mean():.5f} · B {base[B].mean():.5f}")

    todo = np.concatenate([ms, mc], 1)  # columnas: 5 subidos + candidatos
    nombre = SUB + [f"{fn} L{L:.4f} γ{G:.2f}" for fn, L, G in cand]
    # preselección en A: los 40 candidatos que más bajan la terna al reemplazar a uno de sus miembros
    def mejor_reemplazo(k):
        return min(np.minimum(ms[A][:, [j for j in TERNA if j != q]].min(1), mc[A][:, k]).mean() for q in TERNA)
    top = sorted(range(len(cand)), key=mejor_reemplazo)[:40]
    pool = list(range(5)) + [5 + k for k in top]
    res = sorted((todo[A][:, list(c)].min(1).mean(), c) for c in itertools.combinations(pool, 3))
    print("\nmejores carteras de 3 (elegidas en A; B y ganancia en B frente a 03+04+05):")
    for a, c in res[:8]:
        b = todo[:, list(c)].min(1)
        d = base[B] - b[B]
        nuevos = sum(i >= 5 for i in c)
        print(f"  {[nombre[i] for i in c]} ({nuevos} nuevos): A {a:.5f} · B {b[B].mean():.5f} · "
              f"ganancia {d.mean():+.5f} ± {d.std() / np.sqrt(d.size):.5f}")
    # la elegida en A, medida en B y por verdad
    c = res[0][1]
    b = todo[:, list(c)].min(1)
    d = base[B] - b[B]
    print(f"\nelegida en A: {[nombre[i] for i in c]}")
    for v in posts:
        m = B & (verdad == v)
        print(f"  verdad {v:6s}: terna {base[m].mean():.5f} · elegida {b[m].mean():.5f} · "
              f"ganancia {base[m].mean() - b[m].mean():+.5f}")
    por_verdad = [base[B & (verdad == v)].mean() - b[B & (verdad == v)].mean() for v in posts]
    cumple = d.mean() >= 0.0001 and d.std() / np.sqrt(d.size) < d.mean() / 2 and min(por_verdad) >= 0
    print(f"ganancia B {d.mean():+.5f} ± {d.std() / np.sqrt(d.size):.5f} · regla {'CUMPLE' if cumple else 'NO cumple'}")



def lider(publico=0.007587):
    f019 = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
    posts = cargar()
    r = np.concatenate([p["r"] for p in posts.values()])
    S = np.concatenate([p["S"] for p in posts.values()])
    rS = np.take_along_axis(r, S, 1)
    print(f"\nparte 2 · MAE público con el mejor (L, γ) por sorteo (cota optimista), frente al 1.º ({publico}):")
    for fn, f in (("019", f019), ("v1", T.F_V1)):
        malla = [(L, G) for L in np.arange(0.185, 0.2201, 0.0025) for G in np.arange(0.8, 1.21, 0.05)]
        subs = np.stack([L * T.g(f, G)[0] for L, G in malla])
        mejor = np.stack([np.abs(s[S] - rS).mean(1) for s in subs], 1).min(1)
        q = " / ".join(f"{v:.5f}" for v in np.quantile(mejor, [.05, .25, .5, .75, .95]))
        print(f"  forma {fn}: p05/p25/med/p75/p95 {q} · P(≤ {publico}) {np.mean(mejor <= publico):.2f}")


if __name__ == "__main__":
    main()
    lider()
