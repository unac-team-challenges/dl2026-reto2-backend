"""Revisión de la fila 019 (ficha 014): forma `sin_julio_en_lgbm` + `comp_mezcla` frente a v1.

Implementación propia del revisor (no importa `banco.py`), para auditarla. Entrena LightGBM (parámetros de v1)
con 9 semillas en 6 pliegues de validación y en el envío, con y sin julio en el entrenamiento, y guarda solo
agregados por perfil: como la media es lineal, promediar probabilidades de k semillas y luego agregar por perfil
es lo mismo que promediar los agregados por semilla. Así se arma cualquier trío de semillas sin reentrenar.

Formas (iguales a `formas()` de banco.py; r = tasa del perfil / nivel del mes fuente):
  fm   = media predicha del perfil en el objetivo / media predicha del objetivo
  fh   = media sobre meses fuente de r_km                                  (histórica de v1)
  comp = media sobre meses fuente de r_km · fm_k / c_km, con c_km = composición predicha del perfil k en el
         mes fuente m (predicción dentro de la muestra si m se usó para entrenar)
  v1 = 0.5 fm + 0.5 fh (modelo con julio) · 019 = 0.5 fm + 0.5 comp (modelo sin julio)

Uso:
  scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_019.py entrenar   # ~10 min, 10 hilos
  .venv/bin/python modelo/experimentos/revision_019.py analizar                            # segundos
Salida: datos/cache/rev019.npz (agregados) y tablas en pantalla.
"""
import sys
import time
from pathlib import Path
from typing import Any, cast

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

CACHE = Path(P.DATOS) / "cache" / "rev019.npz"
PERF = [f"P{i:02d}" for i in range(1, 21)]
SEMILLAS = range(9)
TRIOS = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]
MAY, JUN, JUL, AGO = "2025-05-31", "2025-06-30", "2025-07-31", "2025-08-31"
PLIEGUES = {"lomo_may": ([JUN, JUL, AGO], MAY), "lomo_jun": ([MAY, JUL, AGO], JUN), "lomo_ago": ([MAY, JUN, JUL], AGO),
            "adel_jun": ([MAY], JUN), "adel_ago_hueco": ([MAY, JUN], AGO), "adel_ago": ([MAY, JUN, JUL], AGO)}


def agregados(h, o, cats, sin_julio, semilla):
    """Entrena con h (sin julio si se pide) y devuelve (po por perfil, po media, ph por perfil×mes, ph por mes)."""
    Xh, Xo = P.matriz(h, cats), P.matriz(o, cats)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cats})
    fit = (h.FECHA != JUL).to_numpy() if sin_julio else np.ones(len(h), bool)
    m = lgb.LGBMClassifier(**cast(dict[str, Any], P.LGBM), random_state=semilla).fit(Xh[fit], h.TARGET[fit])
    po, ph = m.predict_proba(Xo)[:, 1], m.predict_proba(Xh)[:, 1]
    meses = sorted(h.FECHA.unique())
    po_k = pd.Series(po).groupby(o.P.to_numpy()).mean().reindex(PERF).to_numpy()
    d = pd.DataFrame({"p": ph, "P": h.P.to_numpy(), "F": h.FECHA.to_numpy()})
    ph_km = d.pivot_table(index="P", columns="F", values="p", aggfunc="mean").reindex(index=PERF, columns=meses)
    ph_m = d.groupby("F").p.mean().reindex(meses)
    return po_k, po.mean(), ph_km.to_numpy(), ph_m.to_numpy()


def entrenar():
    tr, te, cats = P.cargar()
    mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
    te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
    tareas = {k: (tr[tr.FECHA.isin(f)], tr[tr.FECHA == o]) for k, (f, o) in PLIEGUES.items()}
    tareas["envio"] = (tr, te)
    out = {}
    for clave, (h, o) in tareas.items():
        meses = sorted(h.FECHA.unique())
        tasa = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean").reindex(index=PERF, columns=meses)
        out[f"{clave}|r"] = (tasa / h.groupby("FECHA").TARGET.mean().reindex(meses)).to_numpy()  # r_km
        if "TARGET" in o:
            out[f"{clave}|y"] = o.TARGET.to_numpy(np.int8)
            out[f"{clave}|P"] = o.P.to_numpy(dtype=str)
        for sj in ((False, True) if JUL in meses else (False,)):
            t0 = time.time()
            res = [agregados(h, o, cats, sj, s) for s in SEMILLAS]
            for i, nombre in enumerate(("po_k", "po", "ph_km", "ph_m")):
                out[f"{clave}|sj{int(sj)}|{nombre}"] = np.stack([r[i] for r in res])
            print(f"{clave} sin_julio={sj}: {time.time() - t0:.0f} s", flush=True)
    CACHE.parent.mkdir(exist_ok=True)
    np.savez_compressed(CACHE, **out)


def formas(C, clave, sj, semillas):
    """Formas por perfil (fm, fh, comp) para un conjunto de semillas."""
    k = f"{clave}|sj{int(sj)}|"
    s = list(semillas)
    fm = C[k + "po_k"][s].mean(0) / C[k + "po"][s].mean()
    ckm = C[k + "ph_km"][s].mean(0) / C[k + "ph_m"][s].mean(0)[None, :]
    r = C[f"{clave}|r"]
    fh = r.mean(1)
    comp = (r * fm[:, None] / ckm).mean(1)
    return fm, fh, comp


def variantes(C, clave, semillas):
    tiene_jul = f"{clave}|sj1|po" in C
    fm, fh, comp = formas(C, clave, False, semillas)
    fm_s, _, comp_s = formas(C, clave, True, semillas) if tiene_jul else (fm, fh, comp)
    return {"v1": 0.5 * fm + 0.5 * fh, "v1_comp_mezcla": 0.5 * fm + 0.5 * comp,
            "sj_mezcla": 0.5 * fm_s + 0.5 * fh, "019": 0.5 * fm_s + 0.5 * comp_s, "sj_comp": comp_s}


def mae_nivel_real(C, clave, f):
    y, Pk = C[f"{clave}|y"], C[f"{clave}|P"]
    real = pd.Series(y).groupby(Pk).mean().reindex(PERF).to_numpy()
    return np.abs(f * y.mean() - real).mean()


def analizar(B=2000):
    C = dict(np.load(CACHE))
    pl = list(PLIEGUES)
    # 1. Tabla por trío de semillas
    filas = []
    for t in TRIOS + [tuple(SEMILLAS)]:
        for clave in pl:
            for v, f in variantes(C, clave, t).items():
                filas.append(dict(semillas=str(t), pliegue=clave, variante=v, mae=mae_nivel_real(C, clave, f)))
    df = pd.DataFrame(filas)
    tab = df.pivot_table(index=["semillas", "variante"], columns="pliegue", values="mae")[pl]
    tab["prom6"] = tab[pl].mean(1)
    base = tab.xs("v1", level="variante")
    tab["Δ_vs_v1"] = tab.prom6 - base.prom6.reindex(tab.index.get_level_values(0)).to_numpy()
    tab["gana"] = [(tab.loc[i, pl] < base.loc[i[0], pl] - 1e-12).sum() for i in tab.index]
    pd.set_option("display.width", 250)
    print(tab.round(5).to_string())
    # 2. Bootstrap pareado de clientes del mes objetivo (9 semillas), Δ = 019 − v1 por pliegue y promedio
    rng = np.random.default_rng(12)
    d = np.zeros((B, len(pl)))
    for j, clave in enumerate(pl):
        vs = variantes(C, clave, SEMILLAS)
        y, Pk = C[f"{clave}|y"], C[f"{clave}|P"]
        grupos = [y[Pk == k] for k in PERF]
        idx = [rng.integers(0, g.size, (B, g.size)) for g in grupos]
        real = np.stack([g[i].mean(1) for g, i in zip(grupos, idx)], 1)                  # (B × 20)
        nivel = np.stack([g[i].sum(1) for g, i in zip(grupos, idx)], 1).sum(1) / y.size  # nivel real por réplica
        e = {v: np.abs(vs[v][None, :] * nivel[:, None] - real).mean(1) for v in ("v1", "019")}
        d[:, j] = e["019"] - e["v1"]
    dm = d.mean(1)
    print(f"\nbootstrap pareado (B={B}, 9 semillas), Δ 019 − v1 por pliegue (media):",
          dict(zip(pl, d.mean(0).round(5))))
    print(f"Δ prom6 {dm.mean():+.5f} | IC90 [{np.quantile(dm, .05):+.5f}, {np.quantile(dm, .95):+.5f}] | "
          f"P(019 mejor) {(dm < 0).mean():.3f}")
    # 3. Hipótesis R5: residuo por perfil r/c dentro de la muestra (meses entrenados) y fuera (julio sin entrenar)
    for sj in (False, True):
        k = f"envio|sj{int(sj)}|"
        ckm = C[k + "ph_km"].mean(0) / C[k + "ph_m"].mean(0)[None, :]
        dev = np.abs(C["envio|r"] / ckm - 1).mean(0)
        print(f"envío, modelo {'sin' if sj else 'con'} julio: media |r/c − 1| por mes fuente (may, jun, jul, ago):",
              np.round(dev, 4).tolist())
    # 4. Envío: diferencia entre formas de v1 y 019 en septiembre y estabilidad entre tríos de semillas
    env = {t: variantes(C, "envio", t) for t in TRIOS}
    for v in ("v1", "019"):
        M = np.stack([env[t][v] for t in TRIOS])
        print(f"envío {v}: sd entre tríos de semillas (×0.2, máx por perfil) {M.std(0).max() * 0.2:.6f}")
    dif = (env[TRIOS[0]]["019"] - env[TRIOS[0]]["v1"]) * 0.2
    print("envío: 0.2·(019 − v1) por perfil:", np.round(dif, 5).tolist(), f"| media |·| {np.abs(dif).mean():.5f}")


def cruce(ruta_banco):
    """Control de la reimplementación: semilla 0 frente a banco.csv del investigador (mismas formas y pliegues)."""
    C = dict(np.load(CACHE))
    b = pd.read_csv(ruta_banco).set_index(["variante", "pliegue", "tipo"]).mae
    peor = 0.0
    for clave in PLIEGUES:
        for sj, var in ((False, "v1"), (True, "sin_julio_en_lgbm")):
            if sj and f"{clave}|sj1|po" not in C:
                continue  # sin julio en las fuentes: banco entrena igual que v1
            fm, fh, comp = formas(C, clave, sj, (0,))
            for tipo, f in (("mezcla", 0.5 * fm + 0.5 * fh), ("solo", fm), ("comp", comp), ("comp_mezcla", 0.5 * fm + 0.5 * comp)):
                peor = max(peor, abs(mae_nivel_real(C, clave, f) - b[(var, clave, tipo)]))
    print(f"máx |MAE revisor − MAE banco| (semilla 0, 4 formas, 6 pliegues): {peor:.2e}")


if __name__ == "__main__":
    {"entrenar": entrenar, "analizar": analizar, "cruce": lambda: cruce(sys.argv[2])}[sys.argv[1]]()
