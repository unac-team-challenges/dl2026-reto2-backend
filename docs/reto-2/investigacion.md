# Investigación del modelo: hallazgos, resultados y próximos pasos

Bitácora viva. Antes de probar una idea, mira si ya está aquí. Cada envío se registra también en [`../../envios/registro.md`](../../envios/registro.md).

## 1. Hallazgos sobre los datos (2 dic 2026)

1. **Regla de perfiles confirmada.** Filas = `AVANCE_CUO_TOT` (<25, 25–45, 45–65, ≥65); columnas = `SOW_ENT` (<25, 25–50, 50–75, 75–<100, 100). Coincide con `mapa_perfiles_reto2.csv` en el 99.9985 % de los casos (1 registro con `AVANCE_CUO_TOT` nulo). Sirve para poner perfil a los meses de entrenamiento. En la prueba manda el mapa.
2. **Cada `ID_REGISTRO` aparece una sola vez.** No hay historial por cliente entre meses, ni clientes de prueba en el entrenamiento.
3. **La forma por perfil es estable.** El orden de los 20 perfiles se mantiene todos los meses. Los perfiles con `SOW_ENT = 100 %` (P05, P10, P15, P20) tienen siempre la tasa más baja (8–13 %).
4. **El nivel del mes manda.** Tasa global: mayo 18.16 %, junio 18.21 %, julio **28.40 %**, agosto 19.36 %.
5. **En julio no todos los perfiles suben igual.** Suben entre ×1.25 (P20) y ×1.67 (P01). Los de `SOW_ENT = 100 %` suben menos. El cambio de nivel no es puramente proporcional.
6. **El modelo no anticipa el nivel.** LightGBM entrenado sin julio predice 18.5 % para julio (real: 28.4 %). Las variables no traen la información del mes.
7. **Piso de ruido: MAE ≈ 0.0058.** Es el error esperado aun conociendo la probabilidad exacta de cada cliente, por el azar de octubre y el tamaño de cada perfil (1 498 a 6 296 clientes).

## 2. Validación local

Esquema: predecir mayo, junio y agosto con los demás meses (julio queda solo como fuente, nunca como objetivo). MAE por perfil, igual que Kaggle. El código está en `modelo/pipeline.py validar`.

| Configuración | MAE promedio | Comentario |
|---|---|---|
| Línea base: tasa histórica por perfil | 0.025–0.042 | Arrastra el pico de julio |
| **v1** (0.5 LightGBM + 0.5 histórica, nivel = media sin julio) | 0.0112 | Envío 01 |
| Mejor de 60 variantes (peso, julio, escala mult/logit, regla de nivel) | 0.0107 | Diferencia con v1 por debajo del ruido |
| Techo: v1 con el nivel real del mes | 0.0071 | Lo que se gana acertando el nivel |
| Piso de ruido | 0.0058 | No se puede bajar de aquí |

Conclusión: **la forma ya está resuelta, hasta ±0.002**. La brecha con el techo (0.004) es el nivel.

## 3. Resultados en Kaggle

| Envío | Nivel usado | MAE local | MAE público | Lectura |
|---|---|---|---|---|
| 01 | 0.1858 | 0.0112 | 0.0157 | Peor de lo esperado: el nivel de octubre probablemente se desvía 0.012–0.015 |
| 02 | 0.200 | — | **0.008941** | Escenario alto confirmado. 1.º del ranking público (3 dic, 21:50) |

**Simulación (agosto como octubre, 38 760 grupos de 6 perfiles):** un MAE público de 0.0157 en el envío 01 solo es compatible con octubre en **17.0–17.5 %** (escenario bajo) o en **19.7–20.5 %** (escenario alto). Con octubre entre 18 y 19 % el MAE esperado sería de 0.006–0.007.

| Si octubre es… | MAE público esperado, envío 02 (nivel 0.200) |
|---|---|
| ~20 % | ~0.006 |
| ~17 % | ~0.030 |

En los escenarios compatibles, la dirección se acierta entre el 99 y el 100 % de las veces. Supuesto: octubre conserva la forma de agosto.

El ranking público usa solo 6 perfiles. Una diferencia de 0.0045 entre lo local y lo público puede ser en parte ruido, pero lo más probable es el nivel. Un envío dice cuánto nos equivocamos, no hacia dónde.

**Nivel de octubre estimado con los envíos 01 y 02:** entre 0.195 y 0.2075, con el valor más probable entre **0.200 y 0.2025**. Se obtiene buscando qué niveles explican a la vez los dos MAE públicos (simulación con la forma de agosto). Con nivel 0.200 el MAE privado esperado es de unos 0.0063, cerca del piso de 0.0058.

**Brecha pendiente:** con el nivel bien puesto, se esperaba un MAE público de ~0.006 y salió 0.0089. Puede ser ruido de los 6 perfiles públicos o que la forma de octubre difiera de la estimada. Con el nivel resuelto, **ahora la forma es la palanca principal** (P2 y P3).

## 4. Próximos pasos, por prioridad

### P1. Nivel de octubre (el que más pesa)

1. ~~**Envío 02: misma forma, nivel más alto (≈ 0.200).**~~ Hecho: MAE público 0.008941. Octubre está en 0.195–0.2075. La tendencia de los meses normales sube (18.2 → 18.2 → 19.4 %).
   - Si el MAE público baja a menos de 0.010, octubre está cerca de 20 %.
   - Si sube a más de 0.025, octubre está por debajo (cerca de 17 %).
2. Con los dos puntos, estimar el nivel que minimiza el MAE público. Un tercer envío confirma el nivel. Máximo 3 envíos dedicados al nivel.
3. **Advertencia:** los 6 perfiles públicos también tienen ruido. No perseguir el último 0.001 del ranking público.

### P2. Forma que depende del nivel

Hallazgo 5: los perfiles no escalan igual cuando sube el nivel. Idea: por cada perfil, ajustar `tasa_p = a_p + b_p · nivel` con los 4 meses (julio da la pendiente) y predecir con el nivel de octubre. Medirla contra v1 con la validación de la sección 2. **Solo importa si el nivel de octubre se aleja de 18–19 %.**

### P3. Mejoras pequeñas de la forma (ganancia esperada < 0.002)

- Más semillas, ajuste de hiperparámetros de LightGBM, otra familia (regresión logística) para la mezcla.
- Pesar más los meses recientes.
- Solo vale la pena si se mide como mejora en los 3 meses y no solo en uno.

### P4. Elección de los 3 envíos finales (vie 4 dic, antes de las 5:00 pm)

- Uno con el nivel que mejor encaja en el ranking público.
- Uno con el nivel por validación local (v1).
- Uno intermedio.

Así se cubre el riesgo de que los 6 perfiles públicos engañen sobre el nivel.

## 5. Reglas para investigar

1. Toda idea se mide con `modelo/pipeline.py validar` (los 3 meses) contra v1. Una mejora menor de 0.002 es ruido.
2. No elegir solo por el ranking público.
3. Cada envío: CSV validado, tag `envio-NN`, fila en el registro y actualización de la sección 3 de este archivo.
4. Las corridas usan `nice` y 6 hilos como máximo, para no congelar la laptop.
