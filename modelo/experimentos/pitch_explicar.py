"""Filas 360 y 361 (pitch): de dónde sale cada tasa final y cuánto confiar en ella. Solo agregados por perfil.

360: rehace la forma 019 desde la caché de la ficha 200 (modelo E = LightGBM sin julio, semillas 0–2, mismos
     parámetros que pipeline.py) y la descompone por perfil: forma de LightGBM (fm), histórica relativa media (r̄),
     residuo por composición (ā), forma 019, γ y tasa. Comprueba que reproduce envio-03, 04 y 05 a 6 decimales.
361: IC 90 % por perfil: σ² = t(1−t)/n (azar de octubre, n = clientes de prueba) + (τ·t)² (error episódico de la
     forma) + (s_nivel·t)² (incertidumbre del nivel, posterior del ranking: p05–p95 0.1925–0.2094).
     τ = 0.05 fijado ANTES de medir (ABC de la ficha 010, hallazgo 10). La cobertura se mide con la forma 019 de
     los pliegues lomo (nivel real conocido, sin s_nivel) en mayo, junio y agosto, y en julio (modelo E).

Uso: scripts/correr.sh investigador .venv/bin/python modelo/experimentos/pitch_explicar.py
Salida: datos/cache/pitch_explicar_360.csv y pitch_explicar_361.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodos_externos as M  # noqa: E402

TAU = 0.05
Z90 = 1.6449
S_NIVEL = (np.log(0.2094) - np.log(0.1925)) / (2 * Z90)  # sd en log del nivel de octubre
FINALES = {"03": (0.200, 0.90), "04": (0.195, 1.05), "05": (0.205, 1.00)}


def descomponer():
    D = M.Datos((0, 1, 2))
    pte, _, kte = D.te
    nte = np.bincount(kte, minlength=20).astype(float)
    fm = np.bincount(kte, pte, 20) / nte / pte.mean()
    p = D.p["E"]
    r = np.stack([D.gm(D.y, D.mes[m]) / D.nivel[m] for m in M.MESES], 1)
    c = np.stack([D.gm(p, D.mes[m]) / p[D.mes[m]].mean() for m in M.MESES], 1)
    abar = (r / c).mean(1)
    f019 = 0.5 * fm + 0.5 * fm * abar
    filas = []
    for e, (nivel, g) in FINALES.items():
        fg = f019 ** g
        fg = fg / ((fg * nte).sum() / nte.sum())
        tasa = np.clip(fg * nivel, 0, 1)
        real = pd.read_csv(f"envios/envio-{e}.csv").set_index("ID_PERFIL").TASA_ESTIMADA.reindex(M.PERF).to_numpy()
        dif = np.abs(np.round(tasa, 6) - real).max()
        assert dif < 1.5e-6, f"envio-{e} no se reproduce (máx. diferencia {dif})"
        print(f"envio-{e}: reproducido a 6 decimales (máx. diferencia {dif:.1e})")
        filas.append(pd.DataFrame({"envio": e, "perfil": M.PERF, "fm_lightgbm": fm, "hist_media": r.mean(1),
                                   "residuo_comp": abar, "forma_019": f019, "gamma": g, "nivel": nivel,
                                   "tasa": tasa, "clientes_pct": nte / nte.sum()}))
    out = pd.concat(filas)
    out.to_csv(Path(M.P.DATOS) / "cache" / "pitch_explicar_360.csv", index=False)
    pd.set_option("display.width", 200)
    print("\n360 · descomposición de envio-05 (forma 019 = 0.5·fm + 0.5·fm·ā; tasa = nivel · forma^γ normalizada):")
    print(out[out.envio == "05"].drop(columns=["envio", "gamma", "nivel"]).round(4).to_string(index=False))
    return out, nte


def ic(t, n, s_nivel=0.0):
    sd = np.sqrt(t * (1 - t) / n + (TAU * t) ** 2 + (s_nivel * t) ** 2)
    return t - Z90 * sd, t + Z90 * sd


def cobertura():
    D = M.Datos(tuple(range(9)))
    pl = {"mayo": "lomo_may", "junio": "lomo_jun", "agosto": "lomo_ago"}
    filas = []
    for mes, nombre in pl.items():
        T = M.PLIEGUES[nombre][2]
        fm, a = M.forma_019(D, nombre, D.p[M.PLIEGUES[nombre][0]])
        filas.append((mes, (0.5 * fm + 0.5 * fm * a.mean(1)) * D.nivel[T], T))
    # julio: modelo E (may, jun, ago), fuentes may, jun, ago
    M.PLIEGUES["julio"] = ("E", [M.MAY, M.JUN, M.AGO], M.JUL)
    fm, a = M.forma_019(D, "julio", D.p["E"])
    filas.append(("julio", (0.5 * fm + 0.5 * fm * a.mean(1)) * D.nivel[M.JUL], M.JUL))
    res = []
    for mes, t, T in filas:
        n = np.bincount(D.k[D.mes[T]], minlength=20).astype(float)
        real = D.gm(D.y, D.mes[T])
        lo, hi = ic(t, n)
        sd0 = np.sqrt(t * (1 - t) / n)  # solo el azar de octubre, para comparar
        lo0, hi0 = t - Z90 * sd0, t + Z90 * sd0
        res.append(dict(mes=mes, cobertura_ic90=np.mean((real >= lo) & (real <= hi)),
                        cobertura_solo_binomial=np.mean((real >= lo0) & (real <= hi0)),
                        ancho_medio=np.mean(hi - lo)))
    return pd.DataFrame(res)


def main():
    out, nte = descomponer()
    cob = cobertura()
    print("\n361 · cobertura del IC 90 % con el nivel real conocido (τ = 0.05 fijado antes):")
    print(cob.round(3).to_string(index=False))
    e = out[out.envio == "05"]
    lo, hi = ic(e.tasa.to_numpy(), nte, S_NIVEL)
    tab = pd.DataFrame({"perfil": M.PERF, "tasa": e.tasa.to_numpy(), "ic90_bajo": lo, "ic90_alto": hi})
    tab.to_csv(Path(M.P.DATOS) / "cache" / "pitch_explicar_361.csv", index=False)
    print("\n361 · IC 90 % de octubre por perfil (envio-05; incluye el nivel del posterior):")
    print(tab.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
