# ARCHITECTURE.md — servicio local del Reto 2

Cómo está armado el backend y, sobre todo, `servicio/` (FastAPI). Diseños de origen: [arquitectura del servicio](docs/superpowers/specs/2026-12-05-servicio-fastapi-arquitectura-design.md) y [chatbot local](docs/superpowers/specs/2026-12-05-python-llm-local-design.md) (este último manda en el chatbot, las intenciones y el alcance).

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

| Ruta | Para qué |
|---|---|
| `GET /api/v1/salud` | `{servicio, datos, ollama}`. Siempre responde 200. `ollama` es `true` solo si Ollama responde y tiene descargado el modelo configurado (sondeo de `GET /api/tags`, tope de 1,5 s). |
| `POST /api/v1/chat` | Asistente con candado de cifras. Cuerpo `{mensaje (1–500 caracteres), historial (máx. 4 turnos; se valida pero hoy no se usa), controles: {capacidad, escenario}}`, respuesta `{respuesta, intencion, fuente: "llm" \| "plantilla", resultado}`. Códigos 200, 422 (petición inválida) y 503 (sin `datos.json`). Fuera de alcance o sin parámetros suficientes responde 200 con una frase fija. |

Plan, perfiles, escenarios, historia y evidencia **no se piden al servicio**: los calcula `nucleo.ts` en la web a partir de `datos.json`. Si el servicio o Ollama fallan, la web cae a sus respuestas locales (`respuestas.ts`). `capacidad` es una **fracción de 0 a 1** (25 % es `0.25`) en todo el sistema.

## 3. Mapa de carpetas de `servicio/`

```text
servicio/
  openapi.json           contrato versionado
  scripts/exportar_openapi.py  lo regenera (--comprobar: falla si difiere)
  pyproject.toml         entorno propio con uv (fastapi, uvicorn, pydantic-settings, langchain-ollama; dev: pytest, httpx, ruff)
  uv.lock
  app/
    main.py              create_app(): CORS, middleware de logs, errores y rutas; ejecutar() arranca uvicorn
    config.py            Settings (variables DL_*): datos_path, host (solo 127.0.0.1), puerto, modelo_ollama, ollama_url, plazos y concurrencia de Ollama, origenes_cors
    logging.py           logs JSON y MiddlewareAcceso: X-Request-ID, método, ruta sin valores, estado, ms
    errores.py           RespuestaError {detalle, codigo} y errores de dominio (404, 422, 503)
    api/
      deps.py            obtener_settings, obtener_datos (carga perezosa), cliente LLM y puerta de concurrencia
      v1/salud.py        GET /salud
      v1/chat.py         POST /chat
    chat/
      intenciones.py     lista cerrada de intenciones, frases fijas y plantillas
      orquestador.py     clasificar, validar, consultar, redactar, verificar; PuertaLLM acota llamadas simultáneas
      palabras_clave.py  clasificador sin LLM (respaldo)
      redactor.py        formatea el resultado y pide el texto al LLM
      candado.py         verificar(): cada cifra del texto debe estar en el resultado
    llm/
      cliente.py         ClienteLLM (Protocol), ClienteOllama (langchain-ollama) y ClienteFalso para pruebas
      prompts.py         prompts del clasificador y del redactor
    dominio/             lógica pura, sin LLM ni HTTP
      calculo.py         tasas() y plan(): mismas fórmulas que frontend/src/nucleo.ts
      datos.py           cargar_datos(): lee y valida datos.json
      consulta.py        una función por intención (plan, perfil, escenarios, historia, evidencia); no se exponen por HTTP
    schemas/           modelos pydantic: consultas.py (resultados) y chat.py (petición y respuesta de /chat)
  tests/                 pytest sin Ollama ni datos de la competencia (fixtures/datos_prueba.json, inventado)
```

## 4. Flujo del chat y el candado

El límite del chat es código, no una instrucción al modelo (enfoque B del diseño).

```text
mensaje + historial + controles
  1. Clasificar   el LLM (o, sin Ollama, palabras clave) elige una intención de una lista cerrada y extrae parámetros
  2. Validar      el código comprueba intención, perfil, capacidad 0–1 y escenario contra datos.json; si falla, frase de aclaración
                  (capacidad y escenario salen de `controles` si el mensaje no los dice; un perfil solo vale si el mensaje lo nombra)
  3. Consultar    dominio/consulta.py calcula el resultado (aquí nace toda cifra)
  4. Redactar     el LLM escribe un texto corto a partir del resultado ya formateado, no de datos.json
  5. Candado      cada cifra del texto debe estar en el resultado; se rechazan frases prohibidas («ganamos», «somos 1.º»…)
  6. Plantilla    si el candado falla, o el LLM no está, responde la plantilla fija de la intención (fuente: "plantilla")
```

Si Ollama está apagado, no tiene el modelo, no responde a tiempo o ya hay `DL_OLLAMA_CONCURRENCIA` preguntas usando el modelo, el chat responde igual: clasifica por palabras clave y redacta con la plantilla. Nunca devuelve error por culpa del LLM.

Sin conversaciones guardadas: el historial vive en el navegador y llega acotado a 4 turnos; hoy se valida pero no se usa.

## 5. Contrato OpenAPI

`servicio/openapi.json` es el contrato versionado; el frontend genera sus tipos desde él (`openapi-typescript`, en su repo). Una prueba compara la app con el archivo y falla si difieren. Para regenerarlo o comprobarlo:

```bash
cd servicio && uv run python scripts/exportar_openapi.py              # lo regenera
cd servicio && uv run python scripts/exportar_openapi.py --comprobar  # sale con 1 si está desactualizado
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

Variables `DL_*` (`app/config.py`):

| Variable | Por defecto | Para qué |
|---|---|---|
| `DL_DATOS_PATH` | `../frontend/public/datos.json` | dónde está `datos.json` |
| `DL_PUERTO` | `8000` | puerto en `127.0.0.1` |
| `DL_MODELO_OLLAMA` | `qwen3:0.6b` | modelo de Ollama para clasificar y redactar |
| `DL_OLLAMA_URL` | `http://127.0.0.1:11434` | dirección de Ollama |
| `DL_OLLAMA_TIMEOUT_CLASIFICAR` | `15` | segundos de espera de cada lectura al clasificar; si se pasa, palabras clave |
| `DL_OLLAMA_TIMEOUT_REDACTAR` | `30` | segundos de espera de cada lectura al redactar; si se pasa, plantilla |
| `DL_OLLAMA_CONCURRENCIA` | `2` | preguntas que pueden usar el modelo a la vez; las demás responden sin él |
| `DL_ORIGENES_CORS` | `127.0.0.1:5173`, `127.0.0.1:4173` y los de Tauri | orígenes permitidos (lista JSON) |

### Con Ollama

Sin Ollama el chat funciona por palabras clave y plantilla. Para probar con el modelo:

```bash
ollama pull qwen3:0.6b                      # o el que pongas en DL_MODELO_OLLAMA
cd servicio && uv run python -m app.main
curl -s http://127.0.0.1:8000/api/v1/salud  # "ollama": true si responde y tiene el modelo
curl -s http://127.0.0.1:8000/api/v1/chat -H 'Content-Type: application/json' \
  -d '{"mensaje": "¿A quién llamo primero con el 25 %?"}'
```

Con otro modelo: `DL_MODELO_OLLAMA=<modelo> uv run python -m app.main` (tiene que estar descargado). Medido con `qwen3:0.6b` en CPU: unos 11 s la primera respuesta (carga del modelo) y unos 4,5 s las siguientes; `fuente: "llm"` si el texto pasó el candado.

## 8. Cómo probar

```bash
cd servicio
uv run pytest -q       # sin Ollama ni datos reales
uv run ruff check
```

El CI (`.github/workflows/ci.yml`) corre lo mismo en el job `servicio`, y el job `changelog` exige una entrada nueva cuando un PR toca `servicio/`.
