# Investigación del modelo: estado actual

**Lee esto primero.** Una sola pantalla con el estado. El detalle está en los archivos enlazados: ábrelos solo si los necesitas.

## Estado al 3 dic 2026, 13:00 (hora de Perú)

| Qué | Valor |
|---|---|
| Mejor envío público | `envio-02` · **0.008941** (forma v1, nivel 0.200). Con forma 019: `envio-05` 0.009284, `envio-03` 0.009714, `envio-04` 0.010141 |
| Modelo | Forma **019** (LightGBM sin julio + histórica corregida por composición), **congelada** (R15, R16). Nivel de octubre ≈ 0.2008 |
| Validación local de la forma (`mae_nivel_real`) | 019: 0.0065 (v1: 0.0072) · piso de ruido 0.0058 |
| Finales propuestos ([R03](experimentos/R03-finales.md)) | **03 + 04 + 05**, E[MAE privado del mejor] 0.01025. Se regeneran idénticos desde `develop` (R16) |
| Qué puede cambiar la terna | Un nivel de octubre más preciso desde las variables (R17, [R04](experimentos/R04-valor-de-la-informacion.md): vale −0.00037; ficha 200 en curso). Las formas nuevas (≤ 0.0001) y los envíos-sondeo, no. Plazo: vie 4 dic, 12:00 pm |
| Envíos del día UTC 3 dic (hasta 7:00 pm de Perú) | 5 de 10 |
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
2. **Código de los finales en `main`** antes del vie 4 dic, 5:00 pm: PR `release` de `develop` a `main` (lo fusiona el humano). Después, el humano marca 03, 04 y 05 en Kaggle.
3. **Nivel desde los datos (ficha 200, R17):** es la única palanca que queda. Vara: error ≤ 1.5 % en cada mes sin ver su `TARGET`, julio incluido.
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
| 3 dic, 12:00 | Revisor: finales reproducibles desde `develop`; `ens019` y "9 semillas" descartados; cola cerrada | [R16](respuestas-revisor.md) |
| 3 dic, 13:00 | Revisor: el ranking público está agotado (ni con las 6 tasas públicas se mejora la terna); la única palanca es el nivel desde los datos | [R04](experimentos/R04-valor-de-la-informacion.md) |
