"""Revisión R23: ¿el puntaje público de envio-06 (0.008674) cambia la terna de finales?

Agrega la 6.ª observación a los sorteos aceptados de la ficha 600 (rechazo con el mismo EPS del ABC) y rehace las
ternas con los 6 envíos (se elige en A, se mide en B).

Uso: scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_obs6.py   (segundos)
Requiere las cachés de R03 y de la ficha 600 (fin_verdad_*.npz en el worktree del investigador).
"""
import sys, itertools; sys.path.insert(0, "modelo/experimentos")
import numpy as np, revision_cartera as RC, revision_trio as T
e6 = T._leer("envios/envio-06.csv"); OBS6 = 0.008674
subs = np.vstack([T.SUB_OBS, e6]); nom = ["01", "02", "03", "04", "05", "06"]
posts = RC.cargar()
for etiqueta, vs in (("verdad 019", ["019"]), ("3 verdades", ["019", "v1", "mezcla"])):
    r = np.concatenate([posts[v]["r"] for v in vs]); S = np.concatenate([posts[v]["S"] for v in vs])
    T_ = np.concatenate([posts[v]["T"] for v in vs])
    rS = np.take_along_axis(r, S, 1)
    ok = np.abs(np.abs(e6[S] - rS).mean(1) - OBS6) < T.EPS
    r, S, T_ = r[ok], S[ok], T_[ok]
    ms = T.mae_priv({"r": r, "S": S}, subs)
    A = np.arange(len(r)) % 2 == 0; B = ~A
    q = " / ".join(f"{v:.4f}" for v in np.quantile(T_, [.05, .5, .95]))
    print(f"\n{etiqueta}: aceptados {ok.sum()} de {ok.size} · T {q}")
    print("  solo (B):", {n: round(float(ms[B, i].mean()), 5) for i, n in enumerate(nom)})
    t = sorted((ms[A][:, list(c)].min(1).mean(), ms[B][:, list(c)].min(1).mean(), c)
               for c in itertools.combinations(range(6), 3))
    for a, b, c in t[:5]:
        print(f"  {'+'.join(nom[i] for i in c)}: A {a:.5f} · B {b:.5f}")
    ref = next(x for x in t if x[2] == (2, 3, 4))
    print(f"  03+04+05: puesto {t.index(ref)+1} de {len(t)} · B {ref[1]:.5f} · elegida en A, en B: {t[0][1]:.5f}")
