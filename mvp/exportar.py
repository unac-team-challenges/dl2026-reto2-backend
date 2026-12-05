"""Módulo 1 del MVP (issue #46): escribe datos.json en el repo frontend (../frontend/public/datos.json), el contrato único que leen la web, el núcleo en
Rust y Tauri (docs/mvp/06-arquitectura.md).

Solo agregados por perfil: tasas de los envíos (envios/*.csv), clientes de prueba por perfil (mapa) y la tasa real por
perfil y mes de entrenamiento (historia). Ningún dato de un cliente individual, pero sí agregados de la competencia: por
eso datos.json queda fuera de git y no se publica (Vercel, .deb/AppImage) mientras D5 no se decida.

Escenarios: mvp/escenarios.py (el centro 06 por defecto, los mejores del privado y los 3 finales marcados),
con tasas(forma, nivel, γ) = nivel · forma^γ normalizada a media 1 ponderada por clientes, recortada a [0, 1]
(igual que pipeline.py enviar y mvp/generar.py).

Uso: .venv/bin/python mvp/exportar.py   (otra ruta de salida: DL_DATOS_JSON=/ruta/datos.json)
Autoprueba: reproduce cada envío desde el JSON escrito con error ≤ 1e-6 y falla si no.
"""
import hashlib
import json
import os
import subprocess
import sys

from pathlib import Path

import numpy as np
from escenarios import (ESCENARIOS, LINEA_BASE, MESES, POR_DEFECTO, PREDICCION, PRIVADO_DECIMO, PRIVADO_PRIMERO,
                        REGLA)
from generar import PERF, RAIZ, leer

import pandas as pd

SALIDA = Path(os.environ.get("DL_DATOS_JSON") or RAIZ.parent / "frontend/public/datos.json")
FILAS = ["< 25 %", "25–45 %", "45–65 %", "≥ 65 %"]  # perfil i está en la fila i // 5 y la columna i % 5
COLUMNAS = ["0–25 %", "25–50 %", "50–75 %", "75–<100 %", "100 %"]


def tasas(forma, clientes, nivel, gamma):
    x = np.asarray(forma) ** gamma
    return np.clip(nivel * x / np.average(x, weights=clientes), 0, 1)


def git(*args):
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def historia():
    """Tasa real por perfil y mes de entrenamiento (agregados, como `clientes`): alimenta el relieve 3D."""
    sys.path.insert(0, str(RAIZ))
    from modelo.pipeline import perfil
    tr = pd.read_csv(RAIZ / "datos/entrenamiento.csv", usecols=["FECHA", "TARGET", "AVANCE_CUO_TOT", "SOW_ENT"])
    tr["P"] = perfil(tr)
    m = tr.dropna(subset=["P"]).groupby(["FECHA", "P"]).TARGET.mean().unstack().reindex(columns=PERF)
    return {f[:7]: fila.round(6).tolist() for f, fila in m.iterrows()}


def datos():
    n = pd.read_csv(RAIZ / "datos/mapa_perfiles_reto2.csv").ID_PERFIL.value_counts().reindex(PERF)
    assert n.notna().all(), "faltan perfiles en el mapa"
    clientes = n.astype(int).tolist()
    formas = {}
    for k, (f, _, gamma, *_) in ESCENARIOS.items():
        if f not in formas and gamma == 1.00:
            t = leer(k).to_numpy()
            formas[f] = (t / np.average(t, weights=clientes)).round(8).tolist()
    procedencia = {}
    for k in ESCENARIOS:
        csv = RAIZ / f"envios/{k}.csv"
        procedencia[k] = {"md5": hashlib.md5(csv.read_bytes()).hexdigest(), "commit": git("rev-list", "-n1", k)}
    return {
        "version": 1,
        "perfiles": PERF,
        "matriz": {"filas": FILAS, "columnas": COLUMNAS},
        "clientes": clientes,
        "formas": formas,
        "escenarios": {k: {"forma": f, "nivel": nivel, "gamma": gamma, "nombre": d,
                           "mae_publico": pub, "mae_privado": priv, "final": fin}
                       for k, (f, nivel, gamma, d, pub, priv, fin) in ESCENARIOS.items()},
        "por_defecto": POR_DEFECTO,
        "kaggle": {"privado_primero": PRIVADO_PRIMERO, "privado_decimo": PRIVADO_DECIMO},
        "historia": historia(),
        "evidencia": {"capacidad": 0.25, "meses": {m: {"nivel": n, "modelo": a, "perfecto": b, "spearman": r}
                                                   for m, (n, a, b, r) in MESES.items()},
                      "prediccion": PREDICCION, "regla": REGLA, "linea_base": LINEA_BASE},
        "procedencia": procedencia,
    }


def comprobar(d):
    peor = 0.0
    for k, e in d["escenarios"].items():
        t = tasas(d["formas"][e["forma"]], d["clientes"], e["nivel"], e["gamma"])
        peor = max(peor, float(np.abs(t - leer(k).to_numpy()).max()))
    assert peor <= 1e-6, f"datos.json no reproduce los envíos: máx |Δ| {peor:.1e}"
    print(f"control: reproduce {', '.join(d['escenarios'])} (máx |Δ| {peor:.1e})")


if __name__ == "__main__":
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    SALIDA.write_text(json.dumps(datos(), ensure_ascii=False, indent=1), encoding="utf-8")
    comprobar(json.loads(SALIDA.read_text(encoding="utf-8")))
    print(f"escrito {SALIDA.relative_to(RAIZ)}")
