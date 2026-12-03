"""R17 · ¿Cuánto vale conocer la tasa real de los 6 perfiles públicos? Cota de lo que el ranking público puede enseñar.

En cada mes de validación (mayo, junio, agosto: pliegues LOMO de rev019.npz; julio: lomo_jul de rev_junio_julio.npz,
forma 019 con el trío de semillas 0-2) se recorren los C(20, 6) = 38 760 subconjuntos S de perfiles "públicos". Con la
tasa real de los perfiles de S se ajusta una corrección de la forma 019, y se mide el MAE en los 14 perfiles restantes
("privados"). Todas las reglas están fijadas antes de mirar el resultado: nada se elige por pliegue.

Escenarios (p_k = predicción del perfil k; f = forma 019; L = nivel real del mes):
  oraculo_nivel   f·L                                     (nivel exacto; ningún dato público)
  nivel_ruido     f·L·(1+e), e ~ N(0, 0.023)               (lo que sabemos hoy: sd del posterior de T / 0.20)
  S_nivel         f·T̂, T̂ = Σ_S N·y / Σ_S N·f             (nivel ajustado solo con los 6 públicos)
  S_nivel_gamma   T̂·f^γ̂ / media_N(f^γ̂), γ̂ por mínimos cuadrados en log sobre S (pesos N), recortado a [0.7, 1.3]
  S_nivel_kappa   columna 100 × κ̂ (κ̂ = ratio en S si S tiene columna 100; si no, 1) y nivel con el resto de S
  terna_hoy       mejor de 3 en privado: (0, γ 0.90), (−2.5 %, γ 1.05), (+2.5 %, γ 1.00) sobre el nivel de hoy
  S_terna_kappa   mejor de 3 en privado con T̂ y κ̂ de S: κ̂ × (0.95, 1, 1.05)
  terna_nivel_exacto   γ (0.90, 1.05, 1.00) con el nivel real: techo de un método de nivel desde los datos
  terna_nivel_mitad_sd terna de hoy con la mitad de incertidumbre de nivel (sd 1.15 %, desplazamientos ±1.25 %)
  sondeo_c100     columna 100 con la tasa real de sus perfiles públicos (si hay); el resto, como nivel_ruido
  oraculo_nivel_kappa  nivel y κ reales del mes (techo de S_nivel_kappa)
  S_fila_col      S_nivel × exp(a_fila + b_col): a y b = media del log-residuo de S en esa fila / columna,
                  encogidas n/(n+2) (n = perfiles de S en esa fila o columna)

Uso: .venv/bin/python modelo/experimentos/revision_publico.py   (segundos; solo lee la caché del revisor)
Salida: tabla en pantalla y datos/cache/rev_publico.csv.
"""
import sys
from itertools import combinations
from pathlib import Path
from typing import cast

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revision_019 as R  # noqa: E402

CACHE = Path(R.P.DATOS) / "cache"
FILA = np.repeat(np.arange(4), 5)   # P01-P05 fila 0 … P16-P20 fila 3 (AVANCE_CUO_TOT)
COL = np.tile(np.arange(5), 4)      # columna 4 = SOW_ENT 100 %
C100 = COL == 4
SD_NIVEL = 0.023


def mes(C, clave):
    f = 0.5 * R.formas(C, clave, True, range(3))[0] + 0.5 * R.formas(C, clave, True, range(3))[2]
    y, P = C[clave + "|y"], C[clave + "|P"]
    N = np.array([(P == p).sum() for p in R.PERF], float)
    real = np.array([y[P == p].mean() for p in R.PERF])
    return f, real, N, y.mean()


def escenarios(f, real, N, L, S):
    """S: matriz booleana (nS, 20) de perfiles públicos. Devuelve {escenario: MAE en privados (nS,)}."""
    priv = ~S
    mae = lambda p: (np.abs(p - real) * priv).sum(1) / priv.sum(1)  # noqa: E731
    w = S * N
    T = (w * real).sum(1) / (w * f).sum(1)
    out = {"oraculo_nivel": mae(np.broadcast_to(f * L, S.shape)), "S_nivel": mae(T[:, None] * f)}
    e = np.random.default_rng(0).normal(0, SD_NIVEL, (2000, 1))
    out["nivel_ruido"] = priv @ np.abs(f * L * (1 + e) - real).mean(0) / priv.sum(1)  # la media sobre e es lineal
    # γ = pendiente de log(real) sobre log f en S (pesos N): con f^γ, log real = γ·log f + c
    lf = np.log(f)
    lfc = lf - (w * lf).sum(1, keepdims=True) / w.sum(1, keepdims=True)
    lr = np.log(real)[None, :] - np.log(T)[:, None]
    g = (w * lfc * lr).sum(1) / (w * lfc**2).sum(1)
    g = np.clip(g, 0.7, 1.3)
    fg = f[None, :] ** g[:, None]
    fg = fg / ((N * fg).sum(1) / N.sum())[:, None]
    Tg = (w * real).sum(1) / (w * fg).sum(1)
    out["S_nivel_gamma"] = mae(Tg[:, None] * fg)
    # κ: multiplicador de la columna 100
    wr, w1 = w * ~C100, w * C100
    Tk = (wr * real).sum(1) / np.maximum((wr * f).sum(1), 1e-12)
    Tk = np.where(wr.sum(1) > 0, Tk, T)
    k = np.where(w1.sum(1) > 0, (w1 * real).sum(1) / np.maximum((w1 * f).sum(1), 1e-12) / Tk, 1.0)
    out["S_nivel_kappa"] = mae(Tk[:, None] * f * np.where(C100, k[:, None], 1.0))
    # lo que darían sondeos solo de la columna 100: tasa real de las públicas de esa columna; el resto, nivel de hoy
    n1 = (w * C100).sum(1)
    c100 = np.where(n1 > 0, (w * C100 * real).sum(1) / np.maximum((w * C100 * f).sum(1), 1e-12), np.nan)
    err = np.abs(f * L * (1 + e) - real)                                           # (2000, 20), nivel de hoy
    err_c = np.abs(c100[:, None] * f - real)                                       # (nS, 20)
    priv_r, priv_c = priv & ~C100, priv & C100
    sin = n1 == 0
    out["sondeo_c100"] = (priv_r @ err.mean(0) + np.where(sin, priv_c @ err.mean(0),
                                                          np.nan_to_num((err_c * priv_c).sum(1)))) / priv.sum(1)
    # terna de hoy: mejor de 3 en privado, (Δnivel, γ) = (0, 0.90), (−2.5 %, 1.05), (+2.5 %, 1.00) alrededor del nivel de hoy
    ternas = []
    for o, gam in ((0.0, 0.90), (-0.025, 1.05), (0.025, 1.00)):
        fg1 = f**gam / ((N * f**gam).sum() / N.sum())
        ternas.append(np.abs(fg1 * L * (1 + e[:200]) * (1 + o) - real))           # (200, 20)
    m3 = np.stack([(priv @ t.T) / priv.sum(1)[:, None] for t in ternas])          # (3, nS, 200)
    out["terna_hoy"] = m3.min(0).mean(1)
    # techo de la ficha 200 (nivel desde los datos): la misma cobertura de γ, pero con el nivel exacto
    out["terna_nivel_exacto"] = np.min([mae(np.broadcast_to(f**gam / ((N * f**gam).sum() / N.sum()) * L, S.shape))
                                        for gam in (0.90, 1.05, 1.00)], 0)
    sd = 0.0115  # la mitad de la incertidumbre de hoy sobre el nivel
    m3b = np.stack([(priv @ np.abs(f**gam / ((N * f**gam).sum() / N.sum()) * L * (1 + e[:200] * sd / SD_NIVEL)
                                   * (1 + o / 2) - real).T) / priv.sum(1)[:, None]
                    for o, gam in ((0.0, 0.90), (-0.025, 1.05), (0.025, 1.00))])
    out["terna_nivel_mitad_sd"] = m3b.min(0).mean(1)
    # terna con lo que darían los 6 públicos: (T̂, κ̂·0.95), (T̂, κ̂), (T̂, κ̂·1.05), mejor de 3 en privado
    out["S_terna_kappa"] = np.min([mae(Tk[:, None] * f * np.where(C100, (k * c)[:, None], 1.0))
                                   for c in (0.95, 1.0, 1.05)], 0)
    # techo: nivel y κ reales del mes (todos los perfiles)
    Lr = (N * real * ~C100).sum() / (N * f * ~C100).sum()
    kr = (N * real * C100).sum() / (N * f * C100).sum() / Lr
    out["oraculo_nivel_kappa"] = mae(np.broadcast_to(Lr * f * np.where(C100, kr, 1.0), S.shape))
    # fila + columna encogidas
    res = np.where(S, np.log(real)[None, :] - np.log(T[:, None] * f), 0.0)
    adj = np.zeros(S.shape)
    for grupo in (FILA, COL):
        for v in np.unique(grupo):
            m = grupo == v
            n = S[:, m].sum(1)
            media = np.where(n > 0, res[:, m].sum(1) / np.maximum(n, 1), 0.0)
            adj[:, m] += (media * n / (n + 2))[:, None]
    out["S_fila_col"] = mae(T[:, None] * f * np.exp(adj))
    return out


def main():
    S = np.zeros((38760, 20), bool)
    for i, c in enumerate(combinations(range(20), 6)):
        S[i, list(c)] = True
    assert S.sum(1).min() == 6 and len(S) == 38760
    C1, C2 = np.load(CACHE / "rev019.npz"), np.load(CACHE / "rev_junio_julio.npz")
    filas = []
    for nombre, C, clave in (("mayo", C1, "lomo_may"), ("junio", C1, "lomo_jun"), ("julio", C2, "lomo_jul"),
                             ("agosto", C1, "lomo_ago")):
        f, real, N, L = mes(C, clave)
        print(f"{nombre}: media ponderada de la forma 019 = {(N * f).sum() / N.sum():.4f}, L = {L:.4f}")
        out = escenarios(f, real, N, L, S)
        base = out["nivel_ruido"]
        n100 = S[:, C100].sum(1)
        for n in range(5):
            m = n100 == n
            print(f"  {nombre}: {n} perfiles de la columna 100 en S ({m.mean():.1%} de los S): "
                  f"Δ kappa {(out['S_nivel_kappa'][m] - base[m]).mean():+.5f}, Δ nivel {(out['S_nivel'][m] - base[m]).mean():+.5f}")
        for esc, v in out.items():
            filas.append(dict(mes=nombre, escenario=esc, mae14=v.mean(), p10=np.quantile(v, 0.1),
                              p90=np.quantile(v, 0.9), delta_vs_hoy=v.mean() - base.mean(),
                              gana_vs_hoy=(v < base).mean()))
    r = pd.DataFrame(filas)
    r.to_csv(CACHE / "rev_publico.csv", index=False)
    print(r.round(5).to_string(index=False))
    print("\nMedia de los 4 meses:")
    media = cast(pd.DataFrame, r.groupby("escenario")[["mae14", "delta_vs_hoy", "gana_vs_hoy"]].mean())
    print(media.sort_values("mae14").round(5))


if __name__ == "__main__":
    main()
