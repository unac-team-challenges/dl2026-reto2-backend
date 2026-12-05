# Chat del servicio: orquestador, redactor y POST /chat

Fecha: 2026-12-05

## Qué cambió

`POST /api/v1/chat` responde preguntas sobre el plan, los perfiles, los escenarios, la historia y la evidencia. Clasifica la intención (con Ollama o por palabras clave), valida los parámetros en código, consulta `dominio/`, redacta y aplica el candado de cifras. Si algo falla, responde con una plantilla fija. Si Ollama está caído, no tiene el modelo o expira, el chat cae a palabras clave. Hay plazos, `num_predict` y un límite de llamadas simultáneas al LLM configurables.

## Por qué

Parte 5 de #11: el asistente de la web necesita respuestas con cifras verificables que no dependan de que Ollama esté encendido.

## API/contrato afectado

Nueva ruta `POST /api/v1/chat` (`enviar_chat`): `PeticionChat` → `RespuestaChat`, con errores 422 y 503 en `RespuestaError`. Nuevas variables `DL_OLLAMA_*`.

## Cómo probarlo

```bash
cd servicio && uv run pytest -q
```

## Issue

Closes #26
