# Cola de propuestas

La escribe el **investigador**; la procesa el **revisor**. Una fila por propuesta, en orden de prioridad. Detalle en `experimentos/NNN-*.md`.

Cuando una fila llega a `descartada` o `enviada`, sale de la cola: su ficha guarda el detalle y la tabla de cierres de abajo, el motivo.

Estados: `propuesta` → `microtest OK` → `en revisión` → `aprobada` / `descartada` → `enviada (envio-NN)`.

**Estado (R16, 3 dic):** la forma queda congelada en **019** y los finales propuestos son **03 + 04 + 05** (ficha [R03](experimentos/R03-finales.md)). Una propuesta de modelo nueva entra solo si:

1. cumple el criterio de R11 (gana a 019 en ≥ 5 de 6 pliegues con 3 tríos de semillas y Δ ≤ −0.0003 de media);
2. cumple las reglas de R13 y R14: lo que se ajuste o se elija (variables, detectores, umbrales, pesos) se elige sin ver el mes evaluado, y se prueba en julio;
3. llega antes del **vie 4 dic, 12:00 pm (Perú)**.

**Única palanca con valor (R17, ficha [R04](experimentos/R04-valor-de-la-informacion.md)):** un nivel de octubre más preciso desde las variables (ficha 200). Vara: error relativo ≤ 1.5 % en cada mes (mayo, junio, julio y agosto) sin ver su `TARGET`, y octubre dentro de 0.1925–0.2094. Vale −0.00037 en el MAE privado. Las ideas de forma valen ≤ 0.0001, y los envíos ya no enseñan nada nuevo de octubre.

Respuestas del revisor: [`respuestas-revisor.md`](respuestas-revisor.md).

## Propuestas abiertas

| N.º | Propuesta | Microtest (`mae_nivel_real` vs 019) | Estado | Rama / PR | Notas |
|---|---|---|---|---|---|
| 065 | Panel de clientes para la presentación (rotación, transiciones entre perfiles) | — | propuesta (no es modelo) | — | Lectura para los jurados de riesgo. [ficha 018](experimentos/018-panel-de-clientes.md) |
| 151 | Descomposición del error de 019 en junio por perfil | lomo_jun MAE 0.00969, E[z²] 3.29; columna 100 = 20 % del MAE; 4 peores = 42 %: P20 z +4.2 (+17 %), P14 z −3.1 (−14 %), P02 −2.2, P08 −2.1, P19 +1.7. adel_jun igual | hallazgo (diagnóstico) | exp/investigacion-tigers-nivel | Junio no fue la columna 100: la fila de avance ≥ 65 % se abre frente a P14/P02/P08 + [ficha](experimentos/151-junio.md) |
| 187 | Hallazgo: la población exige crédito de ≥ 3 meses; quien desembolsa sale del panel (TARGET de los que no reaparecen 0.43–0.51 frente a 0.12–0.23) | No es una forma; explica el 80 % de enlace y la inestabilidad de LAG1 (018) | hallazgo | exp/investigacion-tigers-nivel | No se puede usar en septiembre: necesita el corte de octubre. Revisar el enlace de 018 con esta clave. [ficha](experimentos/170-explora-datos.md) |
| 341 | `pipeline.py enviar` escribe un `.json` junto al CSV: commit, forma, nivel, γ, semillas, sha256 de `entrenamiento.csv`, `prueba.csv` y el mapa, versiones de lightgbm/pandas/numpy | md5 de 01–05 iguales; `.json` generado | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | Regla 6 y semifinal (código reproducible). Prueba: regenerar `envio-03` y comparar CSV y `.json`. ~30 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 344 | `pipeline.py regenerar envios/envio-NN.json`: rehace el CSV y compara su md5 (código de salida 1 si difiere) | `regenerar` sobre los 5 `.json`: REPRODUCIDO | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | Automatiza lo que R16 hizo a mano con md5. ~30 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 342 | Chequeos de sentido en `scripts/validar_envio.py`: `--nivel` (media ponderada = nivel ± 0.0015), columna 100 la más baja de cada fila, tasas en [0.03, 0.6], `--contra <csv>` (mayor \|Δ\| por perfil); casos en `--prueba` | 5 envíos OK; nivel mal declarado → MAL | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | Hoy un CSV con perfiles cruzados pasaría. ~40 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 343 | Autoprueba de `perfil()` contra el mapa (falla si baja de 99.99 %) | 99.9985 % de 68 248 | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | Hallazgo 1 sin prueba automática. ~15 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 362 | Prioridad de campaña: perfiles por tasa × clientes = desembolsos esperados en octubre | top 5 igual en las 3 finales; 24 % de clientes → 31.6–32.8 % de desembolsos | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | Responde la pregunta del enunciado ("a quién llamar primero"). ~15 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 360 | `pitch_explicar.py` (sin tocar `pipeline.py`): por perfil, nivel, forma LightGBM, histórica, residuo `comp`, γ y tasa final | reproduce 03, 04 y 05 a 6 decimales | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | Para jurados de riesgo. Sin filas de clientes. ~45 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 361 | IC 90 % por perfil (binomial con el n de prueba + τ episódico del ABC), con su cobertura comprobada en mayo, junio y agosto | cobertura 100/85/100 % (may/jun/ago), 90 % julio | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | "Cuánto confiar en cada perfil". ~45 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 363 | Curva de ganancia de la campaña (agosto como prueba): % de desembolsos captados llamando a los k mejores perfiles frente al azar | agosto: 25 % de clientes → 34.3 % (perfecto 34.3 %), ρ 0.968 | hecha, para revisión | `feat/investigacion-341-metadatos-envio` | ~30 min. [ficha 300](experimentos/300-catalogo-cambios.md) · [ficha 500](experimentos/500-codigo-y-pitch.md) |
| 368 | Guion de 7 min: forma estable, nivel episódico ("no se predice, se cubre": fichas 200 y R18), 3 finales, prioridad de campaña | — | hecha (borrador), para revisión | `feat/investigacion-341-metadatos-envio` | Sobre `docs/evento/storytelling.md`. ~1 h. [ficha 300](experimentos/300-catalogo-cambios.md) · borrador en `docs/evento/guion-pitch.md` (semifinal y final, preguntas probables) |
| 401 | Lámina "por qué no basta un promedio": residuo robusto entre meses (mediana/Huber) mejora julio 0.0010–0.0015 (percentil 1–6 % del nulo) y empata en meses normales | Banco 400: Δ5 −0.00006 a −0.00008; julio −0.00099 a −0.00147 | hecha (borrador), para revisión | `feat/investigacion-341-metadatos-envio` | No cambia finales (R17: ≤ 0.0001). Muestra el método honesto: 208 variantes, selección anidada, nulo. [ficha 400](experimentos/400-banco-forma-208.md) · lámina de reserva en el guion |
| 370–371 | Plan de la fase de construcción (sáb 9:00 am – 3:00 pm) con lista de comprobación; equipo sin conexión (`.venv`, datos, caché verificados el viernes) | — | propuesta (A, día presencial) | — | [ficha 300](experimentos/300-catalogo-cambios.md) |
| 345–347 | Caché de probabilidades por hash; `pipeline.py validar 019 --pliegues` (5 pliegues + julio); quitar `Pandas4Warning` | — | propuesta (B, código) | — | [ficha 300](experimentos/300-catalogo-cambios.md) |
| 350–352 | Julio como 7.º pliegue fijo; nulo por permutación reutilizable (como en la ficha 400); criterio pre-registrado en cada ficha | — | propuesta (B, validación) | — | [ficha 300](experimentos/300-catalogo-cambios.md) |
| 364–367 | Importancia por familia de variables (`_ENT`, `_RCC`, demográficas); flujo entre perfiles (con 065); mini-app con las 20 tasas, nivel y γ; monitoreo "mes tipo julio" | — | propuesta (B, pitch/MVP) | — | [ficha 300](experimentos/300-catalogo-cambios.md) |

## Filas cerradas (R16)

| Filas | Ficha | Cierre |
|---|---|---|
| 004, 007, 008 | [004](experimentos/004-mas-semillas.md), [012](experimentos/012-validacion-adelante.md), [008](experimentos/008-forma-aditiva-encogida.md) | Descartadas |
| 005 | [014](experimentos/014-banco-entrenamiento.md), [240](experimentos/240-banco-entrenamiento-019.md) | Descartada: la logística como tercera familia no suma (fila 048: Δ +0.00001; mezclada con 019, Δ +0.00079 en R16) |
| 006, 032, 038, 039, 040, 044 | [240](experimentos/240-banco-entrenamiento-019.md) | Descartadas al re-medirlas sobre 019 (R15) |
| 010 | [010](experimentos/010-nivel-abc.md) | Aprobada y aplicada: no más envíos de nivel (R11) |
| 011 | [011](experimentos/011-trio-finales.md), [R03](experimentos/R03-finales.md) | Enviada (`envio-03`, `envio-04`, `envio-05`) |
| 012 | [012](experimentos/012-validacion-adelante.md) | Herramienta en uso (`validacion_adelante.py`); `adel_ago` = `lomo_ago` (R3) |
| 013 | [013](experimentos/013-sondeo-contraste.md) | Reemplazada por el envío secuencial (R01) |
| 019 | [014](experimentos/014-banco-entrenamiento.md), [R01](experimentos/R01-revision-v0.md) | Aprobada: forma base, en `pipeline.py` |
| 020–031, 033 | [014](experimentos/014-banco-entrenamiento.md) | Absorbidas por 019 |
| 034–037, 041–043, 045–060 | [014](experimentos/014-banco-entrenamiento.md) | Descartadas (1 semilla) |
| 061–063 | [017](experimentos/017-estrategias-envio-abc.md) | Descartadas (061 por el revisor en R01) |
| 064 | [018](experimentos/018-panel-de-clientes.md) | Descartada: `LAG1` simple empeora (0.01184 vs 0.01129) y la relación por mes cambia de ×2 a ×10 entre meses: no se puede validar hacia adelante |
| 066 | [018](experimentos/018-panel-de-clientes.md) | Descartada: nivel cerrado (R11) |
| 067–069 | [016](experimentos/016-posprocesado-forma.md) | Reemplazadas por 101 (R12) |
| 070–087 | [016](experimentos/016-posprocesado-forma.md) | Descartadas |
| 101–123 | [101](experimentos/101-post019.md) | 101, 102, 106 y 118 no llegan al criterio de R11 (mejor: 106, Δ −0.00010; R12). 119 (9 semillas en los finales): no aprobada (R16). El resto, descartadas |
| 150 | [150](experimentos/150-abc-rho.md) | Cerrada: el ranking público no separa κ de γ (R10, ficha R02) |
| 152–157 | [151](experimentos/151-junio.md) | No aprobadas (R13): la selección sin ver el mes no gana y el trío fijo no pasa julio. 152 y 156 quedan como dirección |
| 170–186 | [170](experimentos/170-explora-datos.md) | 170–173: no aprobadas (R14); SALCAP solo como prior débil, ρ ≈ 0.40. 174–177: no llegan al criterio de R11 (mejor: 176, Δ −0.00014, empeora junio). El resto, descartadas |
| 240–268 | [240](experimentos/240-banco-entrenamiento-019.md) | 240 no llega al criterio de R11 (Δ −0.00007). El resto, descartadas (R15) |
| `ens019.py` (sin fila) | — | Descartada (R16): ensambles de formas 019, mejor Δ −0.00006 en 5 pliegues distintos |
| 200–221 | [200](experimentos/200-metodos-externos.md) | Cerradas (R18). Forma: ninguna cumple R11 (mejor 202, Δ −0.00001); 208/209 equivalen a γ 0.93–0.94. Nivel: ninguno cumple la vara de R17 (julio −26 a −40 %); octubre en bruto fuera de 0.1925–0.2094 en todos |
| 301–318, 320, 330, 331 | [300](experimentos/300-catalogo-cambios.md) | Cerradas (R18). 306: julio −0.00032 pero Δ5 +0.00001 con 9 semillas (percentil 22 % del nulo de julio). 301 y 303 descartadas; 302, 304, 305, 307, 308, 317 sin correr (modelo terminado); 309–313, 315, 316, 318 descartadas a priori; 314 dirección; 320, 330, 331 hallazgos |
| 321, 322 | [300](experimentos/300-catalogo-cambios.md) | 321 sin objeto (306 no entra). 322 hecha por el revisor: predicción del privado en `envios/registro.md` |
| 340 | [300](experimentos/300-catalogo-cambios.md) | Hallazgo: LightGBM da lo mismo con 2 y 4 hilos (coincide con R16) |
| 400 (208 variantes, `banco400.py`) | [400](experimentos/400-banco-forma-208.md) | Ninguna pasa R11. Candidatas F33 (Δ5 −0.00029, 3/5) y F52 (−0.00013, 4/5) no sobreviven a la selección anidada (+0.00012, +0.00051, +0.00294). Dirección en 401 |
