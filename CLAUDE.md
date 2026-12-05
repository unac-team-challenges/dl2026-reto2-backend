@AGENTS.md

- Responde en español.
- Nunca hagas `git push` a `main` o `develop`: todo entra por PR contra `develop`.
- Un agente puede aprobar (`gh pr review --approve`) y hacer merge (`gh pr merge`) de un PR, también de uno que escribió él, solo con autorización humana explícita para ese PR (en la conversación o como comentario en el PR). Esa autorización no vale para otro PR. Se anota en «Autorizado por» de la sección «Agente de IA» del PR.
- No agregues `Co-Authored-By` ni "Generated with Claude Code" en commits o PRs.
- No leas ni muestres `~/.kaggle/` ni `~/.config/kaggle/`: son credenciales.

## CI y PR

Cada PR corre estos checks (`.github/workflows/`):

- `validar-envios-y-bloquear-datos`: autoprueba del validador, valida los CSV de `envios/` y falla si hay datos de la competencia o credenciales versionados.
- `validar-titulo-pr`: el título cumple `tipo(alcance): descripción` (en `main`, `release: vX.Y.Z` o `fix(...)`).
- `etiquetar-conflicto`: pone la etiqueta `conflicto` si el PR choca con su base y la quita al resolverlo.
- `servicio`: `uv sync`, `uv run ruff check` y `uv run pytest -q` en `servicio/`, sin Ollama ni `datos.json`.
- `changelog`: si el PR toca `servicio/`, debe añadir un archivo nuevo en `changelog/`. La etiqueta `sin-changelog` (la pone un humano) lo salta.

Antes de abrir el PR, corre en local `python3 scripts/validar_envio.py --prueba` y, si tocaste `servicio/`, los comandos de abajo.

Usa la plantilla `.github/pull_request_template.md`: `Closes #N`, «Cómo se probó», checklist y «Agente de IA».

## Servicio local (`servicio/`)

> **Aviso: cómo trabajar con agentes.** El trabajo del servicio se hace con **un agente desarrollador y un agente revisor** (contexto limpio). El revisor devuelve hallazgos con severidad y el desarrollador corrige los importantes, hasta **3 iteraciones**; si tras la tercera quedan hallazgos, se entregan a la persona tal cual. **Un PR por parte** del plan, contra `develop`. Nada de `push` ni `merge` sin autorización humana explícita (ver arriba).

### Mapa del repo

```text
modelo/            entrena y valida; un script por experimento
envios/            CSV enviados a Kaggle + registro.md
mvp/exportar.py    escribe datos.json (contrato version: 1)
servicio/          FastAPI local: /salud y /chat (app/, tests/; entorno propio con uv)
changelog/         un archivo por cambio (README.md, plantilla.md)
ARCHITECTURE.md    cómo está armado el servicio y por qué
docs/              investigación, evento y diseños (docs/INDICE.md)
```

### Comandos

```bash
cd servicio && uv run pytest -q
cd servicio && uv run ruff check
cd servicio && uv run python scripts/exportar_openapi.py   # regenera openapi.json (--comprobar: falla si difiere)
cd servicio && uv run python -m app.main                   # arranca en 127.0.0.1; nunca `uvicorn --host`
```

### Reglas del servicio

- **Candado de cifras:** toda cifra de `/chat` sale de una función de `dominio/` y el candado la comprueba; si falla, responde la plantilla fija. El LLM nunca aporta cifras. Si Ollama falla, el chat cae a palabras clave y plantilla.
- **Logs sin cuerpo ni valores de usuario:** nunca registres el texto de `mensaje`, la query string ni valores de parámetros de ruta; la ruta se registra con `{parametro}`.
- **Solo `127.0.0.1`**, y CORS solo con orígenes concretos (nunca `*`).
- **`capacidad` es una fracción de 0 a 1** (25 % es `0.25`), igual que en el frontend.
- **Solo dos rutas:** `GET /api/v1/salud` y `POST /api/v1/chat`. Plan, perfiles, escenarios, historia y evidencia los calcula `nucleo.ts` en la web.
- **Cambiar la API implica regenerar `servicio/openapi.json` y crear una entrada nueva en `changelog/`** (nunca editar una anterior).
- No toques `modelo/`, `envios/` ni `mvp/exportar.py` desde el servicio. `datos.json` no se versiona.

### Enlaces

- [`ARCHITECTURE.md`](ARCHITECTURE.md)
- [Diseño de la arquitectura del servicio](docs/superpowers/specs/2026-12-05-servicio-fastapi-arquitectura-design.md)
- [Diseño del chatbot local](docs/superpowers/specs/2026-12-05-python-llm-local-design.md)
- [`changelog/README.md`](changelog/README.md)
