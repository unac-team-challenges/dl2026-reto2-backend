# R08 · ¿Dónde está el error que queda, y lo bajaría más cómputo?

- **Estado:** hallazgo y decisión (3 dic, 22:00 PET) · no se hacen más apuestas; más hardware no cambia el resultado
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/32-techo-y-finales`
- **Script:** `modelo/experimentos/revision_techo.py` (segundos)

## Preguntas del humano

1. Las apuestas de score (06–09) se hicieron con detalle y ninguna mejoró. ¿Conviene seguir apostando?
2. ¿Con mejores recursos físicos (más CPU, una GPU) se podría hacer algo?

## Cómo se midió

Con los 3 545 sorteos del ABC que aciertan las 6 primeras observaciones públicas (verdad 019, v1 y mezcla), el MAE privado esperado se parte en capas:

1. **Terna actual:** la mejor de 03, 04 y 05.
2. **Oráculo de nivel y γ:** un envío con el nivel y el contraste verdaderos de octubre. Ningún modelo ve esto antes del mes (R18, 602).
3. **Piso de azar:** la tasa real de octubre es una proporción de 1 498–6 296 clientes por perfil. Aun con la probabilidad exacta de cada perfil, el error esperado es √(p(1 − p)/N) · √(2/π).

```bash
scripts/correr.sh revisor .venv/bin/python modelo/experimentos/revision_techo.py
```

## Resultado

| Capa | E[MAE privado] | Qué la explica | ¿Se baja con más cómputo? |
|---|---|---|---|
| Terna 03 + 04 + 05 | **0.01022** | — | — |
| Con el nivel y γ exactos | 0.00973 | Nivel y γ del mes: **0.00049** (5 %) | **No.** Es información del mes: las variables no la traen (julio +56 % sin aviso; R18, 602) |
| Piso de azar | 0.00588 | Deriva propia de cada perfil en octubre + error de forma: **0.00385** (38 %) | **Casi no.** Solo la parte de forma, ≤ 0.0007 en el mejor caso (ver abajo) |
| — | 0.00588 | Azar de octubre (58 %) | **Nunca.** Lo pone el tamaño de cada perfil |

La deriva domina la capa del medio. Con la mitad de los sorteos de τ más bajo, el oráculo da 0.00758; con la mitad más alta, 0.01188.

## Lectura

1. **Más de la mitad del error es azar puro (0.0059).** Ningún equipo baja de ahí. Es el mismo piso para todos.
2. **El nivel y el contraste explican solo 0.0005**, y la terna ya cubre ese riesgo con tres niveles y tres γ. Ni conociendo el nivel exacto se gana más que eso.
3. **La deriva propia de octubre (~0.0038) es la incógnita grande, y no está en los datos.** Lo midieron 280+ variantes de forma (fichas 014, 240, 400), el panel de clientes (018, 603), κ y el nivel (602) y métodos externos (200). Ninguna anticipa cómo se mueve cada perfil en un mes que no se ve.
4. **Lo que un modelo mejor podría atacar es solo el error de forma.** En la validación, 019 queda a 0.0065 frente a un piso de 0.0058, así que una forma *perfecta* ganaría como mucho ≈ 0.0007. Lo mejor que se midió fue −0.0003, y no sobrevivió a la selección anidada.

## ¿Y con mejores recursos físicos?

| Qué se haría | Ya medido | Techo realista |
|---|---|---|
| Más semillas de LightGBM | R16: 9 semillas frente a 3 | ≈ 0.000001 |
| Búsqueda de hiperparámetros, más árboles, tasa menor | Ficha 240 (30 variantes): la mejor −0.00007, ruido | ≤ 0.0001 |
| Otras familias de modelos (bosque, cruzado, calibraciones) | Fichas 014, 200, 240 | Ninguna ganó a 019 |
| Modelos tabulares profundos con GPU (TabPFN, FT-Transformer) | No medido: falta GPU, y no se instalan paquetes sin permiso | ≤ 0.0007 (techo de forma); por lo medido, ≤ 0.0002 |

**Más hardware ataca el 7 % del error (la forma), no el 93 % restante (azar, nivel y deriva).** Ni con un techo optimista de 0.0007 cambiaría la terna antes del cierre, y no queda tiempo para validarlo con la vara de R11 (vie 3:00 pm).

## Las apuestas (06–09): en qué quedaron

| Envío | Público predicho | Real |
|---|---|---|
| 06 (centro del modelo) | 0.0087 | 0.008674 |
| 07 F33 | 0.0088 | 0.008851 |
| 08 F52 | 0.0087 | 0.008723 |
| 09 F03 | 0.0087 | 0.009056 |

- **No fallaron por mala ejecución.** Cayeron justo donde el modelo de octubre decía que caerían. Eso confirma que el modelo describe bien el mes.
- **Lo que no hay es margen:** cambiar la forma mueve el público en ±0.0004, y eso es ruido de 6 perfiles. La terna sigue 1.ª de 84 (R25).

## Decisión

- **No se hacen más apuestas.** Los 6 envíos del día no tienen valor esperado para el privado.
- **Finales propuestos: 03 + 04 + 05**, marcados así en `envios/registro.md`. Kaggle no permite elegirlos por el CLI: el humano debe marcarlos en la web antes del vie 4 dic, 5:00 pm.
- **Para el investigador:** el score está en su techo con la información disponible. Una idea nueva solo vale si trae **información sobre octubre** que hoy no se tiene, no otra forma de procesar los mismos datos.
