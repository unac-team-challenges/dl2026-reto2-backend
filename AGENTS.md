# AGENTS.md — Data League 2026 · Reto 2

Punto de entrada para personas y agentes de IA. No leas toda la carpeta `docs/`: busca tu pregunta en [`docs/INDICE.md`](docs/INDICE.md) y abre solo el archivo indicado.

## Reglas que no se negocian

1. **Repo privado hasta el cierre de Kaggle** (vie 4 dic 2026, 6:00 pm, hora de Perú). No compartas código con otros equipos ni lo publiques: las reglas de Kaggle lo prohíben en privado y, en público, obligan a publicarlo también en Kaggle.
2. **Los datos de la competencia no se suben.** `datos/` está ignorada. Tampoco pegues filas de los datos en issues, PRs ni prompts a servicios externos (incluido context7).
3. **Nunca hagas push a `main` ni a `develop`.** Todo entra por PR contra `develop`.
4. **Un agente nunca aprueba ni hace merge** de un PR.
5. **Todo trabajo nace de un issue** con criterio de aceptación.
6. **Cada envío a Kaggle queda atado a un commit** (tag `envio-NN` + fila en `envios/registro.md`).
7. **Sin secretos.** Nunca subas `kaggle.json` ni tokens.
8. **Sin atribución de IA en el historial**: nada de `Co-Authored-By` de agentes ni "Generated with…". El uso de IA se declara en la sección "Agente de IA" del PR.
9. **No agregues `LICENSE`** sin acuerdo del equipo.

## Mapa del repo

```text
/
├─ AGENTS.md                  este archivo: reglas + mapa
├─ docs/INDICE.md             buscador: pregunta → archivo
├─ docs/evento/               calendario, reglas, evaluación (rúbrica), entregables
├─ docs/reto-2/               enunciado y datos del reto
├─ docs/metodologia/          flujo de ramas y PRs, registro de envíos
├─ docs/fuentes.md            de dónde sale cada dato y qué no cuadra
├─ datos/                     datos locales (ignorados por git)
├─ envios/                    CSV enviados a Kaggle + registro.md
├─ scripts/validar_envio.py   valida el CSV antes de subirlo
├─ scripts/proteger-ramas.sh  aplica las reglas de rama si el repo pasa a público
└─ .githooks/pre-push         bloquea push directo a main y develop
```

## Flujo

1. Issue → rama `<tipo>/<issue>-<slug>` desde `develop`.
2. Commits Conventional Commits. PR contra `develop` con título `tipo(alcance): descripción` y `Closes #N`.
3. 1 aprobación de otra persona y **Squash and merge**.
4. Versión: PR `develop → main` titulado `release: vX.Y.Z`, **merge commit**, y tag.

Detalle: [`docs/metodologia/flujo.md`](docs/metodologia/flujo.md).

## Verificaciones locales

```bash
python3 scripts/validar_envio.py --prueba
python3 scripts/validar_envio.py envios/*.csv
```

## Estado

Aún no hay código de modelado ni stack elegido. Cuando se elija, agregar aquí las verificaciones (lint, tests) y su job en `.github/workflows/ci.yml`.
