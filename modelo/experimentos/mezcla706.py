# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false
"""Ficha 706 (encargo del revisor): forma = 1/3·019 + 1/3·CatBoost + 1/3·XGBoost, sin búsqueda de pesos.

Regla fijada antes de medir (vie 4 dic 2026, 12:39 PET, hora de `date`):
- Pliegues: lomo_may, lomo_jun y lomo_ago. adel_ago_hueco no está en caché para CatBoost ni XGBoost y no se entrena.
- Insumos de la 705: 019 de LightGBM con semillas 0–2 (rev019.npz), CatBoost con semillas 0–2 y XGBoost con la
  semilla 0 (la criba del revisor).
- Pasa si el Δ medio frente a 019 es ≤ −0.0001 y ningún pliegue empeora más de +0.0002.
"""
import numpy as np

from modelo.experimentos import familias705 as F
from modelo.experimentos import revision_019 as R

C = dict(np.load(R.CACHE))
d = {}
for clave in ("lomo_may", "lomo_jun", "lomo_ago"):
    f019 = F.base_019(C, clave, range(3))
    cb = F.forma_fam(C, clave, F.DIR / f"cb_{clave}_0-1-2.npz")
    xgb = F.forma_fam(C, clave, F.DIR / f"xgb_{clave}_0.npz")
    m3 = (f019 + cb + xgb) / 3
    d[clave] = R.mae_nivel_real(C, clave, m3) - R.mae_nivel_real(C, clave, f019)
    print(f"{clave}: 019 {R.mae_nivel_real(C, clave, f019):.5f} | xgb {R.mae_nivel_real(C, clave, xgb):.5f} | "
          f"mezcla {R.mae_nivel_real(C, clave, m3):.5f} | Δ {d[clave]:+.5f}")
media = float(np.mean(list(d.values())))
pasa = media <= -0.0001 and max(d.values()) <= 0.0002
print(f"Δ medio {media:+.5f}, peor {max(d.values()):+.5f} → {'PASA' if pasa else 'NO PASA'}")
