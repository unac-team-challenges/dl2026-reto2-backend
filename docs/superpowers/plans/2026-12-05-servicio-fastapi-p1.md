# Servicio FastAPI P1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir `backend/servicio/`: API FastAPI v1 de consulta sobre `datos.json`, `/chat` con candado de cifras y modelo falso, contrato `openapi.json` versionado, y la documentación viva (`ARCHITECTURE.md`, `CLAUDE.md`, `changelog/`).

**Architecture:** Capas `api/` → `dominio/` (puro, sin LLM) y `chat/` → `llm/` (Protocol con implementación falsa y Ollama). Settings con pydantic-settings; logs JSON con id de petición. El contrato sale de `app.openapi()` y se compara con `servicio/openapi.json`.

**Tech Stack:** Python ≥ 3.13, FastAPI, pydantic v2, pydantic-settings, uvicorn, langchain-ollama, pytest, httpx, ruff, uv.

**Spec:** `docs/superpowers/specs/2026-12-05-servicio-fastapi-arquitectura-design.md` (estructura, contrato, proceso) y `docs/superpowers/specs/2026-12-05-python-llm-local-design.md` (intenciones, reglas de alcance, candado). El segundo gana en chatbot; el primero en estructura y rutas.

## Global Constraints

- Todo bajo `backend/servicio/`; `modelo/`, `envios/`, `mvp/exportar.py` y el contrato `datos.json` (`version: 1`) no se tocan.
- Escucha solo `127.0.0.1`; CORS solo `http://127.0.0.1:5173`, `http://127.0.0.1:4173`, `tauri://localhost`, `http://tauri.localhost`.
- Rutas bajo `/api/v1`, `operation_id` estable en español, `GET` para consultas y `POST` solo `/chat`. Errores: 404 perfil/escenario, 422 validación, 503 datos no cargados, todos con `RespuestaError {detalle: str, codigo: str}`.
- Toda cifra de `/chat` sale de `dominio/consulta.py`; el candado la comprueba; si falla, plantilla fija con `fuente: "plantilla"`.
- Los logs nunca contienen el texto de `mensaje`.
- Historial de `/chat` acotado a 4 turnos (422 si llega más).
- Tests sin Ollama y sin datos de la competencia: `tests/fixtures/datos_prueba.json` inventado (4 perfiles).
- Sin `Co-Authored-By` ni «Generated with…»; commits Conventional Commits con `(#11)`; rama `feat/11-servicio-fastapi`.
- Antes de usar `langchain-ollama`, consultar su documentación oficial (context7 si está disponible; si no, la web oficial) y fijar versiones exactas.

## Review Focus

- `/chat` con modelo falso que devuelve una cifra inventada → respuesta es la plantilla (Task 7, 8).
- `mensaje` con comillas, saltos de línea, 5 000 caracteres o vacío → 422 o respuesta fija, nunca 500 (Task 8).
- `datos.json` ausente o con `version != 1` → `/salud` sigue vivo y las rutas de datos dan 503 (Task 3, 5).
- `capacidad` fuera de 0–1 (p. ej. `25` por confundirla con un porcentaje), `NaN`, perfil `P99` → 422/404 con `RespuestaError` (Task 5).
- `openapi.json` desactualizado → la prueba falla con instrucción de regenerar (Task 9).
- Ollama apagado → `/chat` responde por palabras clave y `/salud` informa `ollama: false` (Task 6, 8).

---

### Task 1: Esqueleto, configuración, logs y `/salud`

**Files:**
- Create: `servicio/pyproject.toml`, `servicio/app/{__init__,main,config,logging,errores}.py`, `servicio/app/api/{__init__,deps}.py`, `servicio/app/api/v1/{__init__,salud}.py`, `servicio/tests/conftest.py`, `servicio/tests/api/test_salud.py`, `servicio/tests/test_logging.py`
- Modify: `.gitignore` (`servicio/.venv/`)

**Interfaces:**
- Produces: `create_app(settings: Settings | None = None) -> FastAPI`; `Settings(datos_path: Path, host: str = "127.0.0.1", puerto: int = 8000, modelo_ollama: str, ollama_url: str, origenes_cors: list[str])` con prefijo de entorno `DL_`; `RespuestaError(detalle: str, codigo: str)`; `class ErrorDeDominio(Exception)` con `codigo` y `status`; fixture `cliente` (TestClient) en `conftest.py`.

- [ ] **Step 1: Test:** `test_salud_responde_ok` (`GET /api/v1/salud` → 200 `{servicio: "ok", datos: bool, ollama: bool}`); `test_cors_solo_origenes_permitidos` (preflight desde `http://evil.example` sin `access-control-allow-origin`; desde `http://127.0.0.1:5173` con él); `test_log_no_incluye_cuerpo` (`caplog`: petición con `{"mensaje": "SECRETO123"}` a una ruta POST de prueba no deja «SECRETO123» en ningún registro); `test_log_lleva_id_de_peticion`.
- [ ] **Step 2:** `cd servicio && uv run pytest` → FAIL (módulos inexistentes).
- [ ] **Step 3:** Implementar. `logging.py`: middleware que asigna `X-Request-ID` y registra método, ruta, estado y milisegundos en JSON; nunca el cuerpo. `errores.py`: manejador de `ErrorDeDominio` y de `RequestValidationError` que devuelve `RespuestaError`. `/salud` no falla si no hay datos ni Ollama.
- [ ] **Step 4:** `uv run pytest` → PASS; `uv run ruff check`.
- [ ] **Step 5:** Commit `feat(servicio): esqueleto FastAPI con config, logs y /salud (#11)`.

### Task 2: `dominio/calculo.py`

**Files:**
- Create: `servicio/app/dominio/{__init__,calculo}.py`, `servicio/tests/dominio/test_calculo.py`

**Interfaces:**
- Produces: `tasas(forma: Sequence[float], clientes: Sequence[int], nivel: float, gamma: float) -> list[float]` (lanza `ValueError` en español con largos distintos o total de clientes 0); `plan(tasas, clientes, capacidad: float) -> Plan` con `Plan` un `BaseModel` (`perfiles: list[int]`, `partes`, `acum_clientes`, `acum_demanda`, `demanda`, `captado`, `llamados`, `no_molestados`). Mismas fórmulas que `frontend/src/nucleo.ts`.

- [ ] **Step 1: Test** portando exactamente `frontend/src/nucleo.test.ts` (`FORMA=[2,1,.5,.25]`, `CLIENTES=[10,20,30,40]`): media ponderada = nivel para γ ∈ {0.9, 1.0, 1.05}; γ menor acerca los perfiles; recorta a 1; largos distintos → `ValueError`; clientes en cero → `ValueError` con «clientes»; plan completo y vacío (`captado=1`, `no_molestados≈80` con capacidad 0); plan al 20 % da `perfiles=[0,1,2,3]`, `partes≈[1,.5,0,0]`, `captado≈6/13`.
- [ ] **Step 2:** correr → FAIL.
- [ ] **Step 3:** Implementar: `tasas = clip(nivel·forma^γ / media ponderada, 0, 1)`; `plan` ordena por tasa desc (empates por índice), llena capacidad, el último perfil en parte, `no_molestados = Σ (1−parte)·n·(1−tasa)`.
- [ ] **Step 4:** correr → PASS. **Step 5:** Commit `feat(servicio): cálculo de tasas y plan en Python (#11)`.

### Task 3: `dominio/datos.py` y fixture

**Files:**
- Create: `servicio/app/dominio/datos.py`, `servicio/tests/fixtures/datos_prueba.json`, `servicio/tests/dominio/test_datos.py`

**Interfaces:**
- Produces: modelos pydantic `EscenarioDatos`, `Evidencia`, `Datos` con los campos de `frontend/src/datos.ts` (`version, perfiles, matriz, clientes, formas, escenarios, por_defecto, historia, kaggle, evidencia, procedencia`); `cargar_datos(ruta: Path) -> Datos` (lanza `DatosNoDisponibles(ErrorDeDominio)` (definida en `app/errores.py`, no aquí, para evitar imports circulares) con status 503 si falta el archivo o `version != 1` o no valida); en `deps.py`: `obtener_datos(request) -> Datos`.

- [ ] **Step 1: Test:** carga el fixture; archivo inexistente → `DatosNoDisponibles`; `version: 2` → `DatosNoDisponibles` con «versión»; largo de `clientes` ≠ largo de `perfiles` → error; `por_defecto` que no existe en `escenarios` → error. El fixture tiene 4 perfiles `P01..P04`, 2 escenarios y 2 meses de historia, con valores inventados.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar con validadores pydantic. **Step 4:** PASS. **Step 5:** Commit `feat(servicio): carga y validación de datos.json (#11)`.

### Task 4: `dominio/consulta.py` y esquemas de salida

**Files:**
- Create: `servicio/app/dominio/consulta.py`, `servicio/app/schemas/{__init__,consultas}.py`, `servicio/tests/dominio/test_consulta.py`

**Interfaces:**
- Consumes: `Datos`, `tasas`, `plan`.
- Produces: `consultar_plan(d: Datos, capacidad: float, escenario: str | None) -> ResultadoPlan` (capacidad como fracción 0–1, igual que el frontend; se rechaza `25` por parecer un porcentaje); `consultar_perfil(d, perfil: str, escenario: str | None) -> ResultadoPerfil`; `consultar_escenarios(d) -> list[ResultadoEscenario]` ordenados por `mae_privado`; `consultar_historia(d, perfil) -> ResultadoHistoria`; `consultar_evidencia(d) -> ResultadoEvidencia`. Perfil o escenario desconocido → `NoEncontrado(ErrorDeDominio)` status 404 (definida en `app/errores.py`); capacidad fuera de 0–100 o no finita → `ParametroInvalido` status 422 (también en `app/errores.py`). Cada `Resultado*` es un `BaseModel` con cifras ya redondeadas para mostrar.

- [ ] **Step 1: Test** con el fixture: el plan con capacidad `0.5` tiene `llamados≈0.5`; `P99` → `NoEncontrado`; capacidad `-0.1`, `1.1`, `25` y `NaN` → `ParametroInvalido`; escenarios ordenados; historia de `P01` devuelve un valor por mes; `consultar_plan` sin escenario usa `por_defecto`.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar sin LLM ni E/S. **Step 4:** PASS. **Step 5:** Commit `feat(servicio): consultas por intención sobre datos.json (#11)`.

### Task 5: Rutas de datos v1

**Files:**
- Create: `servicio/app/api/v1/{plan,perfiles,escenarios,historia,evidencia}.py`, `servicio/tests/api/test_rutas_datos.py`
- Modify: `servicio/app/main.py` (montar routers, cargar `Datos` al arrancar sin romper si falla), `servicio/app/schemas/consultas.py` (ejemplos)

**Interfaces:**
- Produces: `GET /api/v1/plan?capacidad=&escenario=` (`operation_id="obtener_plan"`), `GET /api/v1/perfiles/{perfil}?escenario=` (`obtener_perfil`), `GET /api/v1/escenarios` (`listar_escenarios`), `GET /api/v1/historia/{perfil}` (`obtener_historia`), `GET /api/v1/evidencia` (`obtener_evidencia`). Todas con `response_model`, `responses={404,422,503: RespuestaError}`, `tags`, `summary`.

- [ ] **Step 1: Test:** cada ruta 200 con el fixture; `capacidad=abc` → 422 con `RespuestaError`; `capacidad=150` → 422; `/perfiles/P99` → 404 con `codigo`; con `datos_path` inexistente cada ruta → 503 y `/salud` 200; `POST /api/v1/plan` → 405.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar rutas delgadas que solo llaman a `consulta.py`. **Step 4:** PASS. **Step 5:** Commit `feat(servicio): rutas v1 de consulta (#11)`.

### Task 6: Capa LLM e intenciones

**Files:**
- Create: `servicio/app/llm/{__init__,cliente}.py`, `servicio/app/chat/{__init__,intenciones,palabras_clave}.py`, `servicio/tests/chat/{test_intenciones,test_palabras_clave}.py`, `servicio/tests/llm/test_cliente.py`

**Interfaces:**
- Produces: `class Intencion(StrEnum)`: `plan, perfil, escenarios, historia, evidencia, ayuda, fuera_de_alcance`; `PLANTILLAS: dict[Intencion, Callable[[BaseModel], str]]` y `FRASE_FUERA_DE_ALCANCE`; `class ClienteLLM(Protocol)` con `clasificar(mensaje: str) -> ClasificacionIntencion` (`intencion: Intencion`, `parametros: dict[str, str | float]`) y `redactar(mensaje: str, resultado_formateado: str) -> str`, y `disponible() -> bool`; `ClienteFalso(clasificacion=…, texto=…)` configurable; `ClienteOllama(modelo, url)` según la documentación oficial de `langchain-ollama` (`ChatOllama.with_structured_output` con un esquema cuyo campo `intencion` es el enum; cualquier valor inválido → `fuera_de_alcance`); `clasificar_por_palabras(mensaje: str) -> ClasificacionIntencion`. `exportar` queda fuera de la lista en P1.

- [ ] **Step 1: Test:** palabras clave: «plan al 25 %» → `plan` con `capacidad=25`; «por qué P16 está primero» → `perfil` con `perfil="P16"`; «compara escenarios» → `escenarios`; «qué puedo preguntar» → `ayuda`; «receta de lasaña» → `fuera_de_alcance`; `ClienteFalso` implementa el Protocol; `ClienteOllama.disponible()` es `False` si la URL no responde (sin lanzar).
- [ ] **Step 2:** FAIL. **Step 3:** Implementar; plantillas fijas por intención en español. **Step 4:** PASS. **Step 5:** Commit `feat(servicio): intenciones, clientes LLM y clasificador de respaldo (#11)`.

### Task 7: Candado de cifras

**Files:**
- Create: `servicio/app/chat/candado.py`, `servicio/tests/chat/test_candado.py`

**Interfaces:**
- Produces: `verificar(texto: str, resultado: BaseModel) -> bool` (cada número del texto debe estar en el resultado, redondeado a los decimales con que aparece en el texto; ignora años `20xx`, perfiles `Pnn` y ordinales «1.º»; rechaza números escritos en palabras como «veinte»; rechaza frases prohibidas «ganamos», «somos 1.º», «llegamos al piso de azar» y mención de bandas ABC).

- [ ] **Step 1: Test:** texto con cifras del resultado → `True`; una cifra inventada («37 %» cuando el resultado trae 34) → `False`; «el 34,0 %» coincide con 34 → `True`; «P16» y «2026» no cuentan; «veinte perfiles» → `False`; «ganamos» → `False`; texto sin cifras → `True`.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar con `re`. **Step 4:** PASS. **Step 5:** Commit `feat(servicio): candado de cifras y frases prohibidas (#11)`.

### Task 8: Orquestador, redactor y `POST /api/v1/chat`

**Files:**
- Create: `servicio/app/chat/{orquestador,redactor}.py`, `servicio/app/schemas/chat.py`, `servicio/app/api/v1/chat.py`, `servicio/tests/chat/test_orquestador.py`, `servicio/tests/api/test_chat.py`
- Modify: `servicio/app/api/deps.py` (`obtener_cliente_llm`, sobrescribible en pruebas), `servicio/app/main.py`

**Interfaces:**
- Consumes: `ClienteLLM`, `consulta.*`, `verificar`, `PLANTILLAS`.
- Produces: `PeticionChat(mensaje: str (1–500 caracteres, sin espacios solos), historial: list[Turno] (máx. 4), controles: Controles(capacidad: float | None, escenario: str | None))`; `RespuestaChat(respuesta: str, intencion: Intencion, fuente: Literal["llm", "plantilla"], resultado: dict | None)`; `responder(peticion, datos, cliente) -> RespuestaChat`; `POST /api/v1/chat` con `operation_id="enviar_chat"`.
- Flujo: clasificar (LLM, o palabras clave si `disponible()` es falso o falla) → validar parámetros en código (faltantes: usar `controles`; si aún faltan: frase de aclaración fija) → consulta → redactar → `verificar`; si falla o el LLM lanza → plantilla. `fuera_de_alcance` y `ayuda` siempre frase fija.

- [ ] **Step 1: Test:** `ClienteFalso` que clasifica `plan` y redacta con las cifras correctas → `fuente="llm"`; redacta con una cifra inventada → `fuente="plantilla"` y el texto no contiene la cifra inventada; redacta «ganamos» → plantilla; `clasificar` lanza excepción → respuesta por palabras clave, `fuente="plantilla"`; intención fuera de lista → `fuera_de_alcance`; `ayuda` → frase fija; `P99` → frase de aclaración, 200 (no 500); `mensaje` vacío, 501 caracteres y solo espacios → 422; historial de 5 turnos → 422; mensaje con comillas y saltos de línea y 500 caracteres → 200; `ClienteLLM` no disponible → igual responde.
- [ ] **Step 2:** FAIL. **Step 3:** Implementar. **Step 4:** `uv run pytest` completo → PASS. **Step 5:** Commit `feat(servicio): chat con orquestador, redactor y candado (#11)`.

### Task 9: Contrato OpenAPI versionado

**Files:**
- Create: `servicio/scripts/exportar_openapi.py`, `servicio/openapi.json`, `servicio/tests/contrato/test_openapi.py`

**Interfaces:**
- Produces: `exportar_openapi.py` escribe `servicio/openapi.json` ordenado y con sangría desde `create_app().openapi()` (comando `uv run python scripts/exportar_openapi.py`); `--comprobar` sale con código 1 si difiere.

- [ ] **Step 1: Test:** `test_openapi_json_esta_al_dia` (compara `create_app().openapi()` con el archivo y, si difiere, el mensaje dice «regenera con: uv run python scripts/exportar_openapi.py»); `test_operation_id_unicos_y_estables` (conjunto exacto: `obtener_plan, obtener_perfil, listar_escenarios, obtener_historia, obtener_evidencia, obtener_salud, enviar_chat`); `test_todas_las_rutas_bajo_api_v1`; `test_solo_chat_es_post`; `test_toda_ruta_declara_error_422_o_404`.
- [ ] **Step 2:** FAIL (sin archivo). **Step 3:** Escribir el script y generar el archivo. **Step 4:** PASS. **Step 5:** Commit `feat(servicio): contrato openapi.json versionado (#11)`.

### Task 10: Documentación, changelog y CI

**Files:**
- Create: `ARCHITECTURE.md`, `changelog/README.md`, `changelog/plantilla.md`, `changelog/2026-12-05-11-servicio-fastapi.md`
- Modify: `CLAUDE.md`, `.github/pull_request_template.md`, `.github/workflows/ci.yml`, `docs/INDICE.md`, `README.md`

**Interfaces:** ninguna de código.

- [ ] **Step 1:** `ARCHITECTURE.md`: de dónde salen los datos (`modelo/` → `mvp/exportar.py` → `datos.json` → servicio y frontend), mapa de carpetas de `servicio/`, flujo del chat con el candado, contrato OpenAPI y cómo regenerarlo, decisiones (sin balanceador ni roles, por qué), cómo correr y probar. Debe coincidir con el código.
- [ ] **Step 2:** `changelog/`: `README.md` explica «cada cambio crea un archivo nuevo `AAAA-MM-DD-<issue>-<slug>.md` con la plantilla; no se edita uno anterior»; `plantilla.md` con secciones Qué cambió, Por qué, Contrato/API afectado, Cómo probarlo, Issue; la entrada de este cambio completa.
- [ ] **Step 3:** `CLAUDE.md`: conservar las líneas actuales (`@AGENTS.md`, español, push, sin atribución de IA, credenciales de Kaggle) y añadir mapa del repo, comandos (`cd servicio && uv run pytest`, `uv run ruff check`, `uv run python scripts/exportar_openapi.py`), reglas del servicio (candado, logs sin cuerpo, `127.0.0.1`, cambiar la API implica regenerar `openapi.json` y crear un changelog) y enlaces a `ARCHITECTURE.md` y a los diseños.
- [ ] **Step 4:** PR template: casilla «Entrada nueva en `changelog/`» y «`openapi.json` regenerado si cambió la API». `ci.yml`: job `servicio` con `uv sync`, `ruff check`, `pytest`, y una comprobación de que existe un archivo nuevo en `changelog/` cuando el PR toca `servicio/` o `docs/` de código (`git diff --name-only origin/${{ github.base_ref }}`). `INDICE.md` y `README.md`: filas que apunten a `ARCHITECTURE.md` y `changelog/`.
- [ ] **Step 5:** Commit `docs(servicio): ARCHITECTURE, CLAUDE, changelog y CI del servicio (#11)`.
