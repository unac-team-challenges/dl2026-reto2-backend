# 707 · Apuestas drásticas D1 (panel reciente) y D2 (cambio de población)

- **Estado:** D1 subida como envío 11 (público 0.008250) y marcada como final (03 + 05 + 11, R15); D2 no se subió. Ninguna mejora la validación local
- **Autor (rol):** investigador, por encargo del revisor (a pedido del humano) · **Fecha:** 2026-12-04
- **Rama / PR:** `exp/score-viernes` (local)
- **Script:** `modelo/experimentos/apuestas_d.py` (regla en `b14b969`, 12:54 PET por `date`, antes de medir)

## Qué es cada una

- **D1 · Panel reciente:** LightGBM con los parámetros de 019 y semillas 0–2, entrenado con **un solo corte**. Sus variables son `LAG1` (TARGET del corte anterior del cliente enlazado; clave de la ficha 018), `ENLAZADO` y las variables normales. Para el envío entrena con agosto (`LAG1` de julio) y predice septiembre (`LAG1` de agosto). Es la 064, que nunca se había probado como envío.
- **D2 · Cambio de población:** 019 con pesos adversariales por pliegue. Un clasificador separa la fuente sin julio (0) del mes objetivo (1); los pesos son w = p/(1−p), recortados en su p1–p99 y aplicados al ajuste de LightGBM. Misma mezcla 0.5 con la histórica corregida.
- **Las dos:** forma = media por perfil / media de todos los clientes de prueba, × 0.200.

## Resultado (`mae_nivel_real`, Δ frente a 019 con semillas 0–2)

| Apuesta | Pliegue | Apuesta | 019 | Δ |
|---|---|---|---|---|
| D1 | julio → agosto | 0.00939 | 0.00520 | **+0.00420** (½ D1 + ½ 019: +0.00070) |
| D2 | lomo_may | 0.00499 | 0.00465 | +0.00035 |
| D2 | lomo_jun | 0.01030 | 0.00969 | +0.00060 |
| D2 | lomo_ago | 0.00568 | 0.00520 | +0.00048 |
| D2 | **media** | | | **+0.00048** |

- **Pesos de D2:** tamaño efectivo de muestra (ESS/n) de 0.70 a 0.78. El envío (fuente may–ago contra septiembre) queda en 0.72.
- **Ojo con la validación de D1:** entrena con julio, el mes atípico, porque es el único corte con `LAG1` que tiene un mes siguiente con TARGET. Por eso exagera la caída. El envío entrena con agosto, un mes normal, pero ese esquema no se puede validar con otro par de meses normales.

## Envíos entregados

`D1.csv` (md5 `8a6443…7f6b`) y `D2.csv` (md5 `3ddfca…264f`) en la carpeta del revisor. Ambos pasan `scripts/validar_envio.py`. La media ponderada por clientes de prueba es 0.200000 en D1 y 0.199974 en D2: la parte histórica de 019 no está normalizada a 1, igual que en `pipeline.py`.

## Decisión

Ninguna mejora la validación local: D1 empeora +0.00420 y D2 empeora en los 3 pliegues. Si se suben, son apuestas con un «tal vez» lógico, no candidatas a la terna. Esa decisión es del revisor, con su ABC.
