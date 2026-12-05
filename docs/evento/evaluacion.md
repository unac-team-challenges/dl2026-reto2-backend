# Cómo nos evalúan (rúbrica)

La evaluación tiene tres filtros. Solo el primero tiene criterio numérico publicado.

## Filtro 1: ranking privado de Kaggle (hasta vie 4 dic)

| Aspecto | Detalle |
|---|---|
| Métrica | **MAE** (error absoluto medio). Menor es mejor. |
| Cálculo | Por cada perfil evaluado: `|TASA_ESTIMADA − tasa real|`. Luego el promedio de esos errores. |
| Ejemplo oficial | Estimar 0.25 cuando la real es 0.20 da un error de 0.05 (5 puntos porcentuales) en ese perfil. |
| Ranking público | **6 perfiles** (30 %). Es el que se ve durante la competencia. |
| Ranking privado (final) | **14 perfiles** reservados (70 %). Se reveló el vie 4 dic, 7:00 pm. **Resultado (4 dic):** nuestros finales 03 + 05 + 11 quedaron **12.º con 0.005530**; el corte del 10.º fue 0.005250 y el 1.º sacó 0.004308. El 06, que no marcamos, sacó 0.004181 y habría sido 1.º (fuente: [`registro.md`](../../envios/registro.md), «Resultado privado»; contraste con lo predicho en [R16](../investigacion/experimentos/R16-privado-vs-prediccion.md)). |
| Quién pasa | Los **10 mejores del ranking privado** del Reto 2 que cumplan las bases. Con 0.005530 quedamos 12.º de 16 equipos, fuera del corte de 0.005250 (el 11.º, Team Markowitz, sacó 0.005263). Seguimos en la semifinal porque, según el equipo (5 dic), se ampliaron los cupos; no hay confirmación escrita de la organización en el repo (no verificado). |

Fórmula:

```text
MAE = (1 / n) · Σ |tasa_estimada_p − tasa_real_p|     (n = 14 en el ranking privado)
```

Consecuencia práctica: con solo 6 perfiles en el ranking público, ese puntaje es muy ruidoso. Elegir los envíos finales por validación local, no solo por el ranking público.

## Filtro 2: semifinal técnica (sáb 5 dic)

- Una sala por reto, 3 jurados por sala.
- Antes, de 9:00 am a 3:00 pm, hay una fase de construcción con mentores.
- La presentación de esta fase es **solo con diapositivas** sobre el modelo (respuesta de la organización, jue 3 dic; ver abajo).
- **Los criterios y pesos aún no están publicados.** La organización dijo que comparte la rúbrica el **vie 4 dic**, junto con las bases.

## Filtro 3: Gran Final (sáb 5 dic)

- 5 jurados + 1 jurado sorpresa.
- Presentación ejecutiva y preguntas.
- **Los criterios y pesos aún no están publicados** (llegan el vie 4 dic con la rúbrica).

## Respuesta de la organización (jue 3 dic)

Un administrador respondió por el canal interno de participantes, el jueves 3 dic:

> Hola
> Si se va tener que hacer un mbp
> La rubrica mañana les comparto con las bases
> Es full diapos para la fase inicial del modelo tenemos una data oculta para validar con sus resultados
> El leaderbord que le comentamos en la sesión del reto

Cómo lo leemos (la interpretación es del equipo; lo dudoso está marcado):

| Frase | Lectura | Qué hacemos |
|---|---|---|
| "Si se va tener que hacer un mbp" | Hay que construir un **MVP** (producto mínimo viable). "mbp" se lee como errata de MVP: encaja con la fase de construcción del sábado y con el taller "IA para MVPs". | Preparar el MVP para el sábado. Ver [`entregables.md`](entregables.md). |
| "La rubrica mañana les comparto con las bases" | La rúbrica llega el **vie 4 dic**, con una versión de las bases. | Revisar el grupo el viernes y actualizar este archivo. |
| "Es full diapos para la fase inicial" | La primera fase de presentación (entendemos que la **semifinal**) es **solo con diapositivas**. *Dudoso:* no queda claro si "fase inicial" es la semifinal o la presentación del modelo antes del MVP. | Llevar diapositivas del modelo listas; no depender de una demo en vivo para esa fase. |
| "tenemos una data oculta para validar con sus resultados" / "El leaderbord que le comentamos" | Los resultados se validan con datos ocultos: es el **ranking privado de Kaggle** (14 perfiles, 70 %) explicado en la sesión del reto. | Nada nuevo: seguir eligiendo los envíos finales por validación local, no por el ranking público. |

## Jurados anunciados

Publicados en el LinkedIn del evento ("Meet the judges", fines de noviembre de 2026). La lista puede estar incompleta: las bases hablan de 9 jurados de semifinal (3 por sala) y de 5 + 1 sorpresa en la final.

| Fase | Jurado | Perfil |
|---|---|---|
| Semifinal | Raúl Mogollón | Riesgos y cumplimiento, más de 20 años. Comité de Riesgos de la Asociación de Bancos del Perú. ISO 31000 y 37301. |
| Semifinal | Maria Emilia Arias Condori | Ciencia de datos e IA aplicadas a auditoría (Pacífico Seguros, APOYO Consultoría). Docente de analítica financiera. |
| Semifinal | Victor Racsó Galván Oyola | Programación competitiva (dos veces finalista mundial del ICPC). Magíster en Computación (UNICAMP). Data Science. |
| Semifinal | Miguel Antonio Zevallos Castillo | Más de 10 años en riesgo de crédito corporativo y financiamiento inmobiliario. |
| Gran Final | Luis Eduardo San Martin | Data Science en el Banco Mundial. Evaluación de impacto y ciencia abierta. |
| Gran Final | Ana Silvonio | Gerente de IA y Data en Indra. Directora de She Leads Data. |
| Gran Final | Omar F. | Senior Software Engineer en BBVA Perú. Full stack, ex-CTO. |

Lectura del equipo (inferencia, no regla): la semifinal tiene perfil de **riesgo de crédito y auditoría** más uno de **algoritmos**. Conviene explicar el modelo con lenguaje de riesgo (calibración, estabilidad entre meses, sesgos) y mostrar código limpio y reproducible. La final mezcla **impacto**, **IA en empresa** e **ingeniería**: historia de negocio clara y una solución que se vea usable.

## Pistas de la organización (Instagram y Luma)

Ninguna es una rúbrica, pero dicen qué esperan:

- El taller de storytelling (27 nov) se anunció como clave "para presentar nuestras soluciones de forma clara y convincente ante el jurado" y "para preparar tu pitch de la Gran Final" (Instagram, 26 nov). **La final es un pitch.**
- Las diapositivas de ese taller (Drive de la organización) dicen que el pitch dura **7 minutos** y que sin el hilo **Problema → Solución → Impacto** "el esfuerzo técnico pasará desapercibido". También piden buscar el insight, no mostrar "una tabla de precisión matemática". Resumen y reglas visuales: [`storytelling.md`](storytelling.md).
- La página del evento en Luma dice que los equipos deben "desarrollar soluciones innovadoras y presentarlas ante un jurado en la Gran Final". Recomienda combinar perfiles de datos con perfiles de negocio, producto o diseño.
- La postulación pedía una propuesta inicial de hasta 300 palabras sobre el problema y la idea de solución. Era del formato de "tracks", anterior a los retos; no hay señal de que se evalúe.

## Cómo prepararnos mientras no haya rúbrica (llega el vie 4 dic)

Esto es criterio del equipo, no una regla oficial. Se basa en el formato anunciado (semifinal "técnica", final "ejecutiva"):

| Fase | Qué conviene tener listo |
|---|---|
| Semifinal técnica | Diapositivas del modelo (la fase inicial es solo con diapositivas). Código reproducible de punta a punta, validación temporal explicada, MAE local frente a MAE de Kaggle, decisiones de calibración. |
| Gran Final | Pitch de 7 minutos con hilo Problema → Solución → Impacto: qué perfiles llamar primero, cuántos clientes y por qué. Gráficos con las reglas de [`storytelling.md`](storytelling.md). Respuestas a preguntas sobre riesgo y uso responsable de datos. |

Actualizar este archivo en cuanto la organización publique la rúbrica (anunciada para el vie 4 dic).
