# dl2026-reto2-backend

Modelo, envíos a Kaggle y exportador de datos del **Reto 2** de [Data League 2026](https://data-league-2026.web.app/) (perfiles con mayor demanda de crédito de consumo).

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

## Envío elegido y cómo reproducirlo

Métrica: **MAE** (error absoluto medio entre la tasa estimada y la real de los 20 perfiles). Kaggle no publica las respuestas de octubre, así que el MAE no se puede recalcular en local. La prueba de reproducción es otra: el código rehace **el mismo CSV, byte a byte (mismo md5)**, que Kaggle calificó.

| Envío | MAE privado | MAE público | Marcado en Kaggle | Comando | md5 esperado |
|---|---|---|---|---|---|
| **03** (puntaje oficial) | **0.005530** | 0.009714 | Sí | `.venv/bin/python modelo/pipeline.py regenerar envios/envio-03.json` | `5b6a92bd0d6d7671d3525d3e67e1594d` |
| 05 | 0.007942 | 0.009284 | Sí | `.venv/bin/python modelo/pipeline.py regenerar envios/envio-05.json` | `f35700cc3c6f3caf978b485ba58cf167` |
| 11 | 0.006989 | 0.008250 | Sí | ver abajo | `8a6443047786ecd72315bb7f7f319f6b` |
| 06 (métrica mejor) | **0.004181** | 0.008674 | No | `.venv/bin/python modelo/pipeline.py regenerar envios/envio-06.json` | `f3e937715a13d2035e7102b203122add` |

Kaggle califica los tres finales marcados (03 + 05 + 11) y se queda con el mejor: el 03. El 06 es la misma forma de modelo (019) con γ = 1.00 en lugar de 0.90; no lo marcamos y habría sido 1.º.

`regenerar` rehace el CSV en una carpeta temporal, compara su md5 con el del `.json` y con el CSV de `envios/`, imprime `REPRODUCIDO` y sale con código 0 (o 1 si no coincide). Tarda ~1.5 min por envío en una laptop.

El 11 usa una caché de agregados que se arma primero (de 10 a 40 min según los núcleos de la máquina):

```bash
.venv/bin/python modelo/experimentos/revision_019.py entrenar          # escribe datos/cache/rev019.npz
PYTHONPATH=. .venv/bin/python modelo/experimentos/apuestas_d.py d1 /tmp/d1
md5sum /tmp/d1/D1.csv envios/envio-11.csv                             # deben coincidir
```

03, 05 y 06 comprobados el 5 dic de 2026 en este repo, con Python 3.14 y las versiones de `requirements.txt`; el 11, el 4 dic en el repo original. Los envíos se generaron con Python 3.13 (versiones exactas en cada `envios/envio-NN.json`).

## Carpetas

La diapositiva de entregables propone `data/`, `notebooks/`, `src/` y `models/`. Aquí se usan nombres en español; la equivalencia es:

| Diapositiva | En este repo | Qué contiene |
|---|---|---|
| `data/` | [`datos/`](datos/README.md) | Vacía en git. Aquí van `entrenamiento.csv`, `prueba.csv`, `mapa_perfiles_reto2.csv` y `plantilla_envio_reto2.csv` |
| `src/` | [`modelo/pipeline.py`](modelo/pipeline.py) | Preparación, modelo y predicción: `validar`, `enviar` y `regenerar` |
| `notebooks/` | [`modelo/experimentos/`](modelo/experimentos/) y [`docs/investigacion/`](docs/investigacion/README.md) | Análisis y pruebas: un script por experimento y una ficha `.md` por cada uno |
| `models/` | No aplica | No se guardan modelos: LightGBM se entrena en cada corrida, con semillas fijas |
| `requirements.txt` | [`requirements.txt`](requirements.txt) | Librerías con versión exacta |
| `README.md` | este archivo | Contexto, carpetas y paso a paso |

Además: [`envios/`](envios/registro.md) (CSV enviados a Kaggle, su `.json` y el registro), `mvp/` (exportador `datos.json` para el frontend), `servicio/` (API local del MVP), `scripts/` (validador de envíos) y `docs/` (evento, reto, investigación).

## Paso a paso

```bash
git clone https://github.com/unac-team-challenges/dl2026-reto2-backend.git && cd dl2026-reto2-backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # Python 3.13 o 3.14
# Datos: descarga los archivos de la competencia en datos/ (ver docs/reto-2/datos.md)
.venv/bin/python modelo/pipeline.py regenerar envios/envio-03.json   # → REPRODUCIDO
python3 scripts/validar_envio.py envios/envio-03.csv                 # formato del CSV
```

## Decisiones y límites del modelo

- **Qué hace:** tasa por perfil = nivel × forma. El **nivel** (qué proporción de toda la cartera recibe crédito en octubre) se fija en 20.0 %: mayo–agosto dieron 18.2 %, 18.2 %, 28.4 % y 19.4 %, y julio es atípico. La **forma** (qué perfiles quedan por encima o por debajo) sale de un LightGBM que puntúa a cada cliente de septiembre, mezclado con la historia de cada perfil corregida por composición (forma 019).
- **Lo que acierta:** el orden de los perfiles, en todos los meses de validación.
- **Lo que no:** el nivel del mes, que no se puede anticipar con estos datos. Por eso los tres finales cubren escenarios de octubre distintos.
- **Límites:** mide probabilidad, no causa. Usa solo los datos de la competencia, sin datos externos.
- Detalle: [`docs/investigacion/README.md`](docs/investigacion/README.md) y [`cierre-kaggle.md`](docs/investigacion/cierre-kaggle.md).

## Para desarrollar

[`uv`](https://docs.astral.sh/uv/) es opcional (lo usa `servicio/`); el paso a paso de arriba funciona con `venv` y `pip`.

```bash
git config core.hooksPath .githooks            # bloquea push directo a main y develop
```

Descarga los archivos de la competencia en `datos/` siguiendo [`docs/reto-2/datos.md`](docs/reto-2/datos.md). **No se suben a git, issues, PRs ni prompts externos**: las bases lo prohíben y es causal de descalificación.

### Modelo y envíos

```bash
.venv/bin/python modelo/pipeline.py validar                       # MAE por mes
.venv/bin/python modelo/pipeline.py enviar envios/envio-NN.csv    # genera un envío
.venv/bin/python modelo/pipeline.py regenerar envios/envio-03.json  # rehace el CSV y compara el md5
python3 scripts/validar_envio.py envios/*.csv                     # validador de formato
```

Cada envío tiene una fila en `envios/registro.md` y, desde el 03, un `.json` con el comando, el md5 y las versiones. Los commits citados en los `.json` son del repo de trabajo original (privado durante la competencia); la reproducción se comprueba por md5.

### Datos para el frontend

```bash
.venv/bin/python mvp/exportar.py
```

Escribe `../frontend/public/datos.json` (o la ruta de `DL_DATOS_JSON`) y comprueba que reproduce los envíos con error ≤ 1e-6. Lleva agregados de la competencia: **no se versiona**.

### Servicio local

FastAPI en `127.0.0.1`, con su propio entorno `uv`: `GET /api/v1/salud` y, más adelante, `POST /api/v1/chat` (chat con candado de cifras; llega en las partes 4–6). Lee el `datos.json` de arriba. Diseño y decisiones: [`ARCHITECTURE.md`](ARCHITECTURE.md).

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

