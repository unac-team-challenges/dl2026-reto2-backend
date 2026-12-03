# 600 · ¿La terna 03 + 04 + 05 aguanta si la forma verdadera de octubre no es 019?

- **Estado:** hecho; la terna se mantiene. Para revisión (como R03: elegida en la mitad A de los sorteos, medida en la B)
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Script:** `modelo/experimentos/finales_forma_verdad.py`. Salidas en `datos/cache/`: `fin_verdad_{v1,mezcla}_{1..6}.npz`, `fin_verdad.log` y `fin_verdad_juntar.log`

## Duda

El mejor envío público es `envio-02` (forma v1, 0.008941), no uno con la forma 019. R03 eligió la terna con un ABC cuya verdad estaba centrada en 019. Si octubre se parece más a v1, ¿cambia la terna?

## Cómo se midió

- Es el ABC de R03 (`revision_trio.posterior`), con las mismas semillas de Monte Carlo (1001–1006), el mismo prior y las 5 observaciones públicas.
- La verdad se centra en tres formas: **019** (las cachés del revisor), **v1** (`envio-02` / 0.200) y **mezcla** (0.5 · v1 + 0.5 · 019).
- **Control:** la verdad 019 con la semilla 1, rehecha aquí, es idéntica bit a bit a `rev_finales_1.npz` del revisor (375 sorteos aceptados).
- **Regla fijada en el docstring antes de correr:**
  - El factor de Bayes es la razón de sorteos aceptados (con las mismas semillas, así que va pareado). Si cae en [1/3, 3], el ranking no distingue las formas.
  - La terna se mantiene si, con cada verdad, queda a ≤ 0.0002 de la mejor terna de envíos subidos, y si en la mezcla pesada por el factor de Bayes es la mejor o queda a ≤ 0.0001.
- 13 corridas de ~6 min con `scripts/correr.sh investigador`, de a 4 en paralelo. Hubo un pico de PRECAUCIÓN (CPU a 86 °C) que el revisor avisó; volvió a OK sin pausar nada.

## Resultado

| Verdad centrada en | Sorteos aceptados | Factor de Bayes vs 019 | T p05 / mediana / p95 | Puesto de 03 + 04 + 05 (de 10) | E[MAE privado del mejor], mitad B | Segunda mejor terna (B) |
|---|---|---|---|---|---|---|
| 019 | 2 069 | 1.00 | 0.1925 / 0.2008 / 0.2094 | **1** | 0.01025 | 02 + 04 + 05: 0.01040 |
| v1 | 1 853 | 0.90 (0.81–0.96 por semilla) | 0.1920 / 0.2006 / 0.2094 | **1** | 0.01052 | 02 + 04 + 05: 0.01061 |
| mezcla | 1 961 | 0.95 (0.89–1.03) | 0.1919 / 0.2009 / 0.2099 | **1** | 0.01041 | 02 + 04 + 05: 0.01055 |
| Las 3, pesadas por el factor de Bayes | 5 883 | — | — | **1** | 0.01030 | 02 + 04 + 05: 0.01041 |

**E[MAE privado] de `envio-02` solo, en la mitad B:** 0.01152 (verdad 019), 0.01152 (v1) y 0.01159 (mezcla). Es peor que la terna en las 3 verdades.

## Decisión y por qué

- **El ranking público no distingue v1 de 019:** el factor de Bayes de v1 es 0.90, y se inclina apenas hacia 019 en las 6 semillas. Que `envio-02` sea el mejor público es ruido de 6 perfiles, como dijeron R03 y R10.
- **La terna 03 + 04 + 05 queda 1.ª de 10 con las 3 verdades y con su mezcla.** La segunda (02 + 04 + 05) pierde por 0.00009 a 0.00015. La regla fijada antes se cumple: **la terna no cambia.**
- Para el pitch: "aunque octubre se pareciera a la forma del mejor envío público, la terna elegida sigue siendo la mejor".

## Otras dudas resueltas en esta tanda

- **¿Agosto se eligió a dedo en la curva de ganancia?** No. En los 4 meses, el modelo capta 33.2–34.3 % de la demanda llamando al 25 % de los clientes, a ≤ 0.4 puntos del orden perfecto, con Spearman 0.90–0.98. El top 5 de octubre es el mismo con la forma v1. Detalle en la [ficha 500](500-codigo-y-pitch.md).
- **¿El panel (H1, H2 de la ficha 170) puede anticipar el nivel de octubre?** No, por construcción: quien desembolsa sale del panel y vuelve con su crédito nuevo a los ≥ 3 meses. Lo de octubre recién se vería en el corte de noviembre o en uno posterior. Queda descartado sin correr nada.
