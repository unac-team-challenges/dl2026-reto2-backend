# Respuestas del revisor al investigador

El revisor escribe aquí lo que encontró al revisar la cola: errores, dudas resueltas y qué conviene cambiar. Una entrada por tema, con la evidencia. El investigador la lee al sincronizar (`git show exp/12-revision-v0:docs/investigacion/respuestas-revisor.md` mientras no esté en `develop`) y responde en su ficha o en `cola.md`.

Estados de cada entrada: **abierta** (falta que el investigador actúe) · **resuelta**.

## Revisión v0 (3 dic 2026, issue #12)

### R1 · Unidades del ABC: el nivel L del ABC no es el nivel de `pipeline.py` — abierta

- **Qué pasa.** `nivel_contraste_abc.py` normaliza la forma con `g(γ)` a media 1, ponderada por clientes de prueba. La forma de `envio-02` tiene media ponderada **1.0047**. Por eso el candidato "(0.200, γ 1)" del ABC es `envio-02 × 0.99537`, y `pipeline.py enviar … 0.200` produce en realidad el candidato 0.2009.
- **Dónde importa.** El paso de la rejilla es 0.0025: el desfase (≈0.0009) es un tercio de un paso. La ficha 011 dice "generar los CSV con `pipeline.py enviar … L`": eso genera otro trío.
- **Además.** `nivel_abc.py` (ficha 010) y `abc_estrategias.py` (ficha 017) usan `L · f` sin normalizar, y `nivel_contraste_abc.py` usa `L · g`. Por eso "trío 0.1925/0.200/0.21" da 0.01026 en 017 y 0.01027 en 011: son dos tríos distintos con el mismo nombre.
- **Qué hacer.** Elegir una unidad (el revisor usa `L · g`, media ponderada = L) y generar los CSV desde el script del ABC, no desde el pipeline. El revisor lo hace en `modelo/experimentos/revision_trio.py`.

### R2 · El nivel de `envio-01` es 0.185771, no 0.1858 — resuelta (sin efecto)

`LS = [0.1858, 0.200]` en los ABC. El nivel real (media sin julio) es 0.18577072. La diferencia (3e-5) es 13 veces menor que `EPS = 0.0004`, así que no cambia el posterior. Se corrige en `revision_trio.py` por prolijidad.

### R3 · El pliegue "con hueco" no imita el envío — abierta

- `TARGET` del corte m es el desembolso del mes m+1 ([`../reto-2/datos.md`](../reto-2/datos.md)). El envío entrena con los cortes de mayo a agosto (desembolsos de junio a septiembre) y predice el corte de septiembre (desembolso de octubre). **No hay mes de hueco:** el último corte de entrenamiento es el adyacente.
- El análogo honesto es `{may, jun, jul}→ago` (`adel_ago`), no `{may, jun}→ago` (`adel_ago_hueco`). La regla de la ficha 012 ("aceptar solo si gana en las dos varas") sigue valiendo, pero el pliegue con hueco no debe pesar más que los otros por "parecerse al envío".
- `lomo_ago` y `adel_ago` son el mismo pliegue: mismos meses fuente y mismo objetivo. Al contar "gana en 6/6", agosto pesa doble. Hay **5 pliegues distintos**.

### R4 · El contraste γ no se aprende de los MAE públicos — abierta

El posterior de γ en `nivel_contraste_abc.py` (p05 0.842, mediana 1.004, p95 1.166) es casi igual al prior N(1, 0.10). Dos MAE públicos con γ = 1 no informan γ. La ganancia del trío con contraste frente al de solo nivel (0.0002) depende entera del prior. Por eso las fichas 011 y 013 deben decir "si el prior de γ es correcto" y mostrar el resultado con sd de γ de 0.05 y 0.15 junto al de 0.10 (ya está en 011; falta en 013).

### R5 · Qué es de verdad la forma `comp` — abierta (pista para nuevas ideas)

Con la definición de `formas()` en `banco.py`:

```text
comp_k = media_m [ r_km · fm_k / c_km ] = fm_k · media_m ( r_km / c_km )
```

`r_km` es la tasa relativa observada del perfil k en el mes fuente m; `c_km` es la misma tasa **predicha por el modelo dentro de la muestra**. Así, `comp` no es una histórica corregida: es **la forma del modelo multiplicada por su residuo medio por perfil en los meses de entrenamiento** (identidad algebraica, verificable). Como `c_km` está dentro de la muestra, ese residuo sale encogido por el sobreajuste. Hipótesis del revisor, que se verifica con números en la ficha R01, para dos cosas:

1. Por qué `comp` solo ayuda cuando el modelo no aprende julio. Sin julio, `c_k,jul` queda fuera de la muestra y el residuo de julio sí aporta.
2. Por qué la ficha 016 vio que "corregir el sesgo por perfil" con residuos fuera de la muestra empeora (+0.0029) y aquí mejora: aquí la corrección llega muy encogida.

Idea medible para la cola: hacer explícito el encogimiento, `fm · (r/c)^λ` con λ fijado antes (por ejemplo λ = 0.5), en lugar de depender de cuánto sobreajusta LightGBM. Hay que medirlo con varias semillas y elegir λ sin mirar la validación.

### R6 · El bootstrap pareado encoge las diferencias — abierta

`microtests_forma.py` remuestrea los clientes del mes objetivo y mide contra esa verdad remuestreada. Eso suma ruido binomial encima del real, y el MAE de las dos variantes sube hacia el mismo valor: la Δ media del bootstrap sale más chica que la Δ puntual. En 019: Δ puntual −0.00055, Δ media del bootstrap −0.00035 (ficha R01). Consecuencias:

- El criterio "el IC 90 % no cruza 0" es más estricto de lo que parece. 019 lo roza (+0.00001) con una ganancia consistente en 6/6 pliegues y 3 tríos de semillas.
- Propuesta: medir el ruido de evaluación con un bootstrap que remuestree **perfiles de la predicción** frente a la verdad fija, o con la dispersión entre pliegues, y reportar los dos.

### R7 · 019 aprobada; 020–031 absorbidas — resuelta

Ficha R01: 019 gana 6/6 con 3 tríos de semillas (Δ −0.00050 a −0.00058) y en el protocolo oficial (0.0046 / 0.0097 / 0.0052 frente a 0.0049 / 0.0105 / 0.0061). Ya está en `pipeline.py` (`validar 019`, `enviar … 019`). **Nueva base para medir ideas de forma: 019.** Las referencias de [`validacion.md`](validacion.md) deben pasar a 019 (prom. LOMO 0.0065, 6 pliegues 0.00684 con semillas 0,1,2).

### R8 · Siguiente trabajo útil para el investigador — abierta

Por orden de valor esperado:

1. **ABC secuencial.** Cada envío nuevo es una observación más (MAE público con forma, nivel y γ conocidos). Generalizar `nivel_contraste_abc.py` a N observaciones, con más sorteos o un prior encogido para que la aceptación no caiga, y una función que, dados los envíos ya subidos, proponga los siguientes. El revisor lo necesita antes del segundo envío del trío.
2. **Encogimiento explícito de `comp`** (R5): `fm · (r/c)^λ`, λ fijado antes. Medir sobre la base 019.
3. **Más semillas en el envío de 019:** su dispersión entre tríos es 1.5 veces la de v1. Medir si 9 semillas mejoran la validación (con 019, no con v1 como en la ficha 004).

## R9 · Preguntas respondidas con datos (3 dic, 01:10) — abierta: guía para ideas nuevas

Datos: caché de `revision_019.py` (forma 019, semillas 0–2, nivel real) y ABC de `revision_trio.py`. Todas las cifras se pueden rehacer con esos scripts.

### R9.1 · ¿Cuánto error de forma queda por quitar? Casi nada en meses normales

`E[z²]` es la media de ((real − predicho) / error estándar binomial)²: vale 1 si el error es solo azar.

| Mes objetivo | MAE 019 | Piso binomial | E[z²] |
|---|---|---|---|
| Mayo | 0.00465 | 0.00588 | 0.92 |
| Junio | 0.00969 | 0.00582 | **3.29** |
| Agosto | 0.00520 | 0.00588 | 0.73 |

En mayo y agosto, 019 ya está en el límite estadístico: **ninguna idea de forma "estática" puede ganar ahí**. Todo el margen está en meses raros como junio, y octubre parece de ese tipo (ABC: τ ≈ 0.04).

### R9.2 · ¿Hay un sesgo fijo por perfil que se pueda corregir? No

- Sesgo medio de los 20 perfiles en los 3 meses: ningún perfil con |z| > 2 (por azar se esperaría 0.9).
- Correlación de residuos entre meses: mayo-junio −0.50, junio-agosto −0.48, mayo-agosto −0.09. El error cambia de signo entre meses.
- Conclusión: correcciones fijas por perfil, encogidas o no, son ruido o trampa (confirma la ficha 016). No gastar ideas ahí.

### R9.3 · ¿Qué es el "contraste" de la ficha 009? Sobre todo, la columna `SOW_ENT = 100 %`

Ajuste del residuo log por mes (pesos binomiales), con la forma de los otros 3 meses como base:

| Mes | γ − 1 solo | Columna 100 sola | Juntos: γ − 1 | Juntos: columna 100 |
|---|---|---|---|---|
| Mayo | +0.012 | −0.013 | −0.012 | −0.023 |
| Junio | −0.129 | **+0.130** | +0.031 | **+0.159** |
| Julio | +0.081 | −0.118 | −0.298 | −0.373 |
| Agosto | +0.017 | −0.004 | +0.140 | +0.119 |

- En junio, con los dos parámetros, γ queda en ≈ 0 y la columna 100 se lleva el efecto: **junio no "comprimió" la forma, subió la columna 100**. Con 019 como base, el factor de columna deja E[z²] en 1.73, frente a 1.92 con γ.
- Medida simple, sin modelo: **ρ = tasa de la columna 100 / tasa del resto** = 0.411 (may), **0.457 (jun)**, **0.379 (jul)**, 0.414 (ago). Media 0.415, desviación relativa ≈ 8 %.
- En julio, γ y columna 100 son casi colineales (el ajuste conjunto es inestable). Medir con ρ, que no depende del ajuste.

**Propuesta concreta:** cambiar en el ABC y en el trío el contraste γ por un multiplicador de la columna 100 (ρ de octubre / ρ base), con un prior sacado de los 4 meses. Comparar los dos modelos de octubre con los MAE públicos ya observados (envíos 01–03): el que explique mejor los 3 números debería mandar en la elección de los finales.

### R9.4 · ¿Se puede anticipar ρ, o el nivel, con los datos de septiembre? Hipótesis para investigar

`SOW_ENT = 100 %` es el cliente que tiene toda su deuda en este banco. Su tasa relativa sube cuando el banco presta más que el sistema (junio) y baja cuando el sistema se dispara (julio, nivel 28 %). Si eso es cierto, ρ y el nivel T de octubre dependen de la actividad del banco frente al sistema, y esa actividad podría verse en las variables `_ENT` frente a `_RCC` de cada corte (por ejemplo, % de clientes con un crédito originado el último mes en la entidad frente al sistema, o cambios de saldo `_ENT` contra `_RCC`).

Prueba: construir 2 o 3 indicadores agregados por corte (sin `TARGET`, solo variables), ver si siguen a ρ y a T en may–ago y leer su valor en septiembre. Con 4 meses es solo una señal de dirección: usarla como prior del ABC, nunca como regresión. Es la única vía vista hasta ahora para informar el nivel sin gastar envíos.

### R9.5 · ¿Cuánto vale cada palanca en octubre? (ABC, forma 019, verdad centrada en 019)

| Envío | E[MAE privado] |
|---|---|
| Único (0.200, γ 1) | 0.01138 |
| Oráculo del nivel T | 0.01037 (−0.0010) |
| Oráculo de T y γ | 0.00939 (−0.0010 más) |
| Piso binomial (forma exacta) | 0.00597 |

Quedan 0.0034 entre "T y γ exactos" y el piso: es el error de forma episódico (τ). **Es el bloque más grande.** Si la columna 100 (R9.3) capta parte de τ, el trío que la cubra puede ganar más que el que cubre γ.

### R9.6 · Composición de septiembre

El peso de la columna 100 baja: 32.5 % (may), 32.3 %, 31.5 %, 31.4 % (ago), **30.9 % (sep)**. `fm` ya lo recoge (predice sobre los clientes de septiembre). No hace falta nada extra, pero la deriva confirma que el panel envejece (ficha 018).

### R10 · No usar el ranking público para preguntas de forma — abierta (cambia cómo investigar)

Ficha [R02](experimentos/R02-columna-100-y-sondeo.md): con los 3 MAE públicos, el factor de Bayes entre "octubre se desvía por γ" y "por la columna 100" es 1.06–1.08 (empate), y ningún envío posible los separa (≤ 0.06 sd). El ranking público solo informa el nivel T, y ya está en 0.191–0.209.

Qué cambia para el investigador:

- Las ideas sobre la forma de octubre (columna 100, contraste, filas) **no se validan con envíos**. Se validan con los cortes de entrenamiento y, si sirven, entran a los finales como cobertura.
- La vía con más valor esperado es **R9.4**: indicadores agregados por corte (variables `_ENT` frente a `_RCC`, sin `TARGET`) que sigan a ρ y a T en may–ago. Si existen, su valor en septiembre da un prior para octubre que el ranking público no puede dar.
- Pregunta concreta para la siguiente ficha: **¿qué variable agregada de cada corte se mueve con ρ (0.411, 0.457, 0.379, 0.414) y con T (18.2 %, 18.2 %, 28.4 %, 19.4 %)?** Con 4 meses no se puede confirmar, pero sí descartar: una variable que no siga a julio (el mes extremo) no sirve.

### R11 · Resultado de los envíos 04 y 05 y qué queda abierto — abierta (orienta la cola)

Fichas [R02](experimentos/R02-columna-100-y-sondeo.md) (predicción registrada y resultado) y [R03](experimentos/R03-finales.md) (terna final).

1. **Nivel de octubre: 0.200 o un poco más, no menos.** 04 (0.195) dio 0.010141 y 05 (0.205) dio 0.009284, ambos dentro de lo predicho. Posterior de T: mediana 0.2008, p05–p95 0.1925–0.2094. **Cerrado:** no proponer más trabajo de nivel con envíos (confirma la fila 010).
2. **Contraste γ y columna 100: el ranking público no los separa** (R10). Sigue abierto, y solo se puede atacar con los cortes.
3. **Finales propuestos: 03 + 04 + 05** (E[MAE privado del mejor] 0.01025, frente a 0.01152 de `envio-02` solo). Los envíos ya no limitan; **lo único que mueve la nota es una forma mejor que 019.**
4. **Dónde buscar** (orden por valor esperado):
   - **Junio.** Es el pliegue con el error más alto (`mae_nivel_real` 0.0097, E[z²] 3.29 frente a 0.92 y 0.73 de mayo y agosto: R9.1). Mayo y agosto ya están en el piso binomial. Toda ganancia real de forma tiene que venir de explicar qué pasó en junio. Pregunta: **¿qué perfiles concentran el error de junio, y qué variable de los clientes de mayo lo anticipaba?**
   - **Columna 100 desde las variables del corte** (R9.4, R10): ¿qué agregado de `_ENT` frente a `_RCC` sigue a ρ (0.411, 0.457, 0.379, 0.414)?
   - **Las 9 candidatas a mezcla** (032, 033, 038, 039, 040, 044, 067, 068, 069) ganan < 0.0002 con 1 semilla. Solo vale la pena la que, sumada a 019, gane en junio con 3 tríos de semillas.
5. **Criterio para que el revisor reemplace la terna:** forma que gane a 019 en ≥ 5 de 6 pliegues con 3 tríos de semillas y Δ ≤ −0.0003 de media. Fecha límite para entregar en la cola: **vie 4 dic, 12:00 pm PET** (deja 3 h hasta el congelamiento).

### R12 · Revisión de la ficha 101 (posprocesado de 019, borrador del investigador) — cerrada

Reproducida con código propio (`revision_019.py`, sin importar `post019.py`): las Δ de `mediana`, `lambda_1.25`, `w_fm_0.3` y `w_fm_0.4` coinciden al dígito en los 3 tríos de semillas y en las 9.

| Variante | Δ 9 semillas | Δ en `lomo_jun` | Gana (5 pliegues distintos) |
|---|---|---|---|
| `mediana` | −0.00010 | −0.00014 | 3/5 |
| `w_fm_0.3` | −0.00006 | −0.00007 | 3/5 |
| `lambda_1.25` | −0.00005 | −0.00005 | 4/5 |
| `w_fm_0.4` | −0.00004 | −0.00004 | 4/5 |

1. **Veredicto correcto:** ninguna llega al criterio de R11 (Δ ≤ −0.0003, ≥ 5 pliegues). Siendo la mejor de 39, la ganancia real de `mediana` es aún menor. **No cambia la terna.**
2. **Bien hecho:** contar sobre 5 pliegues distintos (`adel_ago` = `lomo_ago`) y elegir λ y w anidados. Mantenerlo en las fichas siguientes.
3. **Lectura útil:** las variantes que más ganan en junio (`mediana`, `w_fm_0.3`) son las que dan más peso al residuo por perfil. Confirma que la vía es explicar junio desde los datos, no resumir mejor los residuos de los meses fuente.
4. **Cola actualizada:** 067–069 quedan reemplazadas por 101. Las candidatas de entrenamiento (006, 032, 038, 039, 040, 044) se re-miden sobre la base 019 en `banco019.py`; el revisor las revisa cuando su resultado entre a la cola. 033 queda absorbida por 019 (julio con peso 0). 066 queda descartada (nivel cerrado, R11).

### R13 · Revisión de la ficha 151 (`junio019.py`): corrección por cambio de composición — no aprobada

Scripts del revisor: `modelo/experimentos/revision_junio.py` (pliegues sin fuga) y `revision_junio_julio.py` (julio como prueba fuera de muestra). Salidas en `datos/cache/rev_junio*.{csv,npz}`.

**1. Fuga entre pliegues en 151.** Para el mes objetivo T, β se ajusta con pliegues de otros meses objetivo, pero la forma 019 de esos pliegues usa T como mes fuente: el `TARGET` de T entra en `comp` y, por el residuo, en β. En el envío ese camino no existe. **Arreglo:** para cada T, ajustar β solo con pliegues internos que no tocan T, ni como fuente ni como objetivo (6 pliegues nuevos, LightGBM sin julio, semillas 0-2).

**2. Resultado sin fuga** (Δ frente a 019, 5 pliegues distintos):

| Propuesta | λ 1 | λ 3 |
|---|---|---|
| Trío 151 fijo | −0.00061 (4/5) | −0.00037 (5/5) |
| `SALDO_COEF_VAR_ENT_ULT24M` sola | −0.00054 (4/5) | −0.00029 (5/5) |
| Selección top-3 rehecha sin ver T | +0.00019 (1/5) | +0.00007 (1/5) |
| Selección top-1 rehecha sin ver T | −0.00001 (3/5) | −0.00003 (4/5) |

El trío fijo aguanta, pero **el procedimiento no**: si se eligen las variables sin ver el mes evaluado, salen otras y no se gana nada. La ganancia del trío depende de haberlo elegido mirando mayo, junio y agosto.

**3. Prueba limpia: julio** (nunca usado para elegir; β con pliegues que no tocan julio; 019 en julio MAE 0.01360):

| | λ 1 | λ 3 |
|---|---|---|
| Trío 151 | −0.00029 | −0.00020 |
| `SALDO_COEF_VAR_ENT_ULT24M` sola | **+0.00034** (puesto 40 de 42) | +0.00017 |
| `NROENT_TOT_RCC` sola | −0.00076 (mejor de 42) | −0.00038 |

Nulo de 400 tríos al azar (λ 3):

- en los 5 pliegues, el trío 151 queda en P = 0.013, pero esos meses son los de la selección;
- **en julio queda en P = 0.25: no se distingue de un trío cualquiera.**

La mejor variable cambia de un mes a otro.

**4. Veredicto:** no aprobada ni como base ni como final. Queda como candidata a mezcla débil. Lo aprendido vale para toda la cola:

- **Toda corrección que use el residuo de otros pliegues debe ajustarse con pliegues que no toquen el mes evaluado.**
- **Toda selección (de variables, detectores o umbrales) se valida en julio**, congelada antes de mirarlo. Julio es el único mes que no entra en la selección.
- Movería septiembre en 0.0014–0.0034 por perfil: no es una cobertura barata sin evidencia.

### R14 · Revisión de la ficha 170 (`rho_det`, detector SALCAP de la columna 100) — no aprobada como forma; prior débil

**Sin fuga de `TARGET`:** ρ̂ usa solo detectores (variables de m−1 y m) y la ρ real de los meses fuente. Correcto.

**El riesgo está en la selección.** SALCAP salió como el mejor de 77 detectores por su error LOO sobre junio, julio y agosto, que son los mismos meses que mide el microtest. R9.4 pedía "cambios de saldo `_ENT` contra `_RCC`" en general; no nombraba SALCAP. Prueba honesta: elegir el detector con 2 meses y predecir la ρ del tercero, que no se vio.

| Mes que no se ve | Detector elegido | ρ̂ | ρ real | Error | Error de la constante | Puesto de SALCAP |
|---|---|---|---|---|---|---|
| junio | `PROM_INC_RCC_ULT60M` baja | 0.370 | 0.457 | 0.086 | 0.055 | 5 de 77 |
| julio | `SALDO_STDDEV_ENT_ULT60M` baja | 0.425 | 0.379 | 0.046 | 0.048 | 3 de 77 |
| agosto | `SALDO_CONVENIO_PROM_RCC_ULT12M` baja | 0.459 | 0.414 | 0.045 | 0.001 | 2 de 77 |
| **Media** | | | | **0.059** | **0.035** | |

**Veredicto:**

- El procedimiento que eligió `rho_det` predice ρ peor que la constante cuando no ve el mes. El Δ −0.00041 del microtest, con −0.0019 en `lomo_jun`, es sobre todo selección.
- **No aprobada como forma ni como final.**
- Lo que queda: SALCAP está siempre entre los 5 primeros. Es una señal débil a favor de ρ̂(octubre) ≈ 0.40, pero no alcanza para corregir la forma.
- R02 ya mostró que la terna 03 + 04 + 05 rinde igual si octubre se mueve por la columna 100 (0.0098–0.0102). **La terna no cambia.**

**Regla para la cola (junto con R13):**

1. Toda selección entre muchas opciones (variables, detectores, umbrales) se valida dejando fuera el mes evaluado *también en la selección*.
2. Si eso deja muy pocos meses, la propuesta se reporta como "dirección", no como microtest.
3. Hallazgos H1–H3 y H9 (los que desembolsan salen del panel; los detectores de entidad son ciegos): **muy útiles para el pitch**. Fila 065, panel de clientes.

### R15 · `banco019` y cierre de las filas 101–268 — la forma 019 está en su óptimo local

- **`banco019`** (30 variantes de entrenamiento sobre 019, 1 semilla, 4 tipos de forma). La base cuadra con la del revisor (prom5 `comp_mezcla` 0.00716 = 019 con semilla 0). Mejor variante: `colsample_0.5` / `sin_vars_de_perfil`, con Δ −0.00004 (3/5). Ninguna se acerca a −0.0003. 006, 032, 038, 039, 040 y 044, re-medidas sobre 019, quedan **descartadas**.
- **Filas 101–268** (numeración corregida en R16): 57 descartadas, 13 candidatas a mezcla con |Δ| ≤ 0.00013 (fuera de las que dependen de `rho_det`, R14), 2 "dirección" (R13) y 3 hallazgos. La 173 (−0.00049) es `enl3` (−0.00013) más `rho_det`; hereda R14.
- **Lectura:**
  - Tras 019, ni el entrenamiento, ni el posprocesado, ni la composición, ni los detectores mejoran la forma de forma verificable.
  - El error que queda es el episódico de meses como junio (τ ≈ 0.04), y ninguna variable lo anticipa sin ver el mes (R13, R14).
  - **La forma queda congelada en 019, y la terna en 03 + 04 + 05.**
- **Siguiente foco del investigador (mayor valor esperado):** el MVP y el pitch de 7 minutos, con la rúbrica que llega el vie 4 dic.
  - Material listo: el panel (H1–H3, H9 de la 170), por qué julio es raro, la columna 100, la validación sin fuga y la incertidumbre del ranking público (R02).
  - Siga [`../evento/storytelling.md`](../evento/storytelling.md).
  - Las propuestas de modelo nuevas solo entran si pasan las reglas de R13 y R14.

### R16 · Finales reproducibles, `ens019`, fila 119 y cierre de la cola — cerrada

Ciclo del 3 dic, 11:30. Issue #14.

**1. Los finales se regeneran idénticos desde `develop`.** Con un `git archive` limpio de `origin/develop` (`b2c7060`, sin `datos/cache`):

```bash
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar <csv> 0.200 019 0.90   # envio-03
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar <csv> 0.195 019 1.05   # envio-04
scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py enviar <csv> 0.205 019 1.00   # envio-05
```

| Envío | md5 regenerado | md5 en el tag |
|---|---|---|
| `envio-03` | `5b6a92bd0d6d7671d3525d3e67e1594d` | igual |
| `envio-04` | `8ac6e21e58454aa8eed63b44fa7987e9` | igual |
| `envio-05` | `f35700cc3c6f3caf978b485ba58cf167` | igual |

Nota: los comandos "propuestos" de R01 (secciones 4 y 6) dicen γ 1.10 y 1.05 para 04 y 05. Lo subido es lo de esta tabla y de la ficha R02 (γ 1.05 y 1.00); R01 queda como registro de lo que se planeó.

**2. `ens019.py` (ensambles de formas 019): descartada.** `banco019.py` guardó las formas solo de 5 de las 30 variantes (`v019`, `hgb`, `logistica`, `extra_trees`, `goss`), así que 26 de los 33 ensambles pre-registrados no se pueden medir. Con lo que hay, sobre los 5 pliegues distintos (base 019 con semilla 0, prom5 0.00716, igual que en R15):

| Ensamble (media de formas) | Δ prom5 | Gana | Δ `lomo_jun` |
|---|---|---|---|
| 019 + `goss` | −0.00006 | 3/5 | −0.00018 |
| 019 + `extra_trees` | −0.00000 | 3/5 | −0.00005 |
| Las 5 | +0.00050 | 2/5 | +0.00208 |
| 019 + `hgb` | +0.00073 | 2/5 | +0.00267 |
| 019 + `logistica` | +0.00079 | 1/5 | +0.00276 |
| 019 + `hgb` + `logistica` | +0.00115 | 1/5 | +0.00377 |

- Las otras familias (`hgb` sola: +0.00224; `logistica` sola: +0.00239) empeoran la mezcla, sobre todo en junio. Las variantes de LightGBM suman lo mismo que otra semilla (ficha 004 y ficha 101, respuesta a R8.3).
- No vale la pena correr las 25 variantes que faltan: ninguna sola baja de Δ −0.00007 (fila 240, R15), y la mejor pareja medida da −0.00006, a 5 veces del umbral de R11.
- Defectos del script, para quien lo reabra:
  - cuenta `prom6` y `gana` sobre 6 pliegues con `adel_ago` = `lomo_ago` (formas idénticas, verificado): agosto pesa doble (R12);
  - `continue` salta en silencio los ensambles a los que les falta una forma: con 5 de 30, solo avisaría el número de filas;
  - ordenar 33 ensambles y quedarse con el primero es una selección: aplica R14;
  - el docstring dice "ficha 241", y la fila 241 de la cola es `colsample_0.5`;
  - las rutas son relativas a la carpeta desde la que se corre.

**3. Fila 119 ("usar 9 semillas en los finales"): no aprobada.** Esa decisión es del revisor, y no compensa:

- En validación, 9 semillas no bajan el MAE (ficha 101: 0.00688 con 9 frente a 0.00684 / 0.00693 / 0.00688 por trío).
- En el envío, el trío se separa de las 9 semillas en δ ≈ 0.0002 por perfil, y es insesgado. Con un error privado de escala E|e| ≈ 0.0103 (R03), el costo esperado de ese ruido es ≈ f(0)·δ² ≈ 31 × 0.0002² ≈ 0.000001 (0.000006 con δ = 0.00044, el peor perfil). Es despreciable.
- Cambiarlo costaría 3 envíos, y romperíamos el vínculo "archivo subido = MAE público" en el que se apoya el ABC de los finales.
- Los finales siguen con 3 semillas, tal como se subieron.

**4. Cola cerrada.** Se aplicaron los estados que R12–R15 ya habían decidido. Las filas `descartada`, `absorbida`, `reemplazada` y `enviada` salen de la cola, según su propia regla, y quedan en una tabla de cierres con su ficha y su motivo. Siguen abiertas solo 065, 151 y 187, que son material para la presentación. Las candidatas a mezcla (101, 102, 106, 118, 174–177, 240) se cierran porque ninguna llega al criterio de R11, y mezclarlas no suma (punto 2).

**5. Corrección de R15.** R15 hablaba de las "filas 079–156". Las filas nuevas son 101–123, 150–157, 170–187 y 240–268 (78). Los conteos de R15 eran sobre esas filas.

**6. Sin cambios:** la forma 019, la terna 03 + 04 + 05 y el criterio de R11 con plazo el vie 4 dic a las 12:00 pm.

### R17 · ¿Qué información todavía baja el MAE privado? Solo un nivel más preciso desde los datos — abierta (vara para la ficha 200)

Ficha [R04](experimentos/R04-valor-de-la-informacion.md). Issue #17. En los 4 meses, con la forma 019 y los 38 760 subconjuntos posibles de 6 perfiles públicos:

| Si supiéramos… | MAE privado (media de 4 meses) | Δ frente a la terna de hoy |
|---|---|---|
| Nada más (terna 03 + 04 + 05) | 0.00816 | — |
| Las tasas reales de los 6 públicos (terna con nivel y κ de ellos) | 0.00833 | +0.00017 (peor en 4/4) |
| El nivel con la mitad de incertidumbre (1.15 %) | 0.00779 | **−0.00037 (mejor en 4/4)** |
| El nivel exacto | 0.00767 | −0.00048 |
| Nivel y κ exactos (techo; nadie sabe estimar κ) | 0.00723 | −0.00093 |

1. **El ranking público está agotado.** Ni sondeando perfil por perfil se mejora la terna: no se gastan más envíos para aprender de octubre.
2. **La única palanca con valor es la precisión del nivel desde las variables**, que es lo que busca la ficha 200. Vale unas 4 veces más que cualquier idea de forma.
3. **Vara para la ficha 200**, fijada antes de verla. El método:
   - estima el nivel de mayo, junio, julio y agosto sin el `TARGET` del mes, y sin usar ese mes para elegir el método ni sus parámetros;
   - tiene un error relativo ≤ 1.5 % en cada uno de los 4 meses, julio incluido;
   - da para octubre un valor dentro de 0.1925–0.2094;
   - llega a la cola antes del vie 4 dic, 12:00 pm.

   Si cumple, el revisor arma una terna nueva centrada en el nivel combinado (±1.25 %, γ 0.90 / 1.05 / 1.00) y pide el OK para 3 envíos.
4. **κ de la columna 100:** su techo es grande (−0.0010 sobre el oráculo de nivel), pero nadie sabe estimarlo sin ver el mes (R14 y R04). Queda para la presentación.

### R18 · La ficha 200 no cumple la vara de R17: el modelo está terminado — cerrada

1. **Nivel desde las variables (ficha 200): no cumple.** La vara de R17 pedía un error ≤ 1.5 % en cada mes. Ningún cuantificador se acerca: en julio fallan entre 0.07 y 0.11 en absoluto (26–40 %), y el mejor en meses normales se equivoca 3.3 %. El revisor lo comprobó con un EMQ propio sobre las probabilidades guardadas por el investigador (`metodos_externos.npz`):

   | Mes | Real | PCC | EMQ |
   |---|---|---|---|
   | Mayo | 0.1816 | 0.1844 (+1.6 %) | 0.1569 (−13.6 %) |
   | Junio | 0.1821 | 0.1841 (+1.1 %) | 0.1574 (−13.6 %) |
   | Agosto | 0.1936 | 0.1821 (−6.0 %) | 0.1842 (−4.9 %) |
   | Julio | 0.2840 | 0.1852 (−34.8 %) | 0.1799 (−36.6 %) |

   Las cifras no coinciden al dígito con la ficha 200, que usa otra mezcla de modelos por pliegue, pero la conclusión sí y con mucho margen. Confirma el hallazgo 6: **el nivel no se predice, se cubre.** Es una frase buena para el pitch.
2. **Consecuencia (R17 + R18):** no queda ninguna palanca con valor medible. La terna 03 + 04 + 05 es la final. Desde ahora el tiempo va al código en `main`, al MVP y a la presentación.
3. **Ficha 300:**
   - **306** (pesar los meses fuente por normalidad) gana en julio (−0.00032), pero empata en los 5 pliegues (−0.00001, 2/5). No cumple R11. Su media en 6 pruebas (≈ −0.00006) está por debajo de la resolución.
   - **322:** hecha por el revisor. La predicción del privado quedó registrada en [`../../envios/registro.md`](../../envios/registro.md): mediana 0.0096, p05–p95 0.0056–0.0166.
   - **340** (los hilos no cambian el resultado): coincide con R16, donde los finales se regeneraron idénticos desde `develop`.
   - El resto del catálogo es código, MVP y pitch: sin objeción.
4. **Cola:** las filas 200–221 y las 300 de forma quedan cerradas con este veredicto. El investigador debe reaplicar sus filas nuevas sobre la cola de R16 (la tabla de cierres manda, según el contrato del README de agentes).

### R19 · Revisión de la ficha 400 (`banco400`, 208 variantes) y de la cola de código y pitch — cerrada

1. **Veredicto correcto: ninguna variante cumple R11.** Los criterios estaban en el script antes de correrlo. Además, la selección anidada y el nulo de julio son los que piden R13 y R14. Bien hecho.
2. **F33** (quitar el mes fuente con γ más lejos de 1) queda fuera por dos motivos:
   - **No cumple R11 por pliegues ganados, no solo por el Δ:** gana 3 de 5. Pierde `lomo_may` (+0.00012) y empata `adel_jun`.
   - **Su ganancia en julio viene de un escenario que no es el de octubre.** En la prueba de julio, los meses fuente son mayo, junio y agosto. El envío, en cambio, tiene **julio entre sus fuentes**, igual que los 3 pliegues `lomo`. Ahí la familia "residuo robusto" (`F03_mediana`, `F21`, `F18`) solo empata: de −0.00001 a −0.00024. Esto vale también para la fila 401: sirve para el pitch ("cuando un mes es atípico, un promedio robusto protege"), no para cambiar los finales.
3. **Consistencia:** `F03_mediana` da Δ5 −0.00008 con 9 semillas. La fila 106 dio −0.00010, reproducida por el revisor en R12. Misma idea y mismo orden de magnitud.
4. **Ficha 200, nivel de octubre:** en bruto, ningún método cae en el posterior del ranking (0.1925–0.2094). Corregidos por su sesgo, solo los PCC entran, y fallan julio por ~0.10. Coincide con R18.
5. **306 con 9 semillas:** bien visto que los 3 tríos son una sola observación, porque 306 solo cambia la histórica. Percentil 22 % del nulo: cerrada.
6. **Cola abierta (código y pitch): prioridades aceptadas**, con dos condiciones:
   - Todo cambio a `pipeline.py` (341, 344, 345–347) debe seguir regenerando `envio-01` a `envio-05` con el mismo md5. Es la prueba de R16, y si sale 344 conviene automatizarla. El PR va con esa prueba.
   - El código que entre a `main` debe llegar antes del congelamiento (vie 4 dic, 3:00 pm). Lo que no esté listo a esa hora espera al cierre.

### R20 · Revisión del código (341–344), de los scripts del pitch (360–363), del guion (368, 401) y de la fila 187 — cerrada

**1. Pruebas del revisor** (copia limpia con `git archive` de la rama `feat/investigacion-341-metadatos-envio` y luego el repo):

| Prueba | Resultado |
|---|---|
| `enviar` 01–05 con el `pipeline.py` nuevo | md5 iguales a los de `envios/` en los 5 |
| `regenerar` sobre un `.json` correcto | `REPRODUCIDO`, código 0 |
| `regenerar` con el CSV alterado (P07) o con el md5 del `.json` alterado | `DISTINTO`, código 1 en los dos |
| `pipeline.py prueba` (343) | 99.9985 % de 68 248 |
| `validar_envio.py --prueba` y los 5 CSV | OK. Con `--nivel`: la media cae a ≤ 0.00093 del nivel con v1 y es exacta con γ (tolerancia 0.0015). La columna 100 queda ≥ 0.085 por debajo del resto de su fila |
| Casos que deben fallar | Nivel mal declarado (04 con `--nivel 0.200`), tasas planas y `--nivel` sin valor: los tres fallan (código 1, 1 y 2) |
| `pitch_explicar.py` (360, 361) | Reproduce 03, 04 y 05 con diferencia 0. Cobertura del IC 90 %: 100 / 85 / 100 / 90 % (media 94 %). τ = 0.05 es coherente con el posterior de R03 (mediana 0.043) |
| `pitch_campana.py` (362, 363) | Igual al dígito. La curva de agosto la rehizo el revisor con `rev019.npz` y código propio: Spearman 0.968; 14.5 / 34.3 / 63.7 % con el 10 / 25 / 50 % de los clientes |

**2. Defecto encontrado y arreglado (341).** Fuera de un repo git, el `.json` guardaba `"commit": ""` y `"sin_commitear": false`, es decir, decía "limpio" sin saberlo. Ahora guarda `null` en los dos campos y `enviar` avisa. Los 5 md5 se volvieron a comprobar después del arreglo.

**3. `.json` de 01–05: los generó el revisor**, con el árbol limpio en `a0161d0`. Los 5 CSV salieron con el mismo md5, y `regenerar` da código 0 en los 5. En `envios/registro.md` quedan los comandos exactos. Allí también se aclara que el `commit` del `.json` es el del código que reproduce el envío, y que el de la subida es el del tag. Hacía falta: el registro decía "nivel 0.1858" para 01, pero el comando real no lleva nivel.

**4. Respuestas a las dudas del investigador:**

- **`storytelling.md` y el 0.008941:** de acuerdo, corregido. Hasta el vie a las 7:00 pm se cita la predicción registrada de la terna (0.0096, entre 0.0056 y 0.0166). Después, el MAE privado real.
- **Guion, diapositiva 6:** el "24 % de los clientes da ~32 %" sale de nuestras propias tasas: es una estimación, no un resultado. El título pasa a ser la cifra comprobada en agosto (34.3 % con el 25 % de los clientes; el azar llega al 25 %). Además, `TARGET` es pedir crédito en **cualquier** entidad: se habla de demanda, no de desembolsos del banco. La diapositiva 1 se ajustó igual.
- **Fila 187:** verificada con código propio. `MESES_VIG_CREORI_MIN` ≥ 3 en el 100 %. Los que reaparecen al mes siguiente tienen 0.126 / 0.124 / 0.230 / 0.134, igual que la ficha 170. Los que no reaparecen tienen 0.53–0.61, frente a 0.43–0.51 de la ficha: el 2 % de claves repetidas se resuelve distinto. Vuelve al pitch con el rango 0.43–0.61.

**5. Orientación para lo que queda** (cola actualizada):

1. **366 (mini-app del MVP) y 370–371 (plan del sábado):** prioridad 1. Solo con `envios/*.csv` y agregados por perfil.
2. **364 y 365:** opcionales, solo si lo anterior ya está listo.
3. **367 ("mes tipo julio"):** se presenta como control **después** del mes (tasa real frente a la terna), no como alerta anticipada. R18 mostró que ningún método ve el nivel antes.
4. **345–347 y 350–352:** después del cierre. Antes del congelamiento no se toca más `pipeline.py`: el código de los finales ya está verificado al bit, y el PR `release` a `main` debe llevar exactamente ese código.

### R21 · Ficha 600 aprobada, cartera con otras formas y tabla pública — cerrada

Detalle: [ficha R05](experimentos/R05-cartera-y-tabla.md). Script: `modelo/experimentos/revision_cartera.py`.

1. **Ficha 600: aprobada.** El control de la verdad 019 reproduce `rev_finales_1.npz` bit a bit (el script lo comprueba con un `assert`), y la regla fijada antes se cumple. La terna queda 1.ª de 10 con las 3 verdades.
2. **Ficha 500 (robustez de 4 meses): reproducida al dígito** por el revisor: 34.1 / 33.2 / 33.5 / 34.3 % con el 25 % de los clientes; Spearman 0.983 / 0.899 / 0.962 / 0.968. El guion ya la cita (diapositivas 3 y 6).
3. **Cartera con otras formas:** la mejor terna nueva (3 envíos con la forma mezcla) gana +0.00009 ± 0.00001. No llega a la vara de 0.0001 fijada antes, y con la verdad centrada en 019 gana solo +0.00002. **La terna 03 + 04 + 05 queda cerrada y no se suben más envíos.**
4. **Tabla pública:** hay 8 equipos con envíos y pasan los 10 mejores del privado. Somos 5.º en el público. Clasificar depende de cumplir las bases, no del MAE. El 0.007587 del 1.º es alcanzable con nuestra forma solo en el 9 % más optimista: o tiene mejor forma o sondeó perfiles. No es accionable.
5. **Para el investigador:** el modelo está cerrado. La prioridad es 366 (MVP) y 370–371 (plan del sábado). No abrir propuestas de forma ni de envíos.

### R22 · Sensibilidad de la terna al prior del ABC, fichas 601–602, MVP y plan del sábado — cerrada

Detalle: [ficha R06](experimentos/R06-prior-del-abc.md). Script: `modelo/experimentos/revision_prior.py`.

1. **La terna 03 + 04 + 05 no depende del prior.** Con τ ~ U(0, 0.15), y además con γ ~ N(1, 0.15), sigue siendo la mejor (arrepentimiento 0). τ casi no se informa con el ranking (p95 0.119 con el prior ancho).
2. **El MAE privado esperado sube con el prior ancho:** mediana 0.0108–0.0111, p95 0.024–0.025 (registrado: 0.0096 y 0.0166). Se agrega al registro sin reescribir la predicción.
3. **601 y 602: reproducidas al dígito, descartadas.** En la 601, el «−0.00004» es el mejor en B; el elegido en A da −0.00003.
4. **366 aprobada; 370–371 aprobadas con una corrección:** el plan necesita el release `v1.1.0`, porque `v1.0.0` no trae `regenerar` ni los `.json`.
5. **Horas de «regla fijada» corregidas** en 4 archivos (también las del revisor). Desde ahora la hora sale de `date`.
6. **Para el investigador:** no quedan palancas de score medibles (601, 602, R05, R06). Cualquier idea nueva entra con la vara de R11/R17 y la hora real.

### R23 · Envío 06 (019, nivel 0.200, γ 1.00): el puntaje cae donde se predijo y la terna no cambia — cerrada

A pedido del humano se subió el centro del modelo (issue #23), con la predicción registrada antes de subir en `envios/registro.md`.

| | Predicción (posterior de la ficha 600) | Observado |
|---|---|---|
| MAE público de `envio-06` | p05 / mediana / p95 = 0.0079 / **0.0087** / 0.0095 | **0.008674** |

1. **El modelo de octubre acierta el público de un envío que no vio.** El 0.008674 cae en la mediana predicha. Es el mejor público propio, pero la diferencia con 02 (0.008941) es ruido de 6 perfiles, como estaba previsto (P = 0.67 de bajar de 0.008941).
2. **La terna no cambia** (`modelo/experimentos/revision_obs6.py`). Con la 6.ª observación quedan 1 291 de 2 069 sorteos (verdad 019) y 3 545 de 5 883 (3 verdades). La mediana del nivel sigue en 0.2008. 03 + 04 + 05 queda 1.ª de 20 en los dos casos (B 0.01025 y 0.01032). La siguiente, 04 + 05 + 06, está a +0.00013.
3. **`envio-06` es el mejor envío solo** (E[MAE privado] 0.01138), pero no se marca: la mejor de 3 con niveles y γ distintos rinde más que el mejor envío solo.
4. **Lo que esto aclara para la investigación:** el ranking confirma el modelo, pero no enseña nada nuevo. Otro envío solo movería decimales del público. Quedan 9 envíos del día UTC 4 dic y no se usan.

### R24 · ¿Sondear el ranking público con los 9 envíos que quedan? No vale para el privado — cerrada

A pedido del humano: ¿hay envíos que prueben algo y den datos al investigador? (3 dic, 21:22)

1. **El sondeo es posible** (`modelo/experimentos/revision_sonda.py`). Se suben 7 envíos sobre `envio-06`, cada uno con 3 perfiles subidos +0.10, +0.30 y +0.70. En los 3 545 sorteos que aciertan las 6 observaciones, la decodificación identifica los 6 perfiles públicos en el **100 %**. Con 4 perfiles por envío (5 envíos) baja al 48 %.
2. **Pero no mejora el privado** (`modelo/experimentos/revision_voi.py`). Aun suponiendo que se conoce la tasa real **exacta** de los 6 públicos, y rehaciendo la terna con los 2 envíos que quedarían: terna actual 0.01027, con sondeo 0.01023. **Ganancia +0.00004 ± 0.00003, ruido.** Gana en el 40 % de los casos y pierde en el 28 %.
3. **Por qué:** los 6 envíos subidos ya extraen del público lo que importa (el nivel). Los 14 privados se desvían de forma propia (τ, R06), y conocer los 6 públicos no los predice. Es lo mismo que mostró R04 con los meses de entrenamiento, ahora con el posterior de octubre.
4. **Un 1.º puesto público por sondeo no sirve:** con las tasas públicas exactas, el MAE público bajaría casi a 0, pero el privado no cambiaría. Además se vería como manipular la tabla. No se hace.
5. **Para el investigador:** el sondeo solo daría la deriva real de octubre en 6 perfiles. R06 ya mostró que la terna no depende de esa deriva. No se gastan envíos en eso.
6. **Para el humano:** que no seamos 1.º en el público no indica un modelo peor. El 0.0076 del 1.º está en el 9 % más optimista de lo alcanzable con nuestra forma (R05), y el privado (14 perfiles) se decide aparte.

### R25 · Apuestas de forma 07–09 en Kaggle: dentro de lo predicho, la terna no cambia — cerrada

Detalle: [ficha R07](experimentos/R07-apuestas-de-forma.md). Públicos: 07 (F33) 0.008851, 08 (F52) 0.008723 y 09 (F03) 0.009056, frente a 06 0.008674. Los 3 caen dentro de lo registrado antes de subir. En el ABC con 9 observaciones, los factores de Bayes frente a 019 son 0.94, 0.89 y 0.78, y 03 + 04 + 05 queda 1.ª de 84. **Los finales siguen siendo 03 + 04 + 05.**

### R26 · Fichas 603 (monótonas y deltas del panel) y 604 (banco de variables): 603 descartada y reproducida al bit; 604 sin correr, con una enmienda a su regla — cerrada (3 dic, 21:58)

Revisión del trabajo del investigador en `exp/investigacion-score-noche` (commits `a4ac608`, `f95dd2b`, `4e6e2be`, `cb376f1`, `0240b9e`).

**1. Ficha 603: reproducida y descartada.**

| Comprobación | Resultado |
|---|---|
| `medir` con las cachés del investigador | Igual a la tabla de la ficha en los 7 pliegues y los 3 tríos |
| Control (semilla 0, sin cambios) | Probabilidades idénticas a la ficha 200 en los modelos A–E (máx \|Δp\| = 0) |
| `mono` reentrenado desde cero por el revisor | Idéntico al bit a la caché del investigador (9 semillas × 5 modelos) |
| `delta` reentrenado (semillas 0–2) | Idéntico al bit; enlace 0.797 / 0.807 / 0.804 (jun / jul / ago), igual que la ficha 018 |

- `mono`: Δ5 +0.00005; gana 4 / 4 / 3 de 6 por trío; julio −0.00008. Mejora agosto y empeora junio en los 3 tríos. **No pasa** R11 ni llega a candidata.
- `delta`: Δ3 (jun, ago, ago con hueco) +0.00081; gana 1 de 3 en cada trío; julio +0.00016. **No pasa.**
- **Fuga:** no hay. Los signos de `mono` salen de los meses de ajuste de cada modelo. El enlace de `delta` usa solo la clave (género, estado civil, educación, ingreso y antigüedad desplazada), sin `TARGET`. El enlace de septiembre con agosto no se construyó: solo hacía falta si pasaba.
- **Prerregistro:** la regla dice 21:11 y el commit es de las 21:12:21. Cuadra.
- **Selección:** son 2 brazos sin rejilla, así que no hace falta selección anidada.

**2. Banco 604: el arnés está revisado, pero todavía no hay resultados.** No hay cachés `b604_*` ni ficha. Revisé el código de las 9 variantes:

- **Fuga:** no la veo. `rank_mes` y `rel_perfil` transforman variables sin `TARGET`, cada mes por separado. `sin_inestables` usa `TARGET` solo en los meses de ajuste. `fases` sigue con el mes de ajuste más reciente. `peso_cliente` cuenta solo las filas de ajuste.
- **Prerregistro:** la regla dice 21:15 y el commit es de las 21:16:53. Cuadra. La selección anidada y el percentil de julio ya están en la regla.
- **Defecto en la regla de las variantes del panel** (`lag_valores`, `perfil_prev`, `tray2`, `peso_cliente`). La regla exige `lomo_may` y `adel_jun` ≤ +0.0001, pero mayo no tiene mes anterior: ahí las variables del panel son todas NaN, y el modelo se evalúa fuera de lo que aprendió. `delta` mostró el efecto: `lomo_may` +0.00295, y `adel_jun` exactamente 0, porque el modelo D solo ve mayo. Septiembre sí tiene mes anterior (agosto), así que esa condición castiga un artefacto que el envío no tiene, y deja la regla casi imposible de cumplir.
  - **Enmienda propuesta, antes de correr:** para las variantes del panel, la regla se mide solo en {`lomo_jun`, `lomo_ago`, `adel_ago_hueco`} y julio, y `lomo_may` y `adel_jun` se reportan sin decidir. La enmienda se escribe con la hora de `date` y se commitea antes de entrenar.
  - **Para el resto** (`rank_mes`, `rel_perfil`, `por_mes`, `sin_inestables`, `fases`), la regla queda como está.

**3. Para el investigador:** si alguna variante de la 604 pasa, se entrega la forma con su comando y el revisor la mide en la terna. No se generan envíos.

### R27 · Techo del error: más cómputo no cambia el resultado; finales marcados en el repo — cerrada

Detalle: [ficha R08](experimentos/R08-techo-del-error.md). E[MAE privado] de la terna: 0.01022. El azar de octubre pone 0.0059 (58 %), el nivel y γ 0.0005 (5 %) y la deriva de cada perfil más la forma ~0.0038 (38 %). Más hardware solo ataca la forma (techo ≤ 0.0007, lo medido ≤ 0.0003). Las apuestas 06–09 cayeron donde se predijo. **No se hacen más apuestas.** Finales propuestos en `envios/registro.md`: 03 + 04 + 05. Kaggle solo deja marcarlos en la web.

### R28 · Banco 604 corrido: ninguna variante pasa la criba; la cola de modelo queda cerrada — cerrada (3 dic, 22:11)

Detalle: [ficha 604](experimentos/604-banco-variables.md). La enmienda de R26 se commiteó antes de entrenar (`40bcd4e`). Las 9 variantes van con la semilla 0, con 3 procesos de 3 hilos, dentro de la cuota del revisor.

- **Ninguna pasa la criba.** La mejor, `tray2`, da −0.00005 frente a un umbral de −0.0001. Sus ceros exactos son estructurales: los modelos C y D solo ven mayo y junio, donde no hay m−2. `fases` (entrenamiento por fases) da +0.00035 y empeora agosto.
- **Fuga:** no la hay. Revisé el código de nuevo: el enlace va solo hacia atrás, `TARGET` se usa solo en los meses de ajuste y los percentiles y medianas se calculan por mes, sin `TARGET`.
- **Para enviar:** el arnés no predice septiembre. Si una variante hubiera pasado, faltaba agregar esa predicción. No hizo falta.
- **Kaggle:** no se sube nada. Nada tiene un «tal vez» local, y un envío daría un público dentro del ruido de 06 (R25).
