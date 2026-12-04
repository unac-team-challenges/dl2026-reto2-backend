# R13 · Apuesta drástica D1 (panel reciente) como envío 11

- **Estado:** subida (público 0.008250, mejor propio) · **final desde el 4 dic, 14:42** (R15)
- **Autor (rol):** revisor · **Fecha:** 2026-12-04
- **Origen:** ficha 707 del investigador (D1), regla en `b14b969` (12:54, antes de medir). Código: `modelo/experimentos/apuestas_d.py`

## Qué es

LightGBM entrenado **solo con el corte de agosto**, con LAG1 = TARGET de julio del mismo cliente (enlace del panel, ficha 018) y ENLAZADO. Se aplica a septiembre con LAG1 = TARGET de agosto. Forma por perfil, normalizada a nivel 0.200. Es la única idea que usa información propia de septiembre → octubre (quién recibió crédito en septiembre).

## Evidencia local (707)

- Validación julio → agosto: 0.00939 frente a 0.00520 de 019 (**+0.00420**). La validación entrena con julio, el mes atípico, así que es una vara imperfecta, pero es la única posible.
- Distancia a 06: MAE entre vectores 0.00643. Más baja en P19 (−0.0158), P09 (−0.0144) y P13 (−0.0130); más alta en P02 (+0.0164) y P01 (+0.0141).

## Predicción registrada antes de subir (vie 04 dic 2026 13:09:06 -05, hora de `date`)

Posterior de R25 (9 observaciones, 1 098 sorteos):

| | Valor |
|---|---|
| Público p05 / mediana / p95 | 0.00642 / **0.01103** / 0.01528 |
| P(público < 06 = 0.008674) | 0.21 |
| E[MAE privado] como envío único | 0.01320 (06: 0.01147) |
| Terna con D1 (mejor reemplazo) | 0.01063 frente a 0.01038 de 03 + 04 + 05 |

## Regla

1. Es una **apuesta**, no una candidata: con lo que sabemos, empeora el privado esperado. Subirla no toca los finales.
2. **Solo si su público sale ≤ 0.0075** (fuera de lo alcanzable con 019, R09), el modelo del ABC queda en duda: se corre el ABC con D1 como verdad (factor de Bayes) y la regla de la terna. Si sale > 0.0075, no se hace nada más.

`envios/envio-11.csv` · md5 `8a6443047786ecd72315bb7f7f319f6b`: reproducido al bit por el revisor con
`PYTHONPATH=. DL_HILOS=3 scripts/correr.sh revisor .venv/bin/python modelo/experimentos/apuestas_d.py d1 <carpeta>`.

## Resultado en Kaggle (4 dic, 13:11 PET, tag `envio-11` / `dce04ba`)

- MAE público **0.008250**: mejor público propio; percentil 16 de lo predicho. Pasamos del 7.º al 5.º de 12 en la tabla pública.
- No llegó a ≤ 0.0075, así que la regla 2 no se activó. Igual se corrió un control (R15): el ABC con D1 como verdad da un factor de Bayes de 1.15 (11 observaciones) y de 1.54 (12 observaciones).
- **Desenlace:** entra a los finales en lugar de 04 (R15), como cobertura de un octubre «tipo D1».
