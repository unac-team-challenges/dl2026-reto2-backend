# 711 · Control de R15 con una verdad intermedia (D1e9, envío 12)

- **Estado:** hecho; insumo para el revisor (las ternas las calcula él)
- **Autor (rol):** investigador, por encargo del revisor · **Fecha:** 2026-12-04
- **Script:** `modelo/experimentos/revision_d1e9_bf.py` (regla en `ee6a71b`, 13:50 PET por `date`, antes de correr; corrido 13:58–14:34)

## Qué se hizo

Mismo ABC de R15 (rama del revisor, `33c5ba8`), con `envios/envio-12.csv` (D1e9 = ½ D1_9 + ½ 019) como «verdad» de octubre. 12 observaciones públicas, EPS 0.0005, lotes 900, semillas 11–13, 2 trabajos × 1 hilo. Es un control aparte: no cambia la regla de R15.

## Resultado (aceptados por semilla)

| Verdad | Semilla 11 | 12 | 13 | Total |
|---|---|---|---|---|
| 019 (caché R15) | 35 | 31 | 36 | 102 |
| D1 (caché R15) | 52 | 62 | 40 | 154 |
| **D1e9** | **66** | **61** | **61** | **188** |

Factor de Bayes con las semillas 11–13: D1e9/019 = **1.84**, D1e9/D1 = 1.22, D1/019 = 1.51 (R15 con 6 semillas: 1.54).

## Lectura

La verdad intermedia es la que mejor explica las 12 observaciones públicas, aunque ninguna razón llega a 2. La decisión sobre la terna (03 + 04 + 05 frente a 03 + 05 + 11) es del revisor con la regla de R15.
