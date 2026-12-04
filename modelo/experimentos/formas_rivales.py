# pyright: reportCallIssue=false, reportAttributeAccessIssue=false, reportArgumentType=false
"""Ficha 703 (encargo del revisor): mae_nivel_real de formas que podrían usar los rivales, sin entrenar.

Sale de datos/cache/rev019.npz (9 semillas) y datos/cache/lag_perfil_jul.npz (pliegue de julio, 3 semillas; ficha 702).
Formas: lgbm_todos = LightGBM con julio (fm cruda); lgbm_sin_jul = fm sin julio; hist_todos = media de r;
hist_sin_jul = media de r sin julio; hist_ult = r del último mes fuente que no es julio (equivalente a hist_ago).
lgbm_solo_ago no está en ningún banco: no se entrena.
"""
import numpy as np
import pandas as pd

from modelo.experimentos import revision_019 as R

C = dict(np.load(R.CACHE))
C.update(dict(np.load("datos/cache/lag_perfil_jul.npz")))
FUENTES = {"lomo_may": [R.JUN, R.JUL, R.AGO], "lomo_jun": [R.MAY, R.JUL, R.AGO], "lomo_ago": [R.MAY, R.JUN, R.JUL],
           "adel_ago_hueco": [R.MAY, R.JUN], "lomo_jul": [R.MAY, R.JUN, R.AGO]}
filas = []
for clave, fu in FUENTES.items():
    sem = range(9) if f"{clave}|sj0|po" in C and C[f"{clave}|sj0|po"].shape[0] == 9 else range(3)
    v = R.variantes(C, clave, sem)
    fm, fh, _ = R.formas(C, clave, False, sem)
    fm_s = R.formas(C, clave, True, sem)[0] if f"{clave}|sj1|po" in C else fm
    r = C[f"{clave}|r"]
    normales = [i for i, m in enumerate(fu) if m != R.JUL]
    formas = {"019": v["019"], "v1": v["v1"], "lgbm_todos": fm, "lgbm_sin_jul": fm_s, "hist_todos": fh,
              "hist_sin_jul": r[:, normales].mean(1), "hist_ult": r[:, normales[-1]]}
    for n, f in formas.items():
        filas.append(dict(pliegue=clave, forma=n, mae=R.mae_nivel_real(C, clave, f), semillas=len(sem)))
t = pd.DataFrame(filas).pivot(index="forma", columns="pliegue", values="mae")
t = t[list(FUENTES)]
d = t - t.loc["019"]
d["Δ4 (sin julio)"] = d[["lomo_may", "lomo_jun", "lomo_ago", "adel_ago_hueco"]].mean(axis=1)
print("mae_nivel_real:\n", t.round(5).to_string())
print("\nΔ frente a 019:\n", d.round(5).sort_values("Δ4 (sin julio)").to_string())
