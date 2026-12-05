# Documentación: estado del servicio tras las partes 4–6

Fecha: 2026-12-05

## Qué cambió

- `ARCHITECTURE.md`: sin notas de «llega en las partes 4–6». El mapa de carpetas describe todo lo que existe (`chat/`, `llm/`, `api/v1/chat.py`, `schemas/chat.py`, `openapi.json`, `scripts/exportar_openapi.py`). La tabla de rutas detalla `/salud` (con `ollama` real) y `/chat`. Nueva tabla de variables `DL_*`, incluidas `DL_OLLAMA_TIMEOUT_CLASIFICAR`, `DL_OLLAMA_TIMEOUT_REDACTAR` y `DL_OLLAMA_CONCURRENCIA`, y una sección para probar con Ollama (`ollama pull qwen3:0.6b`, `DL_MODELO_OLLAMA`, tiempos medidos en CPU).
- `CLAUDE.md` y `README.md`: sin notas de estado obsoletas.

Solo documentación: el servicio no cambia.

## Por qué

El chat (partes 4 y 5), el contrato `openapi.json` (parte 6) y los arreglos de #35 ya están en `develop`; la documentación seguía diciendo que faltaban.

## API/contrato afectado

Ninguno.

## Cómo probarlo

```bash
cd servicio && uv run pytest -q
```

## Issue

Closes #36
