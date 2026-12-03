# 300 · Catálogo de cambios funcionales posibles (modelo, código, validación, MVP y día presencial)

- **Estado:** catálogo. Las filas de forma, contraste y nivel quedan cerradas por R18 (modelo terminado). 306 con 9 semillas, en la ficha [400](400-banco-forma-208.md). 322 la hizo el revisor. Quedan abiertas las de código, validación, MVP, pitch y día presencial
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Script:** `modelo/experimentos/catalogo300.py` (segundos; usa la caché de la ficha 200). Salida: `datos/cache/catalogo300.csv`

## Para qué sirve

El humano pidió listar **todos** los cambios funcionales posibles, con detalle, y dejarlos en la cola. Este catálogo cumple tres cosas:

1. No repetir lo ya probado (filas 004–268 y 200–221).
2. Dejar a cada propuesta su protocolo y su criterio **antes** de medirla (reglas R13 y R14).
3. Ordenar por valor: tras R15, el modelo de forma está congelado en 019. Lo que más vale ahora es el código reproducible, el MVP y el pitch.

## Reglas que aplican a toda propuesta de forma

- **Pliegues:** los 5 distintos de 019 (`lomo_may`, `lomo_jun`, `lomo_ago`, `adel_jun`, `adel_ago_hueco`) más **julio como prueba limpia**: modelo con mayo, junio y agosto; fuentes mayo, junio y agosto; objetivo julio. 019 en julio: MAE 0.01360.
- **Criterio para cambiar la forma o la terna (R11):** Δ ≤ −0.0003 contra 019, con ≥ 5 pliegues ganados y Δ en julio ≤ 0, con 9 semillas.
- **Candidata a mezcla:** Δ entre −0.0003 y 0, o gana en julio pero empata en los 5 pliegues.
- **Selección:** todo parámetro se fija antes de medir o se elige con pliegues que no tocan el mes evaluado (R13, R14). Si eso no es posible, la propuesta es "dirección".
- **Plazo:** el vie 4 dic a las 3:00 pm se dejan de proponer cambios al modelo. Las filas de código y MVP no tienen ese corte.

## Lo medido hoy

| N.º | Propuesta | Δ 5 pliegues | Gana (de 5) | Julio (Δ) | Decisión |
|---|---|---|---|---|---|
| 301 | Histórica des-contrastada: cada mes fuente dividido por su γ_m antes de promediar | +0.00003 | 1 | +0.00004 | descartada |
| 303 | Residuo ā (matriz 4 × 5) suavizado por rango 1 en log | +0.00026 | 1 | −0.00005 | descartada |
| 306 | Meses fuente pesados por normalidad: w_m ∝ 1 / ((γ_m − 1)² + 0.01), ε fijado antes | −0.00001 | 2 | **−0.00032** | candidata a mezcla |
| 320 | Isotónica y Platt (ficha 200) frente a 019 | — | — | — | hallazgo: equivalen a γ 0.93–0.94 |
| 340 | LightGBM con 2 hilos frente a 4 hilos, mismo modelo y semilla | — | — | — | hallazgo: diferencia 0.0 por cliente y por perfil |

Comandos:

```bash
OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/catalogo300.py
```

La prueba de hilos (340) entrenó el modelo de `pipeline.py` sin julio con `n_jobs` 2 y 4 y comparó las probabilidades de julio: diferencia máxima 0.0. Los envíos se reproducen bit a bit con cualquier cuota de `scripts/correr.sh`.

**Actualización (3 dic, 11:50):** con 9 semillas, 306 da Δ5 +0.00001 (2/5) y julio −0.00032 en los 3 tríos. Julio es igual en los 3 tríos porque 306 solo cambia la histórica. En el nulo de 208 variantes (ficha 400) queda en el percentil 22 %. Cerrada (R18).

**Lectura de 306 (antes de las 9 semillas):** es la única que mejora la prueba limpia. Baja el peso de julio (γ 1.10) y de junio (γ 0.87) como fuentes del residuo. En los 5 pliegues empata, así que no pasa R11. Siguiente paso, con criterio fijado: 9 semillas (`metodos_externos.py entrenar_extra`, ~30 min con 2 hilos). Pasa a mezcla solo si julio sigue ≤ −0.0002 en los 3 tríos.

## Catálogo completo

Prioridad: **A** (hacer hoy), **B** (si sobra tiempo), **C** (solo para el pitch o después del cierre), **—** (descartada a priori, con la razón).

### A. Forma (modelo de cliente y composición)

| N.º | Propuesta | Hipótesis y mecanismo | Cómo medir y criterio | Costo | Ganancia esperada | Prioridad |
|---|---|---|---|---|---|---|
| 302 | Peso w de LightGBM frente a `comp` **por columna `SOW_ENT`** (5 pesos) | La columna 100 se mueve distinto (R9.3). Un w por columna podría dar más peso al residuo donde es estable | w por columna elegido con pliegues internos que no tocan T (6 modelos extra) + julio. Criterio R11 | ~45 min | ≤ 0.0001 (el w global, fila 102, dio −0.00006) | B |
| 304 | Mezcla 0.5 · 019 + 0.5 · 306 | Mitad del paso de 306: menos varianza si 306 es real | Igual que 306, sin parámetro nuevo | segundos tras 306 | ≤ 0.0002 en julio | B (depende de 306) |
| 305 | Restricciones monótonas en LightGBM para `AVANCE_CUO_TOT` y `SOW_ENT` | Conocimiento de negocio: dentro del perfil, más avance de cuotas y menos deuda en el banco cambian la propensión en un solo sentido. Regulariza y se explica mejor ante jurados de riesgo | Signo de cada restricción tomado de la correlación en los meses fuente del pliegue. Variante en `banco019.py`. Criterio: Δ ≤ +0.0001 (no empeora) → versión "explicable" del pitch, no envío | ~10 min | ~0 en MAE; valor en el pitch | B |
| 307 | **Variables de cambio del panel** m−1 → m (Δ saldo `_ENT` y `_RCC`, Δ `NROENT_TOT_RCC`, Δ `SOW_ENT`, Δ `NRO_DESEMBOLSOS_ENT_ULT60M`) como entradas de LightGBM | Quien busca crédito cambia antes de desembolsar: abre entidades, mueve saldo (H1–H3 de la 170). No usa `TARGET`, solo variables, así que no repite el riesgo de 064. Septiembre se enlaza con agosto (ficha 018) | Enlace de `panel_lag.py`; NaN si no hay enlace (~20 %). Mayo no tiene mes anterior: pliegues sin mayo como fuente del modelo. Criterio R11 + julio | ~1.5 h | Incierta; es la única señal nueva sin probar en el modelo de cliente | B (la mejor de forma, pero el tiempo no alcanza para validarla bien antes del congelamiento) |
| 308 | Posestratificación por **distancia al corte** del perfil (borde o centro en `AVANCE_CUO_TOT` y `SOW_ENT`) | Los clientes cerca del borde cambian de perfil entre meses; si su tasa difiere, la composición borde/centro de septiembre mueve la forma | MRP de la ficha 170 (`explora_datos.py`), una variable fijada antes. Criterio R11 + julio | ~20 min | Baja: 12 segmentos MRP ya dieron 0 (fila 181) | B |
| 309 | Aprendizaje con proporciones (pérdida a nivel de perfil-mes) | El objetivo de Kaggle es la tasa por perfil | — | — | Equivale a `comp` (R5): el residuo por perfil ya ajusta la tasa del perfil | — |
| 310 | Forma como mediana L1 de los meses fuente | El MAE premia la mediana | — | — | Absorbida por 106 (mediana de ρ) | — |
| 311 | Pseudo-etiquetas de septiembre | Más datos del mes objetivo | — | — | Los cuantificadores de la ficha 200 no ven el mes: las pseudo-etiquetas no traen información nueva | — |
| 312 | Bagging de clientes en la histórica | Menos varianza | — | — | La media por perfil ya es el estimador eficiente; el remuestreo no baja la varianza binomial | — |
| 313 | Encoger el residuo hacia la columna `SOW_ENT` | Más clientes por grupo | — | — | Absorbida por 111 (agrupado por columna, descartada) | — |
| 314 | Predecir el γ del mes con agregados de la población (dispersión de `SOW_ENT`, % columna 100, % clientes nuevos) | γ es episódico (hallazgo 9); si un agregado lo anticipa, se elige la final | Solo 4 meses: no se puede validar sin ver el mes (R14 regla 2) | ~30 min | Dirección; sirve para el pitch | C |
| 315 | CatBoost o XGBoost como familia nueva | Otra familia en la mezcla | Requiere instalar paquetes (pedir permiso). HGB ya empató (263) | — | ~0 | — |
| 316 | Pesos por parecido de composición de perfil con septiembre | Entrenar en lo que se parece a la prueba | — | — | Absorbida por 043 (adversarial) y 251 (`peso_perfil`), ambas descartadas | — |
| 317 | 306 + composición nuevo/permanece/cambia (174) | Dos correcciones independientes | Solo si 306 pasa a mezcla. Criterio R11 + julio | segundos | ≤ 0.0002 | B (depende de 306) |
| 318 | Semillas 9 → 30 en la forma final | Menos varianza | — | — | Curva saturada (004, 119) | — |

### B. Contraste y terna (sin envíos nuevos)

| N.º | Propuesta | Detalle | Criterio | Costo | Prioridad |
|---|---|---|---|---|---|
| 320 | Isotónica/Platt = γ 0.93–0.94 | Medido (arriba). La calibración no aporta una forma nueva; la terna ya cubre γ 0.90–1.05 | Hallazgo, sin acción | — | hecho |
| 321 | Re-evaluar la terna 03 + 04 + 05 con la forma 306 como verdad | Si 306 entra a mezcla, comprobar con `revision_finales.py` que la terna sigue siendo la mejor | La terna cambia solo si E[MAE del mejor de 3] baja > 0.0002 | ~10 min | B (depende de 306) |
| 322 | Pre-registrar en `envios/registro.md` qué final se espera mejor bajo cada escenario (γ bajo, normal, alto) | Antes de las 7:00 pm del vie: honestidad del método y material para el pitch | Texto fijado antes de ver el privado | ~15 min | A |

### C. Nivel (cerrado por R11; solo robustez y pitch)

| N.º | Propuesta | Detalle | Prioridad |
|---|---|---|---|
| 330 | 9 cuantificadores (ficha 200) no ven julio | Error 0.07–0.11 en julio. Confirma el hallazgo 6. Para septiembre dan 0.19–0.25, con sesgo al alza en meses normales: no mueven el 0.200 del ranking público | hecho (pitch) |
| 331 | La posestratificación por perfiles (219) es el mejor nivel en meses normales | Error 0.0062 frente a 0.0072 de la regla; gana 10 de 10. En septiembre da 0.1877. No cambia nada (nivel cerrado), pero es el método a recomendar al banco para meses sin sorpresa | C |

### D. Código del pipeline (funcional, sin tocar el modelo)

| N.º | Propuesta | Por qué | Cómo y criterio | Costo | Prioridad |
|---|---|---|---|---|---|
| 340 | Determinismo entre hilos | Medido: diferencia 0.0. Los envíos se reproducen con cualquier cuota | Hallazgo: anotarlo en `metodologia/envios.md` | — | hecho |
| 341 | `pipeline.py enviar` escribe un `.json` junto al CSV: commit, forma, nivel, γ, semillas, sha256 de `entrenamiento.csv`, `prueba.csv` y el mapa, y versiones de lightgbm, pandas y numpy | Regla 6 (cada envío atado a un commit) y la semifinal (código reproducible) | Prueba: regenerar `envio-03` y comparar el `.json` y el CSV a 6 decimales | ~30 min | **A** |
| 342 | Chequeos de sentido en `scripts/validar_envio.py` | Hoy valida formato. Un CSV con perfiles cruzados pasaría | (1) media ponderada por clientes de prueba = nivel declarado ± 0.001 si se pasa `--nivel`; (2) en cada fila, la columna 100 es la tasa más baja (hallazgo 3); (3) tasas en [0.03, 0.6]; (4) `--contra <csv>` imprime el mayor \|Δ\| por perfil. Pruebas en `--prueba` | ~40 min | **A** |
| 343 | Autoprueba de `perfil()` contra el mapa | Hallazgo 1 (99.9985 %) no tiene prueba automática | `pipeline.py prueba`: falla si la coincidencia baja de 99.99 % | ~15 min | A |
| 344 | `pipeline.py regenerar envio-NN` | Demostrar ante jurados que cada final sale del código del tag | Lee el `.json` de 341, rehace el CSV y compara a 6 decimales; código de salida 1 si difiere | ~30 min | A (después de 341) |
| 345 | Caché de probabilidades por hash de parámetros (`datos/cache/`) | La fase de construcción del sábado (9:00 am – 3:00 pm) necesita respuestas en segundos | `predecir` guarda y lee un `.npz` con clave sha256(parámetros + datos) | ~40 min | B |
| 346 | `pipeline.py validar 019 --pliegues` con los 5 pliegues + julio, Δ y "gana" | Hoy cada experimento rehace la vara (`revision_019.py`, `metodos_externos.py`, `catalogo300.py`) | Una sola función de pliegues; las fichas nuevas la llaman | ~1 h | B |
| 347 | Quitar los `Pandas4Warning` (`mean(1)` → `mean(axis=1)`) | Logs limpios; pandas 4 los volverá errores | `grep -rn "mean(1)\|sum(1)" modelo/` | ~10 min | B |
| 348 | Archivo de bloqueo de dependencias | — | `requirements.txt` ya fija las versiones exactas | — | — |

### E. Herramientas de validación

| N.º | Propuesta | Detalle | Costo | Prioridad |
|---|---|---|---|---|
| 350 | Julio como séptimo pliegue fijo en todas las herramientas | Ya en `catalogo300.py`. Llevarlo a `revision_019.py` y a 346 | ~20 min | B |
| 351 | Nulo por permutación reutilizable | Función que, dada una selección "mejor de N", da el P-valor con N variantes al azar (como R13 con 400 tríos) | ~30 min | C |
| 352 | Criterio pre-registrado en la ficha antes de correr | La ficha se comitea con el criterio antes del resultado; el revisor compara los dos commits | 0 (práctica) | A |

### F. MVP y pitch (funcional para jurados)

Rúbrica inferida (`evento/evaluacion.md`): semifinal con perfil de riesgo y algoritmos; final con impacto, IA en empresa e ingeniería. **Nota:** R15 cita `evento/storytelling.md`, que no existe en el repo; hay un `docs/evento/Storytelling con datos.pptx.md` sin seguimiento en la carpeta principal. Hay que comitearlo o corregir el enlace.

| N.º | Propuesta | Qué muestra | Cómo | Costo | Prioridad |
|---|---|---|---|---|---|
| 360 | `pipeline.py explicar` | Por perfil: nivel, forma LightGBM, forma histórica, residuo `comp`, γ y tasa final | Tabla CSV/Markdown desde `predecir`; sin filas de clientes | ~45 min | **A** |
| 361 | Intervalo por perfil (IC 90 % de la tasa de octubre) | "Cuánto confiar en cada perfil": binomial con el n de prueba + τ episódico del ABC (0.04–0.05) | Fórmula cerrada; se comprueba la cobertura en mayo, junio y agosto | ~45 min | A |
| 362 | Prioridad de campaña | Perfiles ordenados por tasa × clientes = desembolsos esperados: responde "a quién llamar primero" (enunciado) | Desde el envío final y los n del mapa | ~15 min | **A** |
| 363 | Curva de ganancia de la campaña | % de desembolsos capturados llamando a los k mejores perfiles frente al azar, con agosto como prueba | Con la forma 019 del pliegue `lomo_ago` | ~30 min | A |
| 364 | Importancia de variables por familia (`_ENT`, `_RCC`, demográficas) | Historia "el banco ve solo su parte de la deuda" | Ganancia de LightGBM agregada por prefijo (SHAP si sobra tiempo) | ~30 min | B |
| 365 | Flujo de clientes entre perfiles mayo → agosto (fila 065) | Panel: rotación, quien desembolsa sale del panel (H1–H3, 187) | Matriz de transición desde el enlace de la ficha 018; gráfico tipo sankey | ~1 h | B |
| 366 | Mini-app MVP | Matriz 4 × 5 coloreada, controles de nivel y γ, y la lista de llamadas de 362. Solo 20 tasas agregadas: ningún dato de clientes | Página HTML estática | ~1.5 h | B |
| 367 | Propuesta de monitoreo en producción | El modelo no anticipa el nivel (hallazgo 6, ficha 200). Alerta de "mes tipo julio" (PSI de variables, % de clientes nuevos) y recalibración con el primer mes observado | Diapositiva + umbrales con los 4 meses | ~30 min | B |
| 368 | Guion de 7 minutos | Tres decisiones: forma estable, nivel episódico, cobertura con 3 finales. Cierre con la prioridad de campaña (362) | Markdown en `docs/evento/` | ~1 h | **A** |

### G. Día presencial (sáb 5 dic)

| N.º | Propuesta | Detalle | Prioridad |
|---|---|---|---|
| 370 | Plan de la fase de construcción (9:00 am – 3:00 pm) | Qué se mejora en 6 h: 366, 360 y 363. Lista de comprobación: `salud.sh`, `correr.sh`, `regenerar` (344) | A |
| 371 | Equipo sin conexión | `.venv`, datos y caché verificados la noche del viernes; plan B si no hay internet en la UNI | A |

## Orden sugerido para el revisor

1. **Hoy, código (no toca el modelo):** 341 → 344 → 342 → 343.
2. **Hoy, pitch:** 362 → 360 → 361 → 363 → 368.
3. **Modelo, antes del vie 3:00 pm:** 306 con 9 semillas; si pasa a mezcla, 304, 317 y 321.
4. **Si sobra tiempo:** 305, 307, 345, 346, 364–367.
