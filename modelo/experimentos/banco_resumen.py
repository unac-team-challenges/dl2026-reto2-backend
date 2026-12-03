"""Resumen de datos/cache/banco.csv (banco.py): tabla Markdown por variante y tipo de forma, contra v1 (mezcla).

Columnas: LOMO = promedio may/jun/ago; Adelante = promedio de los 3 pliegues hacia adelante; Δ = promedio de los
6 pliegues menos v1-mezcla; Gana = pliegues (de 6) en que mejora a v1-mezcla. Veredicto:
  pasa = Δ < −0.0003 y gana ≥ 5/6 · mezcla = Δ < 0 y gana ≥ 4/6 · ruido/peor = resto.
Uso: .venv/bin/python modelo/experimentos/banco_resumen.py [--md] [csv] [variante_base tipo_base]
  (por defecto datos/cache/banco.csv con base v1 mezcla; para el banco 019: datos/cache/banco019.csv v019 comp_mezcla)
"""
import sys

import pandas as pd

args = [a for a in sys.argv[1:] if a != "--md"]
RUTA = args[0] if args else "datos/cache/banco.csv"
BASE = tuple(args[1:3]) if len(args) >= 3 else ("v1", "mezcla")
d = pd.read_csv(RUTA).drop_duplicates(["variante", "pliegue", "tipo"], keep="last")
t = d.pivot_table(index=["variante", "tipo"], columns="pliegue", values="mae")
base = t.loc[BASE]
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
