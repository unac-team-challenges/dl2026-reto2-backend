# 601 · ¿Un envío nuevo (otra forma o la mediana por perfil) que reemplace a uno de la terna?

- **Estado:** descartada (no cumple la regla fijada antes). Confirma [R05](R05-cartera-y-tabla.md) con una familia más
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/investigacion-366-mvp`
- **Script:** `modelo/experimentos/finales_envio_nuevo.py` (2 s; salida en `datos/cache/fin_nuevo.log`)

## Duda

Desde las 7:00 pm del 3 dic hay 10 envíos nuevos (día UTC 4 dic). R03 solo probó reemplazos con la forma 019. ¿Mejora la terna un envío nuevo con forma v1 o mezcla, o con la **mediana por perfil** del posterior (el mejor envío único bajo MAE, que no tiene por qué ser de la forma L · g(f, γ))?

Se corrió a la vez que R05, sin conocerla. R05 mide carteras enteras nuevas; esta ficha mide reemplazos de un final y agrega la familia de cuantiles por perfil.

## Cómo se midió

- Los 5 883 sorteos de la ficha 600 (verdad 019, v1 y mezcla), cada uno con el mismo peso. Se elige en A (sorteos pares) y se mide en B.
- Candidatos: 198 envíos L · g(f, γ) (f ∈ {019, v1, mezcla}, L de 0.1875 a 0.2150, γ de 0.85 a 1.10) y 9 cuantiles por perfil (0.30 a 0.70), calculados **solo con A**.
- **Regla en el docstring antes de correr:** se propone solo si el reemplazo gana ≥ 0.0002 en B, no pierde con ninguna verdad y |Δ| ≥ 2 errores estándar.

```bash
scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/finales_envio_nuevo.py
```

## Resultado

| Reemplazo (elegido en A) | Δ en B | Por verdad (019 / v1 / mezcla) |
|---|---|---|
| sale `envio-03`, entra v1 (0.1975, γ 0.90) | −0.00004 | −0.00001 / −0.00007 / −0.00004 |
| sale `envio-04`, entra mezcla (0.1950, γ 1.05) | −0.00001 | +0.00001 / −0.00004 / −0.00002 |
| sale `envio-05`, entra mezcla (0.2050, γ 1.05) | −0.00003 | 0.00000 / −0.00005 / −0.00005 |

- **Mejor envío único:** la mediana por perfil (B 0.01138), empatada con mezcla (0.200, γ 1) (0.01139) y `envio-02` (0.01142). Como envío único gana por poco; dentro de una terna no entra.
- **Buscando entre los 5 subidos y los 30 mejores candidatos, la mejor terna elegida en A es la misma 03 + 04 + 05.**

## Decisión y por qué

No cumple la regla (mejor reemplazo −0.00004, la vara era −0.0002). La mediana por perfil no aporta: la terna ya cubre la incertidumbre del nivel, que es la que domina. Coincide con R05: la terna 03 + 04 + 05 queda cerrada y no se suben más envíos.
