# Contrato openapi.json versionado

Fecha: 2026-12-05

## Qué cambió

`servicio/openapi.json` es el contrato versionado de la API (`obtener_salud`, `enviar_chat`). `scripts/exportar_openapi.py` lo regenera y `--comprobar` falla si está desactualizado. Las pruebas de `tests/contrato/` fijan los `operationId`, las rutas bajo `/api/v1`, los errores 422 y 503 y la capacidad como fracción 0–1.

## Por qué

Parte 6 de #11: el frontend genera sus tipos con `openapi-typescript` a partir de este archivo, así que backend y web no pueden desalinearse.

## API/contrato afectado

Ninguna ruta nueva. Se añade `openapi.json`, y `RespuestaSalud` gana descripciones.

## Cómo probarlo

```bash
cd servicio && uv run python scripts/exportar_openapi.py --comprobar && uv run pytest -q tests/contrato
```

## Issue

Closes #28
