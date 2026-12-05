# Chat: capacidad inválida, perfil inventado y /salud con Ollama real

Fecha: 2026-12-05

## Qué cambió

- `POST /api/v1/chat`: los `controles` solo dan la capacidad si el mensaje no la dijo. Si el mensaje dice una capacidad que no vale (25, «250 %», booleano, texto), responde la frase de aclaración (200, `fuente: "plantilla"`) en vez de usar en silencio la de los controles. `-0.0` se normaliza a `0.0`.
- `controles.capacidad` es estricta: `true` y `"0.5"` dan 422; los enteros 0 y 1 siguen valiendo.
- Un perfil que propone el LLM solo vale si el mensaje lo nombra («P16», «p16», «p3», «perfil 3»); si no, se descarta y se pide aclarar.
- `GET /api/v1/salud`: `ollama` es el resultado real del sondeo (Ollama responde y tiene descargado el modelo configurado, tope de 1,5 s); antes era siempre `false`.
- Descripciones: `historial` se acepta y valida pero hoy no se usa; `respuesta` se muestra como texto plano.

Sigue a [`2026-12-05-26-servicio-chat.md`](2026-12-05-26-servicio-chat.md).

## Por qué

Hallazgos de la revisión de la parte 5 (#26) y una prueba real con `qwen3:0.6b`, que inventó `perfil: "P16"` para «qué pasó en el escenario envio-06».

## API/contrato afectado

`openapi.json` regenerado: cambian las descripciones de `PeticionChat.historial`, `RespuestaChat.respuesta`, `RespuestaSalud.ollama` y de las dos rutas. Sin rutas ni campos nuevos; `controles.capacidad` rechaza booleanos y cadenas.

## Cómo probarlo

```bash
cd servicio && uv run pytest -q && uv run python scripts/exportar_openapi.py --comprobar
```

## Issue

Closes #26
