# R04 · ¿Qué información todavía puede bajar el MAE privado, y cuánto?

- **Estado:** hallazgo (3 dic) · orienta al investigador y cierra el uso del ranking público
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/17-valor-informacion` · issue #17
- **Script:** `modelo/experimentos/revision_publico.py` (segundos; lee `rev019.npz` y `rev_junio_julio.npz`)

## Pregunta

La forma 019 está en su óptimo local (R15, R16), y los 5 envíos ya fijan el nivel de octubre con una desviación de ≈ 2.3 % (R03). Quedan 15 envíos y un día. ¿Qué información, si la tuviéramos, bajaría el MAE de los 14 perfiles privados, y cuánto?

1. ¿Las tasas reales de los 6 perfiles públicos? Es lo máximo que el ranking público puede enseñar, incluso sondeando perfil por perfil.
2. ¿El contraste κ de la columna `SOW_ENT = 100 %`?
3. ¿Un nivel más preciso? Es lo que busca la ficha 200, que estima el nivel desde las variables.

## Cómo se midió

- **Meses:** los 4 meses de entrenamiento, cada uno con la forma 019 entrenada sin ese mes (LOMO, trío de semillas 0-2). Julio sale de `rev_junio_julio.npz`.
- **Perfiles públicos:** en cada mes se recorren los C(20, 6) = 38 760 subconjuntos posibles S de 6 perfiles "públicos". Se mide el MAE en los 14 restantes. La media es exacta sobre S, sin sorteo.
- **"Hoy":** el nivel se conoce con un error N(0, 2.3 %), que es la desviación del posterior de T en R03.
- **`terna_hoy`:** imita la terna 03 + 04 + 05: (nivel, γ 0.90), (nivel −2.5 %, γ 1.05) y (nivel +2.5 %, γ 1.00). Cuenta la mejor de las 3 en privado, como hace Kaggle.
- Todas las reglas quedaron fijadas en el docstring antes de mirar el resultado. Nada se elige por mes.

```bash
.venv/bin/python modelo/experimentos/revision_publico.py
```

## Resultado

MAE de los 14 privados, media sobre los 38 760 S. Δ frente a `terna_hoy`.

| Escenario | Mayo | Junio | Julio | Agosto | Media | Δ vs terna de hoy | Gana |
|---|---|---|---|---|---|---|---|
| `oraculo_nivel_kappa`: nivel y κ reales, 1 envío | 0.00442 | 0.00785 | 0.01169 | 0.00495 | 0.00723 | −0.00093 | 4/4 |
| `terna_nivel_exacto`: terna de hoy con el nivel real | 0.00453 | 0.00812 | 0.01314 | 0.00490 | 0.00767 | −0.00048 | 3/4 |
| `terna_nivel_mitad_sd`: incertidumbre de nivel a la mitad (1.15 %), terna ±1.25 % | 0.00470 | 0.00835 | 0.01300 | 0.00511 | 0.00779 | **−0.00037** | **4/4** |
| **`terna_hoy`** (03 + 04 + 05) | 0.00515 | 0.00882 | 0.01314 | 0.00553 | **0.00816** | — | — |
| `oraculo_nivel`: nivel real, 1 envío | 0.00465 | 0.00969 | 0.01360 | 0.00520 | 0.00828 | +0.00013 | 2/4 |
| `S_terna_kappa`: terna con nivel y κ sacados de las 6 públicas exactas | 0.00526 | 0.00914 | 0.01319 | 0.00571 | 0.00833 | +0.00017 | 0/4 |
| `S_nivel_kappa`: 1 envío con nivel y κ de las 6 públicas | 0.00563 | 0.00972 | 0.01400 | 0.00587 | 0.00880 | +0.00064 | 0/4 |
| `S_fila_col`: efectos de fila y columna desde las 6 públicas | 0.00602 | 0.01141 | 0.01336 | 0.00572 | 0.00913 | +0.00097 | 0/4 |
| `S_nivel`: nivel desde las 6 públicas | 0.00555 | 0.01088 | 0.01492 | 0.00574 | 0.00927 | +0.00111 | 0/4 |
| `sondeo_c100`: tasas reales de las públicas de la columna 100 | 0.00612 | 0.00996 | 0.01456 | 0.00646 | 0.00927 | +0.00112 | 0/4 |
| `nivel_ruido`: 1 envío con el nivel de hoy | 0.00609 | 0.01038 | 0.01441 | 0.00643 | 0.00933 | +0.00117 | 0/4 |
| `S_nivel_gamma`: nivel y γ desde las 6 públicas | 0.00637 | 0.01056 | 0.01732 | 0.00638 | 0.01016 | +0.00200 | 0/4 |

Controles:

- La media ponderada de la forma 019 es 0.9998–1.0000 en los 4 meses.
- `oraculo_nivel` coincide con el MAE de 019 de R9.1 (mayo 0.00465, junio 0.00969, agosto 0.00520), como debe ser: la media sobre S de los 14 privados es la media de los 20 perfiles.
- `S_nivel` es igual a `nivel_ruido` en media (Δ −0.00006): ver la lectura 1.

## Lectura

1. **El ranking público está agotado.** Con las tasas reales de los 6 públicos, el nivel se estima igual de mal que hoy: `S_nivel` (0.00927) frente a `nivel_ruido` (0.00933). El desvío propio de esos 6 perfiles (τ) pesa tanto como lo que ya sabemos. Aunque se sondeara perfil por perfil, la mejor terna armada con esa información (`S_terna_kappa`, 0.00833) no le gana a la de hoy en ningún mes. Esto confirma R02, R03 y R11 por otra vía. **No se usan más envíos para aprender de octubre**, ni se sondean perfiles.
2. **La terna ya cubre lo que cubre un oráculo de nivel.** La mejor de 3, con γ distintos (0.00816), le gana a un único envío con el nivel exacto (0.00828). La cobertura de γ vale más que conocer el nivel.
3. **κ (la columna 100) es la otra mitad del techo.** El oráculo de nivel + κ (0.00723) queda 0.0010 por debajo del oráculo de nivel solo. Pero nadie sabe estimarlo sin ver el mes: R14 lo intentó con los datos y no pudo, y aquí el ranking tampoco. Queda como hallazgo para la presentación, no como palanca.
4. **La única palanca que queda es la precisión del nivel desde los datos** (ficha 200). Si un método baja la incertidumbre del nivel de octubre a la mitad (de 2.3 % a 1.15 %, ≈ ±0.0023 en absoluto) y la terna se cierra alrededor de él, el MAE privado baja 0.00037 de media, y lo hace en los 4 meses. Es unas 4 veces más que cualquier idea de forma medida (≤ 0.0001).
5. **Cuidado con el orden de magnitud en octubre:** su MAE esperado (≈ 0.0103) es mayor que el de estos meses, así que las Δ son una guía de dirección, no una predicción.

## Decisión y por qué

- **La terna 03 + 04 + 05 sigue.** Ningún uso del ranking público la mejora.
- **Pregunta para el investigador:** ¿algún estimador del nivel desde las variables (ficha 200: EMQ, ACC/PACC, HDy, MRP…) cumple esta vara, fijada antes de verlo?
  1. Estima el nivel de cada mes **sin su `TARGET`** (en mayo, junio, julio y agosto, dejando fuera el mes evaluado también al elegir el método y sus parámetros, como piden R13 y R14).
  2. Error relativo **≤ 1.5 % en cada uno de los 4 meses, julio incluido** (nivel real 18.16 %, 18.21 %, 28.40 % y 19.36 %). Un método que falle en julio no se usa: julio es la prueba de que el nivel se mueve.
  3. Su estimación de octubre cae dentro del posterior del ranking (p05–p95: 0.1925–0.2094).
  4. Se entrega en la cola antes del **vie 4 dic, 12:00 pm (Perú)**.
- **Si cumple:** el revisor combina el método con el posterior del ranking (pesos por precisión), arma una terna nueva centrada en el nivel combinado (±1.25 %, con γ 0.90 / 1.05 / 1.00) y pide el OK para 3 envíos. El cupo alcanza: quedan 5 hoy y 10 el vie.
- **Si no cumple:** no hay nada más que mover en el modelo. El tiempo restante va a la presentación.
