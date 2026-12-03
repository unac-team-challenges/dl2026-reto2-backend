"""Resumen de datos/cache/banco.csv (banco.py): tabla Markdown por variante y tipo de forma, contra v1 (mezcla).

Columnas: LOMO = promedio may/jun/ago; Adelante = promedio de los 3 pliegues hacia adelante; Δ = promedio de los
6 pliegues menos v1-mezcla; Gana = pliegues (de 6) en que mejora a v1-mezcla. Veredicto:
  pasa = Δ < −0.0003 y gana ≥ 5/6 · mezcla = Δ < 0 y gana ≥ 4/6 · ruido/peor = resto.
Uso: .venv/bin/python modelo/experimentos/banco_resumen.py [--md]
"""
import sys

import pandas as pd

d = pd.read_csv("datos/cache/banco.csv").drop_duplicates(["variante", "pliegue", "tipo"], keep="last")
t = d.pivot_table(index=["variante", "tipo"], columns="pliegue", values="mae")
base = t.loc[("v1", "mezcla")]
lomo = [c for c in t.columns if c.startswith("lomo")]
adel = [c for c in t.columns if c.startswith("adel")]
r = pd.DataFrame({"LOMO": t[lomo].mean(axis=1), "Adelante": t[adel].mean(axis=1),
                  "Δ": t.mean(axis=1) - base.mean(), "Gana": (t < base - 1e-9).sum(axis=1)})
r["Veredicto"] = ["pasa" if (x < -0.0003 and g >= 5) else "mezcla" if (x < 0 and g >= 4) else "ruido/peor"
                  for x, g in zip(r["Δ"], r["Gana"])]
r = r.sort_values("Δ").round(5)
if "--md" in sys.argv:
    print("| Variante | Forma | LOMO | Adelante | Δ vs v1 | Gana (de 6) | Veredicto |\n|---|---|---|---|---|---|---|")
    for (v, tp), x in r.iterrows():
        print(f"| `{v}` | {tp} | {x.LOMO:.5f} | {x.Adelante:.5f} | {x['Δ']:+.5f} | {int(x.Gana)} | {x.Veredicto} |")
else:
    print(r.to_string())
