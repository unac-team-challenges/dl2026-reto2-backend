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

Antes de abrir el PR, corre en local `python3 scripts/validar_envio.py --prueba`.

Cuando `servicio/` (FastAPI) llegue a `develop` se añade el check `ruff-y-pytest` (`ruff check`, `ruff format --check` y `pytest` en `servicio/`, sin Ollama ni `datos.json`).

Usa la plantilla `.github/pull_request_template.md`: `Closes #N`, «Cómo se probó», checklist y «Agente de IA».
