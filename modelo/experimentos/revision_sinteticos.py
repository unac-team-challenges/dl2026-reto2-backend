"""Revisión R12: 019 con clientes sintéticos interpolados (tipo SMOTE) solo para LightGBM. Regla en la ficha R12.

Para cada fila real se elige otra al azar del mismo (perfil, mes, TARGET); las numéricas se interpolan con u ~ U(0, 1)
y las categóricas se copian. Solo datos de la competencia. La histórica corregida de 019 usa solo las filas reales.

Uso:
  scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_sinteticos.py           # validar
  scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_sinteticos.py generar   # envío
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pipeline as P  # noqa: E402

SEMILLA_SINT = 123


def sinteticos(hist: pd.DataFrame, cats: list[str]) -> pd.DataFrame:
    rng = np.random.default_rng(SEMILLA_SINT)
    num = [c for c in hist.columns if c not in cats and c not in ("ID_REGISTRO", "FECHA", "TARGET", "P")
           and pd.api.types.is_numeric_dtype(hist[c])]
    grupo = hist.groupby(["P", "FECHA", "TARGET"]).ngroup().to_numpy()
    orden = np.argsort(grupo, kind="stable")
    g_ord = grupo[orden]
    ini = np.searchsorted(g_ord, g_ord, "left")
    tam = np.searchsorted(g_ord, g_ord, "right") - ini
    pareja = np.empty(len(hist), int)
    pareja[orden] = orden[ini + (rng.random(len(hist)) * tam).astype(int)]  # otra fila del mismo grupo
    s = hist.copy()
    x, xp = hist[num].to_numpy(float), hist[num].to_numpy(float)[pareja]
    u = rng.random((len(hist), 1))
    z = x + u * (xp - x)
    z = np.where(np.isnan(x), xp, np.where(np.isnan(xp), x, z))  # si falta uno, se toma el otro
    s[num] = z
    s["ID_REGISTRO"] = -1
    assert (s.P.to_numpy() == hist.P.to_numpy()).all() and (s.TARGET.to_numpy() == hist.TARGET.to_numpy()).all()
    return s


def predecir_sint(hist, obj, cats):
    """Igual que P.predecir(…, "019"), con LightGBM entrenado sobre reales + sintéticos."""
    nivel_mes = hist.groupby("FECHA").TARGET.mean()
    tasa = hist.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean")
    aum = pd.concat([hist, sinteticos(hist, cats)], ignore_index=True)
    Xa, Xh, Xo = P.matriz(aum, cats), P.matriz(hist, cats), P.matriz(obj, cats)
    Xh = Xh.astype({c: Xa[c].dtype for c in cats})
    Xo = Xo.astype({c: pd.CategoricalDtype(Xa[c].cat.categories) for c in cats})
    sj = (aum.FECHA != P.JULIO).to_numpy()
    import lightgbm as lgb
    modelos = [lgb.LGBMClassifier(**P.LGBM, random_state=s).fit(Xa[sj], aum.TARGET[sj])  # pyright: ignore[reportArgumentType]
               for s in P.SEMILLAS]
    p = np.mean([m.predict_proba(Xo)[:, 1] for m in modelos], axis=0)
    forma_lgbm = pd.Series(p, index=obj.index).groupby(obj.P).mean() / p.mean()
    ph = np.mean([m.predict_proba(Xh)[:, 1] for m in modelos], axis=0)
    d = pd.DataFrame({"p": ph, "P": hist.P.to_numpy(), "F": hist.FECHA.to_numpy()})
    comp_mes = d.pivot_table(index="P", columns="F", values="p", aggfunc="mean") / d.groupby("F").p.mean()
    base = ((tasa / nivel_mes) / comp_mes).mean(axis=1) * forma_lgbm
    return P.PESO_LGBM * forma_lgbm + (1 - P.PESO_LGBM) * base.reindex(forma_lgbm.index)


def validar():
    tr, _, cats = P.cargar()
    for obj_mes in ("2025-05-31", "2025-06-30", "2025-08-31"):
        fuente, obj = tr[tr.FECHA != obj_mes], tr[tr.FECHA == obj_mes]
        real, L = obj.groupby("P").TARGET.mean(), obj.TARGET.mean()
        f019, _ = P.predecir(fuente, obj, cats, "019")
        fs = predecir_sint(fuente, obj, cats)
        a, b = (f019 * L - real).abs().mean(), (fs * L - real).abs().mean()
        print(f"lomo {obj_mes}: 019 {a:.5f} · sintéticos {b:.5f} · Δ {b - a:+.5f}", flush=True)


def generar():
    tr, te, cats = P.cargar()
    mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
    te = te.merge(mapa, on="ID_REGISTRO", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
    f = predecir_sint(tr, te, cats)
    w = te.P.value_counts().reindex(f.index)
    f = f / (f * w).sum() * w.sum()  # γ 1.00 en unidades del ABC: media ponderada = nivel
    tasa = (0.200 * f).reindex([f"P{i:02d}" for i in range(1, 21)])
    pd.DataFrame({"ID_PERFIL": tasa.index, "TASA_ESTIMADA": tasa.to_numpy()}).to_csv(
        "envios/envio-11.csv", index=False, float_format="%.6f")
    print("escrito envios/envio-11.csv")


if __name__ == "__main__":
    {"generar": generar}.get(sys.argv[1] if len(sys.argv) > 1 else "", validar)()
