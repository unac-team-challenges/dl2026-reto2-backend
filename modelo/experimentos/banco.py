"""Banco de microtests de entrenamiento (fichas 014–015). Cada variante se mide con 6 pliegues y 1 semilla.

Pliegues: LOMO (may, jun, ago; fuente = los otros 3 meses) + hacia adelante ({may}→jun, {may,jun}→ago, {may–jul}→ago).
Métrica: mae_nivel_real de tres formas por variante:
  mezcla = 0.5 forma del modelo + 0.5 histórica (como v1) · solo = forma del modelo ·
  comp = histórica corregida por composición (cada mes fuente se ajusta por cuánto difiere, según el modelo,
         la composición del perfil entre ese mes y el objetivo).
Salida: datos/cache/banco.csv (una fila por variante y pliegue). Resumen: banco_resumen.py.

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/banco.py [variante ...]
"""
import os
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

H = int(os.environ.get("DL_HILOS", 4))
tr, te, cats = P.cargar()
MAY, JUN, JUL, AGO = sorted(tr.FECHA.unique())
PLIEGUES = [("lomo_may", [JUN, JUL, AGO], MAY), ("lomo_jun", [MAY, JUL, AGO], JUN), ("lomo_ago", [MAY, JUN, JUL], AGO),
            ("adel_jun", [MAY], JUN), ("adel_ago_hueco", [MAY, JUN], AGO), ("adel_ago", [MAY, JUN, JUL], AGO)]
logit = lambda x: np.log(x / (1 - x))  # noqa: E731
NUM = [c for c in te.columns if c not in cats and c not in ("ID_REGISTRO", "FECHA")]

# --- validación adversarial septiembre vs entrenamiento (para variantes de deriva) ---
_adv = pd.concat([tr.assign(_s=0), te.assign(_s=1)], ignore_index=True)
_Xa = P.matriz(_adv.drop(columns=["_s"]), cats)
_m = lgb.LGBMClassifier(n_estimators=200, learning_rate=0.05, num_leaves=31, n_jobs=H, verbose=-1, random_state=0)
_m.fit(_Xa, _adv._s, )
IMP_ADV = pd.Series(_m.booster_.feature_importance("gain"), index=_Xa.columns).sort_values(ascending=False)
_p = _m.predict_proba(_Xa.iloc[: len(tr)])[:, 1]
tr["_wadv"] = np.clip(_p / (1 - _p) * len(tr) / len(te), 0.1, 10)
DERIVA = list(IMP_ADV.index[:5])
DEMOG = ["GENERO", "EDAD", "ESTADO_CIVIL", "TIPO_VIVIENDA", "NIVEL_EDUCATIVO", "INGRESO"]


def fe(df):
    d = df.copy()
    ing = d.INGRESO.where(d.INGRESO > 0)
    d["F_DEUDA_ING"] = d.SALCAP_TOT_RCC / ing
    d["F_SALDO_ING"] = d.SALDO_VIGENTE / ing
    d["F_TARJ_DEUDA"] = d.MTOUSO_TARJETA_RCC / d.SALCAP_TOT_RCC.where(d.SALCAP_TOT_RCC > 0)
    d["F_CONS_DEUDA"] = d.SALDO_CONSUMO_PROM_RCC_ULT3M / d.SALCAP_TOT_RCC.where(d.SALCAP_TOT_RCC > 0)
    d["F_CUOTAS_REST"] = d.MESES_PENDIENTES_MAX / d.PLAZO_MESES_MIN_ORI.where(d.PLAZO_MESES_MIN_ORI > 0)
    d["F_NA"] = df[NUM].isna().sum(axis=1)
    d["F_ENT_FUERA"] = d.NROENT_TOT_RCC - (d.SOW_ENT > 0)
    return d


def lgbm(**kw):
    return dict(P.LGBM, n_jobs=H, **kw)


# Variantes: nombre → dict(params, prep, peso, init, drop, modelo)
V = {
    "v1": {},
    "init_nivel_mes": dict(init=True),
    "peso_iguala_meses": dict(peso="iguala"),
    "sin_julio_en_lgbm": dict(peso="sin_julio"),
    "julio_peso_0.5": dict(peso="julio_0.5"),
    "peso_adversarial": dict(peso="adv"),
    "peso_reciente_2x": dict(peso="reciente"),
    "hojas_15": dict(params=dict(num_leaves=15)),
    "hojas_31": dict(params=dict(num_leaves=31)),
    "hojas_127": dict(params=dict(num_leaves=127)),
    "min_hijos_20": dict(params=dict(min_child_samples=20)),
    "min_hijos_500": dict(params=dict(min_child_samples=500)),
    "min_hijos_2000": dict(params=dict(min_child_samples=2000)),
    "lr_0.02_x1000": dict(params=dict(learning_rate=0.02, n_estimators=1000)),
    "arboles_150": dict(params=dict(n_estimators=150)),
    "arboles_900": dict(params=dict(n_estimators=900)),
    "colsample_0.4": dict(params=dict(colsample_bytree=0.4)),
    "lambda_l2_20": dict(params=dict(reg_lambda=20.0)),
    "extra_trees": dict(params=dict(extra_trees=True)),
    "max_bin_31": dict(params=dict(max_bin=31)),
    "path_smooth_100": dict(params=dict(path_smooth=100.0)),
    "is_unbalance": dict(params=dict(is_unbalance=True)),
    "objetivo_l2": dict(modelo="lgbm_reg"),
    "sin_vars_de_perfil": dict(drop=["AVANCE_CUO_TOT", "SOW_ENT"]),
    "perfil_como_categoria": dict(prep="perfil_cat"),
    "sin_top5_deriva": dict(drop=DERIVA),
    "sin_demograficas": dict(drop=DEMOG),
    "solo_rcc_y_perfil": dict(prep="solo_rcc"),
    "variables_derivadas": dict(prep="fe"),
    "logistica_binned": dict(modelo="logreg"),
    "hgb_sklearn": dict(modelo="hgb"),
    "bosque_aleatorio": dict(modelo="rf"),
    "dart": dict(params=dict(boosting_type="dart", n_estimators=300)),
    "goss": dict(params=dict(data_sample_strategy="goss", subsample=1.0, subsample_freq=0)),
    # segunda tanda: combinaciones de las que ganan 6/6 y arreglo de la deriva de antigüedades
    "init_sin_julio": dict(init=True, peso="sin_julio"),
    "iguala_init": dict(init=True, peso="iguala"),
    "sin_julio_hojas_15": dict(peso="sin_julio", params=dict(num_leaves=15)),
    "sin_julio_min_hijos_500": dict(peso="sin_julio", params=dict(min_child_samples=500)),
    "iguala_hojas_15": dict(peso="iguala", params=dict(num_leaves=15)),
    "antig_relativa": dict(prep="antig_rel"),
    "sin_julio_antig_relativa": dict(peso="sin_julio", prep="antig_rel"),
    "sin_julio_sin_top5_deriva": dict(peso="sin_julio", drop=DERIVA),
    "iguala_derivadas": dict(peso="iguala", prep="fe"),
}
ANTIG = ["ANTIGÜEDAD_SF", "ANTIGUEDAD_PRIMER_DESEM_ENT", "NRO_MESES_ACTIVO_ENT_ULT60M"]
MES_IDX = {f: i for i, f in enumerate(sorted(tr.FECHA.unique()) + ["2025-09-30"])}


def preparar(df, spec):
    d = df
    if spec.get("prep") == "fe":
        d = fe(d)
    if spec.get("prep") == "antig_rel":  # antigüedades crecen +1 por mes (mismo panel): se llevan a mayo
        d = d.assign(**{c: d[c] - d.FECHA.map(MES_IDX) for c in ANTIG})
    if spec.get("prep") == "perfil_cat":
        d = d.assign(PERF=d.P)
    if spec.get("prep") == "solo_rcc":
        keep = [c for c in d.columns if c.endswith(("_RCC", "_RCC_3M", "_RCC_ULT60M", "_RCC_ULT12M", "_RCC_ULT3M"))
                or c in ("AVANCE_CUO_TOT", "SOW_ENT", "ID_REGISTRO", "FECHA", "TARGET", "P", "_wadv")]
        d = d[keep]
    return d.drop(columns=[c for c in spec.get("drop", []) if c in d])


def pesos(h, spec):
    t = spec.get("peso")
    lv = h.groupby("FECHA").TARGET.transform("mean")
    if t is None:
        return None
    if t == "iguala":  # cada mes con la misma tasa efectiva (positivos y negativos reponderados)
        L = h.TARGET.mean()
        return np.where(h.TARGET == 1, L / lv, (1 - L) / (1 - lv))
    if t == "sin_julio":
        return (h.FECHA != JUL).astype(float).to_numpy()
    if t == "julio_0.5":
        return np.where(h.FECHA == JUL, 0.5, 1.0)
    if t == "adv":
        return h._wadv.to_numpy()
    if t == "reciente":
        return np.where(h.FECHA == h.FECHA.max(), 2.0, 1.0)


def ajustar(h, o, spec, semilla=0):
    """Devuelve probabilidades para h (en muestra) y para o."""
    cs = [c for c in cats if c in h] + (["PERF"] if "PERF" in h else [])
    Xh = P.matriz(h.drop(columns=["_wadv"], errors="ignore"), cs)
    Xo = P.matriz(o.drop(columns=["_wadv"], errors="ignore"), cs)
    Xo = Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cs})
    w = pesos(h, spec)
    if w is not None and (w == 0).any():
        keep = w > 0
        h2, Xh2, w2 = h[keep], Xh[keep], w[keep]
    else:
        h2, Xh2, w2 = h, Xh, w
    mod = spec.get("modelo", "lgbm")
    if mod in ("lgbm", "lgbm_reg"):
        prm = lgbm(**spec.get("params", {}))
        if mod == "lgbm_reg":
            prm = {k: v for k, v in prm.items() if k != "objective"}
            m = lgb.LGBMRegressor(**prm, random_state=semilla).fit(Xh2, h2.TARGET, sample_weight=w2)
            return np.clip(m.predict(Xh), 1e-4, 1), np.clip(m.predict(Xo), 1e-4, 1)
        m = lgb.LGBMClassifier(**prm, random_state=semilla)
        if spec.get("init"):
            off = logit(h2.groupby("FECHA").TARGET.transform("mean")).to_numpy()
            m.fit(Xh2, h2.TARGET, sample_weight=w2, init_score=off)
            c = logit(h2.TARGET.mean())
            sig = lambda z: 1 / (1 + np.exp(-(z + c)))  # noqa: E731
            return sig(m.predict(Xh, raw_score=True)), sig(m.predict(Xo, raw_score=True))
        m.fit(Xh2, h2.TARGET, sample_weight=w2)
        return m.predict_proba(Xh)[:, 1], m.predict_proba(Xo)[:, 1]
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import KBinsDiscretizer, OneHotEncoder
    num = [c for c in Xh.columns if c not in cs]
    if mod == "hgb":  # categorías como códigos (las de texto traen pd.NA, que sklearn no acepta)
        Xh, Xo = (X.assign(**{c: X[c].cat.codes.replace(-1, np.nan) for c in cs}) for X in (Xh, Xo))
        Xh2 = Xh.loc[Xh2.index]
        m = HistGradientBoostingClassifier(learning_rate=0.05, max_iter=400, max_leaf_nodes=63, min_samples_leaf=100,
                                           categorical_features=[c in cs for c in Xh.columns], random_state=semilla)
    elif mod == "rf":
        Xh, Xo = (X.assign(**{c: X[c].cat.codes for c in cs}) for X in (Xh, Xo))
        Xh2 = Xh.loc[Xh2.index]
        m = RandomForestClassifier(n_estimators=150, min_samples_leaf=200, max_features=0.3, n_jobs=H,
                                   random_state=semilla)
    else:
        Xh, Xo = (X.astype({c: str for c in cs}) for X in (Xh, Xo))
        Xh2 = Xh.loc[Xh2.index]
        ct = ColumnTransformer([
            ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  KBinsDiscretizer(n_bins=10, strategy="quantile", encode="onehot")), num),
            ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=50), cs)])
        m = make_pipeline(ct, LogisticRegression(C=0.1, max_iter=500))
    m.fit(Xh2, h2.TARGET, **({"logisticregression__sample_weight": w2} if mod == "logreg" and w2 is not None else
                             {} if w2 is None else {"sample_weight": w2}))
    return m.predict_proba(Xh)[:, 1], m.predict_proba(Xo)[:, 1]


def formas(h, o, ph, po):
    nivel = h.groupby("FECHA").TARGET.mean()
    tasa = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean")
    fh = (tasa / nivel).mean(axis=1)
    fm = pd.Series(po).groupby(o.P.to_numpy()).mean() / po.mean()
    # composición: c_km = media pred del perfil k en el mes m / media del mes
    ch = pd.DataFrame({"p": ph, "P": h.P.to_numpy(), "F": h.FECHA.to_numpy()})
    ckm = ch.pivot_table(index="P", columns="F", values="p", aggfunc="mean") / ch.groupby("F").p.mean()
    comp = ((tasa / nivel) * (fm.to_frame().to_numpy() / ckm)).mean(axis=1)
    return fm, fh.reindex(fm.index), comp.reindex(fm.index)


def correr(nombres):
    filas = []
    for nombre in nombres:
        spec = V[nombre]
        t0 = time.time()
        for pl, fuentes, obj in PLIEGUES:
            h = preparar(tr[tr.FECHA.isin(fuentes)], spec)
            o = preparar(tr[tr.FECHA == obj], spec)
            ph, po = ajustar(h, o, spec)
            fm, fh, comp = formas(h, o, ph, po)
            real, L = o.groupby("P").TARGET.mean().reindex(fm.index), o.TARGET.mean()
            for tipo, f in (("mezcla", 0.5 * fm + 0.5 * fh), ("solo", fm), ("comp", comp),
                            ("comp_mezcla", 0.5 * fm + 0.5 * comp)):
                filas.append(dict(variante=nombre, pliegue=pl, tipo=tipo, mae=float((f * L - real).abs().mean())))
        print(f"{nombre}: {time.time() - t0:.0f} s", flush=True)
        pd.DataFrame(filas).to_csv(f"{P.DATOS}/cache/banco.csv", mode="a",
                                   header=not Path(f"{P.DATOS}/cache/banco.csv").exists(), index=False)
        filas = []


if __name__ == "__main__":
    print("top deriva adversarial:", DERIVA, flush=True)
    correr(sys.argv[1:] or list(V))
