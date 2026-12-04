"""Revisión R10: ¿promediar las variantes del banco 400 que ganaron poco suma? Regla en la ficha R10 (fijada antes).

Usa las cachés de la ficha 200 (9 semillas) y `banco400.variantes`; no entrena nada.
  C3   = media de 019, F33_sin_fuente_mas_atipica, F52_col100_sin_atipica y F03_mediana (las formas de 07–09).
  TOPk = media de 019 y las k variantes con menor MAE medio en los pliegues que NO tienen al mes X de objetivo
         (selección anidada: el mes medido nunca participa en la elección).

Uso: scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_mezcla.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banco400 as B4  # noqa: E402
import metodos_externos as M  # noqa: E402

C3 = ["019", "F33_sin_fuente_mas_atipica", "F52_col100_sin_atipica", "F03_mediana"]
KS = (5, 10, 20)


def main():
    D = M.Datos(range(9))
    V, real, nivel = {}, {}, {}
    for pl, (_, _, T) in B4.PLIEGUES.items():
        V[pl] = B4.variantes(D, pl)
        real[pl], nivel[pl] = D.gm(D.y, D.mes[T]), D.nivel[T]
    mae = lambda pl, f: float(np.abs(f * nivel[pl] - real[pl]).mean())  # noqa: E731
    tab = pd.DataFrame({pl: {k: mae(pl, f) for k, f in V[pl].items()} for pl in V})
    print(f"control 019 (9 semillas): {tab.loc['019'].round(5).to_dict()}")

    filas = {"C3": {pl: mae(pl, np.mean([V[pl][k] for k in C3], 0)) for pl in V}}
    sel = {}
    for k in KS:
        for X in ("may", "jun", "ago"):
            fuera = [pl for pl, o in B4.OBJ.items() if o != X]
            top = tab.loc[tab.index != "019", fuera].mean(axis=1).nsmallest(k).index.tolist()
            sel[(k, X)] = top
            for pl in [p for p, o in B4.OBJ.items() if o == X]:
                filas.setdefault(f"TOP{k}", {})[pl] = mae(pl, np.mean([V[pl][v] for v in ["019", *top]], 0))
        # julio y la forma final: elegidas con los 5 pliegues (julio no participa en la elección)
        top_all = tab.loc[tab.index != "019", list(B4.OBJ)].mean(axis=1).nsmallest(k).index.tolist()
        sel[(k, "todos")] = top_all
        filas[f"TOP{k}"]["julio"] = mae("julio", np.mean([V["julio"][v] for v in ["019", *top_all]], 0))
    res = pd.DataFrame(filas).T
    d = res[list(B4.OBJ) + ["julio"]] - tab.loc["019", list(B4.OBJ) + ["julio"]]
    d["anidado_3meses"] = pd.concat({X: d[[p for p, o in B4.OBJ.items() if o == X]].mean(axis=1)
                                     for X in ("may", "jun", "ago")}, axis=1).mean(axis=1)
    d["tal_vez"] = (d.anidado_3meses < 0) & (d.julio <= 0)
    pd.set_option("display.width", 220)
    print("\nΔ mae_nivel_real frente a 019 (negativo = mejor):")
    print((d.drop(columns="tal_vez") * 1e5).round(1).to_string(), "\n(×1e-5)")
    print(d.tal_vez.to_string())
    for k in KS:
        print(f"TOP{k} elegidas con los 5 pliegues: {sel[(k, 'todos')]}")
    for (k, X), v in sel.items():
        if X != "todos":
            print(f"  TOP{k} para medir {X}: {v[:5]}…")



def generar():
    """CSV de C3 para septiembre → octubre (nivel 0.200, γ 1.00), con el pliegue «envío» de revision_apuestas."""
    import revision_apuestas as A
    V = A.formas(range(9))
    f = np.mean([V[k] for k in C3], 0)
    s = A.csv(f)
    e6 = A.T._leer("envios/envio-06.csv")
    pd.DataFrame({"ID_PERFIL": A.R.PERF, "TASA_ESTIMADA": s}).to_csv(RUTA, index=False, float_format="%.6f")
    print(f"{RUTA}: máx |Δ| vs envio-06 {np.abs(s - e6).max():.5f} · media |Δ| {np.abs(s - e6).mean():.5f} · "
          f"media ponderada {np.average(s, weights=A.T.N):.6f}")


def predecir():
    """Público predicho de C3 y terna con C3 (regla 2 de R10), con el posterior de R25 (9 observaciones, 4 verdades)."""
    import itertools
    import revision_apuestas as A
    A._con_9_obs()
    T = A.T
    ps = [dict(np.load(A.CACHE_ABC / f"rev_apuesta_{v}_{s}.npz")) for v in ("019", *A.APUESTAS) for s in range(1, 7)]
    post = {k: np.concatenate([p[k] for p in ps]) for k in ("r", "S")}
    c3 = T._leer(RUTA)
    r, S = post["r"], post["S"]
    rS = np.take_along_axis(r, S, 1)
    pub = np.abs(c3[S] - rS).mean(1)
    p6 = np.abs(T._leer("envios/envio-06.csv")[S] - rS).mean(1)
    q = lambda x: " / ".join(f"{v:.5f}" for v in np.quantile(x, [.05, .5, .95]))  # noqa: E731
    print(f"sorteos {len(r)} · público C3 p05/med/p95 {q(pub)} · Δ vs 06 {q(pub - p6)} · P(C3 < 06) {np.mean(pub < p6):.2f}")
    subs = np.vstack([T.SUB_OBS, c3])
    ms = T.mae_priv(post, subs)
    print(f"E[MAE privado] solo: C3 {ms[:, -1].mean():.5f} · 06 {ms[:, 5].mean():.5f}")
    A_, B_ = np.arange(len(ms)) % 2 == 0, np.arange(len(ms)) % 2 == 1
    base = (ms[A_][:, [2, 3, 4]].min(1).mean(), ms[B_][:, [2, 3, 4]].min(1).mean())
    print(f"terna 03+04+05: A {base[0]:.5f} · B {base[1]:.5f}")
    for c in itertools.combinations([2, 3, 4], 2):
        t = list(c) + [9]
        a, b = ms[A_][:, t].min(1).mean(), ms[B_][:, t].min(1).mean()
        nom = "+".join(f"{i + 1:02d}" for i in c) + "+C3"
        print(f"  {nom}: A {a:.5f} · B {b:.5f} · ganancia B {base[1] - b:+.5f}")


RUTA = "envios/envio-10.csv"

if __name__ == "__main__" and len(sys.argv) > 1:
    {"generar": generar, "predecir": predecir}[sys.argv[1]]()
    sys.exit()

if __name__ == "__main__":
    main()
