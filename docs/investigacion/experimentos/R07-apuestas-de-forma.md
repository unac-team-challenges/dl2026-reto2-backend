# R07 · Apuestas de forma en Kaggle (envíos 07–09): ninguna mejora y la terna no cambia

- **Estado:** decisión (3 dic, 21:56 PET) · la terna 03 + 04 + 05 sigue
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/28-apuestas-forma` · issue #28
- **Script:** `modelo/experimentos/revision_apuestas.py` (`generar`, `predecir`, `formas`, `guardar`, `juntar`)

## Por qué

El humano pidió apostar por cambios con un «tal vez» de mejorar y probarlos en Kaggle. Se tomaron las 3 variantes del banco 400 con mejor evidencia local. Ninguna había pasado R11, pero las 3 bajan julio. Van con el mismo nivel y γ que `envio-06` (0.200, γ 1.00), así que la diferencia de puntaje mide solo el cambio de forma, en los mismos 6 perfiles públicos.

## Cómo se generó y se controló

- **Pliegue «envío»:** el modelo E de la ficha 200 (LightGBM sin julio, 9 semillas, predice septiembre) con los 4 meses como fuente del residuo, igual que 019.
- **Control:** la 019 de este pliegue con las semillas 0–2 coincide con la forma de `envio-06` (máx |Δ| relativo 2e-09).
- Los CSV se reproducen con el mismo md5 al volver a correr `generar`. El validador da OK con `--nivel 0.200`.
- F33 quita **junio** (γ 0.876), el mes fuente con γ más lejos de 1 (mayo 0.992, julio 1.105, agosto 1.015).

## Resultado (predicción registrada antes de subir)

| Envío | Forma | Banco 400 (Δ5 · julio) | Público predicho p05 / mediana / p95 | **Público real** |
|---|---|---|---|---|
| 06 (referencia) | 019 | — | 0.0079 / 0.0087 / 0.0095 | 0.008674 |
| 07 | F33 sin junio | −0.00029 · −0.00106 | 0.0079 / 0.0088 / 0.0097 | **0.008851** |
| 08 | F52 columna 100 sin junio | −0.00013 · −0.00021 | 0.0082 / 0.0087 / 0.0092 | **0.008723** |
| 09 | F03 mediana | −0.00008 · −0.00143 | 0.0078 / 0.0087 / 0.0096 | **0.009056** |

Las 3 caen dentro de lo predicho y quedan peor que 06.

**Regla 2, fijada antes de subir.** Cada forma apostada se puso como verdad posible en el ABC, con las 9 observaciones públicas (6 semillas por verdad):

| Verdad | Sorteos aceptados | Factor de Bayes vs 019 |
|---|---|---|
| 019 | 304 | 1.00 |
| F33 | 285 | 0.94 |
| F52 | 271 | 0.89 |
| F03 | 238 | 0.78 |

Con todas las verdades juntas, **03 + 04 + 05 queda 1.ª de 84 ternas** posibles con los 9 envíos (B 0.01047). La siguiente es 04 + 05 + 09 (0.01056). La regla no se cumple: **la terna no cambia**.

## Lectura

1. El público prefiere 019 a las 3 apuestas, aunque poco (factores de Bayes 0.78–0.94). Es la misma dirección que el banco 400, donde ninguna pasó la selección anidada.
2. Con 4 envíos más, el ranking confirma lo predicho en los 4 (06–09). El modelo de octubre describe bien el público. Llegar a 0.0076 con nuestra forma, ajustando forma, nivel o γ, tenía menos del 5 % de probabilidad, y no ocurrió.
3. Cupo del día UTC 4 dic: 4 de 10 usados (06–09).
