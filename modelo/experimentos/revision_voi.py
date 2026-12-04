"""Revisión R24 (2/2): cota del valor del sondeo para el privado.

Supone lo mejor posible: el sondeo revela los 6 perfiles públicos y su tasa real EXACTA. El posterior se aproxima con
los 150 sorteos de la mitad A más parecidos en esos 6 perfiles, y con los 2 envíos que quedarían se rehace la terna
(reemplazos golosos con candidatos 019 de nivel y γ). Se mide en 600 sorteos de la mitad B.

Uso: scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_voi.py   (~1 min)
"""
import sys; sys.path.insert(0, "modelo/experimentos")
import numpy as np, revision_cartera as RC, revision_trio as T, revision_019 as R
b = T._leer("envios/envio-06.csv"); OBS6 = 0.008674
f019 = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
posts = RC.cargar()
r = np.concatenate([p["r"] for p in posts.values()]); S = np.concatenate([p["S"] for p in posts.values()])
rS = np.take_along_axis(r, S, 1)
ok = np.abs(np.abs(b[S] - rS).mean(1) - OBS6) < T.EPS; r, S = r[ok], S[ok]
subidos = np.vstack([T.SUB_OBS, b])
malla = [(L, G) for L in np.arange(0.185, 0.2176, 0.0025) for G in (0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15)]
cand = np.stack([L * T.g(f019, G)[0] for L, G in malla])
todo = np.vstack([subidos, cand]); NS = len(subidos)
A = np.arange(len(r)) % 2 == 0; rA = r[A]; idx_B = np.flatnonzero(~A)
rng = np.random.default_rng(0); prueba = rng.choice(idx_B, 600, replace=False)
K = 150
g_hoy, g_new = [], []
for j in prueba:
    pubj = np.zeros(20, bool); pubj[S[j]] = True
    d = np.abs(rA[:, pubj] - r[j, pubj]).mean(1)
    vec = rA[np.argsort(d)[:K]]                                    # posterior aprox. dado r[S] exacto
    err = np.abs(todo[:, None, ~pubj] - vec[None, :, ~pubj]).mean(2)  # candidatos × vecinos (14 privados)
    terna = [2, 3, 4]
    for _ in range(2):                                             # hasta 2 envíos nuevos
        base = err[terna].min(0).mean(); mejor = (base, None, None)
        for q in range(3):
            otros = [t for i, t in enumerate(terna) if i != q]
            m = np.minimum(err[otros].min(0)[None, :], err[NS:]).mean(1)
            c = int(np.argmin(m))
            if m[c] < mejor[0]: mejor = (m[c], q, NS + c)
        if mejor[1] is None: break
        terna[mejor[1]] = mejor[2]
    real = np.abs(todo[:, ~pubj] - r[j, ~pubj]).mean(1)
    g_hoy.append(real[[2, 3, 4]].min()); g_new.append(real[terna].min())
g_hoy, g_new = np.array(g_hoy), np.array(g_new); d = g_hoy - g_new
print(f"terna hoy {g_hoy.mean():.5f} · con sondeo (cota: r públicos exactos, 2 envíos nuevos) "
      f"{g_new.mean():.5f} · "
      f"ganancia {d.mean():+.5f} ± {d.std()/np.sqrt(d.size):.5f} · "
      f"gana en {np.mean(d > 0):.0%}, pierde en {np.mean(d < 0):.0%}")
