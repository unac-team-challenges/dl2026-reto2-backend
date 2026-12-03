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

1. **P3, mejoras de la forma:** filas 004–007 de [`cola.md`](cola.md). Ganancia esperada menor de 0.002 cada una; pueden sumar en mezcla.
2. **Búsqueda de ideas nuevas:** el investigador revisa competencias de propensión a crédito y de estimación de tasas por grupo.
3. **Elección de los 3 envíos finales (vie 4 dic, antes de las 5:00 pm):**
   - `envio-02` (nivel 0.200);
   - la misma forma con nivel 0.2025;
   - la mejor variante aprobada de P3, o un nivel intermedio como cobertura.

## Historial de decisiones

| Fecha | Decisión | Ficha |
|---|---|---|
| 2 dic | v1: forma × nivel; ajustes de forma = ruido | [001](experimentos/001-forma-x-nivel-v1.md) |
| 2 dic | Nivel de octubre ≈ 0.200, estimado con los envíos 01 y 02 | [002](experimentos/002-nivel-octubre.md) |
| 3 dic | P2 (forma que depende del nivel) descartada | [003](experimentos/003-p2-forma-por-nivel.md) |
| 3 dic | El ranking público no distingue cambios de forma < 0.002: no gastar envíos en eso | [`validacion.md`](validacion.md) |
