# Cierre de Kaggle (vie 4 dic 2026): datos para la semifinal, el pitch y el MVP

Resumen de una pantalla, con cifras verificadas. Cada cifra enlaza a su ficha. El detalle de cada envío está en [`../../envios/registro.md`](../../envios/registro.md).

## Resultado

| Qué | Valor | Fuente |
|---|---|---|
| Finales marcados (Kaggle toma la mejor de las 3 en el privado) | **03 + 05 + 11** | [R15](experimentos/R15-terna-con-d1.md) |
| Mejor MAE público | **0.008250** (`envio-11`) | [R13](experimentos/R13-apuesta-panel-reciente.md) |
| Puesto público | **5.º de 12** (4 dic, 13:12); pasan los 10 mejores del privado | tabla de Kaggle |
| Envíos | 12 en total; 7 de 10 el último día | registro |
| Privado esperado de la terna (predicho el 4 dic) | ≈ 0.0105; peor caso 0.0111 (ABC, 3 escenarios de octubre). **El real fue 0.005530: muy por debajo** | R15, [R16](experimentos/R16-privado-vs-prediccion.md) |
| **Resultado privado (publicado vie 4 dic, 7:00 pm)** | **12.º con 0.005530** (el de `envio-03`). Corte del 10.º: 0.005250; 1.º: 0.004308. El 06, que no marcamos, sacó **0.004181** y habría sido 1.º | [`../../envios/registro.md`](../../envios/registro.md) («Resultado privado»), [R16](experimentos/R16-privado-vs-prediccion.md) |

## El modelo en simple

1. **Nivel:** qué proporción de todos los clientes recibirá crédito en octubre. Estimado en **20.0 %** (mayo–agosto: 18.2 %, 18.2 %, 28.4 % y 19.4 %; julio es atípico).
2. **Forma:** qué perfiles están por encima o por debajo de ese nivel. Sale de un LightGBM que puntúa a cada cliente de septiembre, mezclado con la historia de cada perfil corregida por composición (forma 019).
3. **Tasa por perfil = nivel × forma.** Se evalúa por perfil, no por cliente, así que lo que importa es la calibración.

## Los 3 finales (cobertura de escenarios)

| Final | Qué es | Cubre |
|---|---|---|
| 03 | 019, nivel 0.200, contraste γ 0.90 | Octubre con perfiles más parecidos entre sí (como junio) |
| 05 | 019, nivel 0.205, γ 1.00 | Octubre con más demanda |
| 11 | **D1**: LightGBM solo con agosto + si el cliente recibió crédito el mes anterior (panel de clientes enlazados) | Octubre que sigue al mes más reciente |

## Hallazgos para contar (pitch y semifinal)

1. **Los clientes son un panel.** El ID cambia cada mes, pero el ~80 % se enlaza con el mes anterior por una clave exacta ([018](experimentos/018-panel-de-clientes.md)). Esa historia (si recibió crédito el mes pasado) es lo que más mejoró el puntaje público: 0.008674 → **0.008250**.
2. **Patrón de D1:** baja la demanda en la columna «75–<100 % de la deuda en el banco» (−3 a −7 % en las 4 filas) y la sube en «0–25 %». Se parece al desvío de agosto (correlación 0.44). En otros meses no se repite (ficha 710): por eso es cobertura, no reemplazo.
3. **Julio es atípico** (28.4 %): entrenar sin julio mejora la forma (fichas 014 y R01).
4. **El público engaña:** son 6 perfiles. Los 3 primeros (0.0061–0.0072, con 10–14 envíos) están fuera de lo alcanzable con cualquier forma medida (P ≤ 0.03, [R09](experimentos/R09-formas-rival.md)). Elegimos los finales con el privado esperado, no con el público. **(Resultado, 4 dic: el público de 6 perfiles sí engañó, pero también lo hizo nuestro privado esperado; 11 fue el mejor público propio y de los peores privados, 0.006989. Ver R16.)**
5. **Disciplina:** cada idea llevó su regla escrita antes de medir (hora de `date`), su validación sin fuga y un envío con tag y predicción registrada. Las predicciones del público acertaron en los 7 envíos del día.

## Qué se probó y no sirvió (por si pregunta el jurado)

| Idea | Resultado | Ficha |
|---|---|---|
| CatBoost, XGBoost y mezclas de familias | Peor que 019 (+0.0001 a +0.0002) | 705, 706 |
| Datos sintéticos (clientes interpolados) | Junio −0.0007, agosto +0.0014 | [R12](experimentos/R12-datos-sinteticos.md) |
| Nivel desde las variables de septiembre | p = 0.50 (azar) | 701 |
| Corrección por población (pesos adversariales) | +0.0005 | 707 |
| Terna optimizada perfil por perfil | Sobreajusta (validación ±0.00003) | [R11](experimentos/R11-terna-libre.md) |
| 300+ variantes de forma | Ninguna pasa la vara | 400, 604 |

## Para el MVP

- Tasas por perfil de los finales: `envios/envio-03.csv`, `envio-05.csv` y `envio-11.csv` (columnas `ID_PERFIL`, `TASA_ESTIMADA`).
- **Pendiente con OK del humano:** `mvp/generar.py` todavía reproduce 03 + 04 + 05; hay que cambiar 04 por 11. (El MVP nuevo usa el 06 por defecto y estos puntajes privados; ver `docs/mvp/09-decisiones.md`, D8.)

## Reproducir

```bash
for n in 03 05; do scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py regenerar envios/envio-$n.json; done
PYTHONPATH=. scripts/correr.sh revisor .venv/bin/python modelo/experimentos/apuestas_d.py d1 /tmp/d1   # envio-11, md5 8a6443047786ecd72315bb7f7f319f6b
```
