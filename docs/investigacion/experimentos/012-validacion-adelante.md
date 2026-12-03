# 012 · Validación hacia adelante (segunda vara)

- **Estado:** microtest OK como herramienta. 007 (recencia) queda descartada.
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/validacion_adelante.py` (~40 s, 4 hilos)

## Hipótesis

Dejar un mes fuera entrena con meses futuros. TheTigers (`34` §2) vio que solo la vara "con hueco" predecía su ranking. Aquí se entrena solo con meses pasados.

## Resultado (`mae_nivel_real`, 3 semillas)

| Variante | {may}→jun | {may,jun}→ago (hueco) | {may–jul}→ago | Prom. | Δ vs v1 | Gana en |
|---|---|---|---|---|---|---|
| **v1 (w 0.5, hist)** | 0.01018 | 0.00678 | 0.00606 | **0.00767** | — | — |
| w 1 (solo LightGBM) | 0.01044 | 0.00595 | 0.00625 | 0.00755 | −0.00012 | 1/3 |
| w 0.5, hist sin julio | 0.01018 | 0.00678 | 0.00588 | 0.00761 | −0.00006 | 1/3 |
| w 0.5, hist con recencia 0.5^edad | 0.01018 | 0.00715 | 0.00631 | 0.00788 | +0.00021 | 0/3 |
| w 0 (solo hist) | 0.01012 | 0.00797 | 0.00630 | 0.00813 | +0.00046 | 1/3 |

## Decisión

- v1 se sostiene hacia adelante. Referencia nueva con esta vara: **0.00767**.
- Ninguna variante gana en ≥ 2 de 3 pliegues.
- **007 descartada:** la recencia empeora en todos los pliegues.
- Regla para ideas futuras: medir con las dos varas (`microtests_forma.py` y este script) y aceptar solo si ganan en las dos.
