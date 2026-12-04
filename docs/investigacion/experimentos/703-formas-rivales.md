# 703 · `mae_nivel_real` de las formas que podrían usar los rivales

- **Estado:** hallazgo (insumo para el ABC del revisor)
- **Autor (rol):** investigador, por encargo del revisor · **Fecha:** 2026-12-04
- **Rama / PR:** `exp/score-viernes` (local)
- **Script:** `modelo/experimentos/formas_rivales.py` (sin entrenar: `rev019.npz` con 9 semillas; julio desde `lag_perfil_jul.npz`, 3 semillas, ficha 702)

## Resultado (Δ frente a 019; negativo = mejor)

| Forma | lomo_may | lomo_jun | lomo_ago | adel_ago_hueco | julio | Δ medio sin julio |
|---|---|---|---|---|---|---|
| 019 (`mae_nivel_real`) | 0.00455 | 0.00972 | 0.00530 | 0.00655 | 0.01360 | — |
| `lgbm_sin_jul` (LightGBM solo, sin julio) | +0.00047 | +0.00023 | +0.00072 | −0.00053 | −0.00033 | +0.00022 |
| v1 | +0.00036 | +0.00079 | +0.00077 | +0.00026 | +0.00006 | +0.00055 |
| `lgbm_todos` (LightGBM con julio) | +0.00014 | +0.00171 | +0.00098 | −0.00053 | −0.00033 | +0.00058 |
| `hist_todos` | +0.00181 | −0.00007 | +0.00100 | +0.00142 | +0.00070 | +0.00104 |
| `hist_sin_jul` | +0.00337 | −0.00032 | +0.00267 | +0.00142 | +0.00070 | +0.00179 |
| `hist_ult` (equivale a `hist_ago`) | +0.00332 | +0.00026 | +0.00531 | +0.00406 | −0.00078 | +0.00324 |

Notas:

- **`hist_ult`** es la tasa del último mes fuente que no es julio: agosto en lomo_may y en julio, junio en lomo_ago y en adel_ago_hueco.
- **Sin julio en la fuente**, en adel_ago_hueco y en julio, `lgbm_todos` = `lgbm_sin_jul` y `hist_todos` = `hist_sin_jul`.
- **`lgbm_solo_ago` no está en ningún banco.** No se entrenó.

## Lectura

- Ninguna forma de los rivales le gana a 019 en promedio. La más cercana, LightGBM solo sin julio, queda a +0.00022.
- LightGBM solo le gana a 019 en adel_ago_hueco (−0.00053) y en julio (−0.00033). Es el mismo patrón de F33 en la ficha 400: 019 pierde cuando la parte histórica arrastra un mes atípico.
- Las formas históricas solo ganan en junio (−0.00007 / −0.00032), el mes "tipo contraste" (hallazgo 9).
