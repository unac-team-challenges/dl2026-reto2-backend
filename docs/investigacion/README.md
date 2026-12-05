# Investigación del modelo: estado actual

**Lee esto primero.** Una sola pantalla con el estado. El detalle está en los archivos enlazados: ábrelos solo si los necesitas.

## Estado al 5 dic 2026: modelo cerrado y privado publicado

| Qué | Valor |
|---|---|
| **Resultado privado** (publicado vie 4 dic, 7:00 pm) | Finales 03 + 05 + 11: **12.º con 0.005530** (el de `envio-03`). Corte del 10.º: 0.005250; 1.º: 0.004308. El **06**, que no marcamos, sacó **0.004181** y habría sido 1.º. La predicción registrada (0.0056–0.0166) no cayó en su banda: el real quedó por debajo del p05. Ficha: [R16](experimentos/R16-privado-vs-prediccion.md); tabla completa en [`registro.md`](../../envios/registro.md) |
| **Finales marcados en Kaggle** | **03 + 05 + 11** (el humano, 14:42). 04 sale y entra 11 como cobertura de un octubre «tipo D1» ([ficha R15](experimentos/R15-terna-con-d1.md)): 1.ª de 220 ternas en valor esperado y en peor caso (0.01108 frente a 0.01200) |
| Mejor envío público | `envio-11` · **0.008250** (D1, panel reciente: LightGBM solo con agosto + si el cliente recibió crédito el mes anterior). `envio-12` 0.008264 (½ D1 + ½ 019). `envio-06` 0.008674 (019) |
| Modelo | Base: forma **019** (LightGBM sin julio + histórica corregida por composición), nivel 0.200. Cobertura: D1. Ninguna variante gana a 019 en validación local (fichas 701–711 y R09–R15) |
| Validación local de la forma (`mae_nivel_real`) | 019: 0.0065 (v1: 0.0072) · piso de ruido 0.0058 |
| Tabla pública (4 dic, 13:12) | **5.º de 12 equipos**; pasaban los 10 mejores del **privado** (14 perfiles), publicado ese día a las 7:00 pm (resultado arriba) |
| Envíos del día UTC 4 dic | 7 de 10 (06–12); los 3 restantes no se usaron: ningún candidato pasaba una regla |
| Reproducibilidad | Todos los envíos con tag `envio-NN` en GitHub; 03–06, 10, 11 y 12 regenerados al bit el 4 dic. Código del 11: `modelo/experimentos/apuestas_d.py` (PR #43) |
| Resumen para el pitch y el MVP | [`cierre-kaggle.md`](cierre-kaggle.md) |

## Archivos

| Archivo | Para qué |
|---|---|
| [`hallazgos.md`](hallazgos.md) | Hechos verificados de los datos. No repetirlos. |
| [`validacion.md`](validacion.md) | Cómo se mide una idea y los umbrales para aceptarla. |
| [`cola.md`](cola.md) | Propuestas del investigador y su estado. |
| [`experimentos/R16-privado-vs-prediccion.md`](experimentos/R16-privado-vs-prediccion.md) | Qué predijimos del privado, qué pasó y qué se aprende (4–5 dic). |
| [`experimentos/`](experimentos/) | Una ficha por experimento (`000-plantilla.md` para nuevas). |
| [`fuentes-externas.md`](fuentes-externas.md) | Papers y proyectos revisados. |
| [`../../envios/registro.md`](../../envios/registro.md) | Todos los envíos a Kaggle. |
| [`../agentes/README.md`](../agentes/README.md) | Roles (revisor, investigador) y flujo de trabajo. |

## Próximos pasos

1. **Modelo cerrado.** No se hacen más envíos ni cambios de forma.
2. **Hecho (5 dic):** el ranking privado ya se contrastó con lo predicho (R15: E[mejor de 3] ≈ 0.0105, peor caso 0.0111; real 0.005530) en la ficha [R16](experimentos/R16-privado-vs-prediccion.md).
3. **Código del 11 en `main`:** fusionar el PR #43 en `develop` y hacer el release a `main` (decisión del humano).
4. **Rúbrica de la semifinal:** cuando llegue (no está en el repo al 5 dic), actualizar [`../evento/evaluacion.md`](../evento/evaluacion.md).
5. **Pitch y MVP:** usar las cifras de [`cierre-kaggle.md`](cierre-kaggle.md).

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
| 4 dic, 13:11 | Revisor: apuesta D1 (panel reciente, ficha 707) como envío 11: público 0.008250, el mejor propio (5.º de 12); envío 12 (½ D1 + ½ 019): 0.008264. Datos sintéticos (R12), terna libre (R11) y patrón por columna (710) descartados | [R11](experimentos/R11-terna-libre.md), [R12](experimentos/R12-datos-sinteticos.md), [R13](experimentos/R13-apuesta-panel-reciente.md), [R14](experimentos/R14-envio-12-d1e9.md) |
| 4 dic, 14:42 | Revisor + humano: ABC con 12 observaciones y 3 verdades (019, intermedia D1e9 y D1; factores de Bayes 1.75 y 1.54 frente a 019). Finales **03 + 05 + 11**, marcados por el humano. Modelo cerrado | [R15](experimentos/R15-terna-con-d1.md), [registro](../../envios/registro.md) |
| 4 dic, 7:00 pm | Privado publicado: finales 03 + 05 + 11 quedan 12.º con 0.005530 (corte del 10.º 0.005250; 1.º 0.004308); el 06, no marcado, habría sido 1.º con 0.004181. La predicción registrada no cayó en su banda; la regla del 3 dic se cumplió (el ABC no describía bien octubre). Ficha de contraste hecha el 5 dic | [R16](experimentos/R16-privado-vs-prediccion.md), [registro](../../envios/registro.md) |
