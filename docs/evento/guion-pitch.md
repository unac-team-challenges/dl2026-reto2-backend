# Guion del pitch de 7 minutos (fila 368)

Borrador del investigador, 3 dic. Se ajusta cuando llegue la rúbrica (vie 4 dic). Hilo: **Problema → Solución → Impacto** ([`storytelling.md`](storytelling.md)). Todas las cifras salen de fichas verificadas; la fuente va entre corchetes y no se dice en voz alta.

**Regla de honestidad:** no decir "1.º del ranking". El 0.008941 es de `envio-02` (forma v1), que no está entre los finales. **Actualización (5 dic):** el privado ya se conoce. Los finales marcados fueron 03 + 05 + 11 (a 3 dic se proponía 03 + 04 + 05; el 4 dic, 14:42, 04 salió y entró 11) y quedaron **12.º con 0.005530**; el corte del 10.º fue 0.005250. La predicción registrada el 3 dic (0.0096, entre 0.0056 y 0.0166) **no cayó en su banda**: el real quedó por debajo del p05. Se dice tal cual, sin llamarlo acierto ni «1.º». Detalle en [`R16`](../investigacion/experimentos/R16-privado-vs-prediccion.md) y [`envios/registro.md`](../../envios/registro.md).

## Versión semifinal (jurados de riesgo y auditoría · enfoque CFO · solo diapositivas)

| Min. | Diapositiva | Título (es la conclusión) | Qué se dice | Visual |
|---|---|---|---|---|
| 0:00–0:45 | 1. Problema | "Llamar a todos desperdicia 4 de cada 5 llamadas" | El banco quiere ofrecer crédito de consumo en octubre. Solo ~1 de cada 5 clientes tomará un crédito, en este banco o en otro (nivel estimado 0.200) [ficha 002]. Llamar a todos cuesta y molesta a quien no lo quiere. | Una tarjeta KPI: "20 %" |
| 0:45–1:45 | 2. Insight | "La demanda depende de dos números: avance de cuotas y deuda en el banco" | La matriz 4 × 5. Los clientes con toda su deuda en el banco (columna 100 %) piden la mitad: 8–13 % frente a 20–30 % en los demás perfiles [hallazgo 3; tasas estimadas de octubre]. El orden de los 20 perfiles se repite todos los meses. | Matriz 4 × 5 en grises; acento en los 5 prioritarios |
| 1:45–3:00 | 3. Solución | "Separamos qué perfiles piden más (estable) de cuánto pide el mes (volátil)" | Tasa = forma × nivel. La forma: LightGBM entrenado sin julio + historia corregida por composición. La forma predicha ordena a los perfiles casi igual que la realidad: Spearman 0.968 en agosto, sin haber visto agosto, y 0.90–0.98 en los 4 meses, cada uno sin verlo [ficha 500]. | Fórmula grande; barras horizontales de la forma |
| 3:00–4:15 | 4. El riesgo que no se predice | "El nivel del mes no se predice: se cubre" | Julio subió de 18 % a 28 % sin aviso en las variables [hallazgo 4]. Probamos 9 métodos publicados para estimar la prevalencia y ninguno lo anticipa: fallan julio por 7–11 puntos [ficha 200, R18]. Por eso elegimos 3 finales con niveles y contrastes distintos (0.195–0.205), que cubren los escenarios de octubre [R03]. | Línea mensual de la tasa global; julio en acento |
| 4:15–5:15 | 5. Cuánto confiar | "Cada tasa lleva su intervalo, y el intervalo cumple" | IC 90 % por perfil: azar de octubre + error episódico + nivel. En meses pasados contiene la tasa real el 85–100 % de las veces; con solo el azar habría cubierto 55 % en junio [ficha 500]. | Barras con intervalo para los 20 perfiles |
| 5:15–6:15 | 6. Impacto | "En agosto, llamando al 25 % de los clientes se habría llegado al 34 % de la demanda" | La cifra comprobada es la de agosto, un mes que el modelo no vio: con el 25 % de los clientes, la lista del modelo llegó al 34.3 % de los clientes que pidieron crédito, igual que la lista perfecta (34.3 %); el azar llega al 25 % [ficha 500]. No es un mes elegido a dedo: en los 4 meses, cada uno sin verlo, la lista llega al 33.2–34.3 %, a ≤ 0.4 puntos de la perfecta (julio incluido). Para octubre, los 5 perfiles prioritarios (P16, P11, P17, P12, P06) son los mismos en los 3 finales, y se espera ~32 % de la demanda con el 24 % de los clientes. Es una estimación con nuestras propias tasas: no presentarla como resultado. `TARGET` es pedir crédito en **cualquier** entidad: hablar de demanda, no de desembolsos del banco [`../reto-2/datos.md`]. | Curva de ganancia: modelo, perfecto y azar |
| 6:15–7:00 | 7. Confianza y cierre | "Reproducible, auditable y sin fuga" | Validación por mes, nunca aleatoria; criterios escritos antes de medir; 208 variantes probadas y descartadas con una prueba fuera de muestra [ficha 400]. Cada envío se regenera bit a bit desde su commit [ficha 500]. MAE: la predicción registrada (o el resultado real, si ya salió). | 3 tarjetas KPI: Spearman 0.968 · 5/5 envíos reproducidos · MAE |

## Versión Gran Final (impacto, IA en empresa, ingeniería · enfoque CEO + Operaciones)

Mismo hilo, con otro peso:

1. **Problema (1 min):** el gerente de campaña y su lista de llamadas. Cifra: 1 de cada 5.
2. **Solución (2 min):** la matriz y "a quién llamar primero" (diapositivas 2 y 3, sin la fórmula). El MVP: la matriz con un control de nivel para el mes y la lista de a quién llamar (`mvp/index.html`, fila 366, ficha [700](../investigacion/experimentos/700-mvp.md)).
3. **Impacto (2.5 min):** la curva de ganancia y el 1.35×. Cómo se usa en operación: la lista de perfiles se rehace cada mes con un comando, y una alerta avisa si el mes viene raro (fila 367).
4. **Por qué confiar (1.5 min):** el nivel se cubre, no se adivina; el orden de los perfiles es estable; todo es reproducible.

## Preguntas probables y respuesta corta

| Pregunta | Respuesta | Fuente |
|---|---|---|
| ¿Por qué no predicen el nivel del mes? | Las variables no lo traen: el modelo predice 18.5 % para julio cuando fue 28.4 %, y 9 cuantificadores publicados fallan igual. Lo cubrimos con 3 finales. | Hallazgo 6, ficha 200, R18 |
| ¿Se sobreajustaron al ranking público? | No elegimos la forma por el ranking (6 perfiles, ruido de ±0.002). El nivel 0.200 sí sale de él, y por eso los finales lo cubren de 0.195 a 0.205. | `validacion.md`, R10, R03 |
| ¿Cómo validaron? | Por mes, nunca aleatoria; julio como prueba que nunca se usó para elegir; selección anidada; bootstrap pareado. | R13, R14, ficha 400 |
| ¿Es reproducible? | Sí: `pipeline.py regenerar` rehace los 5 envíos con el mismo md5. | Ficha 500 |
| ¿Por qué la columna 100 % pide menos? | Clientes con toda su deuda en el banco: piden la mitad, y el orden se repite todos los meses. Además, la base solo tiene clientes con créditos de ≥ 3 meses: quien toma un crédito nuevo sale de ella. Los clientes que no reaparecen al mes siguiente tenían 4 veces más demanda (0.43–0.61 frente a 0.12–0.23, según cómo se resuelvan las claves repetidas). | Hallazgo 3, fila 187 (verificada por el revisor, R20) |
| ¿Qué harían con más tiempo? | Variables de cambio del panel entre un mes y el siguiente (fila 307) y una alerta de "mes tipo julio" (fila 367). | Ficha 300 |
| ¿Por qué no un modelo más complejo? | Probamos más de 270 variantes (familias, hiperparámetros, posprocesado) y ninguna gana a la forma 019 fuera de muestra. | Fichas 014, 240, 400 |

## Lámina de reserva (fila 401): "Un promedio no basta cuando un mes es raro"

Si preguntan por el método: resumir la historia de los meses con la mediana, en vez de la media, mejora julio en 0.0010–0.0015 (entre el 1 % y el 6 % mejor de 208 variantes) y empata en los meses normales. No cambia los finales, pero muestra cómo se decide: criterio escrito antes de medir, prueba fuera de muestra y comparación con el azar [ficha 400].

## Pendiente

- Cruzar con la rúbrica del vie 4 dic.
- Poner el MAE privado real en la diapositiva 7: ya se conoce (03 + 05 + 11 → 0.005530, 12.º; ver `envios/registro.md` y R16). Falta decidir cómo se cuenta.
- Gráficos: matriz 4 × 5, curva de ganancia e intervalos. Datos en `datos/cache/pitch_campana_36{2,3}.csv` y `pitch_explicar_36{0,1}.csv`. Son agregados por perfil, sin filas de clientes.
