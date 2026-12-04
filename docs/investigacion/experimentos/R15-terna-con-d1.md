# R15 · ¿Cambiar un final por D1 (envío 11)? Terna bajo octubres «tipo 019» y «tipo D1»

- **Estado:** cerrada · **finales 03 + 05 + 11, marcados por el humano en Kaggle el 4 dic, 14:42**, por recomendación del revisor tras el control 711 (la regla original decía que no; ver «Transparencia»)
- **Autor (rol):** revisor · **Fecha:** 2026-12-04
- **Scripts:** `modelo/experimentos/revision_d1_bf.py` (ABC) y `revision_terna_d1.py` (ternas)

## Antecedente

ABC con 11 observaciones públicas (R13): factor de Bayes D1/019 = 39/34 = **1.15**. Con las 12 observaciones (36 sorteos), la terna 03 + 04 + 05 es la mejor si octubre es tipo 019 (0.00879) pero queda 31.ª de 56 si es tipo D1 (0.01124). 04 + 05 + 11 da 0.00891 / 0.01036. Punto de equilibrio: P(tipo D1) ≈ 0.12. Muy pocos sorteos para decidir.

## Regla fijada antes del ABC grande (vie 04 dic 2026 13:35:04 -05, hora de `date`)

ABC con las 12 observaciones, EPS 0.0005, verdades 019 y D1, 6 semillas cada una (lotes 900). Para cada terna candidata se calcula E[mejor de 3] bajo cada verdad, en las mitades A y B.

Se propone al humano **cambiar los finales** por la terna T* solo si se cumplen todas estas condiciones:

1. Al menos **100 sorteos por verdad**.
2. Bajo verdad 019, T* pierde **≤ 0.0002** frente a 03 + 04 + 05, en A y en B.
3. Bajo verdad D1, T* gana **≥ 0.0004**, en A y en B.
4. El punto de equilibrio p* (la P(tipo D1) que iguala las dos ternas) es **≤ 0.25**.

T* es la terna que minimiza el máximo arrepentimiento entre las dos verdades, elegida en A. Si no se cumplen las 4 condiciones, los finales no cambian.

## Resultado (4 dic, 14:12; `scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_terna_d1.py`)

ABC con 12 observaciones, EPS 0.0005, 6 semillas por verdad: **019 215 sorteos · D1 331 sorteos · factor de Bayes D1/019 = 1.54**.

| Terna | A: verdad 019 · verdad D1 | B: verdad 019 · verdad D1 | p* (A · B) |
|---|---|---|---|
| **03 + 05 + 11 (T*)** | 0.01025 · 0.01023 | 0.01108 · 0.01058 | 0.21 · 0.10 |
| 04 + 05 + 11 | 0.01026 · 0.01029 | 0.01111 · 0.01065 | 0.22 · 0.13 |
| 05 + 06 + 11 | 0.01032 · 0.01034 | 0.01123 · 0.01064 | 0.25 · 0.19 |
| 03 + 05 + 12 | 0.01006 · 0.01089 | 0.01102 · 0.01123 | 0.20 · 0.13 |
| **03 + 04 + 05 (actual)** | **0.00987** · 0.01167 | **0.01091** · 0.01200 | — |

Condiciones para T* = 03 + 05 + 11: n ≥ 100 sí · pérdida bajo 019 en A **0.00038 (no ≤ 0.0002)** · ganancia bajo D1 en A 0.00144 sí · pérdida en B 0.00017 sí · ganancia en B 0.00142 sí · p* ≤ 0.25 sí.

## Lectura

- El público favorece algo más la forma de D1 con 12 observaciones (1.54) que con 11 (1.15). La validación local (710) no da una razón previa para «octubre tipo D1».
- El cambio de 04 por 11 es un **seguro**. Si octubre se parece a 019, cuesta 0.0002–0.0004. Si se parece a D1, ahorra ~0.0014. Con P(tipo D1) = 0.21, el valor esperado está cerca de 0 en A y es de +0.00016 en B.
- El peor caso baja: 03 + 04 + 05 da 0.0117–0.0120 si octubre es tipo D1; 03 + 05 + 11 se queda en ≤ 0.0111 en los dos escenarios.
- **Por la regla fijada, no se cambia.** Falla una de 6 condiciones, por 0.00018. Se reporta al humano como decisión suya, con el control de la 711 (verdad intermedia D1e9).

## Control 711: verdad intermedia D1e9 (investigador, regla `ee6a71b` 13:50; 14:34)

`scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_terna_d1.py tres`. Sorteos por semilla: 019 35.8 · D1e9 62.7 · D1 55.2. **Factor de Bayes frente a 019: D1e9 1.75 · D1 1.54.**

| Terna | 019 (A / B) | D1e9 (A / B) | D1 (A / B) | Peor caso |
|---|---|---|---|---|
| 03 + 04 + 05 (actual) | **0.00987 / 0.01091** | 0.01083 / 0.01053 | 0.01167 / 0.01200 | 0.01200 |
| **03 + 05 + 11** | 0.01025 / 0.01108 | 0.01049 / 0.01029 | **0.01023 / 0.01058** | **0.01108** |
| 03 + 05 + 12 | 0.01006 / 0.01102 | 0.01049 / 0.01024 | 0.01089 / 0.01123 | 0.01123 |

E[mejor de 3] según el prior sobre (019, D1e9, D1), combinado con los factores de Bayes:

| Prior | 03 + 04 + 05 | 03 + 05 + 11 | 03 + 05 + 12 |
|---|---|---|---|
| Igual (1/3 cada una) | 0.01103 | **0.01046** | 0.01066 |
| Escéptico (0.7 / 0.2 / 0.1) | 0.01069 | **0.01058** | 0.01059 |
| Muy escéptico (0.8 / 0.15 / 0.05) | **0.01056** | 0.01058 | — |

## Recomendación del revisor (decide el humano)

**Cambiar 04 por 11: finales 03 + 05 + 11.**

- Es mejor o igual en valor esperado salvo que se crea, con ≥ 80 % de seguridad, que octubre es tipo 019. El público apunta al revés (factores de Bayes 1.5–1.8).
- Baja el peor caso de 0.0120 a 0.0111. Para clasificar, que se decide por no quedar entre los últimos, el peor caso pesa.
- Conserva 03 y 05, que cubren el nivel y el contraste de R03.
- **Transparencia:** la regla de R15 (fijada antes) decía que no, porque falló una de 6 condiciones por 0.00018. El control 711, también con regla previa, añadió el escenario intermedio, que es el más probable según el público. La validación local (710) no respalda el patrón de D1 en otros meses. Es una decisión de cobertura, no una mejora probada.
- El código del 11 es reproducible desde el tag `envio-11` (`dce04ba`, en GitHub). La regla del equipo pide además tenerlo en `main`: el humano decide si fusiona el PR #43 y hace el release.

## Revisión exhaustiva: las 220 ternas posibles con los envíos 01–12 (14:40)

| Criterio | 1.ª | 03 + 05 + 11 | 03 + 04 + 05 |
|---|---|---|---|
| E[mejor de 3], prior igual | 03 + 05 + 11 (0.01046) | **1.ª** | 65.ª |
| E, prior escéptico (0.7 / 0.2 / 0.1) | 03 + 05 + 11 = 03 + 05 + 12 (0.01055) | **1.ª** | 6.ª |
| E, prior muy escéptico (0.8 / 0.15 / 0.05) | 03 + 05 + 12 (0.01053) | 3.ª (+0.00005) | 2.ª |
| Peor caso (máximo entre las 3 verdades y las 2 mitades) | 03 + 05 + 11 (0.01108) | **1.ª** | 95.ª |

03 + 05 + 11 es la única terna que queda entre las 3 primeras en todos los criterios. La recomendación se mantiene.
