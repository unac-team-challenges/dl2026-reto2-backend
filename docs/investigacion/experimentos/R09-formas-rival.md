# R09 · Brecha con la tabla pública: formas tipo rival como verdad de octubre

- **Estado:** cerrada · ninguna forma cumple la regla; la terna 03 + 04 + 05 no cambia y no se gastan envíos
- **Autor (rol):** revisor · **Fecha:** 2026-12-04
- **Scripts:** `modelo/experimentos/revision_rivales.py` (formas, ~2 min) y `revision_rivales_bf.py <forma> <semilla>` (ABC, ~5 min por trabajo; cachés `datos/cache/rev_bf_*.npz`)

## Regla fijada antes de ver los factores de Bayes (vie 04 dic 2026 11:52:59 -05, hora de `date`)

Se escribió en este archivo con el ABC ya lanzado y antes de leer su primer resultado (12:00). Se commiteó después, con el resultado.

1. Cada forma tipo rival (`lgbm_todos`, `lgbm_sin_jul`, `lgbm_solo_ago`, `hist_ago`, `hist_sin_jul`, `hist_todos`) entra al ABC de R25 como «verdad» de octubre, con las 9 observaciones públicas, 4 semillas × 300 lotes, igual que 019.
2. Una forma se propone como envío de prueba (nivel 0.200, γ 1.00, predicción registrada antes de subir) solo si su factor de Bayes frente a 019 es **≥ 2**.
3. Entra a la terna, reemplazando la final con menor P(mejor), solo si con la observación nueva la terna con ella gana **≥ 0.0001** en la mitad B (regla 2 de R25).
4. Si ninguna llega a 2, la terna 03 + 04 + 05 no cambia y no se gastan envíos.

**Enmienda (12:10:46, antes de ver los resultados de las `hist_*`):** la laptop llegó a 100 °C con la tapa cerrada. Las 3 formas `hist_*` se corren con 2 semillas (no 4), porque la 703 ya las da peores en local (+0.00104 a +0.00324). Su factor de Bayes se compara contra 019 con las semillas 1–2. Las formas `lgbm_*` siguen con 4.

## Por qué se hizo

Tabla pública del 4 dic, 11:45: 11 equipos; nosotros 7.º (0.008674). Con el posterior de R03 y la forma 019, ni afinando nivel y γ a la perfección se alcanza a los primeros: P(≤ 0.006087) = 0.00, P(≤ 0.006617) = 0.00, P(≤ 0.007169) = 0.03 (`revision_cartera.lider`). Los tres primeros llevan 14, 12 y 10 envíos. Pregunta: ¿una forma como la que usaría un rival explica mejor nuestras 9 observaciones públicas?

## Formas (septiembre → octubre, nivel 0.200) y validación local (ficha 703)

| Forma | Qué es | Cota top 6 \|Δ\| frente a 06 | Δ `mae_nivel_real` local frente a 019 (703) |
|---|---|---|---|
| `lgbm_todos` | LightGBM con julio, promedio crudo por perfil | 0.0044 | +0.00058 |
| `lgbm_sin_jul` | LightGBM sin julio, sin la histórica | 0.0031 | +0.00022 |
| `lgbm_solo_ago` | LightGBM solo con agosto | 0.0064 | no está en los bancos |
| `hist_ago` | Tasa de agosto por perfil | 0.0105 | +0.00324 |
| `hist_sin_jul` | Media de mayo, junio y agosto | 0.0048 | +0.00179 |
| `hist_todos` | Media de los 4 meses | 0.0055 | +0.00104 |

## Resultado: factor de Bayes frente a 019 (9 observaciones públicas)

| Forma | Aceptados | Factor de Bayes | ¿≥ 2? |
|---|---|---|---|
| 019 | 219 (4 sem.) / 103 (sem. 1–2) | 1.00 | — |
| `lgbm_sin_jul` | 206 | 0.94 | No |
| `lgbm_solo_ago` | 186 | 0.85 | No |
| `lgbm_todos` | 164 | 0.75 | No |
| `hist_sin_jul` | 100 (sem. 1–2) | 0.97 | No |
| `hist_ago` | 88 (sem. 1–2) | 0.85 | No |
| `hist_todos` | 84 (sem. 1–2) | 0.82 | No |

Familias de otro código abierto (investigador, ficha 705): CatBoost Δ medio +0.00021 (agosto +0.00069), mezcla con 019 +0.00010. No pasan.

## Lectura

1. **Nuestras 9 observaciones públicas no favorecen ninguna forma alternativa.** La brecha con los 3 primeros no se explica por una forma estándar mejor; lo más compatible es sondeo de perfiles públicos o suerte en 6 perfiles, que no se traslada a los 14 privados (R24).
2. **Validación local y público coinciden:** 019 es la mejor de las 7 en los dos criterios.
3. **Clasificación:** pasan 10 de 11 en el privado. Kaggle muestra 4 equipos de 1 integrante, y las bases piden 2 a 4. El riesgo propio está en cumplir las bases, no en el MAE.

## Decisión

Regla 4: la terna 03 + 04 + 05 no cambia. No se sube nada por esta ficha.
