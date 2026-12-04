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
| 600 | ¿La terna 03 + 04 + 05 aguanta si la verdad de octubre está centrada en v1 o en la mezcla v1/019? (ABC de R03, mismas semillas) | BF v1/019 0.90; la terna queda 1.ª de 10 con las 3 verdades (B 0.01025 / 0.01052 / 0.01041) y con su mezcla (0.01030) | **aprobada** (R21) | `exp/19-revision-r21` | La terna no cambia. Control 019 bit a bit con R03 (lo comprueba el `assert` del script). Cifras de la ficha 500 reproducidas al dígito por el revisor; la robustez de 4 meses ya está en el guion. [ficha 600](experimentos/600-finales-forma-verdad.md) |
| 065 | Panel de clientes para la presentación (rotación, transiciones entre perfiles) | — | propuesta (no es modelo) | — | Lectura para los jurados de riesgo. [ficha 018](experimentos/018-panel-de-clientes.md) |
| 151 | Descomposición del error de 019 en junio por perfil | lomo_jun MAE 0.00969, E[z²] 3.29; columna 100 = 20 % del MAE; 4 peores = 42 %: P20 z +4.2 (+17 %), P14 z −3.1 (−14 %), P02 −2.2, P08 −2.1, P19 +1.7. adel_jun igual | hallazgo (diagnóstico) | exp/investigacion-tigers-nivel | Junio no fue la columna 100: la fila de avance ≥ 65 % se abre frente a P14/P02/P08 + [ficha](experimentos/151-junio.md) |
| 366 | Mini-app (MVP del sábado): las 20 tasas en la matriz 4 × 5, control de nivel y γ, y lista "a quién llamar primero" | Reproduce 03, 04 y 05 (máx \|Δ\| 9.0e-07); 33.69 % de la demanda con el 25 % de los clientes (revisor, código propio) | **aprobada** (R22) | `exp/21-revision-r22` | `.venv/bin/python mvp/generar.py` y abrir `mvp/index.html`. Sin internet ni errores de JS. `index.html` no va a git. [ficha 700](experimentos/700-mvp.md) |
| 370–371 | Plan de la fase de construcción (sáb 9:00 am – 3:00 pm) y comprobación sin conexión | `regenerar envio-05` sin red: `REPRODUCIDO` (revisor) | **aprobada con corrección** (R22) | `exp/21-revision-r22` | El plan pedía `regenerar` con `main` en `v1.0.0`, que no lo trae: hace falta el release `v1.1.0` antes del vie 3:00 pm. [`plan-sabado.md`](../evento/plan-sabado.md) |
| 364, 365 | Importancia por familia de variables (`_ENT`, `_RCC`, demográficas); flujo entre perfiles (con 065) | — | propuesta (B, pitch; R20) | — | Opcional: solo si 366 y 370–371 están listos. [ficha 300](experimentos/300-catalogo-cambios.md) |
| 367 | Monitoreo "mes tipo julio" | — | propuesta (B, solo después del mes; R20) | — | Se presenta como control **ex post** (tasa real frente a la terna cuando se conoce el mes), no como alerta anticipada: ningún método ve el nivel antes (R18). [ficha 300](experimentos/300-catalogo-cambios.md) |
| 345–347, 350–352 | Caché por hash, `validar 019 --pliegues`, quitar `Pandas4Warning`; julio como 7.º pliegue, nulo reutilizable, criterio pre-registrado | — | después del cierre (R20) | — | No tocar `pipeline.py` antes del cierre: el código de los finales ya está verificado al bit. [ficha 300](experimentos/300-catalogo-cambios.md) |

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
| 341–344 | [500](experimentos/500-codigo-y-pitch.md) | Aprobadas (R20): los 5 envíos se regeneran con el mismo md5; `regenerar` sale con 0 o con 1 según corresponda (probado con un CSV y un `.json` alterados); el validador rechaza los casos malos. El revisor arregló el `.json` fuera de git (`commit` nulo) y generó los `.json` de 01–05 |
| 360–363 | [500](experimentos/500-codigo-y-pitch.md) | Aprobadas (R20): reproducidas en una copia limpia; la curva de agosto (34.3 %, Spearman 0.968) coincide con el cálculo propio del revisor sobre `rev019.npz` |
| 368, 401 | [500](experimentos/500-codigo-y-pitch.md), [`../evento/guion-pitch.md`](../evento/guion-pitch.md) | Aprobadas con cambios (R20): la diapositiva 6 separa lo comprobado en agosto de lo estimado para octubre, y se habla de demanda, no de desembolsos del banco |
| 187 | [170](experimentos/170-explora-datos.md) | Verificada por el revisor (R20) y llevada al pitch |
| 200–221 | [200](experimentos/200-metodos-externos.md) | Cerradas (R18). Forma: ninguna cumple R11 (mejor 202, Δ −0.00001); 208/209 equivalen a γ 0.93–0.94. Nivel: ninguno cumple la vara de R17 (julio −26 a −40 %); octubre en bruto fuera de 0.1925–0.2094 en todos |
| 301–318, 320, 330, 331 | [300](experimentos/300-catalogo-cambios.md) | Cerradas (R18). 306: julio −0.00032 pero Δ5 +0.00001 con 9 semillas (percentil 22 % del nulo de julio). 301 y 303 descartadas; 302, 304, 305, 307, 308, 317 sin correr (modelo terminado); 309–313, 315, 316, 318 descartadas a priori; 314 dirección; 320, 330, 331 hallazgos |
| 321, 322 | [300](experimentos/300-catalogo-cambios.md) | 321 sin objeto (306 no entra). 322 hecha por el revisor: predicción del privado en `envios/registro.md` |
| 340 | [300](experimentos/300-catalogo-cambios.md) | Hallazgo: LightGBM da lo mismo con 2 y 4 hilos (coincide con R16) |
| 601 | [601](experimentos/601-envio-nuevo.md) | Descartada: reemplazar un final por un envío nuevo (formas v1 o mezcla, o la mediana por perfil) gana como mucho −0.00004 (vara −0.0002). Confirma R05 |
| 602 | [602](experimentos/602-kappa-y-nivel.md) | Descartada: κ de la columna 100 desde la ρ de las probabilidades (error 0.032) o desde el nivel (0.046) no le gana a la constante (0.028); el nivel por tendencia falla en mayo, julio y agosto (−2.9 %, −33.6 %, −5.4 %). La terna ya cubre ρ 0.405–0.461 |
| 603 | [603](experimentos/603-monotonas-y-deltas.md) | Descartada (R26, reproducida al bit por el revisor): `mono` Δ5 +0.00005, gana 4/4/3, julio −0.00008; `delta` Δ3 +0.00081, gana 1/1/1, julio +0.00016 |
| 604 | [604](experimentos/604-banco-variables.md) | Descartada (R28): ninguna de las 9 pasa la criba, ni con la regla enmendada; la mejor, `tray2`, −0.00005. `fases` +0.00035 |
| 701 | [701](experimentos/701-nivel-desde-septiembre.md) | Descartada (encargo del revisor, 4 dic): el corte de septiembre no anuncia el nivel (mejor variable p = 0.50 por permutación; septiembre no se parece a julio, corr −0.03). Mapa = `perfil()` en 0.999985. La terna no cambia |
| 702 | [702](experimentos/702-lag-por-perfil.md) | Descartada (encargo del revisor, 4 dic): la forma LAG1 por perfil contra el residuo de 019 da Δ jun 0.00000, jul −0.00084, ago +0.00095 (medio +0.00004; la vara era ≤ −0.0003 y mejorar los 3). Reversión a la media inestable entre meses |
| 703 | [703](experimentos/703-formas-rivales.md) | Hallazgo para el ABC del revisor: ninguna forma de los rivales le gana a 019 en promedio (la mejor, LightGBM solo sin julio, +0.00022; gana en adel_ago_hueco −0.00053 y en julio −0.00033). `lgbm_solo_ago` no está en los bancos |
| 705 | [705](experimentos/705-catboost-xgboost.md) | Descartada en la criba: CatBoost Δ +0.00021 (agosto +0.00069), XGBoost +0.00014 (agosto +0.00036); sus mezclas con 019, +0.00010 y +0.00007. Finales 03/04/05 reproducidos al bit con el `.venv` nuevo |
| 706 | [705](experimentos/705-catboost-xgboost.md) | Descartada (encargo del revisor): ⅓ 019 + ⅓ CatBoost + ⅓ XGBoost da Δ medio +0.00011, agosto +0.00029. **Cola de modelo cerrada** (4 dic, 12:39) |
| 707 | [707](experimentos/707-apuestas-d1-d2.md) | **D1 subida como envío 11 y final** (público 0.008250; finales 03 + 05 + 11 marcados por el humano a las 14:42, R15 del revisor). Local: D1 Δ julio→agosto +0.00420. D2 (pesos adversariales) no se subió: a 0.0006 de 06 |
| 708 | [708](experimentos/708-revision-d1.md) | **D1 subida como envío 11 y final.** Revisión: sin fuga, enlace sep–ago 81 %, ruido de semilla ≤ 0.0003 de MAE. D1 frente a 019 LOMO: jun→ago +0.00203, jul→ago +0.00420, ago→jun −0.00000; frente a 019 del mismo mes gana −0.00126 / −0.00069. D1e9 subida como envío 12 (0.008264). CSV D1a–D1e, D1_9 y D1e9 entregados |
| 709 | [709](experimentos/709-lag-en-019-y-proyeccion-d1.md) | Descartada: `LAG1` + `ENLAZADO` dentro de 019 da lomo_jun −0.00022 y lomo_ago +0.00110; solo `ENLAZADO`, −0.00001 / +0.00079. El control reproduce 019 |
| 710 | [709](experimentos/709-lag-en-019-y-proyeccion-d1.md) | No es «tal vez» (encargo del revisor): ninguna proyección del desvío de D1 gana en jun→ago y ago→jun. La mejor, columnas a la mitad, +0.00076 / −0.00036. `D1col.csv` entregado como apuesta |
| 711 | [711](experimentos/711-control-r15-d1e9.md) | Hecho (encargo del revisor): ABC de R15 con D1e9 como verdad; aceptados 66/61/61 (019: 35/31/36; D1: 52/62/40). Bayes D1e9/019 = 1.84, D1e9/D1 = 1.22. Insumo de la decisión R15: finales 03 + 05 + 11 (14:42). **Cola del investigador cerrada** |
| 400 (208 variantes, `banco400.py`) | [400](experimentos/400-banco-forma-208.md) | Ninguna pasa R11. Candidatas F33 (Δ5 −0.00029, 3/5) y F52 (−0.00013, 4/5) no sobreviven a la selección anidada (+0.00012, +0.00051, +0.00294). Dirección en 401 |
