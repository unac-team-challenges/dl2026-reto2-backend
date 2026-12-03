# 010 · Posterior del nivel de octubre (ABC) y valor de más envíos de nivel

- **Estado:** microtest OK (como decisión: **no gastar más envíos en el nivel**)
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/nivel_abc.py [tau]` (~20 s, 1 hilo). Sustituye la simulación de 002 con un modelo generativo completo.

## Hipótesis

La ficha 002 simuló octubre con la forma de agosto sin ruido de forma. Un ABC con azar binomial por perfil (n = clientes de prueba), error de forma τ y 6 perfiles públicos al azar da un posterior honesto de T. También dice cuánto ganaría un tercer envío de nivel.

## Resultado

| | τ fijo 0.035 | τ inferido (U(0, 0.12)) |
|---|---|---|
| T: p05 / mediana / p95 | 0.192 / 0.1997 / 0.208 | 0.190 / 0.1998 / 0.210 |
| τ posterior (mediana) | — | 0.051 (p05 0.010, p95 0.105) |
| Mejor L único | 0.200 | 0.200 |
| MAE privado esperado con 0.200 | 0.0094 | 0.0127 |
| Ganancia de un envío extra de nivel (L3 entre 0.195 y 0.22) | ≤ +0.0001 | ≤ +0.0001 |

## Decisión

- **0.200 confirmado** como nivel único óptimo.
- **No subir más envíos de nivel:** valen ≤ 0.0001.
- **Corrección a 002:** el MAE privado esperado no es ~0.0063 sino ~0.009–0.013. El MAE público 0.0089 indica que octubre tiene un error de forma tipo junio (τ ≈ 0.05), no tipo mayo o agosto.
