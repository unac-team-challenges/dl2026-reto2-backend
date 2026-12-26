# Modelo de demanda de crédito de consumo · Data League 2026

Estima qué proporción de cada perfil de clientes de un banco recibirá un crédito de consumo el mes siguiente. Python, pandas y LightGBM, con validación por meses, envíos reproducibles y una API local en FastAPI. Es la solución al **Reto 2** de [Data League 2026](https://data-league-2026.web.app/).

**Finalista de Data League 2026**, datathon universitaria en la FIEECS de la Universidad Nacional de Ingeniería (UNI), Lima, Perú. El equipo superó la semifinal y compitió en la Gran Final entre 6 equipos (5 de diciembre de 2026).

> **English:** consumer credit demand model built for Data League 2026, a Peruvian university datathon (finalist team). It predicts the share of each customer segment that will receive a consumer loan. Python, LightGBM and FastAPI.

**Equipo:** Alex Josue Ynocencio Callirgos, Leandro Zahir Rojas Ortega, Favio Enrique Brañez Choquemamani y Sebastian Rodrigo Rabanal Francia.

Es el **backend** de un proyecto en tres repos:

| Repo | Qué contiene |
|---|---|
| **dl2026-reto2-backend** (este) | Modelo en Python, envíos, exportador `datos.json`, investigación y reglas del reto |
| [dl2026-reto2-frontend](https://github.com/unac-team-challenges/dl2026-reto2-frontend) | MVP: web React + three.js y app de escritorio Tauri |
| [dl2026-reto2-infra](https://github.com/unac-team-challenges/dl2026-reto2-infra) | Flujo de trabajo, roles de los agentes, plantillas, scripts y protección de ramas |

Los tres se clonan **lado a lado** (`backend/`, `frontend/`, `infra/`): las rutas entre ellos (`../frontend`, `../backend`) dependen de esa disposición. Para dejarlo listo: `bash infra/scripts/setup.sh`.

## El problema

Para cada uno de 20 perfiles de clientes, estimar la proporción que recibirá un crédito de consumo en octubre de 2025. Métrica de Kaggle: MAE. Entrena con mayo–agosto de 2025 y predice con septiembre. Enunciado: [`docs/reto-2/enunciado.md`](docs/reto-2/enunciado.md).

**Resultado:** 12.º de 16 con 0.005530 en el privado (finales 03 + 05 + 11). El envío 06, no marcado, sacó 0.004181. Detalle en [`envios/registro.md`](envios/registro.md).

## Qué hay aquí

```text
modelo/             pipeline.py (validar, enviar, regenerar) y un script por experimento
envios/             CSV enviados a Kaggle + registro.md
mvp/exportar.py     escribe datos.json, el contrato único que lee el frontend
mvp/generar.py      plan B: página estática sin internet (mvp/index.html)
scripts/            validar_envio.py (valida el CSV antes de subirlo)
docs/               evento, reto, investigación, fuentes
datos/              datos locales de la competencia (ignorados por git)
```

## Requisitos

- Python 3.13 y [`uv`](https://docs.astral.sh/uv/)
- Los datos de la competencia en `datos/` (ver abajo)

## Empezar

```bash
git config core.hooksPath .githooks            # bloquea push directo a main y develop
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
```

Descarga los archivos de la competencia en `datos/` siguiendo [`docs/reto-2/datos.md`](docs/reto-2/datos.md). **No se suben a git, issues, PRs ni prompts externos**: las bases lo prohíben y es causal de descalificación.

### Modelo y envíos

```bash
.venv/bin/python modelo/pipeline.py validar                       # MAE por mes
.venv/bin/python modelo/pipeline.py enviar envios/envio-NN.csv    # genera un envío
.venv/bin/python modelo/pipeline.py regenerar envios/envio-03.json  # rehace el CSV y compara el md5
python3 scripts/validar_envio.py envios/*.csv                     # validador de formato
```

Cada envío a Kaggle queda atado a un commit: tag `envio-NN` y una fila en `envios/registro.md`.

### Datos para el frontend

```bash
.venv/bin/python mvp/exportar.py
```

Escribe `../frontend/public/datos.json` (o la ruta de `DL_DATOS_JSON`) y comprueba que reproduce los envíos con error ≤ 1e-6. Lleva agregados de la competencia: **no se versiona**.

### Servicio local

FastAPI en `127.0.0.1`, con su propio entorno `uv`: `GET /api/v1/salud` y `POST /api/v1/chat` (chat con candado de cifras; sin Ollama responde por palabras clave y plantilla). Contrato en `servicio/openapi.json`. Lee el `datos.json` de arriba. Diseño y decisiones: [`ARCHITECTURE.md`](ARCHITECTURE.md).

```bash
cd servicio
uv sync
uv run python -m app.main     # arranca en 127.0.0.1:8000 (nunca `uvicorn --host`)
uv run pytest -q              # pruebas sin Ollama ni datos reales
uv run ruff check
```

Cada cambio del servicio añade un archivo nuevo en [`changelog/`](changelog/README.md).

### Núcleo, CLI y MCP

El núcleo de cálculo vive ahora en TypeScript, en el repo `frontend` (`src/nucleo.ts`). La CLI y el servidor MCP se harán en Python dentro del servicio local. Diseño: `docs/superpowers/specs/2026-12-05-python-llm-local-design.md`.

## CI

[`.github/workflows/ci.yml`](.github/workflows/ci.yml): `validar-envios-y-bloquear-datos` (validador de envíos y comprobación de que no hay datos ni credenciales versionados). `servicio` (`ruff check` y `pytest` en `servicio/`) y `changelog` (un PR que toca `servicio/` debe añadir un archivo nuevo en `changelog/`). El título de cada PR se valida con `validar-titulo-pr` (`titulo-pr.yml`) y `etiquetar-conflicto` marca los PR que chocan con su base.

## Reglas y flujo

- Reglas del proyecto y de los agentes: [`AGENTS.md`](AGENTS.md). Arquitectura del servicio: [`ARCHITECTURE.md`](ARCHITECTURE.md). Buscador de documentos: [`docs/INDICE.md`](docs/INDICE.md).
- Flujo de ramas, PR y roles: en el repo **infra** (`docs/metodologia/`, `docs/agentes/`).
- Todo entra por PR contra `develop`. Un agente puede aprobar y hacer merge de un PR solo con autorización humana explícita para ese PR (ver `CLAUDE.md`).

> Los enlaces relativos de `docs/` que apuntaban a `docs/mvp/`, `docs/pitch/`, `docs/agentes/` o `docs/metodologia/` ahora viven en otro repo y pueden estar rotos.
