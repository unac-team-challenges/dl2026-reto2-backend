"""Revisión R04 de la ficha 151 (junio019.py): corrección de 019 por cambio de composición, sin fuga entre pliegues.

En junio019.py, β para el mes objetivo T se ajusta con pliegues de otros meses objetivo, pero la forma 019 de esos
pliegues usa T como mes fuente (su TARGET entra en comp vía r_km). El residuo de ajuste "conoce" la anomalía de T.
En el envío no hay tal camino: el TARGET de septiembre nunca se usa. Esta revisión imita el envío:

  para T en {may, jun, ago}: β se ajusta SOLO con pliegues internos que no tocan T (ni como fuente ni como objetivo):
    objetivo c ∈ {may, jun, ago} \\ {T}, fuentes = {may, jun, jul, ago} \\ {T, c} (LightGBM sin julio, como 019).
  y se aplica a los pliegues de T de la caché (lomo_T; adel_jun; adel_ago_hueco), forma 019 con semillas 0-2.

Rasgos, ridge, pesos y reescalado: los mismos de junio019.py (reimplementados aquí, sin importarlo).
Propuestas: el trío fijo de la ficha 151; la selección top-k rehecha dentro de los 2 pliegues internos (anidada
entre ellos); y cada variable del trío sola.

Uso:
  scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_junio.py entrenar   # ~6 min
  .venv/bin/python -u modelo/experimentos/revision_junio.py analizar
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as P  # noqa: E402
import revision_019 as R  # noqa: E402

CACHE_IN = Path(P.DATOS) / "cache" / "rev_junio_internos.npz"
MESES = {"may": R.MAY, "jun": R.JUN, "jul": R.JUL, "ago": R.AGO}
OBJ = ("may", "jun", "ago")
SEM = (0, 1, 2)
TRIO_151 = ["NROENT_DIR_CONSUMO_RCC_3M", "SALDO_COEF_VAR_ENT_ULT24M", "NROENT_TOT_RCC"]
EXTERNOS = {"may": ["lomo_may"], "jun": ["lomo_jun", "adel_jun"], "ago": ["lomo_ago", "adel_ago_hueco"]}


def internos():
    """{(T, c): (fuentes, objetivo)} para cada T y cada objetivo interno c ≠ T."""
    return {(T, c): ([MESES[m] for m in MESES if m not in (T, c)], MESES[c]) for T in OBJ for c in OBJ if c != T}


def entrenar():
    tr, _, cats = P.cargar()
    out = {}
    for (T, c), (src, tgt) in internos().items():
        h, o = tr[tr.FECHA.isin(src)], tr[tr.FECHA == tgt]
        meses = sorted(h.FECHA.unique())
        tasa = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean").reindex(index=R.PERF, columns=meses)
        k = f"{T}>{c}"
        out[k + "|r"] = (tasa / h.groupby("FECHA").TARGET.mean().reindex(meses)).to_numpy()
        out[k + "|y"], out[k + "|P"] = o.TARGET.to_numpy(np.int8), o.P.to_numpy(dtype=str)
        res = [R.agregados(h, o, cats, True, s) for s in SEM]
        for i, nombre in enumerate(("po_k", "po", "ph_km", "ph_m")):
            out[f"{k}|sj1|{nombre}"] = np.stack([r[i] for r in res])
        print(f"{k}: fuentes {[str(m)[:7] for m in src]} → {str(tgt)[:7]}", flush=True)
    np.savez_compressed(CACHE_IN, **out)


def forma019(C, k):
    s = list(SEM)
    fm = C[k + "|sj1|po_k"][s].mean(0) / C[k + "|sj1|po"][s].mean()
    ckm = C[k + "|sj1|ph_km"][s].mean(0) / C[k + "|sj1|ph_m"][s].mean(0)[None, :]
    return 0.5 * fm + 0.5 * (C[k + "|r"] * fm[:, None] / ckm).mean(1)


def pliegue(C, k, src, tgt, f=None):
    y, Pk = C[k + "|y"], C[k + "|P"]
    g = pd.Series(y).groupby(Pk)
    real, n = g.mean().reindex(R.PERF).to_numpy(), g.size().reindex(R.PERF).to_numpy()
    f = forma019(C, k) if f is None else f
    L = y.mean()
    p = L * f
    return dict(real=real, n=n, f=f, L=L, y=np.log(real / p), w=n * p / (1 - p), src=src, tgt=tgt)


def medias():
    tr, _, _ = P.cargar()
    num = [c for c in tr.columns if pd.api.types.is_numeric_dtype(tr[c]) and c != "TARGET"]
    z = (tr[num] - tr[num].mean()) / tr[num].std()
    z["P"], z["F"] = tr.P.to_numpy(), tr.FECHA.to_numpy()
    M = z.groupby(["P", "F"]).mean()
    return num, {v: M[v].unstack().reindex(R.PERF) for v in num}


def rasgos(M, D, vs):
    cols = []
    for v in vs:
        x = M[v][D["tgt"]].to_numpy() - M[v][D["src"]].mean(axis=1).to_numpy()
        cols.append(x - np.average(x, weights=D["n"]))
    return np.stack(cols, 1)


def ajustar(M, Ds, vs, lam):
    X = np.concatenate([rasgos(M, D, vs) for D in Ds])
    y, w = np.concatenate([D["y"] for D in Ds]), np.concatenate([D["w"] for D in Ds])
    A = X.T @ (w[:, None] * X)
    return np.linalg.solve(A + lam * np.diag(np.diag(A)) + 1e-12 * np.eye(len(A)), X.T @ (w * y))


def mae(D, f):
    return np.abs(D["L"] * f - D["real"]).mean()


def aplicar(M, D, vs, b):
    fn = D["f"] * np.exp(rasgos(M, D, vs) @ b)
    return fn * np.average(D["f"], weights=D["n"]) / np.average(fn, weights=D["n"])


def seleccion(M, num, Ds, k):
    """Top-k variables: β con un pliegue interno, medido en el otro (y al revés)."""
    pun = {}
    for v in num:
        tot = 0.0
        for i in range(len(Ds)):
            otros = [D for j, D in enumerate(Ds) if j != i]
            b = ajustar(M, otros, [v], 1.0)
            tot += mae(Ds[i], aplicar(M, Ds[i], [v], b)) - mae(Ds[i], Ds[i]["f"])
        pun[v] = tot
    return sorted(pun, key=pun.get)[:k]


def analizar():
    C, Cin = dict(np.load(R.CACHE)), dict(np.load(CACHE_IN))
    num, M = medias()
    props = {"trío 151 fijo": lambda Ds: TRIO_151, "selección interna k=1": lambda Ds: seleccion(M, num, Ds, 1),
             "selección interna k=3": lambda Ds: seleccion(M, num, Ds, 3)}
    props.update({f"{v} sola": (lambda v: lambda Ds: [v])(v) for v in TRIO_151})
    filas = []
    for T in OBJ:
        Ds = [pliegue(Cin, f"{T}>{c}", src, tgt) for (TT, c), (src, tgt) in internos().items() if TT == T]
        for pl in EXTERNOS[T]:
            src, tgt = R.PLIEGUES[pl]
            D = pliegue(C, pl, src, tgt, f=R.variantes(C, pl, SEM)["019"])
            for nom, sel in props.items():
                vs = sel(Ds)
                for lam in (1.0, 3.0):
                    b = ajustar(M, Ds, vs, lam)
                    filas.append(dict(propuesta=nom, lam=lam, pliegue=pl, vars="+".join(vs), beta=np.round(b, 4).tolist(),
                                      mae_019=mae(D, D["f"]), delta=mae(D, aplicar(M, D, vs, b)) - mae(D, D["f"])))
    d = pd.DataFrame(filas)
    d.to_csv(Path(P.DATOS) / "cache" / "rev_junio.csv", index=False)
    pd.set_option("display.width", 220, "display.max_colwidth", 90)
    tab = d.pivot_table(index=["propuesta", "lam"], columns="pliegue", values="delta").round(5)
    tab["Δ medio (5)"] = tab.mean(1).round(5)
    tab["gana/5"] = (tab.drop(columns="Δ medio (5)") < 0).sum(1)
    print(tab.to_string())
    print("\nvariables elegidas y β (λ 1):")
    print(d[d.lam == 1.0][["propuesta", "pliegue", "vars", "beta"]].to_string(index=False))


if __name__ == "__main__":
    {"entrenar": entrenar, "analizar": analizar}[sys.argv[1]]()
