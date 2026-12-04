"""Ficha 601: ¿un envío NUEVO (forma mezcla o v1, o la mediana por perfil del posterior) mejora la terna 03 + 04 + 05?

Contexto: R03 midió envíos nuevos L · g(019, γ) que reemplazan a uno de la terna: ganan ≤ 0.00002 (ruido). La ficha 600
mostró que el ranking público no distingue v1 de 019 (factor de Bayes 0.90). Quedan dos familias sin medir:
  a) L · g(f, γ) con f = v1 o mezcla (0.5 · v1 + 0.5 · 019): cobertura de forma, no solo de nivel y γ.
  b) La mediana (y otros cuantiles) por perfil de la tasa real en el posterior: bajo MAE, el mejor envío único es la
     mediana por perfil. No tiene por qué ser de la forma L · g(f, γ).
Desde las 7:00 pm (PET) del 3 dic corre un día UTC nuevo con 10 envíos, así que un envío nuevo es posible.

Datos: los 5 883 sorteos aceptados de la ficha 600 (verdad 019, v1 y mezcla; mismas semillas 1..6). Cada sorteo
guarda la tasa real de los 20 perfiles (r) y los 6 públicos (S). Los cuantiles de b) se calculan SOLO en la mitad A.

REGLA FIJADA ANTES DE CORRER (3 dic, antes de las 20:54, hora del commit; corregida en R22, decía 21:00):
  Se elige en A (sorteos pares) y se mide en B (impares). Se propone un envío nuevo al revisor solo si:
  1. reemplazar a uno de 03 / 04 / 05 por él baja el E[MAE privado del mejor] en B (las 3 verdades juntas) en
     ≥ 0.0002;
  2. no empeora en B con ninguna de las 3 verdades por separado;
  3. |Δ| ≥ 2 · error estándar del Δ pareado en B.
  Si no, la terna queda como está y la ficha se cierra como descartada.

Uso (~1 min, 1 hilo): scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/finales_envio_nuevo.py
Requiere datos/cache/rev019.npz, rev_finales_{1..6}.npz y fin_verdad_{v1,mezcla}_{1..6}.npz.
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import finales_forma_verdad as F  # noqa: E402
import revision_trio as T  # noqa: E402

TERNA = [F.SUB.index(n) for n in F.TERNA]
QS = np.round(np.arange(0.30, 0.701, 0.05), 2)


def cargar():
    posts, etiqueta = [], []
    for i, v in enumerate(F.VERDADES):
        for s in F.SEMILLAS:
            p = dict(np.load(F.ruta(v, s)))
            posts.append(p)
            etiqueta.append(np.full(p["T"].size, i))
    post = {k: np.concatenate([p[k] for p in posts]) for k in ("r", "S")}
    return post, np.concatenate(etiqueta)


def candidatos(post, A):
    nombres, subs = [], []
    for fn in F.VERDADES:
        f = F.forma(fn)
        for L in T.LG:
            for G in T.GG:
                nombres.append(f"{fn} L{L:.4f} γ{G:.2f}")
                subs.append(L * T.g(f, G)[0])
    rA = post["r"][A]  # cuantiles solo con A
    for q in QS:
        nombres.append(f"cuantil {q:.2f}")
        subs.append(np.quantile(rA, q, axis=0))
    return nombres, np.stack(subs)


def main():
    post, ver = cargar()
    A = np.arange(ver.size) % 2 == 0
    B = ~A
    nombres, subs = candidatos(post, A)
    mc = T.mae_priv(post, subs)            # sorteos × candidatos
    ms = T.mae_priv(post, T.SUB_OBS)       # sorteos × subidos
    base = ms[:, TERNA].min(1)
    print(f"sorteos {ver.size} (A {A.sum()}, B {B.sum()}) · terna 03+04+05: A {base[A].mean():.5f} · B {base[B].mean():.5f}")

    print("\n1) Mejor envío único nuevo (elegido en A):")
    sol = mc[A].mean(0)
    for i in np.argsort(sol)[:5]:
        print(f"   {nombres[i]:24s} A {sol[i]:.5f} · B {mc[B, i].mean():.5f}")
    for j, n in enumerate(F.SUB):
        print(f"   {n:24s} A {ms[A, j].mean():.5f} · B {ms[B, j].mean():.5f}")

    print("\n2) Reemplazar a uno de la terna por un candidato nuevo (elegido en A, medido en B):")
    mejor = None
    for sale in TERNA:
        quedan = ms[:, [t for t in TERNA if t != sale]].min(1)
        v = np.minimum(quedan[:, None], mc)
        i = int(np.argmin(v[A].mean(0)))
        d = v[:, i] - base
        se = d[B].std(ddof=1) / np.sqrt(B.sum())
        por_v = [round(float(d[B & (ver == x)].mean()), 5) for x in range(3)]
        print(f"   sale {F.SUB[sale]} · entra {nombres[i]:22s} Δ A {d[A].mean():+.5f} · Δ B {d[B].mean():+.5f} "
              f"(ee {se:.5f}) · por verdad B {por_v}")
        if mejor is None or d[A].mean() < mejor[0]:
            mejor = (d[A].mean(), d[B].mean(), se, por_v, F.SUB[sale], nombres[i])

    print("\n3) Terna toda nueva o mixta (top 30 candidatos en A + los 5 subidos):")
    top = list(np.argsort(sol)[:30])
    pool = np.concatenate([ms, mc[:, top]], 1)
    pn = F.SUB + [nombres[i] for i in top]
    c = min(itertools.combinations(range(pool.shape[1]), 3), key=lambda c: pool[A][:, list(c)].min(1).mean())
    d = pool[:, list(c)].min(1) - base
    print(f"   {[pn[i] for i in c]}: Δ A {d[A].mean():+.5f} · Δ B {d[B].mean():+.5f} "
          f"(ee {d[B].std(ddof=1) / np.sqrt(B.sum()):.5f}) · por verdad B "
          f"{[round(float(d[B & (ver == x)].mean()), 5) for x in range(3)]}")

    assert mejor is not None
    _, dB, se, por_v, sale, entra = mejor
    pasa = dB <= -0.0002 and max(por_v) <= 0 and abs(dB) >= 2 * se
    print(f"\nREGLA: mejor reemplazo (elegido en A) = sale {sale}, entra {entra}: Δ B {dB:+.5f}, ee {se:.5f}, "
          f"peor verdad {max(por_v):+.5f} → {'PASA: proponer al revisor' if pasa else 'NO PASA: la terna queda'}")


if __name__ == "__main__":
    main()
