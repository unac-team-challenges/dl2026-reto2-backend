"""Revisión R25: apuestas de forma para Kaggle, con predicción registrada antes de subir.

El humano pidió probar en Kaggle cambios con un «tal vez» de mejorar. Se toman las 3 variantes del banco 400 con mejor
evidencia local (9 semillas, 5 pliegues y julio; ninguna pasó R11, pero las 3 bajan julio):
  F33_sin_fuente_mas_atipica   Δ5 −0.00029, julio −0.00106, gana 4/6
  F52_col100_sin_atipica       Δ5 −0.00013, julio −0.00021, gana 5/6
  F03_mediana                  Δ5 −0.00008, julio −0.00143, gana 4/6
Cada una se envía con el mismo nivel y γ que envio-06 (0.200, γ 1.00): la diferencia de MAE público frente a 06 mide
solo el cambio de forma, en los mismos 6 perfiles.

Pliegue «envío»: modelo E de la ficha 200 (LightGBM sin julio, 9 semillas, predice septiembre) y los 4 meses como
fuente del residuo, igual que 019 en revision_019.py. Control: la 019 de este pliegue con las semillas 0–2 debe
coincidir con la forma de envio-06.

REGLA FIJADA ANTES DE SUBIR (3 dic, la hora la pone el commit):
  1. Se registra para cada apuesta la predicción del MAE público (posterior de la ficha 600 + envio-06).
  2. Una apuesta entra a los finales solo si, tras agregar su forma como verdad posible en el ABC (factor de Bayes
     con todas las observaciones), la terna con ella gana ≥ 0.0001 en la mitad B a 03 + 04 + 05. Un buen puntaje
     público solo, sin eso, no cambia los finales (6 perfiles).

Uso:
  scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_apuestas.py generar    # CSV + control
  scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_apuestas.py predecir   # público predicho
  scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_apuestas.py formas      # una vez
  scripts/correr.sh revisor bash -c 'for v in 019 07 08 09; do for s in 1 2 3 4 5 6; do echo $v $s; done; done |
      xargs -P 8 -n 2 .venv/bin/python -u modelo/experimentos/revision_apuestas.py guardar'   # regla 2, ~15 min
  scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_apuestas.py juntar
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banco400 as B4  # noqa: E402
import metodos_externos as M  # noqa: E402
import revision_019 as R  # noqa: E402
import revision_trio as T  # noqa: E402

# shortcut: banco400.variantes solo acepta meses 05–08 en T[5:7] (lo usa la tendencia F14, que no se apuesta); la
# etiqueta «2025-08-30s» marca a septiembre sin chocar con agosto (2025-08-31). Si se apuesta F14, corregir banco400.
SEP = "2025-08-30s"
APUESTAS = {"07": "F33_sin_fuente_mas_atipica", "08": "F52_col100_sin_atipica", "09": "F03_mediana"}
NIVEL, GAMMA = 0.200, 1.00


class Envio:
    """Datos de la ficha 200 con las filas de prueba agregadas como el mes SEP (sin TARGET)."""

    def __init__(self, semillas):
        D = M.Datos(semillas)
        pt, qt, kt = D.te
        self.y = np.r_[D.y, np.full(len(kt), np.nan)]
        self.F = np.r_[D.F, np.full(len(kt), SEP)]
        self.k = np.r_[D.k, kt]
        self.p = {"E": np.r_[D.p["E"], pt]}
        self.q = {"E": np.r_[D.q["E"], qt]}
        self.mes = {m: self.F == m for m in [*M.MESES, SEP]}
        self.nivel = {**D.nivel, SEP: np.nan}

    def gm(self, v, mask, k=None):
        k = self.k[mask] if k is None else k
        return np.bincount(k, v[mask] if len(v) == len(self.k) else v, 20) / np.bincount(k, minlength=20)


def formas(semillas):
    B4.PLIEGUES["envio"] = ("E", [M.MAY, M.JUN, M.JUL, M.AGO], SEP)
    return B4.variantes(Envio(semillas), "envio")


def csv(f):
    return np.round(NIVEL * T.g(f, GAMMA)[0], 6)


def generar():
    f019_06 = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
    V3 = formas(range(3))
    d = np.abs(V3["019"] / f019_06 - 1).max()
    print(f"control: 019 de este pliegue (semillas 0–2) vs forma de envio-06: máx |Δ| relativo {d:.2e}")
    assert d < 1e-3, "el pliegue «envío» no reproduce la 019 enviada"
    V = formas(range(9))
    e6 = T._leer("envios/envio-06.csv")
    print(f"019 con 9 semillas vs envio-06: máx |Δ| {np.abs(csv(V['019']) - e6).max():.5f}")
    for n, v in APUESTAS.items():
        s = csv(V[v])
        ruta = Path(f"envios/envio-{n}.csv")
        pd.DataFrame({"ID_PERFIL": R.PERF, "TASA_ESTIMADA": s}).to_csv(ruta, index=False, float_format="%.6f")
        print(f"envio-{n} = {v}: máx |Δ| vs envio-06 {np.abs(s - e6).max():.5f} · media |Δ| {np.abs(s - e6).mean():.5f}"
              f" · media ponderada {np.average(s, weights=T.N):.6f}")


def predecir():
    import revision_cartera as RC
    e6 = T._leer("envios/envio-06.csv")
    posts = RC.cargar()
    r = np.concatenate([p["r"] for p in posts.values()])
    S = np.concatenate([p["S"] for p in posts.values()])
    rS = np.take_along_axis(r, S, 1)
    ok = np.abs(np.abs(e6[S] - rS).mean(1) - 0.008674) < T.EPS
    r, S, rS = r[ok], S[ok], rS[ok]
    priv = np.ones_like(r, bool)
    np.put_along_axis(priv, S, False, 1)
    p6 = np.abs(e6[S] - rS).mean(1)
    terna = np.stack([T.SUB_OBS[i] for i in (2, 3, 4)])
    base = np.stack([(np.abs(s - r) * priv).sum(1) / 14 for s in terna], 1).min(1)
    print(f"sorteos {len(r)} (aciertan las 6 observaciones)")
    for n, v in APUESTAS.items():
        s = T._leer(f"envios/envio-{n}.csv")
        pub = np.abs(s[S] - rS).mean(1)
        d = pub - p6
        pv = (np.abs(s - r) * priv).sum(1) / 14
        q = " / ".join(f"{x:.4f}" for x in np.quantile(pub, [.05, .5, .95]))
        qd = " / ".join(f"{x:+.5f}" for x in np.quantile(d, [.05, .5, .95]))
        mejor = min(np.minimum(np.delete(np.stack([(np.abs(t - r) * priv).sum(1) / 14 for t in terna], 1), k, 1).min(1),
                               pv).mean() for k in range(3))
        print(f"envio-{n} {v}: público p05/med/p95 {q} · Δ vs 06 {qd} · E[MAE privado] solo {pv.mean():.5f}"
              f" · terna con ella (mejor reemplazo) {mejor:.5f} vs {base.mean():.5f}")




# ------------------------------------------------------------------ regla 2: ABC con las 9 observaciones
PUB = {"06": 0.008674, "07": 0.008851, "08": 0.008723, "09": 0.009056}  # MAE público observado (registro)
CACHE_ABC = Path(R.P.DATOS) / "cache"


def _con_9_obs():
    extra = [T._leer(f"envios/envio-{n}.csv") for n in PUB]
    T.SUB_OBS = np.vstack([T.SUB_OBS, *extra])  # posterior() lee estos globales del módulo
    T.OBS = np.r_[T.OBS, list(PUB.values())]


def guardar_formas():
    """Una vez, antes de los procesos en paralelo: cada uno cargaría ~1 GB del caché de la ficha 200."""
    V = formas(range(9))
    f019 = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
    np.savez(CACHE_ABC / "rev_apuesta_formas.npz", **{"019": f019, **{n: V[v] for n, v in APUESTAS.items()}})


def verdad(nombre):
    return np.load(CACHE_ABC / "rev_apuesta_formas.npz")[nombre]


def guardar(nombre, sem):
    _con_9_obs()
    post = T.posterior(verdad(nombre), 1000 + sem, lotes=300)
    np.savez_compressed(CACHE_ABC / f"rev_apuesta_{nombre}_{sem}.npz", **post)  # pyright: ignore[reportArgumentType]
    print(f"verdad {nombre} semilla {sem}: aceptados {post['T'].size}", flush=True)


def juntar():
    import itertools
    _con_9_obs()
    nom = [f"{i:02d}" for i in range(1, 10)]
    ps = {v: [dict(np.load(CACHE_ABC / f"rev_apuesta_{v}_{s}.npz")) for s in range(1, 7)]
          for v in ("019", *APUESTAS)}
    acc = {v: sum(p["T"].size for p in ps[v]) for v in ps}
    print("aceptados y factor de Bayes frente a 019:", {v: (a, round(a / acc["019"], 2)) for v, a in acc.items()})
    post = {k: np.concatenate([p[k] for v in ps for p in ps[v]]) for k in ("r", "S")}
    ms = T.mae_priv(post, T.SUB_OBS)
    A = np.arange(ms.shape[0]) % 2 == 0
    B = ~A
    t = sorted((ms[A][:, list(c)].min(1).mean(), ms[B][:, list(c)].min(1).mean(), c)
               for c in itertools.combinations(range(9), 3))
    ref = next(x for x in t if x[2] == (2, 3, 4))
    for a, b, c in t[:5]:
        print(f"  {'+'.join(nom[i] for i in c)}: A {a:.5f} · B {b:.5f}")
    gan = ref[1] - t[0][1]
    print(f"03+04+05: puesto {t.index(ref) + 1} de {len(t)} · B {ref[1]:.5f} · "
          f"ganancia de la elegida en A {gan:+.5f} → "
          f"{'CAMBIA (≥ 0.0001)' if gan >= 0.0001 else 'la terna NO cambia'}")


if __name__ == "__main__":
    if sys.argv[1] == "guardar":
        guardar(sys.argv[2], int(sys.argv[3]))
    else:
        {"generar": generar, "predecir": predecir, "juntar": juntar, "formas": guardar_formas}[sys.argv[1]]()
