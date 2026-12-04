# 709 y 710 · `LAG1` dentro de 019, y la proyección por filas y columnas del desvío de D1

- **Estado:** descartadas (la 710 tampoco es un «tal vez»); se entrega `D1col.csv` como apuesta
- **Autor (rol):** investigador; la 710 por encargo del revisor (él la llamó 709) · **Fecha:** 2026-12-04
- **Rama / PR:** `exp/score-viernes` (local)
- **Scripts:** `modelo/experimentos/lag019.py` (regla en `0145d8a`, 13:24 PET) y `modelo/experimentos/proy710.py` (regla en `3b72a4e`, 13:35 PET); horas por `date`, antes de medir

## 709 · `LAG1` y `ENLAZADO` dentro de la receta 019 completa

La 708 mostró que el dato del mes anterior aporta cuando se entrena con un solo mes. Aquí entra en 019 con varios meses (LightGBM sin julio, semillas 0–2; mayo con `LAG1` y `ENLAZADO` desconocidos).

| Variante | lomo_jun | lomo_ago | Decisión |
|---|---|---|---|
| Control (019 sin cambios, este código) | — | −0.00000 | Reproduce 019 |
| L1: + `LAG1` + `ENLAZADO` | −0.00022 | **+0.00110** | Descartada |
| L0: + `ENLAZADO` | −0.00001 | +0.00079 | Descartada |

Con varios meses, `LAG1` empeora agosto. Su relación con el TARGET cambia con el nivel del mes anterior: en agosto, `LAG1` es el TARGET de julio, el mes atípico. Es el mismo problema que la 064 encontró con v1.

## 710 · Proyección del desvío de D1 sobre 019

El desvío es δ = D1 / 019 − 1, como matriz de 4 filas (avance de cuotas) × 5 columnas (deuda en el banco). Se aplica a 019 como 019 × (1 + proyección).

| Forma | jun → ago | ago → jun | jul → ago (ref.) | Media de los normales | «Tal vez» |
|---|---|---|---|---|---|
| D1 entera | +0.00203 | −0.00000 | +0.00420 | +0.00102 | No |
| Columnas | +0.00183 | +0.00013 | +0.00126 | +0.00098 | No |
| **Columnas a la mitad** | +0.00076 | **−0.00036** | +0.00002 | +0.00020 | No |
| Filas | +0.00095 | +0.00069 | +0.00295 | +0.00082 | No |
| Filas + columnas | +0.00238 | +0.00014 | +0.00405 | +0.00126 | No |

- **Ninguna gana en los dos pares normales.** La mejor, columnas a la mitad, pierde en junio→agosto (+0.00076). El efecto por columna de D1 no aparece de forma estable fuera de muestra. Por eso esta validación no sube la probabilidad previa de «octubre tipo D1».
- **Proyección para septiembre** (columnas a la mitad, sobre 019 de 9 semillas): 0–25 % +1.42 %, 25–50 % +1.13 %, 50–75 % −1.02 %, **75–<100 % −2.65 %**, 100 % +0.89 %. Es la mitad del patrón que vio el revisor (la columna 75–<100 baja −5.3 %).
- **`D1col.csv`:** pasa `validar_envio.py`; queda a 0.00315 de `envio-06` y a 0.00432 de `envio-11`. Es una apuesta, no una candidata.
