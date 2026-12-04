# 705 y 706 · CatBoost y XGBoost como familia de la forma 019, y la mezcla a tercios

- **Estado:** descartadas (705 en la criba; 706 con la regla del revisor)
- **Autor (rol):** investigador; la 706 por encargo del revisor · **Fecha:** 2026-12-04
- **Rama / PR:** `exp/score-viernes` (local)
- **Scripts:** `modelo/experimentos/familias705.py` (regla en el commit de las 11:57 PET) y `modelo/experimentos/mezcla706.py` (regla en `299d1b8`, 12:39 PET; ambas horas por `date`, antes de medir)

## Hipótesis

Todas las variantes de LightGBM y del posprocesado ya estaban medidas (bancos 014, 240, 400 y 604). Faltaba otra familia de árboles. CatBoost (categóricas nativas, boosting ordenado) y XGBoost tienen otro sesgo. Podrían ver mejor la composición dentro de cada perfil, o sumar diversidad a la mezcla.

## Cómo se midió

- **Receta:** la misma de 019 (0.5·fm + 0.5·comp, modelo entrenado sin julio), cambiando solo el clasificador. CatBoost: 600 iteraciones, lr 0.08, profundidad 6. XGBoost: 400 árboles, lr 0.05, profundidad 6, `hist` con categóricas.
- **Base:** 019 de LightGBM con las mismas semillas (`rev019.npz`).
- **Recorte por calor:** la CPU llegó a 100 °C a las 12:07 con la tapa cerrada. Por eso la criba quedó en los 3 pliegues lomo: CatBoost con semillas 0–2 y XGBoost con la semilla 0. Desde entonces corre el termostato `termostato-dl`, con 2 trabajos y 2 hilos.
- **Criba 705:** pasa a 9 semillas si Δ ≤ −0.0001.
- **Regla 706:** pasa si el Δ medio es ≤ −0.0001 y ningún pliegue empeora más de +0.0002.

## Resultado (Δ `mae_nivel_real` frente a 019; negativo = mejor)

| Variante | lomo_may | lomo_jun | lomo_ago | Δ medio | Decisión |
|---|---|---|---|---|---|
| `cb` (019 con CatBoost; semillas 0–2) | −0.00003 | −0.00003 | +0.00069 | +0.00021 | No pasa la criba |
| `mix_cb` (½ 019 + ½ `cb`) | −0.00001 | −0.00002 | +0.00032 | +0.00010 | No pasa la criba |
| `xgb` (019 con XGBoost; semilla 0) | +0.00008 | −0.00002 | +0.00036 | +0.00014 | No pasa la criba |
| `mix_xgb` | +0.00004 | −0.00001 | +0.00017 | +0.00007 | No pasa la criba |
| **706: ⅓ 019 + ⅓ `cb` + ⅓ `xgb`** | +0.00003 | +0.00000 | **+0.00029** | **+0.00011** | **No pasa** |

## Decisión y por qué

- **Descartadas.** Ninguna familia ni mezcla le gana a 019. Todas empeoran agosto, el mes más parecido a octubre por nivel: CatBoost en +0.00069 y XGBoost en +0.00036. En mayo y junio quedan dentro del ruido (±0.00008).
- **Lo aprendido:** la forma 019 no está limitada por la familia de árboles. Con la 703 y la R09 del revisor, se cierra la última dirección de forma con cómputo razonable.
- Se instalaron `catboost 1.2.10` y `xgboost 3.4.1` en el `.venv`, solo como agregados. Los finales 03, 04 y 05 se regeneran al bit (REPRODUCIDO, 0 avisos). `requirements.txt` no cambia.
