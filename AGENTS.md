# AGENTS.md — Data League 2026 · Reto 2

Punto de entrada para personas y agentes de IA. No leas toda la carpeta `docs/`: busca tu pregunta en [`docs/INDICE.md`](docs/INDICE.md) y abre solo el archivo indicado.

## Reglas que no se negocian

1. **Repo privado hasta el cierre de Kaggle** (vie 4 dic 2026, 6:00 pm, hora de Perú). No compartas código con otros equipos ni lo publiques: las reglas de Kaggle lo prohíben en privado y, en público, obligan a publicarlo también en Kaggle.
2. **Los datos de la competencia no se suben.** `datos/` está ignorada. Tampoco pegues filas de los datos en issues, PRs ni prompts a servicios externos (incluido context7).
3. **Nunca hagas push a `main` ni a `develop`.** Todo entra por PR contra `develop`.
4. **Un agente puede aprobar y hacer merge** de un PR, también de uno que escribió él, **solo con autorización humana explícita para ese PR** (siempre por PR, nunca push directo).
5. **Todo trabajo nace de un issue** con criterio de aceptación.
6. **Cada envío a Kaggle queda atado a un commit** (tag `envio-NN` + fila en `envios/registro.md`).
7. **Sin secretos.** Nunca subas `kaggle.json` ni tokens.
8. **Sin atribución de IA en el historial**: nada de `Co-Authored-By` de agentes ni "Generated with…". El uso de IA se declara en la sección "Agente de IA" del PR.
9. **No agregues `LICENSE`** sin acuerdo del equipo.
10. **Solo el revisor sube a Kaggle**, y siempre con el OK explícito del humano. Roles: `docs/agentes/README.md` en el repo infra.
11. **Sin datos externos en el modelo** mientras la organización no los permita: de afuera se toman métodos, no datos.
12. **Cuida el equipo físico:** `scripts/salud.sh` antes de cada trabajo pesado y `scripts/correr.sh <rol>` para correrlo (`docs/agentes/recursos.md` en el repo infra).
13. **Documenta todo en `.md` modulares** (una ficha por experimento) y haz commits pequeños por tipo. Nada importante queda solo en el chat.

## Mapa del repo

```text
/
├─ AGENTS.md                  este archivo: reglas + mapa
├─ docs/INDICE.md             buscador: pregunta → archivo
├─ docs/evento/               calendario, reglas, evaluación (rúbrica), entregables
├─ docs/reto-2/               enunciado y datos del reto
├─ docs/investigacion/        estado del modelo, hallazgos, validación, cola y fichas de experimentos
├─ docs/fuentes.md            de dónde sale cada dato y qué no cuadra
├─ datos/                     datos locales (ignorados por git)
├─ envios/                    CSV enviados a Kaggle + registro.md
├─ modelo/pipeline.py         modelo v1: validar y generar envíos
├─ modelo/experimentos/       un script por experimento
├─ mvp/generar.py             plan B: genera mvp/index.html (sin internet)
├─ scripts/validar_envio.py   valida el CSV antes de subirlo
└─ mvp/exportar.py            escribe datos.json para el repo frontend
```

## Flujo

1. Issue → rama `<tipo>/<issue>-<slug>` desde `develop`.
2. Commits Conventional Commits. PR contra `develop` con título `tipo(alcance): descripción` y `Closes #N`.
3. 1 aprobación (de otra persona, o de un agente con autorización humana para ese PR) y **Squash and merge**.
4. Versión: PR `develop → main` titulado `release: vX.Y.Z`, **merge commit**, y tag.

Detalle: `docs/metodologia/flujo.md` en el repo infra.

## Verificaciones locales

```bash
python3 scripts/validar_envio.py --prueba
python3 scripts/validar_envio.py envios/*.csv
../infra/scripts/salud.sh
../infra/scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py validar
```

## Repos hermanos

Este repo es el **backend**. Se clona junto a `frontend` e `infra` en la misma carpeta (`../infra/setup.sh`). El frontend lee el `datos.json` que escribe `mvp/exportar.py` y calcula con su propio núcleo en TypeScript (`src/nucleo.ts`). El núcleo en Rust se retiró; queda en la etiqueta `rust-final`.

## Estado

Ver [`docs/investigacion/README.md`](docs/investigacion/README.md). Stack: Python 3.13, pandas 3, LightGBM 4 (`requirements.txt`, entorno en `.venv` con `uv`).
