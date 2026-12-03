# 004 · Más semillas en LightGBM

- **Estado:** descartada (2 dic, microtest)
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/microtests_forma.py` (usa el caché de `cache_oof.py`, 6 semillas)

## Hipótesis

Promediar más semillas reduce la varianza de la forma LightGBM.

## Resultado (`mae_nivel_real`, bootstrap pareado de clientes, 400 réplicas)

| | Mayo | Junio | Agosto | Promedio | vs v1 |
|---|---|---|---|---|---|
| v1 (3 semillas) | 0.00489 | 0.01053 | 0.00606 | 0.00716 | — |
| 1 semilla | 0.00494 | 0.01046 | 0.00611 | 0.00717 | +0.00001 |
| 6 semillas | 0.00491 | 0.01052 | 0.00606 | 0.00716 | 0.00000 |

La dispersión entre semillas de la forma, llevada a tasa, es ~0.0005 por perfil; con 3 semillas ya queda ~0.0003 y se diluye en la mezcla 50/50.

## Decisión

Descartada. Ir a 10 semillas no cambia nada medible (curva de semillas saturada, igual que en TheTigers `18` §4).
