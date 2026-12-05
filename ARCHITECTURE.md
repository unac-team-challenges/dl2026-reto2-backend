# ARCHITECTURE.md — servicio local del Reto 2

Cómo está armado el backend y, sobre todo, `servicio/` (FastAPI). Diseños de origen: [arquitectura del servicio](docs/superpowers/specs/2026-12-05-servicio-fastapi-arquitectura-design.md) y [chatbot local](docs/superpowers/specs/2026-12-05-python-llm-local-design.md) (este último manda en el chatbot, las intenciones y el alcance).

> **Estado.** Lo marcado «llega en las partes 4–6» es parte del diseño, pero su código aún no está en `develop`: el chat (partes 4 y 5) y el contrato `openapi.json` (parte 6). Hoy existen el esqueleto, el dominio, `GET /api/v1/salud`, la carga de datos y los logs seguros.

## 1. De dónde salen los datos

```text
modelo/pipeline.py ──► mvp/exportar.py ──► datos.json ──┬─► frontend (src/nucleo.ts: plan, perfiles, escenarios, historia, evidencia)
 (entrena y valida)    (contrato version: 1)             └─► servicio/ (lo lee para consultar y para el chat)
```

- `mvp/exportar.py` escribe `../frontend/public/datos.json` (o la ruta de `DL_DATOS_JSON`). Trae agregados de la competencia: **no se versiona** (D5, `.gitignore`).
- El servicio lo busca en esa misma ruta; se cambia con `DL_DATOS_PATH`. Lo valida al cargar (`app/dominio/datos.py`): versión 1, un valor por perfil, sin NaN ni infinitos, escenarios calculables. Los campos nuevos y aditivos del exportador se ignoran.
- `modelo/`, `envios/` y `mvp/exportar.py` no dependen del servicio.

## 2. Qué hace el servicio

Decisión vigente (5 dic): **solo dos rutas.**

| Ruta | Para qué | Estado |
|---|---|---|
| `GET /api/v1/salud` | Dice si el servicio, los datos y Ollama están arriba. Siempre responde 200. | existe |
| `POST /api/v1/chat` | Asistente con candado de cifras. Cuerpo `{mensaje, historial (máx. 4 turnos), controles}`, respuesta `{respuesta, intencion, fuente: "llm" \| "plantilla", resultado}`. Códigos 200, 422 y 503. | llega en las partes 4–6 |

Plan, perfiles, escenarios, historia y evidencia **no se piden al servicio**: los calcula `nucleo.ts` en la web a partir de `datos.json`. Si el servicio o Ollama fallan, la web cae a sus respuestas locales (`respuestas.ts`). `capacidad` es una **fracción de 0 a 1** (25 % es `0.25`) en todo el sistema.

## 3. Mapa de carpetas de `servicio/`

Lo que existe hoy:

```text
servicio/
  pyproject.toml         entorno propio con uv (fastapi, uvicorn, pydantic-settings, langchain-ollama; dev: pytest, httpx, ruff)
  uv.lock
  app/
    main.py              create_app(): CORS, middleware de logs, errores y rutas; ejecutar() arranca uvicorn
    config.py            Settings (variables DL_*): datos_path, host (solo 127.0.0.1), puerto, modelo_ollama, ollama_url, origenes_cors
    logging.py           logs JSON y MiddlewareAcceso: X-Request-ID, método, ruta sin valores, estado, ms
    errores.py           RespuestaError {detalle, codigo} y errores de dominio (404, 422, 503)
    api/
      deps.py            obtener_settings y obtener_datos (carga perezosa)
      v1/salud.py        GET /salud
    dominio/             lógica pura, sin LLM ni HTTP
      calculo.py         tasas() y plan(): mismas fórmulas que frontend/src/nucleo.ts
      datos.py           cargar_datos(): lee y valida datos.json
      consulta.py        una función por intención (plan, perfil, escenarios, historia, evidencia); no se exponen por HTTP
    schemas/consultas.py modelos pydantic de los resultados de consulta
  tests/                 pytest sin Ollama ni datos de la competencia (fixtures/datos_prueba.json, inventado)
```

Llega en las partes 4–6:

```text
servicio/
  openapi.json                 contrato versionado (parte 6)
  scripts/exportar_openapi.py  lo regenera (parte 6)
  app/
    api/v1/chat.py             POST /chat (parte 5)
    chat/                      intenciones, orquestador, redactor, candado, palabras clave (partes 4 y 5)
    llm/cliente.py             ChatOllama detrás de un Protocol, con una versión falsa para pruebas (parte 4)
```

## 4. Flujo del chat y el candado

El límite del chat es código, no una instrucción al modelo (enfoque B del diseño). *Llega en las partes 4–6.*

```text
mensaje + historial + controles
  1. Clasificar   el LLM (o, sin Ollama, palabras clave) elige una intención de una lista cerrada y extrae parámetros
  2. Validar      el código comprueba intención, perfil, capacidad 0–1 y escenario contra datos.json; si falla, frase fija
  3. Consultar    dominio/consulta.py calcula el resultado (aquí nace toda cifra)
  4. Redactar     el LLM escribe un texto corto a partir del resultado ya formateado, no de datos.json
  5. Candado      cada cifra del texto debe estar en el resultado; se rechazan frases prohibidas («ganamos», «somos 1.º»…)
  6. Plantilla    si el candado falla, o el LLM no está, responde la plantilla fija de la intención (fuente: "plantilla")
```

Sin conversaciones guardadas: el historial vive en el navegador y llega acotado a 4 turnos.

## 5. Contrato OpenAPI

*Llega en la parte 6.* `servicio/openapi.json` es el contrato versionado; el frontend genera sus tipos desde él (`openapi-typescript`, en su repo). Una prueba compara la app con el archivo y falla si difieren. Para regenerarlo:

```bash
cd servicio && uv run python scripts/exportar_openapi.py
```

Cambiar la API implica regenerar `openapi.json` y crear una entrada en [`changelog/`](changelog/README.md).

## 6. Decisiones

- **Sin balanceador.** Una persona, una máquina; el cuello de botella es Ollama y un balanceador no lo mejora.
- **Sin roles ni login.** No hay red ni usuarios. Si un día se aloja para varias personas, se diseña autenticación aparte.
- **Solo dos rutas.** El cálculo de plan, perfiles, escenarios, historia y evidencia ya existe en `nucleo.ts`; pedirlo al servicio duplicaría la lógica y ataría la web a él. `consulta.py` queda como lo que el chat consulta por dentro.
- **Carga perezosa de datos.** `datos.json` es local y puede faltar o no ser válido. El servicio arranca igual, `/salud` informa `datos: false` y las consultas fallan con 503. Si falta al arrancar, se reintenta en cada petición, así que no hace falta reiniciar. Una vez cargado no se relee: si el archivo cambia, se reinicia el servicio.
- **Logs sin cuerpo ni valores de ruta.** El cuerpo trae el texto de las preguntas del usuario. Se registran solo método, ruta con `{parametro}` en lugar de su valor, estado, milisegundos, id de petición y, si hubo excepción, su tipo. `access_log` de uvicorn se apaga porque registraría la query string. Los errores de validación no devuelven el valor recibido.
- **Solo `127.0.0.1`.** El servicio es local: `host` solo acepta `127.0.0.1` y CORS solo admite orígenes concretos (`127.0.0.1:5173`, `127.0.0.1:4173`, y los de Tauri), nunca `*`.
- **Candado de cifras.** Evita que el modelo pequeño (Qwen3 0.6B) invente números; el costo es que una respuesta puede caer a plantilla.
- **Dos copias de la fórmula.** `calculo.py` (Python) y `nucleo.ts` (TypeScript) calculan lo mismo; cada una se prueba contra los mismos casos.

## 7. Cómo correr

```bash
cd servicio
uv sync
uv run python -m app.main     # 127.0.0.1:8000, configurable con DL_PUERTO
```

**Nunca** `uvicorn app.main:app --host ...`: se salta la validación de `host` de `Settings` y el servicio podría quedar expuesto en la red. `python -m app.main` es la única forma soportada.

Variables `DL_*`: `DL_DATOS_PATH`, `DL_PUERTO`, `DL_MODELO_OLLAMA`, `DL_OLLAMA_URL`, `DL_ORIGENES_CORS`.

## 8. Cómo probar

```bash
cd servicio
uv run pytest -q       # sin Ollama ni datos reales
uv run ruff check
```

El CI (`.github/workflows/ci.yml`) corre lo mismo en el job `servicio`, y el job `changelog` exige una entrada nueva cuando un PR toca `servicio/`.
