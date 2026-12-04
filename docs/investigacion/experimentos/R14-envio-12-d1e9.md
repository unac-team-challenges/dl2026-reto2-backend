# R14 · Envío 12: D1e9 (½ D1 + ½ 019, 9 semillas)

- **Estado:** subida (público 0.008264); no entra a la terna
- **Autor (rol):** revisor · **Fecha:** 2026-12-04
- **Origen:** ficha 708 del investigador (regla `4fb381c`, 13:16). Código: `modelo/experimentos/d1x.py enviar9`

## Por qué esta y no otra

- En la línea de D1 (envío 11, público 0.008250), D1e es **la única variante que gana a 019 en algún par de meses**: agosto → junio −0.00026. En junio → agosto queda +0.00083 y en julio → agosto +0.00070.
- Con 9 semillas, el ruido de semilla del 11 (hasta ~0.0003 de MAE) baja.
- Es la cobertura intermedia: está a 0.00321 de 06 y a 0.00322 de 11.

## Candidatas comparadas (163 sorteos compatibles con los públicos de 10 y 11, EPS 0.0008)

| Candidata | Público p05 / med / p95 | P(< 0.008250) | Privado solo | Terna con ella (mejor reemplazo) |
|---|---|---|---|---|
| **D1e9** | 0.00679 / **0.00795** / 0.00877 | **0.65** | 0.01196 | 0.01045 |
| D1_9 | 0.00761 / 0.00839 / 0.00903 | 0.44 | 0.01341 | 0.01056 |
| REC (½ agosto + ½ 06) | 0.00690 / 0.00869 / 0.01021 | 0.37 | 0.01163 | 0.01040 |
| Referencia: 06 / 11 / terna 03 + 04 + 05 | — | — | 0.01138 / 0.01343 | **0.01024** |

## Predicción registrada antes de subir (vie 04 dic 2026 13:24:30 -05, hora de `date`)

Público p05 / mediana / p95 = **0.00679 / 0.00795 / 0.00877**; P(< 0.008250) 0.65; E[MAE privado] como envío único 0.01196.

## Regla

- Es una apuesta para el público. **No entra a la terna**: con ella, la terna empeora (0.01045 frente a 0.01024).
- Solo se reconsideran los finales si el ABC con D1 como verdad (control de R13) da factor de Bayes ≥ 2.

`envios/envio-12.csv` · md5 `c5d1098ecc2247af15d789ec4a3bfa39`, reproducido al bit por el revisor con
`PYTHONPATH=. DL_HILOS=3 scripts/correr.sh revisor .venv/bin/python modelo/experimentos/d1x.py enviar9 <carpeta>` (escribe `<carpeta>/D1e9.csv`).

## Resultado en Kaggle (4 dic, 13:26 PET, tag `envio-12` / `abb4fca`)

- MAE público **0.008264**: dentro de lo predicho (0.00679–0.00877), por encima de la mediana (0.00795). Igual al 11 (0.008250; +0.000014).
- **Lectura:** ir solo la mitad del camino de 06 a D1 da el mismo público que D1 completa. En los 6 perfiles públicos, la ganancia de D1 se logra a medio camino y después se aplana: unos perfiles mejoran y otros empeoran. No hay una dirección que siga bajando el público. Lo esperable en el privado sigue igual: los finales no cambian.
- Quedan 3 envíos del día UTC (no se usaron).
