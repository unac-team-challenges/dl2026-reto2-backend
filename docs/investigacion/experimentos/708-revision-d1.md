# 708 · Revisión exhaustiva de D1 (envío 11) y variantes D1a–D1e

- **Estado:** revisión entregada al revisor; ninguna variante le gana a 019 en los pares de validación
- **Autor (rol):** investigador, por encargo del revisor (a pedido del humano) · **Fecha:** 2026-12-04
- **Rama / PR:** `exp/score-viernes` (local)
- **Script:** `modelo/experimentos/d1x.py` (regla en `4fb381c`, 13:16 PET por `date`, antes de medir)

## Contexto

El envío 11 (D1, ficha 707) sacó 0.008250 en el público: nuestro mejor, 5.º de 12. Estaba en el percentil 16 de lo predicho. El revisor pidió validarlo en pares de meses normales y medir variantes.

## Revisión de D1

| Chequeo | Resultado |
|---|---|
| **Fuga** | Ninguna. `prueba.csv` no trae TARGET; el enlace solo mira el corte anterior (assert); `LAG1` de septiembre sale solo del TARGET de agosto. No existe ningún dato de octubre en los archivos |
| **Enlace sep–ago** | 81.0 % de los clientes de septiembre; se descartan 2 421 claves duplicadas en agosto y 2 299 en septiembre. Igual que los otros meses (79.7–80.7 %) |
| **Sesgo del enlace** | Los enlazados de septiembre tienen `LAG1` = 13.2 %, frente al 19.4 % de todo agosto: quien desembolsa tiende a no enlazarse. `ENLAZADO` lleva señal, y es estable entre meses |
| **Reproducción** | `D1x_D1.csv` = `envios/envio-11.csv` al bit |
| **Estabilidad entre semillas** | Desviación típica por perfil (sobre la tasa): media 0.00086, máxima 0.00147. Entre tríos de semillas, un perfil cambia hasta **0.00236**. Parte del 0.008250 puede ser suerte de semilla |

## Validación (Δ `mae_nivel_real` frente a 019 LOMO del mes objetivo; negativo = mejor)

| Forma | jun → ago | jul → ago | ago → jun |
|---|---|---|---|
| 019 LOMO (valor) | 0.00520 | 0.00520 | 0.00969 |
| 019 mismo par (fuente = un solo mes) | +0.00329 | — | +0.00069 |
| **D1** (un corte + `LAG1` + `ENLAZADO`) | +0.00203 | +0.00420 | −0.00000 |
| D1a (un corte, sin `LAG1`) | +0.00240 | +0.00427 | +0.00096 |
| D1c (marco 019 con el modelo D1) | +0.00294 | +0.00400 | +0.00018 |
| D1d (D1 + `LAG2` + `NDES`) | — | +0.00420 | — |
| **D1e** (½ D1 + ½ 019) | +0.00083 | +0.00070 | **−0.00026** |

- D1b (junio y agosto apilados) coincide con D1 en estos pares; solo cambia el envío.
- D1d solo se puede validar en julio→agosto, porque junio no tiene `LAG2`.

## Lectura

1. **D1 no le gana a 019 en ningún par.** En el par normal junio→agosto pierde +0.00203, y en agosto→junio empata. Su buen público es compatible con el azar de 6 perfiles más la suerte de semilla.
2. **`LAG1` sí aporta cuando se entrena con un solo mes:** D1 frente a D1a gana −0.00037 (jun→ago) y −0.00096 (ago→jun). Pero entrenar con un solo mes cuesta más de lo que `LAG1` devuelve. Dentro de 019 con varios meses ya se probó (`tray2`, ficha 604) y no pasa.
3. **D1e es la única que gana en algún par** (−0.00026 en ago→jun) y pierde poco en los otros (+0.0007–0.0008). Queda a 0.0032 de 06 y de 11: es la cobertura intermedia.
4. **D1c y D1d son casi D1** (a 0.0014 y 0.0007 de 11): como envío no aportan información nueva.

## Distancia a los envíos (MAE entre vectores)

| Variante | a `envio-06` | a `envio-11` |
|---|---|---|
| D1 | 0.00643 | 0.00000 |
| D1a | 0.00384 | 0.00589 |
| D1b | 0.00348 | 0.00608 |
| D1c | 0.00680 | 0.00143 |
| D1d | 0.00632 | 0.00069 |
| D1e | 0.00322 | 0.00322 |

Los CSV (6 decimales, pasan `validar_envio.py`) están en la carpeta del revisor: `D1a.csv` … `D1e.csv`.
