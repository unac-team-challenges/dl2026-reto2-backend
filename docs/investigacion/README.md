# Investigación del modelo: estado actual

**Lee esto primero.** Una sola pantalla con el estado. El detalle está en los archivos enlazados: ábrelos solo si los necesitas.

## Estado al 3 dic 2026, 01:30 (hora de Perú)

| Qué | Valor |
|---|---|
| Mejor envío público | `envio-02` · **0.008941** · 2.º del ranking público al 3 dic 01:00 (1.º: 0.008273) · `envio-03` (019): 0.009714 |
| Modelo base (v1) | Forma = 0.5 LightGBM + 0.5 histórica; nivel de octubre fijo en **0.200** |
| Validación local de la forma (`mae_nivel_real`) | 0.0072 · piso de ruido 0.0058 |
| Revisión v0 ([R01](experimentos/R01-revision-v0.md)) | Forma **019** aprobada: `mae_nivel_real` LOMO 0.0065 (v1 0.0072). Trío listo, sin subir |
| Palanca actual | Cubrir nivel y contraste con las 3 finales (la nota es la mejor de las 3: confirmado) |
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
2. **No gastar envíos en el nivel** (ficha 010): un envío más vale ≤ 0.0001.
3. **Forma 019 aprobada (R01):** en `pipeline.py` (`validar 019`, `enviar … 019 γ`). Es la nueva base para medir ideas de forma. Respuestas del revisor: [`respuestas-revisor.md`](respuestas-revisor.md).
4. **Datos:** los meses son un panel de clientes con ID nuevo (ficha 018); el lag del objetivo no ayuda.
5. **La forma está cerca de su techo** (ficha 009): las filas 005–007 son de prioridad baja. 012 confirma v1 hacia adelante (0.00767) y descarta 007. 013 es un sondeo opcional de contraste, con la regla de decisión ya escrita.

## Historial de decisiones

| Fecha | Decisión | Ficha |
|---|---|---|
| 2 dic | v1: forma × nivel; ajustes de forma = ruido | [001](experimentos/001-forma-x-nivel-v1.md) |
| 2 dic | Nivel de octubre ≈ 0.200, estimado con los envíos 01 y 02 | [002](experimentos/002-nivel-octubre.md) |
| 3 dic | P2 (forma que depende del nivel) descartada | [003](experimentos/003-p2-forma-por-nivel.md) |
| 3 dic | El ranking público no distingue cambios de forma < 0.002: no gastar envíos en eso | [`validacion.md`](validacion.md) |
| 2–3 dic (noche) | Forma cerca del techo; octubre tipo junio; 3 finales que cubran el nivel; banco de 66 variantes (014, 016) y panel (018) | [009](experimentos/009-forma-episodica-contraste.md), [010](experimentos/010-nivel-abc.md), [011](experimentos/011-trio-finales.md) |
| 3 dic, 01:30 | Revisor: 019 aprobada (3 tríos de semillas, 6/6); trío auditado; unidades del ABC corregidas | [R01](experimentos/R01-revision-v0.md) |
