# R03 · Qué 3 envíos marcar como finales, con los 5 subidos

- **Estado:** decisión propuesta al humano (3 dic) · la elección en Kaggle es del humano (vie 4 dic, antes de las 5:00 pm PET)
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/12-revision-v0` · #13
- **Script:** `modelo/experimentos/revision_finales.py` (6 procesos de 1 hilo, ~6 min; luego `--juntar`)

## Cómo se midió

El mismo ABC de `revision_trio.py` (verdad centrada en la forma 019, EPS 0.0004), ahora con las 5 observaciones públicas. 6 semillas de Monte Carlo × 300 lotes de 200 000 sorteos: 2 069 aceptados. La terna se elige en la mitad A de los sorteos y se mide en la B.

```bash
for s in 1 2 3 4 5 6; do .venv/bin/python -u modelo/experimentos/revision_finales.py --guardar $s & done; wait
.venv/bin/python -u modelo/experimentos/revision_finales.py --juntar 1 2 3 4 5 6
```

## Resultado

| | |
|---|---|
| Posterior con 5 observaciones | T 0.1925 / 0.1975 / **0.2008** / 0.2041 / 0.2094 (p05 / p25 / mediana / p75 / p95) · γ 0.88 / 1.00 / 1.13 · τ 0.008 / 0.043 / 0.075 |
| Cambio frente a 3 observaciones | T: mediana 0.200 → 0.2008, rango 0.191–0.209 → 0.1925–0.2094. γ casi sin cambio |

E[MAE privado] de cada envío solo (B): 01 0.01778 · 02 0.01152 · 03 0.01245 · 04 0.01246 · 05 0.01193.

| Terna de finales | E[MAE privado del mejor] (B) |
|---|---|
| **`envio-03` + `envio-04` + `envio-05`** | **0.01025** |
| `envio-02` + `envio-04` + `envio-05` | 0.01040 |
| `envio-01` + `envio-04` + `envio-05` | 0.01044 |
| `envio-02` + `envio-03` + `envio-05` | 0.01050 |
| Solo `envio-02` (el mejor público) | 0.01152 |

Un envío nuevo de nivel y γ que reemplace a uno de la terna gana como mucho 0.00002 (mejor: 0.205, γ 1.05 en lugar de `envio-05`). Es ruido de Monte Carlo.

## Decisión

1. **Finales propuestos: `envio-03`, `envio-04` y `envio-05`.** No marcar `envio-02` aunque sea el mejor del ranking público: su ventaja ahí (0.0089) es ruido de 6 perfiles, y como terna rinde peor.
2. **No gastar más envíos en nivel ni γ:** el valor de información ya es ≈ 0 (R02, R03).
3. **Solo cambia la terna una forma mejor que 019**, validada en los cortes (6 pliegues con varias semillas, como R01). Si llega antes del congelamiento (vie 3:00 pm), se rehace con la misma cobertura: (0.200, γ 0.90), (0.195, γ 1.05), (0.205, γ 1.00).
