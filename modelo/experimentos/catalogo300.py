"""Catálogo 300 (ficha 300): microtests baratos de forma sobre la caché de la ficha 200 (sin reentrenar).

Propuestas medidas (todas sin parámetros elegidos mirando el mes evaluado):
  301 histórica "des-contrastada": cada mes fuente se divide por su propio contraste γ_m (pendiente de su log-forma
      contra la media de las demás fuentes del pliegue) antes de promediar.
  303 residuo ā (4 × 5) suavizado por rango 1 en log (u_fila · v_columna), en vez de fila + columna (fila 112).
  306 meses fuente pesados por lo "normales" que son: w_m ∝ 1 / ((γ_m − 1)² + 0.01).
Pliegues: los 6 de 019 más `julio` (modelo E: may, jun, ago; fuentes may, jun, ago; objetivo julio), que es la
prueba limpia de R13: nunca se usó para elegir nada.

Uso: OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/catalogo300.py          # semillas 0-2
     OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/catalogo300.py trios    # 3 tríos + 9 semillas
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodos_externos as M  # noqa: E402

PESOS = {}  # pliegue → {mes fuente: (γ_m, peso de 306)}
PLIEGUES = {**M.PLIEGUES, "julio": ("E", [M.MAY, M.JUN, M.AGO], M.JUL)}


def _r(D, m):
    return D.gm(D.y, D.mes[m]) / D.nivel[m]


def _gammas(lr):
    """γ_m: pendiente de la log-forma de cada fuente contra la media de las otras (1 si hay una sola fuente)."""
    if len(lr) == 1:
        return [1.0]
    return [np.polyfit(np.mean([x for j, x in enumerate(lr) if j != i], 0), lr[i], 1)[0] for i in range(len(lr))]


def formas(D, pl):
    mod, S, _ = PLIEGUES[pl]
    M.PLIEGUES[pl] = PLIEGUES[pl]  # forma_019 lee el pliegue del módulo
    p = D.p[mod]
    fm, a = M.forma_019(D, pl, p)
    c = np.stack([D.gm(p, D.mes[m]) / p[D.mes[m]].mean() for m in S], 1)
    out = {"019": 0.5 * fm + 0.5 * fm * a.mean(1)}
    lr = [np.log(_r(D, m)) for m in S]
    g = _gammas(lr)
    a301 = np.stack([np.exp(lr[i] / g[i]) / c[:, i] for i in range(len(S))], 1)
    out["301_hist_descontrastada"] = 0.5 * fm + 0.5 * fm * a301.mean(1)
    la = np.log(a.mean(1)).reshape(4, 5)
    u, s, vt = np.linalg.svd(la)
    out["303_residuo_rango1"] = 0.5 * fm + 0.5 * fm * np.exp(s[0] * np.outer(u[:, 0], vt[0])).ravel()
    w = 1 / ((np.array(g) - 1) ** 2 + 0.01)
    out["306_fuentes_por_normalidad"] = 0.5 * fm + 0.5 * fm * (a * w).sum(1) / w.sum()
    out["304_mezcla_019_306"] = 0.5 * out["019"] + 0.5 * out["306_fuentes_por_normalidad"]
    PESOS[pl] = {m[5:7]: (round(float(gi), 3), round(float(wi / w.sum()), 3)) for m, gi, wi in zip(S, g, w)}
    return out


def tabla(D):
    filas = [dict(pliegue=pl, propuesta=k, mae=M.mae(D, pl, f) if pl != "julio" else
                  np.abs(f * D.nivel[M.JUL] - D.gm(D.y, D.mes[M.JUL])).mean())
             for pl in PLIEGUES for k, f in formas(D, pl).items()]
    tab = pd.DataFrame(filas).pivot_table(index="propuesta", columns="pliegue", values="mae")[list(PLIEGUES)]
    b = tab.loc["019"]
    tab["delta5"] = tab[M.DISTINTOS].mean(axis=1) - b[M.DISTINTOS].mean()
    tab["gana5"] = (tab[M.DISTINTOS] < b[M.DISTINTOS] - 1e-12).sum(axis=1)
    tab["delta_julio"] = tab["julio"] - b["julio"]
    return tab


def main():
    tab = tabla(M.Datos())
    pd.set_option("display.width", 250)
    print(tab.round(5).to_string())
    tab.to_csv(Path(M.P.DATOS) / "cache" / "catalogo300.csv")


def trios():
    """Estabilidad con 9 semillas (requiere `metodos_externos.py entrenar_extra`): cada trío y las 9 juntas.
    Criterio de 306 fijado antes de correr (ficha 300): mezcla si Δ julio ≤ −0.0002 en los 3 tríos."""
    pd.set_option("display.width", 250)
    res = []
    for t in [*M.TRIOS, tuple(range(9))]:
        tab = tabla(M.Datos(t))
        tab.insert(0, "semillas", "-".join(map(str, (t[0], t[-1]))))
        res.append(tab.reset_index())
        print(f"\n=== semillas {t} ===\n" + tab.round(5).to_string())
    print("\nγ_m y peso de 306 por pliegue (mes fuente: (γ, peso)):")
    for pl, d in PESOS.items():
        print(f"  {pl}: {d}")
    pd.concat(res).to_csv(Path(M.P.DATOS) / "cache" / "catalogo300_trios.csv", index=False)


if __name__ == "__main__":
    trios() if sys.argv[1:] == ["trios"] else main()
