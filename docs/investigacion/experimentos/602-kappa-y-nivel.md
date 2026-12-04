# 602 · κ de la columna 100 y nivel de octubre sin ver el mes: tres ideas nuevas

- **Estado:** descartada (ninguna cumple la vara fijada antes)
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/investigacion-366-mvp`
- **Script:** `modelo/experimentos/kappa_pcc.py` (segundos; salida en `datos/cache/kappa_pcc.log`)

## Hipótesis

R04 dejó dos techos: κ de la columna 100 (−0.0010 sobre el oráculo de nivel) y el nivel (−0.00037 con la mitad de incertidumbre). R14 probó 77 detectores para κ y la ficha 200 probó cuantificadores para el nivel. Quedaban tres ideas sin medir:

- **κ-1, ρ PCC:** la ρ (tasa de la columna 100 / tasa del resto) de las probabilidades por cliente de un LightGBM que no vio el mes. Capta lo que la composición explica de ρ.
- **κ-2, ρ(T):** recta de ρ contra el nivel T en los otros 3 meses. En octubre, T sale del ranking público (0.2008): información que R14 no usó.
- **N-1, nivel por tendencia:** recta del nivel contra el número de mes, sin julio y sin el mes evaluado.

Ninguna elige nada mirando el mes evaluado: no hay selección que validar aparte (R13, R14).

## Vara (en el docstring, antes de correr)

- **κ:** error menor que el de la constante (media de los otros 3 meses) en los 4 meses, y error medio ≤ 0.013. Es la mitad de la desviación de ρ en los meses normales (0.026). Con más error no sirve: la terna ya cubre ρ de 0.405 (`envio-04`) a 0.461 (`envio-03`), con 0.423 en `envio-05`.
- **Nivel:** error relativo ≤ 1.5 % en los 4 meses (R17).

```bash
scripts/correr.sh investigador .venv/bin/python modelo/experimentos/kappa_pcc.py
```

## Resultado

| Mes | ρ real | Constante | κ-1 PCC | κ-2 ρ(T) | Nivel real | N-1 tendencia |
|---|---|---|---|---|---|---|
| Mayo | 0.411 | 0.416 | 0.434 | 0.440 | 0.1816 | 0.1764 (−2.9 %) |
| Junio | 0.457 | 0.401 | 0.408 | 0.414 | 0.1821 | 0.1856 (+1.9 %) |
| Julio | 0.379 | 0.427 | 0.419 | 0.278 | 0.2840 | 0.1886 (−33.6 %) |
| Agosto | 0.414 | 0.415 | 0.430 | 0.427 | 0.1936 | 0.1832 (−5.4 %) |
| **Error medio de ρ** | | **0.028** | 0.032 | 0.046 | | |

- **κ-1:** gana a la constante en 2 de 4 meses. **No pasa.** La ρ de las probabilidades va al revés que la real: en junio la real sube y la del modelo baja; en julio la real baja y la del modelo no. El choque de ρ es del mes, no de quiénes son los clientes.
- **κ-2:** gana en 1 de 4. **No pasa.** La recta sale de 3 puntos y julio la domina.
- **N-1:** falla en 3 de 4 meses (mayo, julio y agosto). **No pasa.** Para octubre da 0.2014, casi igual al posterior del ranking (0.2008), pero es casualidad: en agosto se equivoca un 5.4 %.

## Decisión y por qué

Descartada. Con los 3 cierres anteriores (R14, ficha 200, R18), κ y el nivel no se estiman desde los datos con 4 meses. La terna ya cubre el rango plausible de ρ (0.405–0.461, frente a 0.427 ± 0.026 de los meses normales). No quedan ideas de score con valor medible.
