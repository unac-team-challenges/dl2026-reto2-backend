"""R04: prueba de julio (mes nunca usado para elegir variables). β con pliegues sin julio; se mide en {may,jun,ago}→jul.
Uso: scripts/correr.sh revisor .venv/bin/python -u -W ignore modelo/experimentos/revision_junio_julio.py entrenar   # ~80 s
     .venv/bin/python -u -W ignore modelo/experimentos/revision_junio_julio.py analizar
"""
import sys; sys.path.insert(0,'modelo'); sys.path.insert(0,'modelo/experimentos')
import numpy as np, pandas as pd, pipeline as P, revision_019 as R, revision_junio as J
from pathlib import Path
CJ = Path(P.DATOS)/"cache"/"rev_junio_julio.npz"
M3 = [R.MAY, R.JUN, R.AGO]
fold = {"sj>may": ([R.JUN, R.AGO], R.MAY), "sj>jun": ([R.MAY, R.AGO], R.JUN), "sj>ago": ([R.MAY, R.JUN], R.AGO), "lomo_jul": (M3, R.JUL)}
if sys.argv[1] == "entrenar":
    tr, _, cats = P.cargar(); out = {}
    for k, (src, tgt) in fold.items():
        h, o = tr[tr.FECHA.isin(src)], tr[tr.FECHA == tgt]; meses = sorted(h.FECHA.unique())
        tasa = h.pivot_table(index="P", columns="FECHA", values="TARGET", aggfunc="mean").reindex(index=R.PERF, columns=meses)
        out[k+"|r"] = (tasa / h.groupby("FECHA").TARGET.mean().reindex(meses)).to_numpy()
        out[k+"|y"], out[k+"|P"] = o.TARGET.to_numpy(np.int8), o.P.to_numpy(dtype=str)
        res = [R.agregados(h, o, cats, True, s) for s in J.SEM]
        for i, n in enumerate(("po_k", "po", "ph_km", "ph_m")): out[f"{k}|sj1|{n}"] = np.stack([r[i] for r in res])
        print(k, flush=True)
    np.savez_compressed(CJ, **out)
else:
    C = dict(np.load(CJ)); num, M = J.medias()
    Ds = [J.pliegue(C, k, *fold[k]) for k in ("sj>may", "sj>jun", "sj>ago")]
    D = J.pliegue(C, "lomo_jul", *fold["lomo_jul"])
    print("019 en julio (nivel real): MAE %.5f" % J.mae(D, D["f"]))
    res = {}
    for v in num:
        try:
            for lam in (1.0, 3.0):
                b = J.ajustar(M, Ds, [v], lam); res[(v, lam)] = (J.mae(D, J.aplicar(M, D, [v], b)) - J.mae(D, D["f"]), b[0])
        except Exception as e: pass
    for lam in (1.0, 3.0):
        d = pd.Series({v: res[(v, l)][0] for (v, l) in res if l == lam}).dropna().sort_values()
        s = "SALDO_COEF_VAR_ENT_ULT24M"
        print(f"λ {lam}: {s} Δ julio {d[s]:+.5f} (β {res[(s,lam)][1]:+.3f}) · puesto {list(d.index).index(s)+1} de {len(d)} · "
              f"nulo (todas las variables): p10 {d.quantile(.1):+.5f} mediana {d.median():+.5f} · fracción con Δ<0 {(d<0).mean():.2f}")
        print("   top 5:", [(v[:28], round(x,5)) for v, x in d.head(5).items()])
        for t in J.TRIO_151[::2]: print(f"   {t}: Δ {d[t]:+.5f}")
    for lam in (1.0, 3.0):
        b = J.ajustar(M, Ds, J.TRIO_151, lam); print(f"trío 151 λ {lam}: Δ julio {J.mae(D, J.aplicar(M, D, J.TRIO_151, b)) - J.mae(D, D['f']):+.5f} β {np.round(b,3).tolist()}")
