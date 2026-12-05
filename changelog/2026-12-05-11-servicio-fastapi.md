# Servicio FastAPI local con chat y contrato OpenAPI

Fecha: 2026-12-05

## Qué cambió

Nace `servicio/`, un servicio FastAPI local (solo `127.0.0.1`) con su propio entorno `uv`. El issue #11 se entrega en siete partes, cada una en su PR:

1. Diseño, plan y esqueleto con `GET /api/v1/salud` (#12).
2. Dominio: `calculo.py` (`tasas` y `plan`), carga y validación de `datos.json`, y consultas por intención (#16).
3. API reducida a `/salud` y `/chat`; carga perezosa de datos y logs sin cuerpo ni valores de ruta (#18).
4. Base del chat: intenciones, clasificador por palabras clave, candado de cifras y cliente LLM con versión falsa. *Llega en las partes 4–6.*
5. `POST /api/v1/chat` con orquestador, redactor y plantillas de respaldo. *Llega en las partes 4–6.*
6. Contrato `servicio/openapi.json` y `scripts/exportar_openapi.py`, con una prueba que compara la app con el archivo. *Llega en las partes 4–6.*
7. Documentación viva: `ARCHITECTURE.md`, `CLAUDE.md` ampliado, esta carpeta `changelog/`, casillas en la plantilla de PR y los jobs `servicio` y `changelog` del CI.

## Por qué

El MVP quiere un asistente de IA local que responda solo con cifras de nuestros datos. El servicio hace de candado: toda cifra sale de una función de `dominio/` y, si el texto del modelo trae una cifra que no está en el resultado, responde una plantilla fija. El 5 dic se decidió que el servicio ofrezca solo `/salud` y `/chat`: plan, perfiles, escenarios, historia y evidencia los calcula `nucleo.ts` en la web. Sin balanceador ni roles: una persona, una máquina.

## API/contrato afectado

- `GET /api/v1/salud` (`obtener_salud`): `{servicio, datos, ollama}`; siempre 200.
- `POST /api/v1/chat` (`enviar_chat`): `{mensaje, historial (máx. 4 turnos), controles}` → `{respuesta, intencion, fuente: "llm" | "plantilla", resultado}`; 200, 422 y 503. `capacidad` es una fracción de 0 a 1. *Llega en las partes 4–6.*
- Errores: `RespuestaError {detalle, codigo}`.
- `datos.json` (`version: 1`) no cambia; `modelo/`, `envios/` y `mvp/exportar.py` tampoco.

## Cómo probarlo

```bash
cd servicio
uv sync
uv run pytest -q
uv run ruff check
uv run python -m app.main      # 127.0.0.1:8000; luego GET /api/v1/salud
```

## Issue

Closes #11
