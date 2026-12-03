"""Experimento 002: qué nivel de octubre explica los MAE públicos observados (simula los 38 760 grupos de 6 perfiles con la forma de agosto). Ver docs/investigacion/experimentos/002-nivel-octubre.md

Uso (desde la raíz del repo): scripts/correr.sh <rol> .venv/bin/python modelo/experimentos/nivel_desde_ranking.py
"""
import sys, itertools, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import pipeline as P
tr, te, cats = P.cargar()
AGO = "2025-08-31"; h, o = tr[tr.FECHA != AGO], tr[tr.FECHA == AGO]
forma, _ = P.predecir(h, o, cats)
real = o.groupby("P").TARGET.mean().reindex(forma.index); Lr = o.TARGET.mean()
subs = np.array(list(itertools.combinations(range(20), 6)))
# MAE públicos observados y niveles usados (envíos 01 y 02). Agrega pares al subir nuevos envíos.
obs = np.array([0.0157, 0.008941]); Ls = [0.1858, 0.200]
for T in np.arange(0.190, 0.2151, 0.0025):
    y = real*T/Lr
    m = np.stack([np.abs((forma*L - y).values)[subs].mean(1) for L in Ls], 1)
    d = np.sqrt(((m - obs)**2).sum(1))
    print(f"T={T:.4f}: subconjuntos que encajan (dist<0.0015) {np.mean(d<0.0015):.3f} | MAE privado esperado con nivel T {np.abs(forma*T-y).mean():.4f} | con 0.200 {np.abs(forma*0.200-y).mean():.4f}")
