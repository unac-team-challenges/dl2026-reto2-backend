"""Ficha 602: ¿se puede estimar κ (columna SOW_ENT = 100 %) o el nivel de octubre sin ver el mes, con ideas que no
probaron R14 ni la ficha 200?

ρ = tasa de la columna 100 / tasa del resto (R9.3). κ de octubre = ρ(oct) / ρ de la forma enviada.

Métodos (ninguno elige nada mirando el mes evaluado, así que no hay selección que validar aparte):
  κ-1  ρ PCC: ρ de las probabilidades por cliente de un LightGBM que NO vio el mes (cachés de la ficha 200:
       modelo A → mayo, B → junio, E → julio, C → agosto). Capta lo que la composición explica de ρ.
  κ-2  ρ(T): recta de ρ contra el nivel T en los otros 3 meses, evaluada en el T real del mes. En octubre, T sale del
       posterior del ranking público (0.2008), que es información que R14 no usó.
  N-1  Nivel por tendencia: recta del nivel contra el número de mes con los meses que no son el evaluado ni julio.
Referencia: la constante = media de ρ (o del nivel) de los otros 3 meses.

VARA FIJADA ANTES DE CORRER (3 dic, antes de las 21:04, hora del commit; corregida en R22, decía 22:40), de R14 y R17:
  κ: error |ρ̂ − ρ| menor que el de la constante en los 4 meses, y medio ≤ 0.013 (la mitad de la desviación de ρ en
     los meses normales, 0.026: con más error, la terna, que ya cubre ρ 0.405–0.461, no gana nada).
  N: error relativo ≤ 1.5 % en los 4 meses (R17).
Si nada pasa, la ficha se cierra como descartada.

Uso (segundos): scripts/correr.sh investigador .venv/bin/python modelo/experimentos/kappa_pcc.py
Requiere datos/cache/metodos_externos.npz (ficha 200).
"""
from pathlib import Path

import numpy as np

CACHE = Path(__file__).resolve().parents[2] / "datos" / "cache" / "metodos_externos.npz"
COL100 = ["P05", "P10", "P15", "P20"]
MESES = {"2025-05-31": ("mayo", 5, "A"), "2025-06-30": ("junio", 6, "B"),
         "2025-07-31": ("julio", 7, "E"), "2025-08-31": ("agosto", 8, "C")}
T_OCT = 0.2008  # mediana del posterior del ranking público (R03)


def main():
    d = np.load(CACHE)
    y, P, F = d["tr_y"], d["tr_P"], d["tr_F"]
    c = np.isin(P, COL100)
    rho = lambda v, m: v[m & c].mean() / v[m & ~c].mean()  # noqa: E731
    fechas = list(MESES)
    r = np.array([rho(y, F == f) for f in fechas])
    T = np.array([y[F == f].mean() for f in fechas])
    num = np.array([MESES[f][1] for f in fechas])
    pcc = np.array([rho(d[MESES[f][2] + "|p"].mean(0), F == f) for f in fechas])

    print("mes      ρ real  constante  κ-1 PCC  κ-2 ρ(T)  |  T real  constante  N-1 tendencia")
    e = {k: [] for k in ("const", "pcc", "rt", "Tconst", "tend")}
    for i, f in enumerate(fechas):
        otros = [j for j in range(4) if j != i]
        cte = r[otros].mean()
        b, a = np.polyfit(T[otros], r[otros], 1)
        rt = a + b * T[i]
        sin_jul = [j for j in otros if fechas[j] != "2025-07-31"]
        Tc = T[otros].mean()
        bt, at = np.polyfit(num[sin_jul], T[sin_jul], 1)
        tend = at + bt * num[i]
        e["const"].append(abs(cte - r[i])); e["pcc"].append(abs(pcc[i] - r[i])); e["rt"].append(abs(rt - r[i]))
        e["Tconst"].append(abs(Tc / T[i] - 1)); e["tend"].append(abs(tend / T[i] - 1))
        print(f"{MESES[f][0]:8s} {r[i]:.3f}   {cte:.3f}      {pcc[i]:.3f}    {rt:.3f}     |  {T[i]:.4f}  {Tc:.4f}     "
              f"{tend:.4f} ({tend / T[i] - 1:+.1%})")
    e = {k: np.array(v) for k, v in e.items()}
    print(f"\nerror medio de ρ: constante {e['const'].mean():.3f} · PCC {e['pcc'].mean():.3f} · ρ(T) {e['rt'].mean():.3f}")
    for k, n in (("pcc", "κ-1 PCC"), ("rt", "κ-2 ρ(T)")):
        gana = int((e[k] < e["const"]).sum())
        pasa = gana == 4 and e[k].mean() <= 0.013
        print(f"VARA {n}: gana a la constante en {gana}/4, error medio {e[k].mean():.3f} → {'PASA' if pasa else 'NO PASA'}")
    pasa = (e["tend"] <= 0.015).all()
    print(f"VARA N-1 tendencia: error relativo por mes {np.round(100 * e['tend'], 1).tolist()} % → "
          f"{'PASA' if pasa else 'NO PASA'}")

    b, a = np.polyfit(T, r, 1)
    bt, at = np.polyfit(num[[0, 1, 3]], T[[0, 1, 3]], 1)
    print(f"\nOctubre (solo como referencia): ρ(T = {T_OCT}) {a + b * T_OCT:.3f} · ρ media de meses normales "
          f"{r[[0, 1, 3]].mean():.3f} ± {r[[0, 1, 3]].std(ddof=1):.3f} · nivel por tendencia {at + bt * 10:.4f}")


if __name__ == "__main__":
    main()
