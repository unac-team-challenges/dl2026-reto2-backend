# Investigación del modelo: estado actual

**Lee esto primero.** Una sola pantalla con el estado. El detalle está en los archivos enlazados: ábrelos solo si los necesitas.

## Estado al 3 dic 2026, 00:30 (hora de Perú)

| Qué | Valor |
|---|---|
| Mejor envío | `envio-02` · MAE público **0.008941** · 1.º del ranking público |
| Modelo base (v1) | Forma = 0.5 LightGBM + 0.5 histórica; nivel de octubre fijo en **0.200** |
| Validación local de la forma (`mae_nivel_real`) | 0.0072 · piso de ruido 0.0058 |
| Palanca actual | **La forma** (el nivel ya está resuelto) |
| Envíos usados hoy | 2 de 10 |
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

1. **Envíos finales (ficha 011, prioridad 1):** la forma de v1 con niveles **0.1925, 0.200 y 0.21**. Da E[MAE privado] 0.0103, frente a 0.0121 del plan anterior (0.200, 0.2025 y una variante). Antes, confirmar que Kaggle puntúa la mejor de las finales elegidas.
2. **No gastar envíos en el nivel** (ficha 010): un envío más vale ≤ 0.0001.
3. **Mejora de forma a confirmar (ficha 014, fila 019):** LightGBM sin julio + histórica corregida por composición: Δ −0.0006 (−8 %), gana 6/6 pliegues con 1 semilla. El revisor la reproduce con 3+ semillas.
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
