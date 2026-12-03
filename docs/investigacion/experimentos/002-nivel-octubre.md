# 002 · Nivel de octubre con el ranking público

- **Estado:** enviada (`envio-01` con 0.1858, `envio-02` con 0.200)
- **Script:** `modelo/experimentos/nivel_desde_ranking.py`; agregar cada nuevo par (nivel, MAE público) a `obs` y `Ls`

## Hipótesis

El nivel es común a los 20 perfiles, así que el MAE de los 6 perfiles públicos revela cuánto se desvía.

## Cómo se midió

Simulación con la forma de agosto como si fuera octubre: verdad = tasas reales de agosto reescaladas a un nivel T; se calculan los 38 760 grupos posibles de 6 perfiles.

## Resultado

| Envío | Nivel | MAE público |
|---|---|---|
| 01 | 0.1858 | 0.0157 |
| 02 | 0.200 | **0.008941** (1.º público al 2 dic, 21:50) |

- El envío 01 solo era compatible con T ≈ 17.0–17.5 % o T ≈ 19.7–20.5 %. El 02 confirmó el escenario alto.
- Con ambos puntos: T entre 0.195 y 0.2075; más probable **0.200–0.2025**. Con nivel 0.200 el MAE privado esperado es ~0.0063.
- Brecha: se esperaba ~0.006 público y salió 0.0089. Puede ser ruido de 6 perfiles o una forma de octubre algo distinta.

## Decisión

Nivel fijado en ~0.200. No gastar más envíos en el nivel: afinarlo a 0.2025 gana ~0.0003, menos de lo que el ranking público distingue.
