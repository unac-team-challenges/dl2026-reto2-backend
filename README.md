# dl2026-reto2-backend

Modelo, envíos a Kaggle, núcleo de cálculo en Rust y exportador de datos del **Reto 2** de [Data League 2026](https://data-league-2026.web.app/) (perfiles con mayor demanda de crédito de consumo).

Es el **backend** de un proyecto en tres repos:

| Repo | Qué contiene |
|---|---|
| **dl2026-reto2-backend** (este) | Modelo en Python, envíos, núcleo en Rust (`nucleo`, `nucleo-web`, `campana`), exportador `datos.json`, investigación y reglas del reto |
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
crates/nucleo       núcleo en Rust: tasas, plan, bandas, no molestados, backtest
crates/nucleo-web   el mismo núcleo compilado a WASM (lo consume el frontend)
crates/campana      CLI y servidor MCP sobre el núcleo
mvp/exportar.py     escribe datos.json, el contrato único que lee el frontend
mvp/generar.py      plan B: página estática sin internet (mvp/index.html)
scripts/            validar_envio.py (valida el CSV antes de subirlo)
docs/               evento, reto, investigación, fuentes
datos/              datos locales de la competencia (ignorados por git)
```

## Requisitos

- Python 3.13 y [`uv`](https://docs.astral.sh/uv/)
- Rust estable (edición 2024) con `cargo`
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

### Núcleo en Rust

```bash
cargo build --workspace
cargo test -p nucleo --lib      # unitarias, sin datos
cargo test --workspace          # además las de integración: necesitan ../frontend/public/datos.json
cargo run -p campana -- plan --help
```

`campana` ofrece `plan`, `perfil`, `escenarios`, `exportar` y `mcp` (servidor MCP por stdio). Lee `../frontend/public/datos.json` por defecto (`--datos` para otra ruta).

## CI

[`.github/workflows/ci.yml`](.github/workflows/ci.yml): validador de envíos, comprobación de que no hay datos ni credenciales versionados, compilación del workspace y pruebas unitarias del núcleo. El título de cada PR se valida con `titulo-pr.yml`.

## Reglas y flujo

- Reglas del proyecto y de los agentes: [`AGENTS.md`](AGENTS.md). Buscador de documentos: [`docs/INDICE.md`](docs/INDICE.md).
- Flujo de ramas, PR y roles: en el repo **infra** (`docs/metodologia/`, `docs/agentes/`).
- Todo entra por PR contra `develop`. Ningún agente aprueba ni hace merge.

> Los enlaces relativos de `docs/` que apuntaban a `docs/mvp/`, `docs/pitch/`, `docs/agentes/` o `docs/metodologia/` ahora viven en otro repo y pueden estar rotos.
