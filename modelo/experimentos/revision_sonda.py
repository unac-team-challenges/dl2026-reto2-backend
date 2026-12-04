"""Revisión R24 (1/2): ¿se puede saber qué 6 perfiles son públicos con pocos envíos?

Diseño: sobre envio-06 se suben grupos de perfiles perturbados hacia arriba con pesos D distintos. Si D supera el
residuo, el cambio del MAE público es (1/6) Σ_{k ∈ S ∩ G} (D_k + 2·min(e_k, 0)), y la suma se decodifica.
Se simula con los sorteos del ABC que aciertan las 6 observaciones públicas.

Uso: scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_sonda.py   (~1 min)
"""
import sys, itertools; sys.path.insert(0, "modelo/experimentos")
import numpy as np, revision_cartera as RC, revision_trio as T
b = T._leer("envios/envio-06.csv"); OBS6 = 0.008674
posts = RC.cargar()
r = np.concatenate([p["r"] for p in posts.values()]); S = np.concatenate([p["S"] for p in posts.values()])
rS = np.take_along_axis(r, S, 1)
ok = np.abs(np.abs(b[S] - rS).mean(1) - OBS6) < T.EPS; r, S = r[ok], S[ok]
e = b[None, :] - r
print("draws", len(r), "· |e| p50/p95/p99/max", np.round(np.quantile(np.abs(e), [.5, .95, .99, 1]), 4))
pub = np.zeros_like(r, bool); np.put_along_axis(pub, S, True, 1)
orden = np.argsort(-b)                              # perfiles de mayor a menor tasa
def simular(D, por, umin):
    grupos = [orden[i:i + por] for i in range(0, 20, por)]
    acierto = unico = 0
    for j in range(len(r)):
        cands = []
        for g in grupos:
            d = np.zeros(20); d[g] = D[:len(g)]
            m = np.round(np.abs(b + d - r[j])[pub[j]].mean(), 6)
            m0 = np.round(np.abs(b - r[j])[pub[j]].mean(), 6)
            y = 6 * (m - m0)
            ok_g = [A for n in range(len(g) + 1) for A in itertools.combinations(range(len(g)), n)
                    if sum(D[a] for a in A) + umin * len(A) - 1e-5 <= y <= sum(D[a] for a in A) + 1e-5]
            cands.append([[g[a] for a in A] for A in ok_g])
        sols = [sum(c, []) for c in itertools.product(*cands) if sum(len(x) for x in c) == 6]
        unico += len(sols) == 1
        acierto += len(sols) == 1 and set(sols[0]) == set(np.flatnonzero(pub[j]))
    return len(grupos), unico / len(r), acierto / len(r)
for D, por in (((0.1, 0.3, 0.7), 3), ((0.12, 0.3, 0.65), 3), ((0.1, 0.4), 2), ((0.1, 0.25, 0.45, 0.7), 4)):
    for umin in (-0.08,):
        print(D, por, "umin", umin, "→ envíos, P(único), P(correcto):", simular(np.array(D), por, umin))
