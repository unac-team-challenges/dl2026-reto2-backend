# Diseño: chatbot de IA local sobre nuestros datos, núcleo en TypeScript y servicio en Python

Fecha: 2026-12-05 · Estado: **aprobado por el humano el 2026-12-05** (v2); implementación sin empezar · Repos: `dl2026-reto2-backend`, `dl2026-reto2-frontend`

Este documento es el registro de las decisiones tomadas en la conversación del 5 dic 2026. Incluye lo que queda para después (ver «Hoja de ruta») para que no se pierda.

## Intención y por qué

El MVP debe ser sencillo y llegar antes de tiempo. Hoy el núcleo de cálculo está en Rust (`crates/nucleo`, 98 líneas) y se reparte a cuatro destinos: web (WASM), escritorio (Tauri), CLI y servidor MCP. Rust no da mejora de velocidad: con 20 perfiles, el cálculo en JavaScript tarda menos de 1 ms. Lo que sí pesa es tener dos lenguajes, `wasm-pack` y el repo `backend` clonado al lado para poder construir el frontend.

Lo que el humano quiere ahora como función principal: **un chatbot de IA, local, donde el usuario consulte nuestros datos**, servido con FastAPI y LangChain, con una IA local que corre en la máquina de cada usuario, sin internet, en la versión descargable. La CLI y el MCP quedan como objetivos secundarios.

Palabras del humano:
- «un mvp sencillo no nos conviene usar rust ahora ya que no nos da ninguna mejora adicional».
- «mejor tener todo el backend en python, así es el lenguaje nativo del entrenamiento de datos y la forma de servir datos y al llm que integraremos».
- «lo que sí quiero es tener un chatbot de IA donde podamos consultar los datos a través de fast api con langchain a través de una IA local que funcione con el usuario».
- «SOLO de la data que tenemos, vamos a hacer restricciones y reglas para limitarlo a solo ese alcance».
- «un agente orquestador que definirá el alcance de la pregunta y definirá el alcance posible».
- «Para la MVP la parte 2 [app y servicio por separado], ya más adelante vamos a hacer la 1 [todo en uno]».

## Objetivos

1. **Chatbot local** en la app descargable: el usuario pregunta en español sobre los datos que tenemos (perfiles, plan de llamadas, escenarios, historia por mes, evidencia) y recibe respuestas con cifras que salen del cálculo.
2. **Orquestador que define el alcance:** decide si la pregunta está dentro de lo que se puede responder y con qué función. Fuera de alcance, el chatbot lo dice con una frase fija.
3. Quitar Rust del camino de la web: el cálculo (`tasas`, `plan`) pasa a TypeScript en el frontend. Desaparece `pnpm wasm`.
4. Mantener el frontend estático y el modo sin internet. La web sigue leyendo `datos.json` con `fetch("./datos.json")`.
5. Conservar la prueba que reproduce cada envío de Kaggle con error ≤ 1e-6, ahora contra el núcleo en TS y contra el cálculo en Python.
6. Candado de cifras: cada cifra del texto del chatbot debe existir en el resultado de la función ejecutada en ese turno.
7. **Secundario:** reemplazar el servidor MCP y la CLI de Rust (`crates/campana`) por versiones en Python (FastMCP para el MCP), que comparten las mismas funciones que el chatbot.
8. Dejar todo documentado (sección «Documentación»).

## No objetivos

- Servir datos o calcular el plan desde FastAPI para la interfaz: la interfaz sigue calculando en el navegador.
- Responder con conocimiento general, opiniones, o datos que no estén en `datos.json`.
- Datos por cliente: hoy solo hay 20 perfiles. «¿Llamo a este cliente?» no se puede responder (D4 sigue abierta).
- Agente libre que decide solo qué herramientas encadenar (enfoque A del chatbot). Queda en la hoja de ruta.
- Base de datos, login, reentrenar el modelo, guardar conversaciones.
- LLM en la nube o claves de API.
- Publicar `datos.json` o la web con IA (D5 abierta; D6: «la web, sin IA»).
- Instalador todo en uno en este alcance (ver «Hoja de ruta»).
- Comandos que la CLI de Rust no tiene hoy (`backtest`, `tui`, `consentimiento`: `11-tres-versiones.md` los menciona pero no existen en el código).

## Antiobjetivos (fracaso aunque funcione)

- Cualquier dato de la competencia sale a un servicio externo.
- La app deja de abrir sin internet.
- El chatbot responde algo que no sale de `datos.json`, o muestra una cifra que el cálculo no produjo.
- El chatbot inventa cuando no entiende en vez de decir que no puede.
- Las cifras de la pantalla dejan de coincidir con los envíos subidos a Kaggle.
- El chatbot dice lo que `LEEME_AGENTES.md` prohíbe: «ganamos», «somos 1.º», bandas del simulador ABC como si fueran confiables.

## Restricciones

- D5: `datos.json` no se versiona ni se publica. Sigue en `.gitignore`.
- D6: IA local solo en la versión descargable; la web pública no tiene IA.
- `AGENTS.md`: todo nace de un issue, entra por PR contra `develop`, nunca push a `main` ni `develop`, sin atribución de IA en commits, sin claves.
- Equipo modesto: el modelo de partida es Qwen3 0.6B (≈ 500 MB, 4 bits) con Ollama; Qwen3 1.7B si la laptop lo aguanta. Velocidad, RAM y acierto se **miden** en la laptop de la demo (N2, M5 de `09-decisiones.md`).
- Esta decisión revierte D2 («núcleo Rust compartido»), tomada el 4 dic. Se registra como decisión nueva en `docs/mvp/09-decisiones.md` del frontend.

## Enfoques considerados

### Arquitectura

| | Qué es | Costo | Veredicto |
|---|---|---|---|
| A | Frontend calcula en TS y llama a Ollama desde el navegador. Sin Python en ejecución | Lo más simple. Sin FastAPI ni LangChain | Descartado: el humano quiere Python y LangChain |
| **B** | Frontend estático con núcleo TS. FastAPI local para el chatbot (LangChain llama a Ollama) y el candado | Un proceso aparte (`uvicorn`). La fórmula queda en dos copias (TS en el navegador, Python en el servicio), cada una probada contra los envíos | **Elegido por el humano** |
| C | FastAPI para datos, cálculo y LLM | Pierde el modo estático y el empaquetado de Tauri | Descartado: contradice «sin internet, sin servidor» |

### Cómo se limita el chatbot a nuestros datos

| | Qué es | Trade-off | Veredicto |
|---|---|---|---|
| A | Agente libre con herramientas (tool calling de LangChain) | Flexible, pero un modelo de 0.6B elige mal las herramientas o inventa; las reglas viven en el prompt | Descartado por ahora |
| **B** | **Intenciones cerradas con orquestador:** el modelo solo clasifica y extrae parámetros; el código ejecuta la función; el modelo redacta bajo candado | El límite es código, no una instrucción. No entiende preguntas fuera de las intenciones | **Elegido por el humano** |
| C | B por defecto y modo agente (A) opcional si la medición lo justifica | Más trabajo | Hoja de ruta |

### Distribución de la IA local (versión descargable)

| | Qué es | Costo | Veredicto |
|---|---|---|---|
| 1 | Instalador todo en uno: app + servicio Python empaquetado (PyInstaller o sidecar de Tauri) + modelo descargado en el primer uso | Cientos de MB, trabajo de empaquetado y pruebas por sistema | **Después del MVP** |
| **2** | App Tauri y carpeta `servicio/` aparte, con `arrancar.sh` (crea el entorno, instala dependencias, baja Ollama y el modelo). Requiere Python y una terminal la primera vez | Poco trabajo; no es «descargar y listo» | **Elegido para el MVP** |
| 3 | Tauri arranca el servicio solo; Python y Ollama los instala el usuario con una guía | Intermedio | No elegido |

## Diseño

```
backend (offline)                    frontend (estático, navegador o Tauri)
 modelo/pipeline.py                    public/datos.json  ◄── mvp/exportar.py
 mvp/exportar.py ──► datos.json        src/nucleo.ts   tasas() y plan()  (TS, antes Rust/WASM)
                                       vistas: Decisión · Relieve 3D · Evidencia · Asistente
                                          │  solo si el servicio responde
                                          ▼  POST /chat {mensaje, historial, controles}
backend/servicio/ (FastAPI, 127.0.0.1)
  1. ORQUESTADOR  ── LangChain ChatOllama (salida estructurada) ──► {intencion, parametros}
        │   código valida: intención ∈ lista cerrada, perfil ∈ P01..P20, capacidad 0–1 (fracción, igual que el frontend; el chat convierte «25 %» en 0.25),
        │   escenario ∈ datos.json. Si no cumple: frase fija de aclaración o de fuera de alcance
        ▼
  2. EJECUTOR  ── consulta.py (sin LLM) ──► resultado con cifras  (mismas funciones que MCP y CLI)
        ▼
  3. REDACTOR  ── ChatOllama ──► texto corto en español
        ▼
  4. CANDADO   ── cada cifra del texto ∈ resultado  ──► respuesta
        └─ si falla ─► plantilla fija de la intención (fuente: "plantilla")
  calculo.py: tasas() y plan() en Python · mcp.py (FastMCP) · cli.py
Ollama apagado ─► clasificador por palabras clave + plantillas fijas (el chat sigue respondiendo lo básico)
```

### Intenciones (propuesta mía a partir del contenido de `datos.json`)

La lista final se acuerda con el humano al empezar P1.

| Intención | Qué responde | Función (origen) |
|---|---|---|
| `plan` | A quién llamar primero con una capacidad dada, con los 4 KPI | `plan_campana` / `campana plan` |
| `perfil` | Por qué un perfil está donde está, en pocas líneas | `explicar_perfil` / `campana perfil` |
| `escenarios` | Comparar escenarios (03, 05, 06, 11…), ordenados por MAE privado | `comparar_escenarios` / `campana escenarios` |
| `historia` | Tasa real de un perfil por mes (mayo a agosto) | **nueva**, lee `historia` |
| `evidencia` | Cuánto capta el modelo frente al orden perfecto por mes; resultado privado | **nueva**, lee `evidencia` y `kaggle` |
| `exportar` | Escribe el CSV de la lista y da ruta y hash | `exportar_lista` / `campana exportar` |
| `ayuda` | Qué puede preguntar el usuario | frase fija con ejemplos |
| `fuera_de_alcance` | Todo lo demás | frase fija: «No puedo responder eso. Puedo ayudarte con: …» |

### Reglas de alcance (se aplican en código, no solo en el prompt)

1. Solo se responde con el resultado de una función de `consulta.py`. Sin resultado, no hay respuesta del modelo.
2. El orquestador devuelve solo una intención de la lista cerrada (salida estructurada con esquema); cualquier otra cosa se trata como `fuera_de_alcance`.
3. Los parámetros se validan contra `datos.json` antes de ejecutar. Si faltan, se usan los controles actuales de la pantalla (capacidad, escenario) o se pide aclaración con frase fija.
4. El redactor recibe la pregunta y el resultado ya formateado («34 %», «25 %», «3.0 llamadas»); no recibe `datos.json` completo.
5. Candado de cifras (ver «Decisiones mías»). Si falla, plantilla fija.
6. Lista de frases prohibidas, comprobada en código sobre el texto final: «ganamos», «somos 1.º», «llegamos al piso de azar», bandas del simulador ABC. Si aparece, plantilla fija.
7. Sin conversaciones guardadas: el historial vive solo en la memoria del navegador y se envía acotado (últimos 4 turnos).

### Frontend (`dl2026-reto2-frontend`)

- Nuevo `src/nucleo.ts` con `tasas(forma, clientes, nivel, gamma)` y `plan(tasas, clientes, capacidad)`, mismas firmas y fórmula que `crates/nucleo/src/lib.rs`. Se portan sus pruebas (`lib_pruebas.rs`, 54 líneas) a Vitest.
- `src/campana.ts` y `src/analisis.ts` importan de `./nucleo` en lugar de `./nucleo/nucleo_web`. Se elimina el script `wasm`, el directorio generado `src/nucleo/` y la dependencia de `../backend/crates` en `pnpm build` y en el CI del frontend (adiós `BACKEND_READ_TOKEN` y `wasm-pack`).
- La prueba de ≤ 1e-6 contra los envíos vive hoy en `crates/nucleo/tests/envios.rs` y sale con el crate. `analisis.test.ts` no la reemplaza (solo comprueba redondeos de 2 a 6 decimales). Reemplazo: `mvp/exportar.py` escribe un campo nuevo y aditivo `tasas_envio` por escenario (las 20 tasas del CSV del envío, públicas en el repo según `06-arquitectura.md`). Una prueba nueva de Vitest compara `tasas()` TS contra ese campo con error ≤ 1e-6. El contrato sigue en `version: 1`. El CI del frontend no corre `pnpm test` (el `datos.json` es local por D5): esta prueba corre en local antes de cada PR.
- Panel **«Asistente»** (chat), que **extiende** el asistente de respuestas fijas que trae el issue #1 / PR #4 del frontend (ver «Trabajo en curso»), con botones de sugerencias que salen de las intenciones (por ejemplo «Plan al 25 %», «¿Por qué P16 está primero?»). Envía `{mensaje, historial, controles}` a `http://127.0.0.1:8000/chat`. Si el servicio no responde, el panel muestra «IA no disponible» con la guía para arrancarla.
- El panel existe solo si el build define `VITE_LLM=si` o corre dentro de Tauri, y sondea `/salud`. El build público (Vercel) no define la bandera y su CSP no incluye `127.0.0.1:8000`.
- CSP (`tauri.conf.json` y cabeceras de Vite): `connect-src` suma `http://127.0.0.1:8000` solo en los builds con IA.
- Tauri: el shell sigue siendo Rust. `exportar_lista` hoy usa `nucleo` (`src-tauri/src/csv.rs`). Decisión mía: el frontend calcula las filas con el núcleo TS y se las pasa a Tauri, que solo escribe el CSV y calcula el SHA-256. Así `src-tauri` deja de depender de `backend/crates`.

### Backend (`dl2026-reto2-backend`)

- Nuevo paquete `servicio/` (nombre mío): `calculo.py` (`tasas` y `plan`; `mvp/exportar.py` pasa a importar `tasas` de aquí), `consulta.py` (carga y validación de `datos.json` y las funciones por intención), `orquestador.py`, `redactor.py`, `candado.py`, `api.py` (FastAPI), `mcp.py`, `cli.py` y pruebas con pytest. Dependencias en `servicio/requirements.txt`: `fastapi`, `uvicorn`, `langchain-ollama`, `fastmcp`. Versiones: se fijan al implementar (la API de FastMCP y la de LangChain cambian entre versiones, como pasó con `rmcp`).
- `POST /chat` recibe `{mensaje, historial, controles}` y devuelve `{respuesta, intencion, fuente: "llm" | "plantilla", resultado}`. `GET /salud` informa si el servicio y Ollama están arriba.
- El servicio escucha solo en `127.0.0.1`; sin red hacia afuera; CORS solo para `127.0.0.1:5173` (dev), `127.0.0.1:4173` (preview) y los orígenes de Tauri.
- Servidor MCP (FastMCP, stdio) con las cuatro herramientas que existen hoy en `crates/campana/src/mcp.rs`: `plan_campana`, `explicar_perfil`, `comparar_escenarios`, `exportar_lista`. Reglas de `11-tres-versiones.md`: salida corta; `exportar_lista` devuelve solo ruta y md5 (carpeta `CAMPANA_EXPORTAR` o `~/.local/share/campana/exportaciones`); sin red; ninguna herramienta borra. El consentimiento no existe en el código de hoy y no se agrega.
- CLI en Python que porta los comandos de `crates/campana/src/main.rs`: `plan [--capacidad 25] [--escenario X]`, `perfil <P>`, `escenarios`, `exportar --salida ruta.csv` (no sobrescribe; imprime ruta y SHA-256) y `mcp`. Opción global `--datos` (por defecto `../frontend/public/datos.json`). Errores en stderr como `error: ...` con código distinto de cero. `argparse`; `typer` opcional.
- `modelo/` y `envios/` no cambian. `mvp/exportar.py` solo suma `tasas_envio`.
- Rust: `crates/nucleo`, `crates/nucleo-web` y `crates/campana` salen del workspace en una rama, solo después de que pasen las pruebas portadas de `crates/campana/tests/mcp.rs` y `cli.rs`. Antes se deja el tag `rust-final`. El CI de backend quita `cargo build` y `cargo test` y suma `pytest`.

### Distribución para el MVP (opción 2)

- `servicio/arrancar.sh`: crea el entorno, instala `servicio/requirements.txt`, comprueba que Ollama y el modelo estén (si no, los baja) y arranca `uvicorn`. Ollama verifica por sí mismo los hashes de las capas del modelo.
- La app Tauri se instala aparte (`.deb` o AppImage). Guía paso a paso en `14-como-correr.md`.

## Trabajo en curso con el que hay que coordinar

Verificado en GitHub el 2026-12-05:

- **El asistente ya existe en versión sin IA.** El PR #54 del repo original (mergeado, de CoreCodev) agregó un asistente con respuestas fijas armadas con las cifras de la app, sin internet. El frontend lo está trayendo en el issue #1 / PR #4 («Resumen, asistente y Llevarlo al banco»). El chatbot de este diseño no crea un panel nuevo: **extiende ese asistente**. Sus respuestas fijas pasan a ser las plantillas de respaldo y la base del clasificador por palabras clave.
- **PRs abiertos que tocan los mismos archivos:** frontend #4 (resumen y asistente), #5 (navegación por áreas), #6 (relieve continuo), #8 (paleta verde); backend #2 (línea base en `mvp/exportar.py`, igual que el campo `tasas_envio`).
- Propuesta mía: P0 (núcleo TS) entra después de que esos PR se resuelvan, o se rebasea sobre ellos, para no pisar `campana.ts`, `analisis.ts` ni `exportar.py`.

## Orden

Hoy es el día del pitch según `LEEME_AGENTES.md`. La rama `main`/`develop` actual funciona; nada de esto debe romperla. Cada paso deja la app funcionando y va como PR separado, con su issue y criterio de aceptación (los issues se crean al inicio del plan).

1. **P0:** núcleo en TS, sin WASM; mismas cifras que los envíos (≤ 1e-6); Tauri exporta con filas ya calculadas.
2. **P1:** `servicio/` con `calculo.py`, `consulta.py`, orquestador, redactor y candado, probados con un **modelo falso**; `/chat` y `/salud`; panel «Asistente» en el frontend; clasificador por palabras clave y plantillas como respaldo.
3. **P2:** Ollama + Qwen3 0.6B real; `arrancar.sh` y guía; **mediciones** en la laptop de la demo (ver «Verificación»).
4. **P3 (secundario):** MCP con FastMCP y CLI en Python, con las pruebas portadas; después se quita Rust del backend. Solo depende de `calculo.py` y `consulta.py`, así que puede ir en paralelo a P2.

## Verificación y mediciones

Todo sale de los datos que tenemos; no se usan datos externos.

- Vitest (local): el núcleo TS reproduce, contra `tasas_envio`, todos los escenarios de `datos.json` con error ≤ 1e-6. Se portan también las pruebas de `lib_pruebas.rs` y la de `plan` al 25 % de `envios.rs`.
- pytest: `calculo.py` reproduce los envíos con ≤ 1e-6; el candado rechaza un texto con una cifra que no está en el resultado y cae a la plantilla; la lista de frases prohibidas; `/salud` con Ollama apagado; las cuatro herramientas MCP con un cliente en memoria de FastMCP y las expectativas de `crates/campana/tests/mcp.rs`; la CLI con las cuatro pruebas de `crates/campana/tests/cli.rs` (plan 06 al 25 % capta 33.7 %, escenarios ordenados por privado, errores legibles, exportar da ruta y hash y no sobrescribe).
- Prueba del orquestador con el modelo real: un conjunto de preguntas escrito por el equipo (por intención, más preguntas fuera de alcance y preguntas con trampa). Se mide acierto de intención, tiempo por respuesta y RAM. Umbrales propuestos por mí: acierto ≥ 90 % en intenciones válidas y **100 %** en que lo fuera de alcance reciba la frase fija. Si no se cumplen con Qwen3 0.6B, se prueba 1.7B antes de cambiar el diseño.
- E2E (Playwright): la app abre y funciona con el servicio apagado; con el servicio encendido (modelo falso) el asistente responde y rechaza una pregunta fuera de alcance.
- Sin red: la web sigue pasando la comprobación con `unshare -rn`; el servicio local no usa red externa.

## Decisiones mías (revisables)

- **Candado de cifras:** el resultado de la función se formatea antes del prompt. El candado extrae todos los números del texto, normaliza coma y punto, y exige que cada uno coincida con un valor del resultado (tolerancia de un decimal de redondeo). No se aceptan valores derivados ni números en palabras. Se ignoran años, nombres de perfil (`P16`) y ordinales. Si falla cualquier número, plantilla fija.
- **Salida estructurada del orquestador:** `ChatOllama.with_structured_output` con un esquema cerrado (enum de intenciones). Si el modelo devuelve algo inválido, se trata como `fuera_de_alcance`.
- **Controles como valores por defecto:** si el usuario no dice capacidad o escenario, se usan los de la pantalla.
- **Sin memoria persistente:** no se guardan conversaciones.
- **Entorno de `servicio/`:** `requirements.txt` propio para no cargar pandas ni LightGBM.
- **Plataforma de la demo:** Linux (`deb` y `appimage` en `tauri.conf.json`). Orígenes CORS de Tauri en Linux: `tauri://localhost` y `http://tauri.localhost`; el implementador los confirma en la primera prueba.
- **Dos copias de la fórmula:** TS en el navegador y Python en el servicio. Es el costo de quitar Rust; ambas se prueban contra los envíos.
- **Intenciones `historia` y `evidencia`:** son nuevas (no existen en la CLI ni el MCP de hoy); salen de las secciones `historia`, `evidencia` y `kaggle` del contrato.

## Hoja de ruta (para no olvidarlo)

- **Instalador todo en uno (opción 1):** app + servicio Python empaquetado (PyInstaller o sidecar de Tauri) + modelo descargado en el primer uso con hash. Es el siguiente paso después del MVP. Pedido explícito del humano.
- **Modo agente (enfoque C):** activar solo si la medición muestra que el modelo elegido es fiable.
- **Modelo más grande** (Qwen3 1.7B) si la laptop objetivo lo aguanta.
- **Datos por cliente (D4):** cuando la organización libere los datos de octubre; implicaría nuevas intenciones.
- **Publicación web (D5, N5):** la web pública seguiría sin IA (D6).
- **Comandos nuevos de la CLI** (`backtest`) y registro de consentimientos: solo si se decide construirlos.

## Pendientes abiertos

- ¿Antes o después del pitch de hoy? El humano respondió «Sí» a la pregunta «antes o después», sin precisar. Se asume que nada entra sin revisión de otra persona y que P0 es el único candidato a entrar antes; se confirma al revisar los PR.
- Lista final de intenciones y ejemplos de preguntas del equipo (para el conjunto de prueba).
- Resultado de las mediciones de P2 (modelo, RAM, tiempo, acierto).

## Documentación (para que quede guardado)

- Este documento es el registro del diseño. Se publica con un issue y un PR contra `develop`, como pide `AGENTS.md`. El Drive recibe una copia de lectura; la fuente de verdad es el repo.
- Entrada en `docs/INDICE.md` del backend (pregunta → archivo).
- Al implementar, se actualizan en el frontend: `05-stack.md`, `06-arquitectura.md`, `08-despliegue.md`, `11-tres-versiones.md`, `14-como-correr.md`; y `09-decisiones.md` con las decisiones nuevas: reemplazo de D2, chatbot con orquestador (enfoque B), distribución en dos pasos (opción 2 ahora, opción 1 después). Más los READMEs de los dos repos y `AGENTS.md` del backend (el mapa del repo menciona `crates/`). No se describe como construido nada que no lo esté.

## Qué se deja al implementador

El texto exacto de los prompts y de las plantillas fijas, el esquema JSON exacto de `/chat`, el puerto si 8000 choca, el diseño del panel de chat y de las sugerencias, las versiones de las dependencias y los nombres de los módulos dentro de `servicio/`.
