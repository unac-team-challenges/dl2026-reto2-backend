# Diseño: arquitectura del servicio FastAPI (P1)

Complementa [`2026-12-05-python-llm-local-design.md`](2026-12-05-python-llm-local-design.md), que sigue siendo la autoridad sobre el chatbot, las intenciones y las reglas de alcance. Este documento fija la estructura de carpetas, el contrato de la API, el proceso de construcción y la documentación. Issue: #11.

## Intención

El backend es de donde salen los datos: `modelo/` entrena y `mvp/exportar.py` escribe `datos.json`. El servicio local expone esos datos y el chatbot por una API que el frontend consuma sin adivinar rutas, métodos ni formas. El contrato (OpenAPI/Swagger) es la fuente única para ambos lados.

## Objetivos

- Servicio FastAPI en `backend/servicio/` con capas claras: rutas, esquemas, dominio, chat, LLM.
- Contrato OpenAPI versionado en git (`servicio/openapi.json`) y comprobado por una prueba: si la app cambia y el archivo no, falla.
- Logs estructurados con id de petición, sin guardar el texto de las preguntas.
- Pruebas que corren sin Ollama (modelo falso) y sin los datos de la competencia (`datos.json` de prueba pequeño dentro de `tests/`).
- Documentación viva: `ARCHITECTURE.md`, `CLAUDE.md` ampliado y una carpeta `changelog/` con un archivo por cambio.

## No objetivos (de este PR)

- Balanceador de carga: el servicio corre en `127.0.0.1` para una persona y Ollama es el cuello de botella; un balanceador no aporta.
- Roles y login: no hay usuarios ni red. Si un día se aloja para varias personas, se añade autenticación y roles en un diseño nuevo.
- Medición de Ollama en laptop de 8 GB, CLI, servidor MCP, ruta `exportar` y servir el `dist/` del frontend desde FastAPI: van después (P2 y P3 del plan anterior).
- Tocar `modelo/`, `envios/` o el contrato `datos.json`.

## Antiobjetivos

- Un `/chat` que invente cifras: toda cifra sale de una función de `dominio/` (regla 1 del diseño anterior).
- Que el frontend tenga que conocer rutas de memoria: el `openapi.json` debe ser suficiente para generar sus tipos.

## Estructura

```
backend/servicio/
  pyproject.toml         # entorno propio (fastapi, uvicorn, pydantic-settings, langchain-ollama, pytest, httpx, ruff)
  openapi.json           # contrato versionado, generado por scripts/exportar_openapi.py
  scripts/exportar_openapi.py
  app/
    main.py              # fábrica create_app(): rutas, CORS, middleware, manejo de errores
    config.py            # Settings (pydantic-settings): datos_path, host, puerto, modelo_ollama, orígenes CORS
    logging.py           # logs JSON, id de petición, sin cuerpo de preguntas
    errores.py           # ErrorDeDominio -> respuesta JSON uniforme
    api/
      deps.py            # dependencias: Settings, Datos cargados, cliente LLM
      v1/{salud,chat}.py
    schemas/             # modelos pydantic de entrada y salida, con ejemplos
    dominio/
      calculo.py         # tasas() y plan(): mismas fórmulas que frontend/src/nucleo.ts
      datos.py           # carga y validación de datos.json (version: 1)
      consulta.py        # funciones por intención, sin LLM
    chat/
      intenciones.py     # enum cerrado y plantillas fijas
      orquestador.py     # intención + parámetros validados en código
      redactor.py        # texto con el LLM
      candado.py         # cada cifra del texto debe estar en el resultado; frases prohibidas
      palabras_clave.py  # clasificador de respaldo sin Ollama
    llm/
      cliente.py         # ChatOllama; Protocol con una implementación falsa para pruebas
  tests/{dominio,chat,api,contrato}/ + fixtures/datos_prueba.json
backend/ARCHITECTURE.md
backend/changelog/{README.md, plantilla.md, AAAA-MM-DD-<issue>-<slug>.md}
backend/CLAUDE.md        # extendido: mapa, comandos, reglas del servicio
```

## Contrato de la API

Decisión del 5 dic (del humano y del equipo del frontend): **el servicio solo ofrece dos cosas**. `plan`, `perfiles`, `escenarios`, `historia` y `evidencia` ya los calcula `nucleo.ts` a partir de `datos.json`; pedirlos al servicio duplicaría el cálculo y ataría la web a él.

- Prefijo `/api/v1`. Cada ruta tiene `operation_id` estable, `summary`, `tags`, modelos de respuesta y de error (`RespuestaError`) y ejemplos.
- `GET /api/v1/salud` (`obtener_salud`): indica si el servicio, los datos y Ollama están encendidos. Siempre responde 200.
- `POST /api/v1/chat` (`enviar_chat`): el asistente. Cuerpo `{mensaje, historial (máx. 4 turnos), controles}`; respuesta `{respuesta, intencion, fuente: "llm"|"plantilla", resultado}`. Si el servicio o Ollama fallan, la web cae a las respuestas locales de `respuestas.ts`.
- Códigos de `/chat`: 200, 422 (validación) y 503 (datos no cargados). `capacidad` en `controles` es una fracción de 0 a 1.
- `dominio/consulta.py` sigue existiendo, pero solo como lo que el chat consulta por dentro; no se expone por HTTP.
- Esto reemplaza `POST /chat` y `GET /salud` sin prefijo del diseño anterior.
- El frontend genera sus tipos desde `openapi.json` con `openapi-typescript`; esa parte la hace el equipo del frontend en su repo.

## Proceso de construcción

1. Plan por tareas (`writing-plans`) con este documento y el anterior como especificación.
2. **Agente desarrollador** construye todo el código por tareas, con TDD, y deja un commit por tarea.
3. **Agente revisor**, con contexto limpio, revisa el código contra los dos diseños y la lista de verificación de abajo. Devuelve hallazgos con severidad.
4. El desarrollador corrige los hallazgos importantes. Máximo **3 iteraciones** de revisión. Si tras la tercera quedan hallazgos, se entregan al humano tal cual.
5. PR contra `develop` con `Closes #11`, sección «Agente de IA» y el archivo de `changelog/`. Sin `Co-Authored-By`.

## Lista de verificación del revisor

- Todas las rutas del contrato existen, con el método y los códigos indicados, y `openapi.json` coincide con la app.
- Ninguna cifra de `/chat` sale del LLM sin pasar por el candado; con el modelo falso que inventa una cifra, la respuesta es la plantilla.
- `calculo.py` reproduce los casos de `frontend/src/nucleo.test.ts` (mismas entradas, mismas salidas).
- Los logs no contienen el texto de `mensaje`.
- El servicio escucha en `127.0.0.1` y CORS solo permite los orígenes de la lista.
- `modelo/`, `envios/` y `mvp/exportar.py` sin cambios; `datos.json` y datos de la competencia fuera de git.
- `ARCHITECTURE.md`, `CLAUDE.md` y el changelog del cambio existen y coinciden con el código.

## Decisiones mías (revisables)

- Rutas y `operation_id` en español, como el resto del proyecto.
- `pydantic-settings` y `pyproject.toml` con `uv`; Python 3.13 como el resto del repo.
- `datos.json` de prueba propio en `tests/fixtures/`, porque el real es local y no se versiona (D5).
- LangChain se escribe según su documentación oficial (`langchain-ollama`, `ChatOllama.with_structured_output`); las versiones se fijan al implementar tras consultar esa documentación.

## Qué se deja al implementador

Nombres internos de funciones, texto de los prompts y plantillas, puerto si 8000 choca, formato exacto de los logs JSON.
