"""Revisión R27: ¿de dónde sale el MAE privado esperado y qué parte bajaría con más cómputo?

Descompone el E[MAE privado] de la terna 03 + 04 + 05 con los sorteos del ABC que aciertan las 6 primeras
observaciones públicas (verdad centrada en 019, v1 y mezcla; ficha 600 + envio-06):

  1. terna actual (03 + 04 + 05, la mejor de 3)
  2. oráculo de nivel y γ: un envío T · g(019, γ) con el T y el γ verdaderos del sorteo. Lo que queda es la deriva
     propia de cada perfil en octubre (τ) más el azar de octubre. Ningún modelo de clientes ve T ni γ (R18, 602).
  3. piso de azar: E|r − p| con p la tasa verdadera del perfil = √(p(1 − p) / N) · √(2/π) por perfil (la tasa real
     de octubre es una proporción de N clientes). No lo baja ningún modelo.

La parte que un modelo mejor (más cómputo) podría atacar es la forma: en los meses de validación, 019 queda a
0.0065 frente a un piso de 0.0058 (`mae_nivel_real`, hallazgo 7), así que el techo de cualquier forma es ≈ 0.0007, y lo
mejor medido en 280+ variantes fue −0.0003 sin pasar la selección anidada (fichas 014, 240, 400).

Uso: scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_techo.py   (segundos)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402
import revision_cartera as RC  # noqa: E402
import revision_trio as T  # noqa: E402


def main():
    e6 = T._leer("envios/envio-06.csv")
    f019 = R.variantes(dict(np.load(R.CACHE)), "envio", (0, 1, 2))["019"]
    posts = RC.cargar()
    post = {k: np.concatenate([p[k] for p in posts.values()]) for k in ("r", "S", "T", "gam", "tau")}
    rS = np.take_along_axis(post["r"], post["S"], 1)
    ok = np.abs(np.abs(e6[post["S"]] - rS).mean(1) - 0.008674) < T.EPS
    post = {k: v[ok] for k, v in post.items()}
    r, S = post["r"], post["S"]
    priv = np.ones_like(r, bool)
    np.put_along_axis(priv, S, False, 1)
    m14 = lambda s: (np.abs(s - r) * priv).sum(1) / 14  # noqa: E731
    terna = np.stack([m14(T.SUB_OBS[i]) for i in (2, 3, 4)], 1).min(1)
    oraculo = np.stack([post["T"][i] * T.g(f019, post["gam"][i])[0] for i in range(len(r))])
    o_ng = m14(oraculo)
    p = np.clip(r, 1e-6, 1)  # la tasa real aproxima a p para el piso (error de segundo orden)
    piso = (np.sqrt(p * (1 - p) / T.N[None, :]) * np.sqrt(2 / np.pi) * priv).sum(1) / 14
    print(f"sorteos {len(r)}")
    print(f"1. terna 03+04+05            E[MAE privado] {terna.mean():.5f}")
    print(f"2. oráculo de nivel y γ      {o_ng.mean():.5f}   (nivel y γ explican {terna.mean() - o_ng.mean():.5f})")
    print(f"3. piso de azar de octubre   {piso.mean():.5f}   (deriva τ + forma: {o_ng.mean() - piso.mean():.5f})")
    q = np.quantile(post["tau"], [.05, .5, .95])
    print(f"τ del posterior p05/med/p95 {q.round(3).tolist()}")
    alto = post["tau"] > np.median(post["tau"])
    print(f"oráculo de nivel y γ con τ bajo {o_ng[~alto].mean():.5f} · con τ alto {o_ng[alto].mean():.5f}")


if __name__ == "__main__":
    main()
