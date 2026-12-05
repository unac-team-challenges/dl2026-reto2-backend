# Taller "Storytelling con datos" (vie 27 nov) y cómo lo aplicamos

Fuente: presentación oficial del taller, publicada en el Drive de la organización
(<https://drive.google.com/drive/folders/1_70kvGiGG9MvTqoiO_LUwo__QRuZE7oP>), revisada el 3 dic 2026.
Copia local: [`Storytelling con datos.pptx.pdf`](Storytelling%20con%20datos.pptx.pdf) (16 diapositivas, la fuente que manda).
Hubo una conversión automática a `.md` con errores (columnas mezcladas, texto de gráficos ilegible); no se
versiona porque esta ficha la reemplaza.

Ponente: Katia Carpio Zeballos, jefa de Mejora Continua y Productividad en Soltrak.

## Lo que cambia para nosotros

| Dato nuevo | Dónde | Efecto |
|---|---|---|
| **El pitch dura 7 minutos.** | Diapositivas 3, 13 y 15 | El equipo lo toma como dato. Ver [`entregables.md`](entregables.md). |
| El pitch necesita un hilo **Problema → Solución → Impacto**; sin él, "el esfuerzo técnico pasará desapercibido". | Diapositiva 15 | Es lo más cercano a un criterio de evaluación que ha dado la organización. |
| La Gran Final es **en vivo el sáb 5 dic**. | Diapositiva 16 | Confirma el calendario. |
| **No trae rúbrica, pesos ni datos.** | Todo el taller | No cambia el modelo ni los envíos a Kaggle. Solo sirve para la presentación. La rúbrica llega el vie 4 dic ([`evaluacion.md`](evaluacion.md)). |

## Contenido del taller, por secciones

### 1. Por qué los datos solos no convencen (diapositivas 4–6)

- "Un buen modelo estadístico no sirve de nada si el tomador de decisiones no entiende qué hacer con él."
- Un dato aislado exige mucho esfuerzo y se olvida rápido. Envuelto en una historia, une lógica y emoción.
- Caso contado: un equipo presentó 40 diapositivas de métricas (adopción, descargas, velocidad) y la junta
  pospuso el proyecto. Contado como la historia de una clienta que no podía comprar, respaldada con datos de
  pérdida de clientes, se aprobó esa misma semana.
- Lección: los datos muestran el **qué**; la historia explica el **por qué** y **a quién** le importa.

### 2. Estructura de una historia con datos (diapositivas 7–9)

Marco de seis pasos (diapositiva 8):

| Paso | Pregunta que responde |
|---|---|
| Dato | ¿Qué está pasando? |
| Análisis | Hallazgo clave |
| Insight | ¿Por qué importa? |
| Decisión | ¿Qué debemos hacer? |
| Impacto | ¿Qué valor genera? |
| Historia | ¿Para quién? |

"El dato informa, el insight revela y la historia moviliza a la audiencia correcta."

El mismo dato se cuenta distinto según quién decide (diapositiva 9):

| Audiencia | Foco principal | Mayor preocupación | Métricas de éxito |
|---|---|---|---|
| CEO | Crecimiento y estrategia | Perder ventaja competitiva | Participación de mercado, nuevos ingresos |
| CFO | Retorno de la inversión y control | Riesgo financiero y sobrecostos no justificados | Reducción de costos, eficiencia |
| Operaciones | Implementación y continuidad | Interrupciones y resistencia al cambio en primera línea | Tiempo de adopción, reducción de errores |

### 3. Visualizar para decidir (diapositivas 10–12)

Estas dos diapositivas son las exigencias visuales del taller. Se describen en detalle para no depender de las imágenes.

#### Diapositiva 11: "El gráfico refuerza el mensaje, no lo decora"

| | Ruido (carga cognitiva alta) | Señal (foco visual) |
|---|---|---|
| Ejemplo | Torta 3D "Distribución del Mercado 2023" con 8 porciones, cada una con etiqueta de % y de miles de unidades, más una leyenda de 17 entradas (varias repetidas), cuadrícula de fondo y colores apagados parecidos entre sí. | Barras horizontales de 5 productos, con título que **es la conclusión**: "Crecimiento clave: Producto D (+45% YoY)". |
| Color | Un color distinto por categoría, sin significado. | Todas las barras en gris claro; **solo la barra del Producto D en rojo/rosa** (el color de acento). |
| Ejes y etiquetas | Etiquetas duplicadas (en la torta y en la leyenda). | Un solo eje de 0 a 120 y nombres a la izquierda; sin leyenda. |

**Mandamiento del diseño:** "Si una variable, color o línea no apoya directamente tu conclusión principal,
elimínala del dashboard o de la diapositiva."

Reglas que se desprenden:

1. Nada de tortas ni gráficos 3D.
2. El título del gráfico dice la conclusión, no el tema.
3. Un solo color de acento para lo que importa; el resto en gris.
4. Sin leyenda si las etiquetas directas bastan.

#### Diapositiva 12: "Diseña KPIs que se entiendan en 3 segundos"

Tres indicadores iguales en los dos lados: Ingresos $1.2M (+15 % interanual), Margen neto 8 % (−3 % frente al
mes anterior) y Clientes activos 5.4K (+1 %).

| | Mala práctica (ruido) | Buena práctica (señal) |
|---|---|---|
| Fondo de las tarjetas | Colores saturados sin significado: Ingresos en rojo, Margen en verde, Clientes en azul con la cifra en amarillo. | Tarjetas blancas, todas iguales. |
| Significado del color | **Contradicción:** rojo de alerta para un resultado positivo (ingresos que cumplieron la meta) y verde para un margen que cayó. | El color solo marca la dirección: **verde con flecha hacia arriba** para lo bueno (+15 % YoY), **rojo con flecha hacia abajo** para lo malo (−3 %), gris para lo neutro (+1 %). |
| Jerarquía | Textos explicativos largos dentro de la tarjeta ("¡Meta cumplida!"). | Nombre pequeño en gris, cifra grande en negro, variación pequeña debajo o al lado. |

Reglas que se desprenden:

1. El color comunica bueno/malo, nunca decora.
2. Fondos neutros; el acento va solo en la variación.
3. Cada KPI se lee en 3 segundos: nombre, cifra y cambio.

### 4. Del análisis al pitch de 7 minutos (diapositivas 13–15)

Ejemplos de historia del taller (diapositiva 14). Son de los antiguos "tracks", no de nuestro reto:

| Track | Protagonista | Conflicto | Resolución |
|---|---|---|---|
| Salud (hospitales) | Paciente o director médico | 45 días de espera promedio para una cita de especialidad; historiales dispersos | Tablero de triaje predictivo y reasignación de citas canceladas |
| Retail (comercio electrónico) | Gerente comercial | 68 % de carritos abandonados al mes | Mapa de fricción y ofertas automáticas |
| Banca (fraudes) | Analista de riesgos o cliente | 3 de cada 10 alertas son falsos positivos; tarjetas bloqueadas por error | Motor de alertas que aprueba transacciones seguras en segundos |

Para llevar a la hackathon (diapositiva 15):

1. **Busca el insight, no el dato.** El jurado no quiere una tabla de precisión matemática: quiere saber qué
   pasó, por qué y qué decisión tomar a partir del modelo.
2. **Diseña para el protagonista.** La solución es para alguien concreto. Háblale en su idioma.
3. **La estructura es tu salvavidas.** En 7 minutos, sin el hilo Problema → Solución → Impacto, el trabajo
   técnico no se nota.

## Cómo lo aplicamos al reto 2

Criterio del equipo, no regla oficial. Datos del modelo en [`../investigacion/README.md`](../investigacion/README.md).

**Historia base (marco de seis pasos):**

| Paso | Nuestro contenido |
|---|---|
| Protagonista | Gerente de la campaña de crédito de consumo del banco (en la semifinal, el analista de riesgos). |
| Dato / conflicto | Solo cerca de 1 de cada 5 clientes recibirá un desembolso de consumo en octubre (nivel estimado 0.200). Llamar a todos desperdicia llamadas y molesta a quien no lo quiere. |
| Insight | La demanda no es pareja: depende del avance en el pago de cuotas y de cuánta deuda tiene el cliente en el banco (la matriz de 20 perfiles). |
| Decisión | Qué perfiles llamar primero, en orden de tasa estimada. |
| Impacto | Más desembolsos por llamada y menos clientes molestados. Cuantificarlo con nuestras tasas estimadas, no con cifras inventadas. |
| Prueba de confianza | Hasta el vie 7:00 pm: la predicción registrada del MAE privado de la terna, 0.0096 (entre 0.0056 y 0.0166, [`../../envios/registro.md`](../../envios/registro.md)). Después, el MAE privado real. Nunca el 0.008941: es de `envio-02`, que no está entre los finales. Va al final y en una línea, no como tabla. |

**Según la audiencia** (cruza la diapositiva 9 con los jurados de [`evaluacion.md`](evaluacion.md)):

- Semifinal técnica (perfil de riesgo de crédito y auditoría): enfoque **CFO**. Calibración, estabilidad entre
  meses, cómo se estimó el nivel de octubre y código reproducible.
- Gran Final (impacto, IA en empresa, ingeniería): enfoque **CEO** más **Operaciones**. Qué gana el banco y
  cómo se usa la lista de perfiles en la campaña.

**Reglas visuales para nuestras diapositivas:**

1. Gráfico principal: la **matriz 4 × 5 de perfiles** coloreada con un solo tono por tasa estimada, y solo los
   perfiles prioritarios con el color de acento. Título con la conclusión (por ejemplo, "Llamar primero a estos N perfiles").
2. Si hace falta un ranking: barras horizontales ordenadas, grises salvo las prioritarias. Nunca tortas.
3. Tarjetas de KPI blancas: cifra grande, variación con verde (bueno) o rojo (malo). Candidatas: tasa estimada
   de octubre, tasa de los perfiles prioritarios frente al promedio, MAE.
4. Todo elemento que no apoye la conclusión se elimina.

**Pendiente:** como estamos en la semifinal (vie 4 dic, noche), cruzar esta ficha con la rúbrica, que aún no llega, y armar las diapositivas del modelo (la fase inicial es solo con diapositivas), el guion de 7 minutos y el plan del MVP, como dice
[`calendario.md`](calendario.md).
