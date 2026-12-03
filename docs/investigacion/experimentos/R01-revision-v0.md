# R01 · Revisión v0: forma 019 aprobada y trío de finales auditado

- **Estado:** aprobada (forma 019) · trío listo para subir con el OK del humano
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/12-revision-v0` · issue #12
- **Scripts:** `modelo/experimentos/revision_019.py` (forma), `modelo/experimentos/revision_trio.py` (trío); `modelo/pipeline.py` con las opciones `019` y γ

## 1. Reproducibilidad de lo ya enviado

| Comprobación | Resultado |
|---|---|
| `envio-01` desde `30c7ed7` | Idéntico al bit (md5 `3fa95215…`) |
| `envio-02` desde la rama actual, con 4, 6 y 10 hilos | Idéntico al bit (md5 `923eed8c…`) |
| `pipeline.py` modificado (opciones 019 y γ), camino v1 | Sigue dando el md5 de `envio-02` |
| Nivel real de `envio-01` | 0.185771 (los ABC usan 0.1858; diferencia despreciable, ver R2 en [`../respuestas-revisor.md`](../respuestas-revisor.md)) |

## 2. Fila 019: LightGBM sin julio + histórica corregida por composición

**Cómo se midió.** Reimplementación propia (no importa `banco.py`). Con la semilla 0 coincide con `banco.csv` del investigador en las 4 formas y los 6 pliegues: diferencia máxima 6.9e-18. Luego 9 semillas, agrupadas en 3 tríos (como `pipeline.py`, que promedia 3 semillas), y bootstrap pareado de clientes del mes objetivo (B = 2000).

```bash
scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_019.py entrenar   # 6 min
.venv/bin/python modelo/experimentos/revision_019.py analizar
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py validar 019
```

**Resultado** (`mae_nivel_real`; v1 = 0.5 LightGBM + 0.5 histórica):

| Semillas | lomo_may | lomo_jun | lomo_ago | adel_jun | adel_ago_hueco | adel_ago | Prom. 6 | Δ vs v1 | Gana |
|---|---|---|---|---|---|---|---|---|---|
| v1 (0,1,2) | 0.00489 | 0.01053 | 0.00606 | 0.01018 | 0.00678 | 0.00606 | 0.00742 | — | — |
| **019** (0,1,2) | 0.00465 | 0.00969 | 0.00520 | 0.00982 | 0.00648 | 0.00520 | 0.00684 | **−0.00058** | 6/6 |
| 019 (3,4,5) | 0.00468 | 0.00966 | 0.00540 | 0.00985 | 0.00663 | 0.00540 | 0.00693 | −0.00050 | 6/6 |
| 019 (6,7,8) | 0.00437 | 0.00982 | 0.00534 | 0.00984 | 0.00655 | 0.00534 | 0.00688 | −0.00056 | 6/6 |
| 019, 9 semillas | 0.00455 | 0.00972 | 0.00530 | 0.00984 | 0.00655 | 0.00530 | 0.00688 | −0.00055 | 6/6 |

Protocolo oficial (`pipeline.py validar`, 3 meses LOMO): v1 0.0049 / 0.0105 / 0.0061 → **019 0.0046 / 0.0097 / 0.0052**. Mismo signo en los 3 meses.

Controles:

- **Bootstrap pareado (9 semillas):** Δ medio −0.00035, IC 90 % [−0.00070, +0.00001], P(019 mejor) 0.945. Este bootstrap remuestrea la verdad y añade ruido binomial encima del real; eso encoge las diferencias de MAE hacia 0 (por eso su media, −0.00035, es menor que la Δ puntual, −0.00055). Se lee como "casi seguro mejor", no como prueba exacta.
- **¿Es solo contraste?** No. La forma 019 equivale a v1^0.97–0.98 más ajustes propios por perfil de 1–2 %. En los pliegues sin julio en las fuentes (γ 1.01) también gana.
- **Mecanismo (hipótesis R5).** El residuo por perfil |r/c − 1| en julio pasa de 0.028 (dentro de la muestra) a 0.048 al sacar julio del entrenamiento. Mayo y agosto no cambian (0.022 y 0.023); junio baja de 0.049 a 0.041. Es coherente con que la ganancia venga del residuo de julio fuera de la muestra (no lo prueba: correlación, no intervención).
- **Riesgo del ganador:** 019 salió como la mejor de 168 combinaciones medidas con 1 semilla en los mismos pliegues. Las semillas nuevas eliminan el ruido de semilla, no el de selección. Atenúa: sus vecinas de mecanismo (filas 020–031) dan −0.0004 a −0.0006, así que el efecto es de la familia, no de una combinación suelta.
- **Envío:** 019 cambia las tasas de septiembre en 0.0021 de media por perfil (máximo 0.0045): baja los perfiles altos y sube la columna `SOW_ENT = 100 %`. La dispersión entre tríos de semillas es de hasta 0.00044 por perfil (v1: 0.00029).

**Decisión:** **aprobada** como forma de v0. Las filas 020–031 son el mismo mecanismo y no suman (ficha 014): quedan absorbidas por 019.

## 3. Fichas 011, 013 y 017: trío de finales

**Regla de Kaggle:** la nota final es la mejor de las finales elegidas (confirmado por el humano en la competencia, 3 dic). Se cumple el supuesto de 011.

**Auditoría del ABC** (`nivel_contraste_abc.py` reproducido al dígito: 0.01011 / 0.01027 / 0.00989):

1. **Unidades (R1):** el nivel L del ABC es la media ponderada de la tasa; la forma v1 tiene media 1.0047. `pipeline.py enviar … L` no da el candidato L. Corregido: `pipeline.py enviar <csv> L <forma> γ` produce exactamente `L · g(f, γ)` (verificado: diferencia ≤ 5e-7, el redondeo; media ponderada = L).
2. **γ no se aprende (R4):** posterior de γ ≈ prior. La cobertura de contraste depende del prior N(1, 0.10).
3. **El ABC no elige la forma:** con la verdad centrada en v1 gana v1; centrada en 019 gana 019 (±0.00015). Es circular por diseño. La forma la decide la validación (sección 2).

**Resultado** (`revision_trio.py`, 3 semillas de Monte Carlo × verdad centrada en v1 o en 019; E[MAE privado del mejor], elegido en la mitad A y medido en la B):

| Envíos con forma 019, verdad en 019 | MC 1 | MC 2 | MC 3 |
|---|---|---|---|
| Único (0.200, γ 1) | 0.01143 | 0.01125 | 0.01138 |
| Trío de niveles 0.1925 / 0.200 / 0.2075 | 0.01015 | 0.01007 | 0.01012 |
| **Trío nivel + γ** | **0.01004** | **0.00990** | **0.01002** |
| Trío elegido | (0.200, 0.90) (0.195, 1.10) (0.205, 1.05) | (0.2025, 0.90) (0.195, 1.05) (0.205, 1.10) | (0.200, 0.90) (0.205, 1.05) (0.195, 1.10) |

El trío (0.200, 0.90) (0.195, 1.10) (0.205, 1.05) sale en 2 de 3 semillas, y es el mismo que propuso la ficha 011 con v1. Fila 061 (k-medianas, 0.01008) empata con él dentro del ruido de Monte Carlo (±0.0001) y es menos interpretable: **descartada** por no ser mejor.

## 4. Candidatos v0 (generados, no subidos)

```bash
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar envios/envio-NN.csv 0.200 019 0.90
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar envios/envio-NN.csv 0.195 019 1.10
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar envios/envio-NN.csv 0.205 019 1.05
```

| Candidato | md5 (dos corridas iguales) | Validador |
|---|---|---|
| (0.200, γ 0.90) | `5b6a92bd…` | OK |
| (0.195, γ 1.10) | `8d5e2b38…` | OK |
| (0.205, γ 1.05) | `294e4311…` | OK |

**Plan v1 (sondeo sin costo extra, ficha 013 mejorada):** subir primero (0.200, γ 0.90). Su MAE público es una tercera observación para el ABC: reajustar los otros dos del trío con el posterior nuevo antes de subirlos. Así el sondeo de 013 no cuesta un envío aparte.

## 5. Resultado de `envio-03` (subido con el OK del humano, 3 dic 01:09)

| | |
|---|---|
| Archivo | `envios/envio-03.csv` · tag `envio-03` · commit `59291ef` · md5 `5b6a92bd…` (igual al del commit antes de subir) |
| Descripción en Kaggle | `envio-03 59291ef forma 019 nivel 0.200 gamma 0.90 (trio R01, 1 de 3)` · ref 59288654 |
| **MAE público** | **0.009714** (envio-02: 0.008941) |
| Esperado por el ABC antes de subir | p05–p95 0.0047–0.0121 (verdad en 019), 0.0059–0.0143 (verdad en v1); medianas 0.0079 y 0.0102 |

Lectura: el valor cae dentro del rango esperado. Ser mayor que el de `envio-02` no dice que 019 sea peor: con 6 perfiles, el ranking público no distingue cambios de forma menores a ~0.002 ([`../validacion.md`](../validacion.md)), y este envío además cambia γ. Su uso es como tercera observación del ABC secuencial (sección 6).

## 6. ABC secuencial con los 3 envíos subidos

`revision_trio.py` ahora lee las tasas exactas de cada CSV subido (lista `SUBIDOS`) y propone el mejor par que acompaña al último envío. 3 semillas de Monte Carlo × verdad centrada en v1 o en 019; ~5 000 sorteos aceptados en cada corrida.

```bash
.venv/bin/python -u modelo/experimentos/revision_trio.py 1 2 3   # ~5 min por semilla, 1 hilo
```

| | Resultado |
|---|---|
| Posterior con 3 observaciones | T 0.191 / 0.200 / 0.209 (p05 / mediana / p95) · γ 0.87 / 1.00 / 1.15 · τ 0.007 / 0.042 / 0.075 |
| ¿`envio-03` informó γ? | Poco: el rango de γ pasó de 0.84–1.17 a 0.87–1.15 |
| Mejor par para completar el trío (forma 019) | **(0.195, γ 1.05) y (0.205, γ 1.05)** en 5 de 6 corridas (la otra: 0.195 con γ 1.10) |
| E[MAE privado del mejor de 3], `envio-03` + par | 0.00998–0.01029 |
| Mejor trío elegido desde cero | 0.00999–0.01026: quedarse con `envio-03` no cuesta nada |
| `envio-03` sola | ≈ 0.0124 (peor que un único envío a 0.200, ≈ 0.0114: es una cobertura, no un envío individual) |

**Siguientes envíos propuestos** (cada uno con el OK del humano; tras cada uno se rehace el ABC con su MAE público):

```bash
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar envios/envio-04.csv 0.195 019 1.05
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar envios/envio-05.csv 0.205 019 1.05
```
