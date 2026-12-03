"""Métodos externos (ficha 200): cuantificación con cambio de prior (EMQ, ACC/PACC, HDy), calibración por grupo,
empírico-Bayes / Fay-Herriot y posestratificación (MRP), medidos contra la forma 019 y contra la regla de nivel.

Paso 1 (`entrenar`): LightGBM con los parámetros de modelo/pipeline.py, SIN julio, n_jobs=2, semillas 0..2, en los
5 modelos distintos que usan los pliegues de 019:
  A {jun, ago}      → lomo_may          B {may, ago} → lomo_jun        C {may, jun} → lomo_ago, adel_ago_hueco, adel_ago
  D {may}           → adel_jun          E {may, jun, ago} → envío (septiembre) y julio (prueba de nivel)
Cada modelo predice a TODOS los clientes de entrenamiento (4 meses) y, el E, también a prueba. Además se ajustan
2 mitades por cliente de los meses de ajuste (validación cruzada de 2 partes) para tener probabilidades fuera de
muestra en los meses fuente ("|oof"; fuera de los meses de ajuste es la media de las 2 mitades, y "|te_oof" en
prueba): las piden ACC, PACC, HDy y la calibración.
Salida: datos/cache/metodos_externos.npz (ignorado por git).

Paso 2 (`analizar`): todas las propuestas 200–221 (semillas 0-2), en segundos. Salida: datos/cache/metodos_externos.csv.
Paso 3 (`entrenar_extra`, `trios`): semillas 3..8 y estabilidad por tríos → datos/cache/metodos_externos_trios.csv.

Uso (cada `entrenar*` ~5 s por ajuste y semilla con 2 hilos; ~15 y ~30 min):
  scripts/salud.sh -q && OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/metodos_externos.py entrenar
  OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/metodos_externos.py analizar
  OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/metodos_externos.py entrenar_extra
  OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/metodos_externos.py trios
  .venv/bin/python modelo/experimentos/metodos_externos.py autoprueba   # EMQ/PACC/HDy recuperan un prior conocido
"""
import os
import sys
import time
from pathlib import Path
from typing import Any, cast

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

CACHE = Path(P.DATOS) / "cache" / "metodos_externos.npz"
SALIDA = Path(P.DATOS) / "cache" / "metodos_externos.csv"
PERF = [f"P{i:02d}" for i in range(1, 21)]
MAY, JUN, JUL, AGO = "2025-05-31", "2025-06-30", "2025-07-31", "2025-08-31"
MESES = [MAY, JUN, JUL, AGO]
MODELOS = {"A": [JUN, AGO], "B": [MAY, AGO], "C": [MAY, JUN], "D": [MAY], "E": [MAY, JUN, AGO]}
# pliegue: (modelo, meses fuente de la histórica r, mes objetivo)  — iguales a revision_019.PLIEGUES
PLIEGUES = {"lomo_may": ("A", [JUN, JUL, AGO], MAY), "lomo_jun": ("B", [MAY, JUL, AGO], JUN),
            "lomo_ago": ("C", [MAY, JUN, JUL], AGO), "adel_jun": ("D", [MAY], JUN),
            "adel_ago_hueco": ("C", [MAY, JUN], AGO), "adel_ago": ("C", [MAY, JUN, JUL], AGO)}
DISTINTOS = ["lomo_may", "lomo_jun", "lomo_ago", "adel_jun", "adel_ago_hueco"]  # adel_ago = lomo_ago
SEMILLAS = (0, 1, 2)
CACHE_EXTRA = Path(P.DATOS) / "cache" / "metodos_externos_s3a8.npz"  # semillas 3..8 (`entrenar_extra`)
TRIOS = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]
PARAMS = {**cast(dict[str, Any], P.LGBM), "n_jobs": int(os.environ.get("DL_HILOS", 2))}  # hilos del rol (correr.sh); LightGBM da lo mismo con cualquier número (ficha 300, fila 340)


def entrenar(semillas=SEMILLAS, ruta=CACHE):
    tr, te, cats = P.cargar()
    mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
    te = te.merge(mapa, on="ID_REGISTRO", how="left", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
    X, Xte = P.matriz(tr, cats), P.matriz(te, cats)
    Xte = Xte.astype({c: pd.CategoricalDtype(X[c].cat.categories) for c in cats})
    out = {"tr_y": tr.TARGET.to_numpy(np.int8), "tr_P": tr.P.to_numpy(dtype=str), "tr_F": tr.FECHA.to_numpy(dtype=str),
           "te_P": te.P.to_numpy(dtype=str)}
    mitad = np.random.default_rng(2026).integers(0, 2, len(tr))  # partición fija de clientes para la VC de 2 partes
    for nombre, fit_meses in MODELOS.items():
        fit = tr.FECHA.isin(fit_meses).to_numpy()
        p_all, p_oof, p_te = [], [], []
        for s in semillas:
            t0 = time.time()
            m = lgb.LGBMClassifier(**PARAMS, random_state=s).fit(X[fit], tr.TARGET[fit])
            p_all.append(m.predict_proba(X)[:, 1])
            if nombre == "E":
                p_te.append(m.predict_proba(Xte)[:, 1])
            # clasificador "cruzado": en meses de ajuste, la mitad que no lo vio; fuera de ellos, media de las 2 mitades
            mh = [lgb.LGBMClassifier(**PARAMS, random_state=s).fit(X[fit & (mitad == h)], tr.TARGET[fit & (mitad == h)])
                  for h in (0, 1)]
            q = [mm.predict_proba(X)[:, 1] for mm in mh]
            oof = np.where(fit, np.where(mitad == 0, q[1], q[0]), 0.5 * (q[0] + q[1]))
            p_oof.append(oof)
            if nombre == "E":
                p_te.append(0.5 * sum(mm.predict_proba(Xte)[:, 1] for mm in mh))
            print(f"modelo {nombre} semilla {s}: {time.time() - t0:.0f} s", flush=True)
        out[f"{nombre}|p"] = np.stack(p_all).astype(np.float32)
        out[f"{nombre}|oof"] = np.stack(p_oof).astype(np.float32)
        if p_te:  # p_te alterna, por semilla, modelo completo y cruzado
            out[f"{nombre}|te"] = np.stack(p_te[0::2]).astype(np.float32)
            out[f"{nombre}|te_oof"] = np.stack(p_te[1::2]).astype(np.float32)
    np.savez_compressed(ruta, **out)


# ---------------------------------------------------------------- análisis
def _sig(z):
    return 1 / (1 + np.exp(-z))


def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def prior_ajuste(p, pi0, pi):
    """Saerens et al. (2002): posterior con el prior nuevo pi (odds × (pi/(1−pi)) / (pi0/(1−pi0)))."""
    a, b = pi / pi0, (1 - pi) / (1 - pi0)
    return a * p / (a * p + b * (1 - p))


def emq(p, pi0, it=500):
    """EM de Saerens et al. (2002): prevalencia del conjunto nuevo sin etiquetas."""
    pi = pi0
    for _ in range(it):
        nuevo = prior_ajuste(p, pi0, pi).mean()
        if abs(nuevo - pi) < 1e-9:
            break
        pi = nuevo
    return pi


def hdy(q_obj, q_fuente, y_fuente, bins=10):
    """HDy (González-Castro et al. 2013): mezcla de histogramas de positivos y negativos más cercana (Hellinger)."""
    cortes = np.quantile(q_fuente, np.linspace(0, 1, bins + 1)[1:-1])
    h = lambda q: np.bincount(np.searchsorted(cortes, q), minlength=bins) / len(q)  # noqa: E731
    h1, h0, ht = h(q_fuente[y_fuente == 1]), h(q_fuente[y_fuente == 0]), h(q_obj)
    grid = np.linspace(0, 1, 2001)
    hd = [np.sqrt(np.clip(1 - np.sqrt((g * h1 + (1 - g) * h0) * ht).sum(), 0, None)) for g in grid]
    return grid[int(np.argmin(hd))]


class Datos:
    def __init__(self, semillas=SEMILLAS):
        cs = [np.load(CACHE)] + ([np.load(CACHE_EXTRA)] if CACHE_EXTRA.exists() else [])
        C = {k: (np.concatenate([c[k] for c in cs]) if "|" in k else cs[0][k]) for k in cs[0].files}
        s = list(semillas)  # el caché extra trae las semillas 3..8, en orden, después de 0..2
        self.y, self.F = C["tr_y"].astype(float), C["tr_F"]
        self.k = np.searchsorted(PERF, C["tr_P"])
        self.p = {m: C[f"{m}|p"][s].mean(0).astype(float) for m in MODELOS}      # modelo completo
        self.q = {m: C[f"{m}|oof"][s].mean(0).astype(float) for m in MODELOS}    # clasificador cruzado
        self.te = (C["E|te"][s].mean(0).astype(float), C["E|te_oof"][s].mean(0).astype(float),
                   np.searchsorted(PERF, C["te_P"]))
        self.mes = {m: self.F == m for m in MESES}
        self.nivel = {m: self.y[self.mes[m]].mean() for m in MESES}

    def gm(self, v, mask, k=None):
        """Media por perfil de v en las filas mask."""
        k = self.k[mask] if k is None else k
        return np.bincount(k, v[mask] if len(v) == len(self.k) else v, 20) / np.bincount(k, minlength=20)


def forma_019(D, pl, p, p_fuente=None):
    """019 con probabilidades p (por cliente, todo el entrenamiento). p_fuente: otras p para c_km (opcional)."""
    _, S, T = PLIEGUES[pl]
    p_fuente = p if p_fuente is None else p_fuente
    fm = D.gm(p, D.mes[T]) / p[D.mes[T]].mean()
    a = np.stack([(D.gm(D.y, D.mes[m]) / D.nivel[m]) / (D.gm(p_fuente, D.mes[m]) / p_fuente[D.mes[m]].mean())
                  for m in S], 1)  # a_km = r_km / c_km
    return fm, a


def mae(D, pl, f):
    T = PLIEGUES[pl][2]
    return np.abs(f * D.nivel[T] - D.gm(D.y, D.mes[T])).mean()


def formas_propuestas(D, pl):
    """Devuelve {nombre: forma por perfil} para un pliegue."""
    mod, S, T = PLIEGUES[pl]
    p, q = D.p[mod], D.q[mod]
    fit = np.isin(D.F, MODELOS[mod])
    pi0 = D.y[fit].mean()
    tm = D.mes[T]
    fm, a = forma_019(D, pl, p)
    out = {"019": 0.5 * fm + 0.5 * fm * a.mean(1)}
    # 200/201 EMQ-forma: posteriores con el prior del mes objetivo (nivel real, como mae_nivel_real)
    pa = p.copy()
    pa[tm] = prior_ajuste(p[tm], pi0, D.nivel[T])
    fm2, a2 = forma_019(D, pl, pa, p)
    out["200_emq_forma_obj"] = 0.5 * fm2 + 0.5 * fm2 * a2.mean(1)
    for m in S:  # también cada mes fuente a su prior real (conocido)
        pa[D.mes[m]] = prior_ajuste(p[D.mes[m]], pi0, D.nivel[m])
    fm3, a3 = forma_019(D, pl, pa)
    out["201_emq_forma_todo"] = 0.5 * fm3 + 0.5 * fm3 * a3.mean(1)
    # 202 comp en logit (calibración con sesgo por perfil, tipo BCTS): desplazamiento b_km en logit del perfil
    z = _logit(p)
    b = []
    for m in S:
        mk = D.mes[m]
        bm = []
        for k in range(20):
            sel = mk & (D.k == k)
            lo, hi = -5.0, 5.0
            objetivo = D.y[sel].mean()
            for _ in range(40):  # bisección: media de sig(z + b) = tasa real del perfil en el mes
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if _sig(z[sel] + mid).mean() < objetivo else (lo, mid)
            bm.append((lo + hi) / 2)
        lo, hi = -5.0, 5.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _sig(z[mk] + mid).mean() < D.nivel[m] else (lo, mid)
        b.append(np.array(bm) - (lo + hi) / 2)
    pz = _sig(z[tm] + np.mean(b, 0)[D.k[tm]])
    comp_logit = (np.bincount(D.k[tm], pz, 20) / np.bincount(D.k[tm], minlength=20)) / pz.mean()
    out["202_comp_logit"] = 0.5 * fm + 0.5 * comp_logit
    # 203 Fay-Herriot: encoge la corrección ā_k − 1 con peso A/(A + D_k), D_k = varianza binomial de ā_k
    abar = a.mean(1)
    Dk = np.mean([D.gm(D.y, D.mes[m]) * (1 - D.gm(D.y, D.mes[m])) / np.bincount(D.k[D.mes[m]], minlength=20)
                  / D.nivel[m] ** 2 / (D.gm(p, D.mes[m]) / p[D.mes[m]].mean()) ** 2 for m in S], 0) / len(S)
    A = max(0.0, np.mean((abar - 1) ** 2 - Dk))
    out["203_fay_herriot"] = fm * (1 + A / (A + Dk) * (abar - 1))
    # 204 EB con ruido episódico: a_km = 1 + u_k + e_km; γ = σu² / (σu² + σe²/|S|), global
    if len(S) >= 2:
        se2 = a.var(1, ddof=1).mean()
        su2 = max(0.0, abar.var(ddof=1) - se2 / len(S))
        g = su2 / (su2 + se2 / len(S))
    else:
        g = A / (A + Dk.mean())
    out["204_eb_episodico"] = fm * (1 + g * (abar - 1))
    # 205 MRP: histórica posestratificada por perfil × quintil del puntaje cruzado q (κ = 50 hacia el perfil)
    cortes = np.quantile(q[fit], [0.2, 0.4, 0.6, 0.8])
    bq = np.searchsorted(cortes, q)
    cel = D.k * 5 + bq
    w = np.bincount(cel[tm], minlength=100).reshape(20, 5)
    w = w / w.sum(1, keepdims=True)
    hps = []
    for m in S:
        mk = D.mes[m]
        n = np.bincount(cel[mk], minlength=100).reshape(20, 5)
        s1 = np.bincount(cel[mk], D.y[mk], 100).reshape(20, 5)
        rk = D.gm(D.y, mk)
        tasa = (s1 + 50 * rk[:, None]) / (n + 50)
        hps.append((w * tasa).sum(1) / D.nivel[m])
    out["205_mrp_quintiles"] = 0.5 * fm + 0.5 * np.mean(hps, 0)
    # 206 PACC por perfil (cuantificación por grupo con estadísticos de q fuera de muestra en meses de ajuste)
    m1 = D.gm(q, fit & (D.y == 1))
    m0 = D.gm(q, fit & (D.y == 0))
    pk = np.clip((D.gm(q, tm) - m0) / (m1 - m0), 1e-4, 1)
    n_t = np.bincount(D.k[tm], minlength=20)
    f206 = pk / ((pk * n_t).sum() / n_t.sum())
    out["206_pacc_perfil"] = 0.5 * f206 + 0.5 * fm * abar
    # 207 EMQ por perfil (prior de partida = tasa del perfil en los meses de ajuste)
    pik = np.array([emq(p[tm & (D.k == k)], D.y[fit & (D.k == k)].mean()) for k in range(20)])
    f207 = pik / ((pik * n_t).sum() / n_t.sum())
    out["207_emq_perfil"] = 0.5 * f207 + 0.5 * fm * abar
    # 220/221 EMQ y PACC por COLUMNA de SOW_ENT (5 grupos: más clientes que por perfil); corrigen fm del grupo
    col = D.k % 5
    fac_e, fac_p = np.ones(20), np.ones(20)
    for c in range(5):
        gt, gf = tm & (col == c), fit & (col == c)
        pig = emq(p[gt], D.y[gf].mean())
        fac_e[np.arange(20) % 5 == c] = pig / p[gt].mean()
        m1g, m0g = q[gf & (D.y == 1)].mean(), q[gf & (D.y == 0)].mean()
        fac_p[np.arange(20) % 5 == c] = np.clip((q[gt].mean() - m0g) / (m1g - m0g), 1e-4, 1) / q[gt].mean()
    for nombre, fac in (("220_emq_columna", fac_e), ("221_pacc_columna", fac_p)):
        fc = fm * fac
        fc = fc / ((fc * n_t).sum() / n_t.sum())
        out[nombre] = 0.5 * fc + 0.5 * fc * abar
    # 208/209/210 calibración del clasificador cruzado q (isotónica, Platt) y 019 con q (c_km fuera de muestra)
    from sklearn.isotonic import IsotonicRegression
    from sklearn.linear_model import LogisticRegression
    fmq, aq = forma_019(D, pl, q)
    out["210_019_cruzado"] = 0.5 * fmq + 0.5 * fmq * aq.mean(1)
    iso = IsotonicRegression(out_of_bounds="clip", y_min=1e-4, y_max=1 - 1e-4).fit(q[fit], D.y[fit])
    qi = iso.predict(q)
    fmi, ai = forma_019(D, pl, qi)
    out["208_isotonica"] = 0.5 * fmi + 0.5 * fmi * ai.mean(1)
    lr = LogisticRegression(C=1e6).fit(_logit(q[fit])[:, None], D.y[fit])
    qp = lr.predict_proba(_logit(q)[:, None])[:, 1]
    fmp, ap = forma_019(D, pl, qp)
    out["209_platt"] = 0.5 * fmp + 0.5 * fmp * ap.mean(1)
    return out


def niveles(D, p, q, ty, mod):
    """Estimadores de prevalencia del mes objetivo sin etiquetas. p, q: probabilidades del objetivo."""
    from sklearn.linear_model import LogisticRegression
    fit = np.isin(D.F, MODELOS[mod])
    pi0, qf, yf = D.y[fit].mean(), D.q[mod][fit], D.y[fit]
    regla = np.mean([D.nivel[m] for m in MODELOS[mod]])
    lr = LogisticRegression(C=1e6).fit(_logit(qf)[:, None], yf)
    qc, qcf = lr.predict_proba(_logit(q)[:, None])[:, 1], lr.predict_proba(_logit(qf)[:, None])[:, 1]
    j = np.argmax([((qf > t) & (yf == 1)).sum() / yf.sum() - ((qf > t) & (yf == 0)).sum() / (1 - yf).sum()
                   for t in np.linspace(0.02, 0.8, 79)])
    t = np.linspace(0.02, 0.8, 79)[j]
    tpr, fpr = (qf[yf == 1] > t).mean(), (qf[yf == 0] > t).mean()
    m1, m0 = qf[yf == 1].mean(), qf[yf == 0].mean()
    fh = np.mean([D.gm(D.y, D.mes[m]) / D.nivel[m] for m in MODELOS[mod]], 0)
    return {"regla": regla, "211_pcc_completo": p.mean(), "212_pcc_cruzado": q.mean(),
            "213_emq_completo": emq(p, pi0), "214_emq_cruzado": emq(q, qf.mean()),
            "215_emq_platt": emq(qc, qcf.mean()),
            "216_acc_max": float(np.clip(((q > t).mean() - fpr) / (tpr - fpr), 0, 1)),
            "217_pacc": float(np.clip((q.mean() - m0) / (m1 - m0), 0, 1)),
            "218_hdy": hdy(q, qf, yf),
            "219_posestrat_perfiles": regla * (np.bincount(ty, minlength=20) / len(ty) * fh).sum()}


def analizar():
    D = Datos()
    filas = []
    for pl in PLIEGUES:
        for nombre, f in formas_propuestas(D, pl).items():
            filas.append(dict(tipo="forma", pliegue=pl, propuesta=nombre, valor=mae(D, pl, f)))
    df = pd.DataFrame(filas)
    tab = df.pivot_table(index="propuesta", columns="pliegue", values="valor")[list(PLIEGUES)]
    tab["prom6"] = tab.mean(1)
    tab["delta"] = tab.prom6 - tab.loc["019", "prom6"]
    tab["gana5"] = (tab[DISTINTOS] < tab.loc["019", DISTINTOS] - 1e-12).sum(1)
    tab["gana6"] = (tab[list(PLIEGUES)] < tab.loc["019", list(PLIEGUES)] - 1e-12).sum(1)
    pd.set_option("display.width", 250)
    print(tab.round(5).to_string())
    # niveles: cada modelo frente a cada mes que no usó para ajustar (incluye julio) y frente a septiembre (E)
    nf = []
    for mod, fm in MODELOS.items():
        for T in [m for m in MESES if m not in fm]:
            tm = D.mes[T]
            for nombre, v in niveles(D, D.p[mod][tm], D.q[mod][tm], D.k[tm], mod).items():
                nf.append(dict(tipo="nivel", pliegue=f"{mod}->{T[5:7]}", propuesta=nombre, valor=v,
                               real=D.nivel[T], error=abs(v - D.nivel[T])))
    pt, qt, kt = D.te
    for nombre, v in niveles(D, pt, qt, kt, "E").items():
        nf.append(dict(tipo="nivel", pliegue="E->sep(oct)", propuesta=nombre, valor=v, real=np.nan, error=np.nan))
    dn = pd.DataFrame(nf)
    tn = dn.pivot_table(index="propuesta", columns="pliegue", values="valor")
    print("\nreal por pliegue:", dn.groupby("pliegue").real.first().round(4).to_dict())
    sinjul = [c for c in tn.columns if c.endswith("->05") or c.endswith("->06") or c.endswith("->08")]
    conjul = [c for c in tn.columns if c.endswith("->07")]
    err = dn.pivot_table(index="propuesta", columns="pliegue", values="error")
    tn["err_sin_jul"] = err[sinjul].mean(1)
    tn["err_jul"] = err[conjul].mean(1)
    tn["gana_regla"] = (err[sinjul + conjul] < err.loc["regla", sinjul + conjul].to_numpy() - 1e-12).sum(1)
    print(tn.round(4).to_string())
    pd.concat([df.assign(real=np.nan, error=np.nan), dn]).to_csv(SALIDA, index=False)
    print(f"escrito {SALIDA}")


def trios():
    """Estabilidad entre tríos de semillas (0-2, 3-5, 6-8; requiere `entrenar_extra`): Δ prom6 frente a 019,
    pliegues ganados de 6 y de los 5 distintos, y MAE de junio (lomo_jun, adel_jun)."""
    filas = []
    for t in (TRIOS if CACHE_EXTRA.exists() else [SEMILLAS]):
        D = Datos(t)
        for pl in PLIEGUES:
            for nombre, f in formas_propuestas(D, pl).items():
                filas.append(dict(trio=str(t), pliegue=pl, propuesta=nombre, mae=mae(D, pl, f)))
    df = pd.DataFrame(filas)
    tab = df.pivot_table(index=["trio", "propuesta"], columns="pliegue", values="mae")[list(PLIEGUES)]
    base = tab.xs("019", level="propuesta")
    b = base.reindex(tab.index.get_level_values(0))
    b.index = tab.index
    tab["delta"] = tab.mean(1) - b.mean(1)
    tab["gana6"] = (tab[list(PLIEGUES)] < b[list(PLIEGUES)] - 1e-12).sum(1)
    tab["gana5"] = (tab[DISTINTOS] < b[DISTINTOS] - 1e-12).sum(1)
    pd.set_option("display.width", 250)
    print(tab.round(5).to_string())
    df.to_csv(SALIDA.with_name("metodos_externos_trios.csv"), index=False)


def autoprueba():
    """EMQ, PACC y HDy deben recuperar un prior cambiado (0.20 → 0.30) con p(x|y) fijo y p calibrada."""
    rng = np.random.default_rng(0)
    def muestra(pi, n):
        y = rng.random(n) < pi
        x = rng.normal(y * 1.0, 1)
        return x, y
    post = lambda x, pi: _sig(x - 0.5 + np.log(pi / (1 - pi)))  # noqa: E731  posterior exacta (μ1 = 1, μ0 = 0)
    xf, yf = muestra(0.2, 200_000)
    xt, _ = muestra(0.3, 200_000)
    qf, qt = post(xf, 0.2), post(xt, 0.2)
    m1, m0 = qf[yf].mean(), qf[~yf].mean()
    est = dict(emq=emq(qt, 0.2), pacc=(qt.mean() - m0) / (m1 - m0), hdy=hdy(qt, qf, yf.astype(int)))
    assert all(abs(v - 0.3) < 0.01 for v in est.values()), est
    print("autoprueba OK", {k: round(float(v), 4) for k, v in est.items()})


if __name__ == "__main__":
    {"entrenar": entrenar, "entrenar_extra": lambda: entrenar(range(3, 9), CACHE_EXTRA), "analizar": analizar, "trios": trios, "autoprueba": autoprueba}[sys.argv[1]]()
