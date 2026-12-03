"""Ficha 151: ¿qué perfiles concentran el error de 019 en junio y qué variable del mes fuente lo anticipaba?

(a) Descomposición por perfil del error de 019 (nivel real) en lomo_jun y adel_jun: aporte al MAE y
    z = (real − predicho) / error estándar binomial.
(b) Cambio de composición por perfil entre meses fuente y mes objetivo: para cada variable numérica, estandarizada
    con todo el entrenamiento, Δ_k = media del perfil k en el objetivo − media de sus medias en los meses fuente
    (solo variables X, nunca TARGET del objetivo: en el envío el objetivo es septiembre y sus X se conocen).
    Modelo del residuo: log(real_k / (L · f_k)) ≈ Σ β_v · Δ_kv (centrado ponderado), ridge fuerte
    β = (XᵀWX + λ·diag(XᵀWX))⁻¹ XᵀWy con λ = 1 (fijado antes de ver resultados; λ = 3 de sensibilidad),
    W = pesos binomiales del log. ANIDADO por mes objetivo: para un pliegue se ajusta solo con los pliegues de
    OTRO mes objetivo (lomo_jun y adel_jun nunca se entrenan entre sí; adel_ago no entra al ajuste: es lomo_ago).
    Forma nueva = f · e^{Xβ}, reescalada a la misma media ponderada que f. Vara: mae_nivel_real (revision_019.py),
    6 pliegues × 3 tríos de semillas.
AVISO (R13 del revisor): este anidado tiene FUGA. La forma 019 de los pliegues de ajuste usa el mes evaluado como
mes fuente, así que su TARGET entra en β por el residuo. `--sin-fuga` solo quita las fuentes posteriores y no
arregla eso. La versión sin fuga es modelo/experimentos/revision_junio.py (y revision_junio_julio.py para julio).
Veredicto: el procedimiento queda descartado y la variable fija queda como dirección (ficha 151).
Propuestas: una por variable a priori, la mejor variable elegida anidada entre todas, las 3 mejores anidadas,
y Δ mensual × columna 100.

Uso: OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python -W ignore modelo/experimentos/junio019.py [--sin-fuga]
     (~4 min, 1 hilo; --sin-fuga ajusta solo con lomo_ago, adel_jun y adel_ago_hueco, cuyas fuentes son anteriores
     al objetivo: en los lomo de mayo y junio las fuentes posteriores ya ven el desembolso del mes objetivo)
Salida: datos/cache/junio019[_sin_fuga].csv (formato largo) y tablas en pantalla.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as P  # noqa: E402
import revision_019 as R  # noqa: E402

PL6 = ["lomo_may", "lomo_jun", "lomo_ago", "adel_jun", "adel_ago_hueco", "adel_ago"]
AJUSTE = ["lomo_may", "lomo_jun", "lomo_ago", "adel_jun", "adel_ago_hueco"]  # 5 pliegues distintos
SIN_FUGA = "--sin-fuga" in sys.argv
if SIN_FUGA:  # solo pliegues cuyas fuentes son anteriores al objetivo (el corte m+1 ya ve el desembolso de m+1)
    AJUSTE = ["lomo_ago", "adel_jun", "adel_ago_hueco"]
COL = np.isin(np.arange(20), [4, 9, 14, 19])
A_PRIORI = ["ANTIGÜEDAD_SF", "AVANCE_CUO_TOT", "SOW_ENT", "NRO_DESEMBOLSOS_ENT_ULT60M", "MONTO_DESEMBOLSADO_ENT",
            "MESES_VIG_CREORI_MIN", "SALCAP_TOT_RCC", "NROENT_TOT_RCC", "INGRESO", "EDAD"]


def medias():
    """Medias por perfil × mes de cada variable numérica estandarizada con todo el entrenamiento."""
    tr, _, _ = P.cargar()
    num = [c for c in tr.columns if pd.api.types.is_numeric_dtype(tr[c]) and c != "TARGET"]
    z = (tr[num] - tr[num].mean()) / tr[num].std()
    z["P"], z["F"] = tr.P.to_numpy(), tr.FECHA.to_numpy()
    M = z.groupby(["P", "F"]).mean()
    return num, {v: M[v].unstack().reindex(R.PERF) for v in num}


def datos_pliegue(C, pl, tr):
    y, Pk = C[pl + "|y"], C[pl + "|P"]
    g = pd.Series(y).groupby(Pk)
    real, n = g.mean().reindex(R.PERF).to_numpy(), g.size().reindex(R.PERF).to_numpy()
    f, L = R.variantes(C, pl, tr)["019"], y.mean()
    p = L * f
    return dict(real=real, n=n, f=f, L=L, y=np.log(real / p), w=n * p / (1 - p))


def rasgos(M, pl, vs, n, mensual=False):
    """(20 × len(vs)) Δ por perfil (o Δ del mes × columna 100), centrado con pesos del objetivo."""
    src, tgt = R.PLIEGUES[pl]
    cols = []
    for v in vs:
        if mensual:  # Δ de la media del mes (mismo valor para todos) × indicador de columna 100
            d = np.average(M[v][tgt], weights=n) - np.mean([np.average(M[v][m], weights=n) for m in src])
            x = d * COL.astype(float)
        else:
            x = M[v][tgt].to_numpy() - M[v][src].mean(axis=1).to_numpy()
        cols.append(x - np.average(x, weights=n))
    return np.stack(cols, 1)


def ridge(X, y, w, lam):
    A = X.T @ (w[:, None] * X)
    return np.linalg.solve(A + lam * np.diag(np.diag(A)) + 1e-12 * np.eye(len(A)), X.T @ (w * y))


def mae(D, f):
    return np.abs(D["L"] * f - D["real"]).mean()


def aplicar(D, X, b):
    fn = D["f"] * np.exp(X @ b)
    return fn * np.average(D["f"], weights=D["n"]) / np.average(fn, weights=D["n"])


def entrenables(pl):
    return [q for q in AJUSTE if R.PLIEGUES[q][1] != R.PLIEGUES[pl][1]]


def evaluar(C, M, sel, lam=1.0, mensual=False):
    """sel(pl, Ds) → lista de variables (elegidas sin el mes objetivo de pl). Δ MAE por pliegue y trío."""
    out = []
    for tr in R.TRIOS:
        Ds = {pl: datos_pliegue(C, pl, tr) for pl in PL6}
        for pl in PL6:
            vs = sel(pl, Ds)
            fit = entrenables(pl)
            X = np.concatenate([rasgos(M, q, vs, Ds[q]["n"], mensual) for q in fit])
            b = ridge(X, np.concatenate([Ds[q]["y"] for q in fit]), np.concatenate([Ds[q]["w"] for q in fit]), lam)
            D = Ds[pl]
            out.append((tr[0], pl, "+".join(vs), mae(D, D["f"]), mae(D, aplicar(D, rasgos(M, pl, vs, D["n"], mensual), b)),
                        b.round(4).tolist()))
    return pd.DataFrame(out, columns=["trio", "pliegue", "vars", "mae_019", "mae_nuevo", "beta"])


def mejores(M, num, Ds, pl, k):
    """Las k variables que más bajan el MAE en los pliegues de entrenamiento (ajuste y medida dentro de ellos)."""
    fit = entrenables(pl)
    pun = {}
    for v in num:
        tot = 0.0
        for q in fit:  # anidado también aquí: cada pliegue de ajuste se mide con β de los otros meses objetivo
            fq = [r for r in fit if R.PLIEGUES[r][1] != R.PLIEGUES[q][1]] or [q]  # sin otro mes: en la muestra
            X = np.concatenate([rasgos(M, r, [v], Ds[r]["n"]) for r in fq])
            b = ridge(X, np.concatenate([Ds[r]["y"] for r in fq]), np.concatenate([Ds[r]["w"] for r in fq]), 1.0)
            tot += mae(Ds[q], aplicar(Ds[q], rasgos(M, q, [v], Ds[q]["n"]), b)) - mae(Ds[q], Ds[q]["f"])
        pun[v] = tot
    return sorted(pun, key=pun.get)[:k]


def resumen(d):
    d = d.assign(delta=d.mae_nuevo - d.mae_019)
    por_trio = d.groupby("trio").agg(delta=("delta", "mean"), gana6=("delta", lambda x: int((x < 0).sum())))
    dist = d[d.pliegue != "adel_ago"].groupby("trio").delta.apply(lambda x: int((x < 0).sum()))
    ok = (por_trio.gana6 >= 5).all() and d.delta.mean() <= -0.0003
    return d.delta.mean(), por_trio.delta.round(5).tolist(), por_trio.gana6.tolist(), dist.tolist(), ok


def envio(C, num, M):
    """Tamaño de la corrección que el procedimiento 'mejores k' daría en septiembre (ajuste con los 5 pliegues).
    Solo diagnóstico: no genera ningún CSV de envío."""
    tr, te, _ = P.cargar()
    te = te.merge(pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv"), on="ID_REGISTRO", how="left")
    mu, sd = tr[num].mean(), tr[num].std()
    Mte = ((te[num] - mu) / sd).groupby(te.ID_PERFIL).mean().reindex(R.PERF)
    n = te.ID_PERFIL.value_counts().reindex(R.PERF).to_numpy()
    f = R.variantes(C, "envio", (0, 1, 2))["019"]
    Ds = {pl: datos_pliegue(C, pl, (0, 1, 2)) for pl in PL6}
    R.PLIEGUES["_sep"] = ([R.MAY, R.JUN, R.JUL, R.AGO], "_sep")  # mes objetivo ficticio: entrena con los 5
    for v in num:
        M[v]["_sep"] = Mte[v].to_numpy()
    try:
        for k in (1, 3):
            vs = mejores(M, num, Ds, "_sep", 3)[:k]
            X = np.concatenate([rasgos(M, q, vs, Ds[q]["n"]) for q in AJUSTE])
            b = ridge(X, np.concatenate([Ds[q]["y"] for q in AJUSTE]), np.concatenate([Ds[q]["w"] for q in AJUSTE]), 1.0)
            xs = rasgos(M, "_sep", vs, n)
            fn = f * np.exp(xs @ b)
            fn *= np.average(f, weights=n) / np.average(fn, weights=n)
            rel = fn / f - 1
            print(f"  envío (sept) mejores {k}: {vs} β {np.round(b, 4).tolist()} · cambio relativo de la forma: "
                  f"máx |Δ| {np.abs(rel).max():.3f}, media |Δ| {np.abs(rel).mean():.3f} · "
                  + " ".join(f"{R.PERF[i]}{rel[i]:+.3f}" for i in np.argsort(-np.abs(rel))[:5]))
        v = "MONTO_DESEMBOLSADO_ENT"  # Δ mensual × columna 100: κ implícito de octubre
        X = np.concatenate([rasgos(M, q, [v], Ds[q]["n"], True) for q in AJUSTE])
        b = ridge(X, np.concatenate([Ds[q]["y"] for q in AJUSTE]), np.concatenate([Ds[q]["w"] for q in AJUSTE]), 1.0)
        xs = rasgos(M, "_sep", [v], n, True)[:, 0]
        print(f"  envío (sept) Δ mensual {v} × col100: β {b[0]:.3f} · Δ del mes {xs[4] - xs[0]:+.4f} · "
              f"κ implícito (col100 / resto) {np.exp(b[0] * (xs[4] - xs[0])):.4f}")
    finally:
        del R.PLIEGUES["_sep"]
        for v in num:
            del M[v]["_sep"]


def nulo_permutacion(C, M, num, obs, veces=100):
    """Nulo del procedimiento anidado completo: Δ de cada pliegue con los perfiles barajados (permutación propia
    por pliegue), trío 0-2. Devuelve {k: (Δ medio por permutación, gana/6 por permutación)}."""
    global rasgos
    orig, trios = rasgos, R.TRIOS
    R.TRIOS = [(0, 1, 2)]
    rng = np.random.default_rng(1)
    out = {1: [], 3: []}
    try:
        for _ in range(veces):
            perm = {pl: rng.permutation(20) for pl in PL6}
            perm["adel_ago"] = perm["lomo_ago"]  # mismo pliegue

            def rasgos(M_, pl, vs, n, mensual=False, _p=perm):  # noqa: F811
                x = orig(M_, pl, vs, n, mensual)[_p[pl]]
                return x - np.average(x, weights=n, axis=0)
            cache = {}
            for k in (1, 3):
                def s(pl, Ds, k=k):
                    if pl not in cache:
                        cache[pl] = mejores(M, num, Ds, pl, 3)
                    return cache[pl][:k]
                d = evaluar(C, M, s, 1.0)
                dl = d.mae_nuevo - d.mae_019
                out[k].append((dl.mean(), int((dl < 0).sum())))
    finally:
        rasgos, R.TRIOS = orig, trios
    for k in (1, 3):
        a = np.array(out[k])
        print(f"  nulo mejores {k}: Δ medio p05 {np.quantile(a[:, 0], .05):+.5f} p50 {np.median(a[:, 0]):+.5f} · "
              f"P(Δ ≤ obs {obs[k]:+.5f}) = {(a[:, 0] <= obs[k]).mean():.2f} · P(Δ ≤ −0.0003 y gana ≥5/6) = "
              f"{((a[:, 0] <= -0.0003) & (a[:, 1] >= 5)).mean():.2f}")
    return out


if __name__ == "__main__":
    C = dict(np.load(R.CACHE))
    num, M = medias()
    filas = []
    # (a) descomposición de junio, trío 0-2
    for pl in ("lomo_jun", "adel_jun", "lomo_may", "lomo_ago"):
        D = datos_pliegue(C, pl, (0, 1, 2))
        pred = D["L"] * D["f"]
        z = (D["real"] - pred) / np.sqrt(pred * (1 - pred) / D["n"])
        ap = np.abs(D["real"] - pred) / 20
        orden = np.argsort(-ap)
        print(f"\n[a] {pl}: MAE {ap.sum():.5f} · E[z²] {np.mean(z ** 2):.2f} · columna 100 aporta "
              f"{ap[COL].sum() / ap.sum():.0%} del MAE (4 de 20 perfiles) · top 4 aportan {ap[orden[:4]].sum() / ap.sum():.0%}")
        print("    " + " ".join(f"{R.PERF[i]}:z{z[i]:+.1f}/rel{D['real'][i] / pred[i] - 1:+.3f}" for i in orden[:8]))
        filas += [("a", pl, R.PERF[i], "z", z[i]) for i in range(20)]
        filas += [("a", pl, R.PERF[i], "aporte_mae", ap[i]) for i in range(20)]
        filas += [("a", pl, R.PERF[i], "rel", D["real"][i] / pred[i] - 1) for i in range(20)]
    # (b0) correlación descriptiva (en la muestra) Δ vs residuo de junio, con nulo por permutación del máximo
    rng = np.random.default_rng(0)
    for pl in ("lomo_jun", "adel_jun"):
        D = datos_pliegue(C, pl, (0, 1, 2))
        X = rasgos(M, pl, num, D["n"])
        cor = np.array([np.corrcoef(X[:, j], D["y"])[0, 1] for j in range(len(num))])
        nulo = [np.nanmax(np.abs([np.corrcoef(X[:, j], yp)[0, 1] for j in range(len(num))]))
                for yp in (rng.permutation(D["y"]) for _ in range(300))]
        top = np.argsort(-np.abs(np.nan_to_num(cor)))[:6]
        print(f"\n[b0] {pl}: |corr| máx {np.nanmax(np.abs(cor)):.2f} (nulo por permutación: p95 del máximo "
              f"{np.quantile(nulo, .95):.2f}, p50 {np.median(nulo):.2f}) · " + " · ".join(f"{num[j]} {cor[j]:+.2f}" for j in top))
        filas += [("b0", pl, num[j], "corr", cor[j]) for j in range(len(num))]
        filas.append(("b0", pl, "nulo", "p95_max_abs_corr", np.quantile(nulo, .95)))
    # (b) propuestas anidadas
    props = {f"Δ {v}": (lambda v: lambda pl, Ds: [v])(v) for v in A_PRIORI}
    cache_sel = {}

    def sel_k(k):
        def s(pl, Ds):
            clave = (pl, float(Ds[pl]["f"].sum()))  # distingue el trío de semillas
            if clave not in cache_sel:
                cache_sel[clave] = mejores(M, num, Ds, pl, 3)
            return cache_sel[clave][:k]
        return s

    props["mejor 1 variable (elegida anidada)"] = sel_k(1)
    props["mejores 3 variables (anidadas)"] = sel_k(3)
    res = []
    for nom, s in props.items():
        for lam in (1.0, 3.0):
            d = evaluar(C, M, s, lam)
            dm, pt, g6, g5, ok = resumen(d)
            res.append((nom, lam, dm, pt, g6, g5, ok, " | ".join(sorted(set(d.vars)))[:120]))
            filas += [("b", nom, f"lam{lam:g}|{r.pliegue}|t{r.trio}", "delta", r.mae_nuevo - r.mae_019) for r in d.itertuples()]
    for v in ("SOW_ENT", "ANTIGÜEDAD_SF", "NRO_DESEMBOLSOS_ENT_ULT60M", "MONTO_DESEMBOLSADO_ENT", "SALCAP_TOT_RCC"):
        d = evaluar(C, M, lambda pl, Ds, v=v: [v], 1.0, mensual=True)
        dm, pt, g6, g5, ok = resumen(d)
        nom = f"Δ mensual {v} × columna 100"
        res.append((nom, 1.0, dm, pt, g6, g5, ok, v))
        filas += [("b", nom, f"lam1|{r.pliegue}|t{r.trio}", "delta", r.mae_nuevo - r.mae_019) for r in d.itertuples()]
    print("\n[b] Δ MAE (nuevo − 019), vara mae_nivel_real; gana = pliegues con Δ < 0 de 6 (y de 5 distintos)")
    for nom, lam, dm, pt, g6, g5, ok, vs in res:
        print(f"  {nom:42s} λ{lam:g}: Δ medio {dm:+.5f} · por trío {pt} · gana/6 {g6} · gana/5 {g5} · "
              f"{'PASA' if ok else 'no pasa'} · vars {vs}")
        filas.append(("b_resumen", nom, f"lam{lam:g}", "delta_medio", dm))
    print("\n[envío] corrección que daría el procedimiento en septiembre (diagnóstico)")
    envio(C, num, M)
    obs = {1: next(r[2] for r in res if r[0].startswith("mejor 1") and r[1] == 1.0),
           3: next(r[2] for r in res if r[0].startswith("mejores 3") and r[1] == 1.0)}
    print("\n[nulo] procedimiento anidado con perfiles barajados por pliegue (100 permutaciones, trío 0-2)")
    nul = nulo_permutacion(C, M, num, obs)
    filas += [("nulo", f"mejores {k}", f"perm{i}", "delta_medio|gana6", f"{a:.6f}|{g}")
              for k in nul for i, (a, g) in enumerate(nul[k])]
    pd.DataFrame(filas, columns=["seccion", "pliegue_o_propuesta", "perfil_o_detalle", "clave", "valor"]).to_csv(
        f"datos/cache/junio019{'_sin_fuga' if SIN_FUGA else ''}.csv", index=False)
    print("guardado", f"datos/cache/junio019{'_sin_fuga' if SIN_FUGA else ''}.csv")
