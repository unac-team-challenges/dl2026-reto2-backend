# Registro de envíos a Kaggle

Una fila por envío. Instrucciones en [`../docs/metodologia/envios.md`](../docs/metodologia/envios.md).

| N.º | Fecha y hora | Archivo | Tag / commit | Qué cambió | MAE local | MAE público | ¿Final? |
|---|---|---|---|---|---|---|---|
| 01 | 2026-12-02 21:41 (PET) | `envio-01.csv` | `envio-01` / `30c7ed7` | Forma 0.5 LightGBM (3 semillas) + 0.5 histórica; nivel 0.1858 (media sin julio) | 0.0112 (prom. may/jun/ago) | 0.015700 | |
| 02 | 2026-12-02 21:49 (PET) | `envio-02.csv` | `envio-02` / `2e232c9` | Misma forma que 01; nivel fijo 0.200 (prueba del nivel de octubre) | — (nivel elegido por el ranking) | **0.008941** (1.º) | Candidato |
| 03 | 2026-12-03 01:09 (PET) | `envio-03.csv` | `envio-03` / `59291ef` | Forma 019 (LightGBM sin julio + histórica corregida por composición), nivel 0.200 y contraste γ 0.90 en unidades del ABC. Primer envío del trío de finales; sirve de sondeo de contraste (ficha R01) | `mae_nivel_real` 0.0046 / 0.0097 / 0.0052 (may/jun/ago) | 0.009714 | Candidato |
| 04 | 2026-12-03 01:27 (PET) | `envio-04.csv` | `envio-04` / `98b69cb` | Forma 019, nivel 0.195, γ 1.05 (unidades del ABC). Cobertura del trío (fichas R01 y R02) | `mae_nivel_real` 0.0046 / 0.0097 / 0.0052 | 0.010141 | Candidato |
| 05 | 2026-12-03 01:27 (PET) | `envio-05.csv` | `envio-05` / `98b69cb` | Forma 019, nivel 0.205, γ 1.00 (unidades del ABC). Cobertura del trío (fichas R01 y R02) | `mae_nivel_real` 0.0046 / 0.0097 / 0.0052 | 0.009284 | Candidato |

## Predicción registrada del ranking privado (fila 322, 3 dic 11:50 PET)

Se escribió antes de que Kaggle revele el privado (vie 4 dic, 7:00 pm), para poder contrastarla después. Viene del posterior del ABC de R03 (2 069 sorteos, 5 observaciones públicas):

```bash
.venv/bin/python modelo/experimentos/revision_prerregistro.py
```

Terna propuesta: `envio-03` + `envio-04` + `envio-05`. La nota es la mejor de las 3.

| | Valor |
|---|---|
| MAE privado de la terna (p05 / p25 / mediana / p75 / p95) | 0.0056 / 0.0076 / **0.0096** / 0.0123 / 0.0166 · media 0.0102 |
| P(es la mejor en privado) | `envio-03` 0.25 · `envio-04` 0.31 · `envio-05` 0.45 |

Qué final debería ganar según cómo sea octubre:

| Escenario | Final más probable |
|---|---|
| Nivel bajo (T < 0.199) | `envio-04` (0.64) |
| Nivel medio (0.199–0.203) | `envio-05` (0.42) o `envio-03` (0.34) |
| Nivel alto (T > 0.203) | `envio-05` (0.81) |
| Contraste bajo (γ < 0.97, tipo junio) | `envio-03` (0.55) |
| Contraste alto (γ > 1.03) | `envio-05` (0.52) o `envio-04` (0.46) |

Si el MAE privado de la terna queda fuera de 0.0056–0.0166, el modelo generativo del ABC no describía bien octubre.
