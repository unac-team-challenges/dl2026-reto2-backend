# R12 · Datos sintéticos semejantes: entrenar con el doble de clientes interpolados

- **Estado:** descartada · agosto empeora +0.00136; no se sube
- **Autor (rol):** revisor, a pedido del humano («data semejante, entrenar al máximo») · **Fecha:** 2026-12-04
- **Script:** `modelo/experimentos/revision_sinteticos.py`

## Qué es y por qué es legal

Se crean clientes sintéticos **solo con los datos de la competencia**. No es dato externo (AGENTS.md, regla 11). Para cada cliente de entrenamiento se elige otro al azar del mismo perfil, mes y TARGET. Sus variables numéricas se interpolan (x + u·(x' − x), con u ~ U(0, 1)) y las categóricas se copian del original (tipo SMOTE). LightGBM de 019 se entrena con los reales más 1 sintético por real; la histórica corregida sigue con los reales.

## Regla fijada antes de medir (vie 04 dic 2026 12:55:20 -05, hora de `date`)

- Validación: `mae_nivel_real` en lomo_may, lomo_jun y lomo_ago con las semillas 0–2, frente a 019 con las mismas semillas (función `predecir` de `pipeline.py`).
- **Envío de prueba («tal vez»):** Δ medio < 0 y ningún mes peor que +0.0003. Con el OK del humano.
- **Entra a la terna:** solo con la regla del ABC (R10, regla 2).

## Resultado (`mae_nivel_real`, semillas 0–2)

Comando: `DL_HILOS=3 scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_sinteticos.py`

| Mes (lomo) | 019 | Con sintéticos | Δ |
|---|---|---|---|
| mayo | 0.00465 | 0.00459 | −0.00005 |
| junio | 0.00969 | 0.00899 | **−0.00071** |
| agosto | 0.00520 | 0.00656 | **+0.00136** |
| Media | | | +0.00020 |

## Lectura

- Interpolar dentro de cada (perfil, mes, TARGET) separa más las clases: LightGBM aprende una relación variable→TARGET más marcada y la forma gana contraste. Eso ayuda en junio (γ 0.87) y castiga agosto (γ 1.01), el mes más parecido a septiembre → octubre.
- Es el mismo patrón que el panel (018, 604, 702): lo que gana en junio pierde en agosto.
- No pasa la regla (agosto > +0.0003). No se genera envío.
