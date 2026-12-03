# R02 · ¿Octubre se desvía por contraste γ o por la columna 100? ¿Puede un envío responderlo?

- **Estado:** hallazgo (3 dic) · decide el diseño de `envio-04` y `envio-05`
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/12-revision-v0` · #13
- **Script:** `modelo/experimentos/revision_columna.py` (~8 min por semilla, 1 hilo)

## Pregunta

R9.3 ([`../respuestas-revisor.md`](../respuestas-revisor.md)) mostró que la desviación mensual de la forma es sobre todo la columna `SOW_ENT = 100 %` (ρ = tasa columna 100 / resto: 0.411, 0.457, 0.379, 0.414). Dos preguntas:

1. ¿Los MAE públicos ya observados (envíos 01–03) dicen si octubre se mueve por γ o por ρ?
2. ¿Hay un `envio-04` que lo responda y que a la vez sea un buen final?

## Cómo se midió

Dos ABC con los mismos priors de T y τ y las mismas observaciones: Mγ (γ ~ N(1, 0.10)) y Mρ (log ρ ~ N(0, 0.08), del rango de may–ago). La razón de tasas de aceptación estima el factor de Bayes. Para cada envío-sondeo candidato (forma 019, nivel L, γ o ρ) se fija una regla "tramo de MAE público → tercer final", elegida en la mitad A de los sorteos de la mezcla de modelos y medida en la mitad B. 3 semillas de Monte Carlo.

```bash
.venv/bin/python -u modelo/experimentos/revision_columna.py 1   # y 2, 3
```

## Resultado

| | MC 1 | MC 2 | MC 3 |
|---|---|---|---|
| Factor de Bayes ρ / γ | 1.07 | 1.06 | 1.08 |
| Posterior de ρ (p05 / mediana / p95) | 0.88 / 1.00 / 1.11 | 0.88 / 1.00 / 1.12 | 0.88 / 1.00 / 1.11 |
| Separación γ/ρ del mejor sondeo (en sd del MAE público) | ≤ 0.04 | ≤ 0.04 | ≤ 0.06 |
| E[MAE privado del mejor], `envio-03` + par fijo | 0.01013 | 0.01002 | 0.00996 |
| Ídem con el mejor sondeo y regla | 0.01011 | 0.01000 | 0.00996 |
| Par fijo elegido | (0.195, γ 1.05) (0.205, γ 1.00) | igual | igual |
| Ese par medido solo en sorteos Mρ | 0.01017 | 0.01001 | 0.00978 |

## Decisión y por qué

1. **El ranking público no responde la pregunta γ frente a columna 100.** Factor de Bayes ≈ 1 y posterior de ρ ≈ prior. Ningún envío la separa (≤ 0.06 sd): cada perfil de la columna 100 entra en los 6 públicos con probabilidad 0.3, y su señal se diluye entre las otras.
2. **Los envíos 04 y 05 no son sondeos:** son cobertura de los finales. Valor de información de un sondeo ≈ 0 (≤ 0.00002).
3. **Par elegido:** `envio-04` = (0.195, γ 1.05) y `envio-05` = (0.205, γ 1.00), forma 019. Es robusto a los dos modelos de octubre.
4. **Para la investigación:** las preguntas de columna 100 y de nivel se responden con datos de los cortes (R9.4), no gastando envíos.

## Candidatos generados (sin subir)

| Archivo | Comando | md5 (dos corridas) | Validador | Media ponderada |
|---|---|---|---|---|
| `envio-04.csv` | `pipeline.py enviar envios/envio-04.csv 0.195 019 1.05` | `8ac6e21e…` | OK | 0.195 |
| `envio-05.csv` | `pipeline.py enviar envios/envio-05.csv 0.205 019 1.00` | `f35700cc…` | OK | 0.205 |

## Predicción registrada antes de subir 04 y 05 (3 dic)

Pregunta que responden: **¿el nivel de octubre está por debajo o por encima de 0.200?** Posterior actual (3 observaciones): T 0.191–0.209, mediana 0.200.

| Envío | MAE público esperado (p05 / p25 / mediana / p75 / p95) | Lectura |
|---|---|---|
| `envio-04` (0.195, γ 1.05) | 0.0075 / 0.0088 / 0.0098 / 0.0108 / 0.0122 | < 0.0091 → T ≈ 0.1986; > 0.0104 → T ≈ 0.2014 |
| `envio-05` (0.205, γ 1.00) | 0.0076 / 0.0087 / 0.0096 / 0.0105 / 0.0118 | < 0.0091 → T ≈ 0.2011; > 0.0102 → T ≈ 0.1988 |
| Signo de MAE(04) − MAE(05) | P(negativo) = 0.48 | Negativo → T ≈ 0.1988 · positivo → T ≈ 0.2011 |

Un valor fuera de p05–p95 en cualquiera de los dos sería una sorpresa: indicaría que el modelo generativo del ABC (forma 019 × nivel × γ + ruido) no describe bien octubre.

## Resultado de 04 y 05 frente a la predicción (subidos 3 dic 01:27 PET)

| Envío | Ref Kaggle | MAE público | Tramo predicho | Lectura |
|---|---|---|---|---|
| `envio-04` (0.195, γ 1.05) | 59289256 | **0.010141** | medio (0.0091–0.0104), cerca del p75 | T ≈ 0.200, algo arriba |
| `envio-05` (0.205, γ 1.00) | 59289258 | **0.009284** | medio (0.0091–0.0102), cerca del p25 | T ≈ 0.200, algo arriba |
| MAE(04) − MAE(05) | | **+0.00086** (positivo) | P(positivo) = 0.52 | T ≈ 0.2011 |

Respuesta a la pregunta: **el nivel de octubre está en 0.200 o un poco por encima, no por debajo.** Los dos valores caen dentro de p05–p95: el modelo generativo del ABC no queda contradicho. Posterior con las 5 observaciones: ficha R03.
