# 003 · Forma que depende del nivel (P2)

- **Estado:** descartada (3 dic)
- **Script:** `modelo/experimentos/p2_forma_por_nivel.py`

## Hipótesis

En julio los perfiles subieron distinto (×1.25 a ×1.67). Ajustar por perfil `tasa_p = a_p + b_p · nivel` (o en logit) y predecir con el nivel de octubre.

## Resultado (`mae_nivel_real`)

| Forma | Promedio sin julio | Julio |
|---|---|---|
| **v1** | **0.0072** | **0.0137** |
| Mezcla v1 + P2 logit | 0.0074 | 0.0311 |
| v1 con elasticidad por perfil | 0.0078 | 0.0734 |
| P2 lineal | 0.0083 | 0.0591 |
| P2 logit | 0.0083 | 0.0630 |

## Decisión

Descartada. Las pendientes, estimadas con 4 meses, extrapolan mal. Con nivel 0.200, P2 movería las tasas de octubre solo 0.001–0.002 frente a v1.
