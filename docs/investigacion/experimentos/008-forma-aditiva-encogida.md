# 008 · Forma histórica suavizada (fila + columna en logit, interacción encogida)

- **Estado:** descartada (2 dic, microtest)
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/microtests_forma.py` (`forma_hist_aditiva`)

## Hipótesis

La forma histórica es ruidosa por perfil. Un modelo logit aditivo (efecto de fila de `AVANCE_CUO_TOT` + columna de `SOW_ENT`) con la interacción encogida por n/(n+λ) (estimación de áreas pequeñas) bajaría ese ruido.

## Resultado (`mae_nivel_real`, promedio may/jun/ago; v1 = 0.00716)

| Variante | Con LightGBM 50/50 | Sola |
|---|---|---|
| Aditiva sin interacción | 0.00803 | 0.01022 |
| λ = 2 000 | 0.00715 | 0.00737 |
| λ = 10 000 | 0.00743 | 0.00819 |
| λ = 30 000 | 0.00771 | 0.00917 |

## Decisión

Descartada. La interacción fila × columna es real: cuanto más se encoge, peor. Con λ pequeño empata con v1 (ruido).
