"""Ficha 019b: banco de entrenamiento sobre la base 019 (LightGBM SIN julio + comp_mezcla). 1 semilla, 6 pliegues.

Toda variante entrena sin julio (además de su propio cambio), salvo las que dicen otra cosa. Reusa preparar(),
ajustar() y formas() de banco.py. Novedades frente a banco.py:
  init_perfil_mes  offset logit(tasa del perfil en su mes): el modelo solo aprende composición dentro del perfil
  por_columna / por_fila  un modelo por columna SOW_ENT o por fila AVANCE_CUO_TOT
  early_julio      julio solo como conjunto de parada temprana (elige el n.º de árboles en el mes raro)
  te_perfil        tasa relativa histórica del perfil como variable
  peso_perfil      cada perfil pesa lo mismo · sin_mayo · julio_0.25
Salida: datos/cache/banco019.csv. Resumen: banco_resumen.py datos/cache/banco019.csv (base = v019).

Uso: scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python -W ignore modelo/experimentos/banco019.py [variante ...]
"""
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import banco as B  # noqa: E402  (al importar corre la validación adversarial, ~20 s)

SALIDA = Path(B.P.DATOS) / "cache" / "banco019.csv"
FORMAS = Path(B.P.DATOS) / "cache" / "formas019"  # una .npz por variante: forma comp_mezcla y real por pliegue (ensambles)
J = B.JUL
V = {
    "v019": {},
    "extra_trees": dict(params=dict(extra_trees=True)),
    "lr_0.02_x1000": dict(params=dict(learning_rate=0.02, n_estimators=1000)),
    "min_hijos_1000": dict(params=dict(min_child_samples=1000)),
    "hojas_7": dict(params=dict(num_leaves=7)),
    "hojas_31": dict(params=dict(num_leaves=31)),
    "arboles_200": dict(params=dict(n_estimators=200)),
    "colsample_0.5": dict(params=dict(colsample_bytree=0.5)),
    "subsample_0.5": dict(params=dict(subsample=0.5)),
    "max_bin_63": dict(params=dict(max_bin=63)),
    "lambda_l1_5": dict(params=dict(reg_alpha=5.0)),
    "derivadas": dict(prep="fe"),
    "sin_demograficas": dict(drop=B.DEMOG),
    "solo_rcc_y_perfil": dict(prep="solo_rcc"),
    "sin_top5_deriva_extra_trees": dict(drop=B.DERIVA, params=dict(extra_trees=True)),
    "hgb": dict(modelo="hgb"),
    "logistica": dict(modelo="logreg"),
    "goss": dict(params=dict(data_sample_strategy="goss", subsample=1.0, subsample_freq=0)),
    "init_perfil_mes": dict(especial="init_perfil_mes"),
    "por_columna": dict(especial="por_columna"),
    "por_fila": dict(especial="por_fila"),
    "early_julio": dict(especial="early_julio"),
    "te_perfil": dict(especial="te_perfil"),
    "peso_perfil": dict(especial="peso_perfil"),
    "sin_mayo": dict(especial="sin_mayo"),
    "julio_0.25": dict(especial="julio_0.25"),
    "init_nivel_mes": dict(init=True),
    "perfil_como_categoria": dict(prep="perfil_cat"),
    "sin_vars_de_perfil": dict(drop=["AVANCE_CUO_TOT", "SOW_ENT"]),
    "bosque": dict(modelo="rf"),
}


def _X(h, o, cs):
    Xh = B.P.matriz(h.drop(columns=["_wadv", "TE_P"], errors="ignore"), cs)
    Xo = B.P.matriz(o.drop(columns=["_wadv", "TE_P"], errors="ignore"), cs)
    if "TE_P" in h:
        Xh["TE_P"], Xo["TE_P"] = h.TE_P.to_numpy(), o.TE_P.to_numpy()
    return Xh, Xo.astype({c: pd.CategoricalDtype(Xh[c].cat.categories) for c in cs})


def ajustar019(h, o, spec):
    """Como banco.ajustar, pero el modelo nunca ve julio (salvo julio_0.25 / early_julio)."""
    esp = spec.get("especial")
    cs = [c for c in B.cats if c in h]
    prm = B.lgbm(**spec.get("params", {}))
    nj = (h.FECHA != J).to_numpy()
    if esp is None:
        if nj.all():
            return B.ajustar(h, o, spec)
        hh = h[nj]
        ph_nj, po = B.ajustar(hh, o, spec)  # entrena sin julio; luego predice todo h
        Xh, Xo = _X(h, o, cs + (["PERF"] if "PERF" in h else []))
        if spec.get("modelo", "lgbm") == "lgbm" and not spec.get("init"):
            m = lgb.LGBMClassifier(**prm, random_state=0).fit(Xh[nj], hh.TARGET)
            return m.predict_proba(Xh)[:, 1], m.predict_proba(Xo)[:, 1]
        ph = np.full(len(h), np.nan)
        ph[nj] = ph_nj
        ph[~nj] = np.nanmean(ph_nj)  # sin predicción para julio en familias no-LightGBM: c de julio = 1
        return ph, po
    Xh, Xo = _X(h, o, cs)
    w = nj.astype(float)
    if esp == "julio_0.25":
        w = np.where(nj, 1.0, 0.25)
    if esp == "sin_mayo":
        w = w * (h.FECHA != h.FECHA.min()).to_numpy() if h.FECHA.nunique() > 1 else w
    if esp == "peso_perfil":
        w = w / h.P.map(h.P.value_counts()).to_numpy() * len(h) / 20
    if esp == "te_perfil":
        lv = h.groupby("FECHA").TARGET.transform("mean")
        te = (h.TARGET / lv).groupby(h.P).mean()
        Xh["TE_P"], Xo["TE_P"] = h.P.map(te).to_numpy(), o.P.map(te).to_numpy()
    k = w > 0
    if esp == "init_perfil_mes":
        tpm = h.groupby(["P", "FECHA"]).TARGET.transform("mean").clip(1e-3, 1 - 1e-3)
        off = B.logit(tpm).to_numpy()
        tp = h[nj].groupby("P").TARGET.mean().clip(1e-3, 1 - 1e-3)
        m = lgb.LGBMClassifier(**prm, random_state=0).fit(Xh[k], h.TARGET[k], init_score=off[k])
        sig = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731
        return (sig(m.predict(Xh, raw_score=True) + off),
                sig(m.predict(Xo, raw_score=True) + B.logit(o.P.map(tp)).to_numpy()))
    if esp in ("por_columna", "por_fila"):
        grupo = lambda d: (d.P.str[1:].astype(int) - 1) % 5 if esp == "por_columna" else (d.P.str[1:].astype(int) - 1) // 5  # noqa: E731
        gh, go = grupo(h).to_numpy(), grupo(o).to_numpy()
        ph, po = np.zeros(len(h)), np.zeros(len(o))
        for gv in np.unique(gh):
            mm = lgb.LGBMClassifier(**prm, random_state=0).fit(Xh[k & (gh == gv)], h.TARGET[k & (gh == gv)])
            ph[gh == gv] = mm.predict_proba(Xh[gh == gv])[:, 1]
            if (go == gv).any():
                po[go == gv] = mm.predict_proba(Xo[go == gv])[:, 1]
        return ph, po
    if esp == "early_julio":
        if nj.all():
            return B.ajustar(h, o, {})
        m = lgb.LGBMClassifier(**dict(prm, n_estimators=2000), random_state=0)
        m.fit(Xh[nj], h.TARGET[nj], eval_set=[(Xh[~nj], h.TARGET[~nj])], callbacks=[lgb.early_stopping(50, verbose=False)])
        return m.predict_proba(Xh)[:, 1], m.predict_proba(Xo)[:, 1]
    m = lgb.LGBMClassifier(**prm, random_state=0).fit(Xh[k], h.TARGET[k], sample_weight=w[k])
    return m.predict_proba(Xh)[:, 1], m.predict_proba(Xo)[:, 1]


def correr(nombres):
    for nombre in nombres:
        spec, t0, filas, guardar = V[nombre], time.time(), [], {}
        for pl, fuentes, obj in B.PLIEGUES:
            h = B.preparar(B.tr[B.tr.FECHA.isin(fuentes)], spec)
            o = B.preparar(B.tr[B.tr.FECHA == obj], spec)
            ph, po = ajustar019(h, o, spec)
            fm, fh, comp = B.formas(h, o, ph, po)
            real, L = o.groupby("P").TARGET.mean().reindex(fm.index), o.TARGET.mean()
            for tipo, f in (("mezcla", 0.5 * fm + 0.5 * fh), ("solo", fm), ("comp", comp), ("comp_mezcla", 0.5 * fm + 0.5 * comp)):
                filas.append(dict(variante=nombre, pliegue=pl, tipo=tipo, mae=float((f * L - real).abs().mean())))
            guardar[f"{pl}|forma"] = (0.5 * fm + 0.5 * comp).to_numpy()
            guardar[f"{pl}|real"], guardar[f"{pl}|L"] = real.to_numpy(), np.array(L)
        FORMAS.mkdir(exist_ok=True)
        np.savez(FORMAS / f"{nombre}.npz", **guardar)
        pd.DataFrame(filas).to_csv(SALIDA, mode="a", header=not SALIDA.exists(), index=False)
        print(f"{nombre}: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    correr(sys.argv[1:] or list(V))
    print("FIN_BANCO019", flush=True)
