"""Ficha 600: ¿la terna 03 + 04 + 05 sigue siendo la mejor si la forma verdadera de octubre no es 019?

Duda: el mejor envío público es envio-02 (forma v1, 0.008941), no uno de 019. R03 eligió la terna con un ABC cuya
verdad está centrada en 019. Aquí se repite el ABC de R03 (revision_trio.posterior, mismas semillas de Monte Carlo
1001..1006, mismo prior y las 5 observaciones públicas) con la verdad centrada en:
  019     (cachés del revisor, rev_finales_{1..6}.npz)
  v1      (envio-02 / 0.200, la forma enviada en 01 y 02)
  mezcla  (0.5 · v1 + 0.5 · 019)

REGLA FIJADA ANTES DE CORRER (3 dic, 12:40):
  1. Factor de Bayes de cada verdad frente a 019 = aceptados(verdad) / aceptados(019), mismas semillas (pareado).
     Si está en [1/3, 3], el ranking público no distingue las formas (lo esperado por R10).
  2. La terna 03 + 04 + 05 se mantiene si, con cada verdad, su E[MAE privado del mejor] (mitad B) queda a ≤ 0.0002 de
     la mejor terna de envíos ya subidos (elegida en la mitad A), y con la mezcla de verdades pesada por el factor
     de Bayes es la mejor o queda a ≤ 0.0001. Si no, se propone el cambio al revisor (decide antes del vie 5:00 pm).

Uso (1 proceso por verdad y semilla, ~6 min cada uno; de a 4 en paralelo con la cuota del investigador):
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/finales_forma_verdad.py --guardar v1 1
  (--guardar 019 1 es el control: debe reproducir bit a bit la caché del revisor)
  scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/finales_forma_verdad.py --juntar
Requiere datos/cache/rev019.npz y rev_finales_{1..6}.npz (del revisor, copiados sin cambios).
"""
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402
import revision_trio as T  # noqa: E402

CACHE = Path(R.P.DATOS) / "cache"
SEMILLAS = range(1, 7)
VERDADES = ("019", "v1", "mezcla")
SUB = [Path(r).stem for r, _ in T.SUBIDOS]
TERNA = ("envio-03", "envio-04", "envio-05")


def forma(nombre):
    f019 = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
    return {"019": f019, "v1": T.F_V1, "mezcla": 0.5 * T.F_V1 + 0.5 * f019}[nombre]


def ruta(verdad, sem, propio=False):
    if verdad == "019" and not propio:
        return CACHE / f"rev_finales_{sem}.npz"  # del revisor (R03)
    return CACHE / f"fin_verdad_{verdad}_{sem}.npz"


def guardar(verdad, sem):
    post = T.posterior(forma(verdad), 1000 + sem, lotes=300)  # igual que revision_finales.guardar
    np.savez_compressed(ruta(verdad, sem, propio=True), **post)  # pyright: ignore[reportArgumentType]
    if verdad == "019":  # control: debe ser idéntico al del revisor
        rev = dict(np.load(ruta("019", sem)))
        assert all(np.array_equal(rev[k], post[k]) for k in rev), "019 no reproduce la caché del revisor"
        print("control 019: idéntico a la caché del revisor (R03)")
    print(f"{verdad} semilla {sem}: aceptados {post['T'].size}", flush=True)


def ternas(ms, A, B):
    out = []
    for c in itertools.combinations(range(len(SUB)), 3):
        out.append((ms[A][:, list(c)].min(1).mean(), ms[B][:, list(c)].min(1).mean(), tuple(SUB[i] for i in c)))
    return sorted(out)


def juntar():
    q = lambda x: " / ".join(f"{v:.4f}" for v in np.quantile(x, [.05, .5, .95]))  # noqa: E731
    acept, por_verdad = {}, {}
    for v in VERDADES:
        ps = [dict(np.load(ruta(v, s))) for s in SEMILLAS]
        acept[v] = np.array([p["T"].size for p in ps])
        post = {k: np.concatenate([p[k] for p in ps]) for k in ps[0]}
        ms = T.mae_priv(post, T.SUB_OBS)
        A = np.arange(ms.shape[0]) % 2 == 0
        por_verdad[v] = (post, ms, A, ~A)
    print("1) Factor de Bayes frente a 019 (aceptados, mismas semillas):")
    for v in VERDADES:
        bf = acept[v].sum() / acept["019"].sum()
        por_sem = np.round(acept[v] / acept["019"], 2).tolist()
        print(f"   {v:7s} aceptados {acept[v].sum():5d} · BF {bf:.2f} · por semilla {por_sem}")
    print("\n2) Posterior y ternas por verdad (elegidas en A, medidas en B):")
    for v, (post, ms, A, B) in por_verdad.items():
        print(f"\n   verdad {v}: T {q(post['T'])} · γ {q(post['gam'])} · τ {q(post['tau'])}")
        print("   E[MAE privado] solo (B):", {n: round(float(ms[B, i].mean()), 5) for i, n in enumerate(SUB)})
        t = ternas(ms, A, B)
        nuestra = next(x for x in t if x[2] == TERNA)
        for a, b, c in t[:4]:
            print(f"     {list(c)}: A {a:.5f} · B {b:.5f}")
        print(f"     terna 03+04+05: puesto {t.index(nuestra) + 1} de {len(t)} · B {nuestra[1]:.5f} · "
              f"distancia a la mejor (B de la elegida en A) {nuestra[1] - t[0][1]:+.5f}")
    print("\n3) Mezcla de verdades pesada por el factor de Bayes (cada sorteo aceptado vale lo mismo):")
    ms_all = np.concatenate([por_verdad[v][1] for v in VERDADES])
    A = np.arange(ms_all.shape[0]) % 2 == 0
    t = ternas(ms_all, A, ~A)
    for a, b, c in t[:5]:
        print(f"   {list(c)}: A {a:.5f} · B {b:.5f}")
    nuestra = next(x for x in t if x[2] == TERNA)
    print(f"   terna 03+04+05: puesto {t.index(nuestra) + 1} · B {nuestra[1]:.5f} · Δ {nuestra[1] - t[0][1]:+.5f}")


if __name__ == "__main__":
    if sys.argv[1] == "--guardar":
        assert sys.argv[2] in VERDADES
        guardar(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == "--juntar":
        juntar()
