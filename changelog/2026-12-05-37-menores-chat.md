# Chat: redacción en texto plano, pruebas de mutaciones y ejemplo real

Fecha: 2026-12-05

## Qué cambió

- El texto del LLM se descarta (responde la plantilla, `fuente: "plantilla"`) si trae `<`, `http`, `[`, `]` o
  comillas invertidas, o si pasa de 600 caracteres (antes 1000).
- Pruebas nuevas: `disponible()` que lanza, escenario hallado por sufijo `-06`, redacción que no es texto y
  excepciones de `redactar` (`ErrorLLM` u otra) cuyo texto no llega al log.
- `openapi.json`: el ejemplo de `RespuestaChat` es un plan completo (`captado`, `no_molestados`, `filas`…) y
  su `respuesta` es la de la plantilla real; `Controles.escenario` dice que acepta «06» y «envio-06».

## Por qué

El frontend muestra la respuesta como texto plano: marcado o enlaces del modelo serían ruido o un riesgo.
Algunas ramas de defensa no tenían prueba que fallara al quitarlas, y el ejemplo del contrato no tenía la
forma real del plan.

## API/contrato afectado

`servicio/openapi.json`: ejemplo de `RespuestaChat` y descripción de `Controles.escenario`. Las rutas y los
tipos no cambian.

## Cómo probarlo

```bash
cd servicio && uv run pytest -q
cd servicio && uv run python scripts/exportar_openapi.py --comprobar
```

## Issue

Closes #37
