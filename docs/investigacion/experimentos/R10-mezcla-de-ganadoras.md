# R10 · Mezcla de las variantes que ganaron poco: ¿juntas suman?

- **Estado:** C3 cumple la vara «tal vez» (envío de prueba opcional); no entra a la terna
- **Autor (rol):** revisor, a pedido del humano · **Fecha:** 2026-12-04
- **Script:** `modelo/experimentos/revision_mezcla.py` (`main` mide, `generar` hace el CSV, `predecir` da el público y la terna). Lee las cachés de la ficha 200 y del ABC de R25; no entrena

## Hipótesis

Varias variantes del banco 400 ganaron un poco por separado (F33, F52, F03_mediana…). Si sus errores no van juntos, promediarlas puede sumar.

## Regla fijada antes de medir (vie 04 dic 2026 12:43:24 -05, hora de `date`)

Se escribió en este archivo antes de correr `main` y se commiteó después, junto con el resultado: el control es la hora de `date` del archivo, no la del commit. En C3, el «Δ anidado» es la media de los 3 meses, no una selección anidada, porque sus piezas son fijas.

Candidatas, todas con 9 semillas y promedio simple de formas (sin pesos ajustados):

- **C3:** 019 + F33_sin_fuente_mas_atipica + F52_col100_sin_atipica + F03_mediana (las 3 subidas como 07–09), a partes iguales.
- **TOPk anidada (k = 5, 10, 20):** para cada mes X (may, jun, ago), se eligen las k variantes con menor media en los pliegues que **no** tienen a X como objetivo, se promedian con 019 y se mide el Δ en los pliegues de X. Esto evita elegir con el mismo mes que se mide.

Vara «tal vez» (más baja que R11, a pedido del humano):

1. **Envío de prueba:** si el Δ anidado medio de los 3 meses es < 0 **y** el Δ de julio es ≤ 0. Se sube con nivel 0.200 y γ 1.00, con el público predicho registrado antes. Subirlo no cambia los finales.
2. **Entra a la terna** solo si, con el posterior de R25 (9 observaciones), la terna que lo incluye gana ≥ 0.0001 en la mitad B frente a 03 + 04 + 05.

## Resultado (Δ `mae_nivel_real` frente a 019, 9 semillas, ×1e-5; negativo = mejor)

Control: 019 da 0.00455 / 0.00972 / 0.00530 / 0.00984 / 0.00655 / julio 0.01353, igual que la ficha 703.

| Mezcla | lomo_may | lomo_jun | lomo_ago | adel_jun | adel_ago_hueco | julio | Δ anidado (3 meses) | ¿«Tal vez»? |
|---|---|---|---|---|---|---|---|---|
| **C3** | −15.3 | −18.0 | −28.6 | 0.0 | −30.9 | −68.8 | **−18.0** | **Sí** |
| TOP5 anidada | −10.5 | +64.8 | +160.1 | +45.5 | +133.4 | −96.6 | +63.8 | No |
| TOP10 anidada | −11.0 | +48.1 | +78.6 | +33.2 | +77.3 | −94.1 | +35.9 | No |
| TOP20 anidada | −14.7 | +22.8 | +41.9 | +15.7 | +53.6 | −53.5 | +17.4 | No |

**Advertencia:** las 3 piezas de C3 salieron del banco 400, que se ordenó con estos mismos pliegues. Las TOP anidadas, elegidas sin ver el mes medido, empeoran: la variante que gana en un mes cambia de un mes a otro. Parte de la ganancia de C3 es selección.

## Envío candidato `envios/envio-10.csv` (C3, nivel 0.200, γ 1.00)

`scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_mezcla.py generar` · md5 `b4f54720857fde24d2a4c09d3e4bd30d` · validador OK · máx |Δ| frente a 06 0.00178, media 0.00048.

**Predicción registrada antes de subir** (posterior de R25: 9 observaciones, verdades 019/07/08/09, 1 098 sorteos):

| | Valor |
|---|---|
| Público p05 / mediana / p95 | 0.00857 / **0.00881** / 0.00904 |
| Δ frente a 06 (p05 / med / p95) | −0.00018 / +0.00009 / +0.00037 · P(C3 < 06) 0.29 |
| E[MAE privado] como envío único | C3 0.01146 · 06 0.01147 |
| Terna 03 + 04 + 05 (A / B) | 0.01030 / 0.01047 |
| 03 + 04 + C3 · 03 + 05 + C3 · 04 + 05 + C3 (ganancia B) | −0.00041 · −0.00022 · −0.00010 |

## Decisión

- Regla 1: C3 cumple; puede subirse como envío de prueba, con el OK del humano. No cambia los finales.
- Regla 2: **no entra a la terna**. Todo reemplazo empeora la mitad B.

## Resultado en Kaggle (4 dic, 12:48 PET, tag `envio-10` / `0e910c5`)

| | Valor |
|---|---|
| MAE público | **0.008768** |
| Predicho | 0.00857 / 0.00881 / 0.00904 (p05 / mediana / p95): dentro, algo mejor que la mediana |
| Frente a 06 | +0.000094 (peor), en línea con P(C3 < 06) = 0.29 |
| Envíos del día UTC 4 dic | 5 de 10 usados al subir el 10 (al cierre: 7 de 10) |

**Lectura:** el público confirma lo predicho. C3 no se distingue de 06 en los 6 perfiles públicos, y la terna 03 + 04 + 05 no cambia (regla 2).
