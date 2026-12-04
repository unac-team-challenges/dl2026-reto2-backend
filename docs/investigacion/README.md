# Investigación del modelo: estado actual

**Lee esto primero.** Una sola pantalla con el estado. El detalle está en los archivos enlazados: ábrelos solo si los necesitas.

## Estado al 3 dic 2026, 21:08 (hora de Perú)

| Qué | Valor |
|---|---|
| Mejor envío público | `envio-06` · **0.008674** (019, nivel 0.200, γ 1.00; predicho 0.0087, R23). `envio-02` 0.008941 (forma v1). Con forma 019: `envio-05` 0.009284, `envio-03` 0.009714, `envio-04` 0.010141 |
| Modelo | Forma **019** (LightGBM sin julio + histórica corregida por composición), **congelada** (R15, R16). Nivel de octubre ≈ 0.2008 |
| Validación local de la forma (`mae_nivel_real`) | 019: 0.0065 (v1: 0.0072) · piso de ruido 0.0058 |
| Finales propuestos ([R03](experimentos/R03-finales.md)) | **03 + 04 + 05**, E[MAE privado del mejor] 0.01025. Se regeneran idénticos desde `develop` (R16) |
| Qué puede cambiar la terna | Nada medible. La única palanca era un nivel más preciso desde las variables ([R04](experimentos/R04-valor-de-la-informacion.md), −0.00037), y la ficha 200 no la alcanza (R18). **La terna 03 + 04 + 05 es la final.** Predicción del privado registrada: mediana 0.0096 |
| Envíos del día UTC 4 dic (desde el jue 7:00 pm hasta el cierre) | 5 de 10 (06, R23; apuestas 07–09, R25; 10, mezcla C3, R10: público 0.008768). Ningún candidato cambia la terna |
| Tabla pública (4 dic, 11:45) | 7.º de **11 equipos** (envío 06, 0.008674); pasan los 10 mejores del privado. Los 3 primeros (0.0061–0.0072, 10–14 envíos) están fuera de lo alcanzable con cualquier forma medida (P ≤ 0.03, [R09](experimentos/R09-formas-rival.md)). 4 equipos figuran con 1 integrante; las bases piden 2 a 4 |
| Cierre de Kaggle | **vie 4 dic, 6:00 pm**; elegir los 3 finales antes de las 5:00 pm |

## Archivos

| Archivo | Para qué |
|---|---|
| [`hallazgos.md`](hallazgos.md) | Hechos verificados de los datos. No repetirlos. |
| [`validacion.md`](validacion.md) | Cómo se mide una idea y los umbrales para aceptarla. |
| [`cola.md`](cola.md) | Propuestas del investigador y su estado. |
| [`experimentos/`](experimentos/) | Una ficha por experimento (`000-plantilla.md` para nuevas). |
| [`fuentes-externas.md`](fuentes-externas.md) | Papers y proyectos revisados. |
| [`../../envios/registro.md`](../../envios/registro.md) | Todos los envíos a Kaggle. |
| [`../agentes/README.md`](../agentes/README.md) | Roles (revisor, investigador) y flujo de trabajo. |

## Próximos pasos

1. **Envíos finales (R03):** subidos 03, 04 y 05 (019 con (0.200, γ 0.90), (0.195, γ 1.05), (0.205, γ 1.00); públicos 0.009714, 0.010141, 0.009284). Terna propuesta: **03 + 04 + 05**, E[MAE privado del mejor] 0.01025. Nivel de octubre ≈ 0.2008. Solo la cambia una forma mejor que 019 (R11).
2. **Código de los finales en `main`: hecho** (#16, `release: v1.0.0`). Falta el tag `v1.0.0` en `origin`, y un PR `release: v1.1.0` antes del vie 3:00 pm para que `main` tenga `regenerar`, los `.json` y el MVP (R22). Pendiente del humano: marcar 03, 04 y 05 en Kaggle antes del vie 5:00 pm (si no, Kaggle suele elegir por puntaje público y tomaría `envio-02`).
3. **Modelo terminado (R17, R18):** el ranking público está agotado y el nivel no se predice desde las variables (julio: −35 %). El tiempo va al código en `main`, al MVP y a la presentación.
4. **No gastar envíos en el nivel ni en semillas** (ficha 010; R16: 9 semillas valen ≈ 0.000001).
5. **Forma 019 congelada** (R15, R16): `pipeline.py` (`validar 019`, `enviar … 019 γ`). La cola está cerrada salvo el material de la presentación (065, 151, 187). Respuestas del revisor: [`respuestas-revisor.md`](respuestas-revisor.md).
6. **Presentación:** panel de clientes (ficha 018, hallazgos de la 170), por qué julio es raro, la columna 100 y la validación sin fuga. Guía: [`../evento/storytelling.md`](../evento/storytelling.md).

## Historial de decisiones

| Fecha | Decisión | Ficha |
|---|---|---|
| 2 dic | v1: forma × nivel; ajustes de forma = ruido | [001](experimentos/001-forma-x-nivel-v1.md) |
| 2 dic | Nivel de octubre ≈ 0.200, estimado con los envíos 01 y 02 | [002](experimentos/002-nivel-octubre.md) |
| 3 dic | P2 (forma que depende del nivel) descartada | [003](experimentos/003-p2-forma-por-nivel.md) |
| 3 dic | El ranking público no distingue cambios de forma < 0.002: no gastar envíos en eso | [`validacion.md`](validacion.md) |
| 2–3 dic (noche) | Forma cerca del techo; octubre tipo junio; 3 finales que cubran el nivel; banco de 66 variantes (014, 016) y panel (018) | [009](experimentos/009-forma-episodica-contraste.md), [010](experimentos/010-nivel-abc.md), [011](experimentos/011-trio-finales.md) |
| 3 dic, 01:30 | Revisor: 019 aprobada (3 tríos de semillas, 6/6); trío auditado; unidades del ABC corregidas | [R01](experimentos/R01-revision-v0.md) |
| 3 dic, 01:30–02:00 | Envíos 04 y 05; terna 03 + 04 + 05; fichas 101, 151, 170 y `banco019` no aprobadas; forma 019 congelada | [R02](experimentos/R02-columna-100-y-sondeo.md), [R03](experimentos/R03-finales.md), [R12–R15](respuestas-revisor.md) |
| 3 dic, 11:30 | Revisor: finales reproducibles desde `develop`; `ens019` y "9 semillas" descartados; cola cerrada | [R16](respuestas-revisor.md) |
| 3 dic, 11:45 | Revisor: el ranking público está agotado (ni con las 6 tasas públicas se mejora la terna); la única palanca es el nivel desde los datos | [R04](experimentos/R04-valor-de-la-informacion.md) |
| 3 dic, 11:50 | Revisor: la ficha 200 no cumple la vara de R17 (EMQ propio: julio −36.6 %); modelo terminado; predicción del privado registrada | [R18](respuestas-revisor.md), [registro](../../envios/registro.md) |
| 3 dic, 11:50 | Investigador: banco de 208 variantes de forma (9 semillas, julio, selección anidada): ninguna pasa; nivel de octubre de la ficha 200 fuera del posterior en todos los métodos; cola con 14 filas abiertas de código, MVP y pitch | [200](experimentos/200-metodos-externos.md), [300](experimentos/300-catalogo-cambios.md), [400](experimentos/400-banco-forma-208.md) |
| 3 dic, 12:12 | Revisor: código reproducible (`.json` y `regenerar`, validador con reglas de sentido) y pitch aprobados; `.json` de 01–05 generados; fila 187 verificada; siguiente: MVP (366) y plan del sábado | [R20](respuestas-revisor.md) |
| 3 dic, 20:52 | Revisor: ficha 600 aprobada; una terna con formas nuevas gana solo +0.00009 (vara 0.0001): terna cerrada, sin más envíos; 8 equipos en la tabla pública | [R05](experimentos/R05-cartera-y-tabla.md), [R21](respuestas-revisor.md), [600](experimentos/600-finales-forma-verdad.md) |
| 3 dic, 21:08 | Revisor: la terna no depende del prior del ABC (τ hasta 0.15); MAE privado esperado más alto con ese prior (mediana 0.011); 601 y 602 reproducidas y descartadas; MVP y plan del sábado aprobados (falta el release `v1.1.0`) | [R06](experimentos/R06-prior-del-abc.md), [R22](respuestas-revisor.md) |
| 3 dic, 21:16 | Revisor: envío 06 (019, 0.200, γ 1.00) con predicción registrada: público 0.008674, en la mediana predicha; la terna 03 + 04 + 05 no cambia con la 6.ª observación | [R23](respuestas-revisor.md), [registro](../../envios/registro.md) |
| 3 dic, 21:22 | Revisor: sondear el público con 7 envíos identificaría los 6 perfiles públicos, pero con sus tasas exactas el privado gana +0.00004 (ruido): no se sondea; release `v1.1.0` en el PR #25 | [R24](respuestas-revisor.md) |
| 3 dic, 21:56 | Revisor: apuestas de forma 07–09 (F33, F52, F03) a pedido del humano: públicos 0.008851 / 0.008723 / 0.009056, dentro de lo predicho y peores que 06; factores de Bayes ≤ 0.94; la terna no cambia | [R07](experimentos/R07-apuestas-de-forma.md), [R25](respuestas-revisor.md) |
| 3 dic, 22:00 | Revisor: techo del error (R08): azar 58 %, deriva de octubre + forma 38 %, nivel y γ 5 %; más hardware solo ataca la forma (≤ 0.0007); no más apuestas; 03 + 04 + 05 marcados como finales propuestos en el registro | [R08](experimentos/R08-techo-del-error.md), [R27](respuestas-revisor.md) |
| 3 dic, 22:11 | Revisor: banco 604 corrido con la regla enmendada; ninguna de las 9 variantes (incluido el entrenamiento por fases) pasa la criba; la cola de modelo queda cerrada; no se sube nada | [604](experimentos/604-banco-variables.md), [R28](respuestas-revisor.md) |
| 4 dic, 12:48 | Revisor: R09, ninguna forma tipo rival supera a 019 (factor de Bayes 0.75–0.97); 701–706 del investigador descartadas (CatBoost y XGBoost incluidos); R10, mezcla C3 subida como envío 10: público 0.008768, dentro de lo predicho; la terna 03 + 04 + 05 no cambia | [R09](experimentos/R09-formas-rival.md), [R10](experimentos/R10-mezcla-de-ganadoras.md) |
