# R16 · Ranking privado frente a lo predicho

- **Estado:** cerrada · contraste hecho con el privado publicado el vie 4 dic, 7:00 pm
- **Autor (rol):** revisor (documentación) · **Fecha:** 2026-12-05
- **Rama / PR:** `feat/48-mvp-rediseno-editorial`
- **Script:** ninguno. Las cifras salen de [`envios/registro.md`](../../../envios/registro.md) («Resultado privado» y «Predicción registrada del ranking privado»); las razones y diferencias son aritmética sobre esa tabla.
- **Nota de nombre:** esta ficha usa «R16» por la serie de fichas de revisión (R01–R15). No es el «R16» de [`../respuestas-revisor.md`](../respuestas-revisor.md), que es otra numeración (respuestas del revisor del 3 dic).

## Hipótesis

El 3 dic se registró una predicción del MAE privado y una regla para juzgarla. La pregunta es qué dijo el privado de esa predicción y de la elección de finales. No se prueba un modelo nuevo.

## Qué predijimos (antes del privado)

| Predicción | Valor | Dónde y cuándo se registró |
|---|---|---|
| MAE privado de la terna 03 + 04 + 05: p05 / p25 / mediana / p75 / p95 | 0.0056 / 0.0076 / **0.0096** / 0.0123 / 0.0166 (media 0.0102) | `registro.md`, fila 322, 3 dic 11:48 (commit `efa0020`) |
| Regla escrita ese día | «Si el MAE privado de la terna queda fuera de 0.0056–0.0166, el modelo generativo del ABC no describía bien octubre» | mismo lugar |
| Terna final 03 + 05 + 11: E[mejor de 3] y peor caso | ≈ 0.0105 (0.01046, prior igual) y peor caso 0.01108 | [R15](R15-terna-con-d1.md), 4 dic 14:42 |
| Envío 06 como envío único | E[MAE privado] ≈ 0.0115 (0.01147 en la fila 10 del registro; la fila 06 dice 0.0114) | `registro.md`, filas 06 y 10 |

## Qué pasó

Privados publicados el 4 dic, 7:00 pm. Pasaban los 10 primeros: corte (10.º) 0.005250, 1.º 0.004308. Nuestros finales marcados fueron 03 + 05 + 11 y quedaron **12.º con 0.005530** (el de `envio-03`, el mejor de los tres).

Tabla privada completa, leída en Kaggle el 5 dic sin sesión iniciada: **16 equipos**, así que fuimos **12.º de 16**. El 10.º, Los migajeros de tokens, sacó 0.005250 (el corte). El **11.º, Team Markowitz, sacó 0.005263**, a 0.000013 del corte y también fuera de los 10. Detrás de nosotros: 0.005876, 0.008795, 0.010213 y 0.012085. Los envíos propios por envío solo constan en `registro.md`; Kaggle muestra únicamente el mejor de los marcados.

| Envío | Público | Privado | Final | Puesto entre nuestros 12 (privado) |
|---|---|---|---|---|
| 06 | 0.008674 | **0.004181** | No | 1.º |
| 08 | 0.008723 | 0.004204 | No | 2.º |
| 10 | 0.008768 | 0.004288 | No | 3.º |
| 07 | 0.008851 | 0.004298 | No | 4.º |
| 12 | 0.008264 | 0.004408 | No | 5.º |
| 09 | 0.009056 | 0.004880 | No | 6.º |
| 04 | 0.010141 | 0.005212 | No (desmarcado el 4 dic, 14:42) | 7.º |
| 02 | 0.008941 | 0.005392 | No | 8.º |
| 03 | 0.009714 | 0.005530 | Sí | 9.º |
| 11 | 0.008250 | 0.006989 | Sí | 10.º |
| 05 | 0.009284 | 0.007942 | Sí | 11.º |
| 01 | 0.015700 | 0.012186 | No | 12.º |

Contraste con lo predicho:

| Qué | Predicho | Real | Lectura |
|---|---|---|---|
| Terna registrada 03 + 04 + 05 (mejor de 3) | p05 0.0056 · mediana 0.0096 · p95 0.0166 | 0.005212 | **Por debajo del p05**; la regla del 3 dic se cumple |
| Terna marcada 03 + 05 + 11 (mejor de 3) | ≈ 0.0105; peor caso 0.0111 | 0.005530 | Cerca de la mitad de lo esperado y también bajo el p05 de 0.0056 |
| Envío 06 | ≈ 0.0115 | 0.004181 | **Sobreestimado unas 2.7 veces** (0.01147 / 0.004181 = 2.74) |

Distancias que importan para la clasificación (aritmética sobre la tabla):

- Nuestro puesto: 0.005530 − 0.005250 = **0.000280** sobre el corte del 10.º.
- Con la terna anterior (03 + 04 + 05) el mejor habría sido el 04, con 0.005212: **0.000038 por debajo del corte** de 0.005250. Con la tabla privada de Kaggle, esa terna habría quedado **10.º** (por detrás del 9.º, 0.004885, y por delante de Los migajeros, 0.005250), el último puesto de clasificación.
- El 06, que no marcamos, sacó 0.004181, por debajo del 1.º real (0.004308): **habría sido 1.º** (0.000127 mejor). También habrían superado al 1.º el 08 (0.004204), el 10 (0.004288) y el 07 (0.004298): cuatro de nuestros envíos no marcados.
- Costo de desviarse del 06 en privado: 03 (+0.0013), 11 (+0.0028), 05 (+0.0038), restando 0.004181.

## Qué se aprende

1. **El público de 6 perfiles engañó.** `envio-11` fue nuestro mejor público (0.008250) y quedó 10.º de 12 en privado (0.006989). `envio-12`, el segundo mejor público, quedó 5.º. Los privados mejores (06, 08, 10, 07) venían del grupo 0.0087–0.0089 del público, no de la cabeza.
2. **El centro ganaba.** El 06 (forma 019, nivel 0.200, γ 1.00) fue nuestro mejor privado y habría sido 1.º. Los desvíos que servían de «cobertura» (nivel 0.205 en el 05, contraste 0.90 en el 03, D1 en el 11) fueron los tres finales marcados, y quedaron 9.º, 10.º y 11.º de nuestros 12 envíos.
3. **El ABC inflaba el error unas 2.7 veces** (06: predicho 0.0115, real 0.004181). La banda 0.0056–0.0166 no contenía el resultado. **Las bandas del MVP no deben salir de ese simulador.**
4. **La regla del 3 dic se cumplió.** Estaba escrita antes: fuera de la banda, el modelo generativo del ABC no describía bien octubre. Se cuenta como lo que fue.
5. **El cambio de 04 por 11 (4 dic, 14:42) se tomó con la evidencia del momento** (R15: decisión de cobertura, «no una mejora probada»). En el privado, el 04 quedó por debajo del corte (0.005212 frente a 0.005250) y el 11 no (0.006989). No se juzga la decisión solo por el resultado, pero se anota.

## Qué NO se puede decir

- **«Ganamos»** o «somos 1.º»: quedamos 12.º; el 06 habría sido 1.º, pero no lo marcamos.
- **«El 06 se eligió antes del privado»** como valor por defecto del MVP: lo probado es que el 06 existe como «el centro del modelo» desde el 3 dic, 21:15 (tag `envio-06`, commit `892ac37`). Los commits que lo dejan por defecto en el MVP son del 4 dic, 23:58, posteriores al privado (ver `docs/mvp/09-decisiones.md`, D8).
- **«Llegamos al piso de azar»**: el 06 sacó 0.004181, por debajo del piso que habíamos estimado (≈ 0.0058, [hallazgo 7](../hallazgos.md)). Ese piso estaba mal estimado; no es un mérito.
- **«Nuestra predicción del error acertó»**: no cayó en su banda.
- Que los líderes del público «sondearon» el ranking, o por qué los demás equipos quedaron donde quedaron: no hay datos en el repo.
- Que habríamos clasificado con otra terna distinta de las calculadas arriba: la tabla de Kaggle solo muestra el mejor puntaje de cada equipo.
- Por qué seguimos en la semifinal siendo 12.º de 16, o quién más entró por la ampliación de cupos: no consta en Kaggle.

## Decisión y por qué

Sin cambios en el código ni en los envíos (Kaggle ya cerró). Para el MVP y el pitch: el centro por defecto, cada desvío con su precio (+0.0013 el contraste, +0.0038 el nivel, +0.0028 D1 frente al 06 en privado), cero bandas del ABC, y contar el resultado tal cual: 12.º, 0.005530, con el 06 habiendo sido 1.º. Sobre la semifinal con el 12.º puesto: según el equipo se ampliaron los cupos; no hay confirmación escrita en este repo, y qué se dirá en la sala lo decide el humano.
