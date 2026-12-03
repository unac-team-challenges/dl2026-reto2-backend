# 001 · Forma por perfil × nivel del mes (v1)

- **Estado:** enviada (`envio-01`, `envio-02`)
- **Script:** `modelo/pipeline.py`; rejilla de variantes en `modelo/experimentos/grid_forma_nivel.py`

## Hipótesis

Tasa del perfil = forma relativa estable × nivel general del mes. Forma = 0.5 LightGBM (3 semillas, tasa media predicha por perfil / media global) + 0.5 histórica (tasa del perfil / nivel del mes, promediada entre meses).

## Resultado

- `mae_nivel_real` promedio 0.0072; `mae` con nivel = media sin julio, 0.0112; línea base 0.0361.
- **Rejilla de 60 variantes** (peso LightGBM 0–1, julio dentro o fuera de la forma, escala multiplicativa o logit, nivel = media sin julio, ponderado reciente o real): la mejor da 0.0107 frente a 0.0112 de v1. La diferencia de 0.0005 es ruido.

## Decisión

v1 queda como base. La forma no se mejora de forma fiable con estos ajustes; el nivel era la palanca (ver 002).
