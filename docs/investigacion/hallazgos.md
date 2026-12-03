# Hallazgos sobre los datos

Verificados con código; no hace falta repetirlos. Fecha de verificación: 2 dic 2026.

1. **Regla de perfiles confirmada.** Filas = `AVANCE_CUO_TOT` (<25, 25–45, 45–65, ≥65); columnas = `SOW_ENT` (<25, 25–50, 50–75, 75–<100, 100). Coincide con `mapa_perfiles_reto2.csv` en el 99.9985 % de los casos (1 registro con `AVANCE_CUO_TOT` nulo). Implementada en `perfil()` de `modelo/pipeline.py`. Sirve para poner perfil a los meses de entrenamiento; en la prueba manda el mapa.
2. **Cada `ID_REGISTRO` aparece una sola vez.** No hay historial por cliente entre meses, ni clientes de prueba en el entrenamiento.
3. **La forma por perfil es estable.** El orden de los 20 perfiles se mantiene todos los meses. Los perfiles con `SOW_ENT = 100 %` (P05, P10, P15, P20) tienen siempre la tasa más baja (8–13 %).
4. **El nivel del mes manda.** Tasa global: mayo 18.16 %, junio 18.21 %, julio **28.40 %**, agosto 19.36 %. Octubre, estimado con el ranking público: **~20.0–20.25 %** (ver [`experimentos/002-nivel-octubre.md`](experimentos/002-nivel-octubre.md)).
5. **En julio no todos los perfiles suben igual.** Suben entre ×1.25 (P20) y ×1.67 (P01); los de `SOW_ENT = 100 %` suben menos. Aun así, modelarlo por perfil no mejora (experimento 003).
6. **El modelo no anticipa el nivel.** LightGBM entrenado sin julio predice 18.5 % para julio (real: 28.4 %). Las variables no traen la información del mes.
7. **Piso de ruido: MAE ≈ 0.0058.** Es el error esperado aun conociendo la probabilidad exacta de cada cliente, por el azar de octubre y el tamaño de cada perfil (1 498 a 6 296 clientes de prueba).
8. **Variables categóricas** (texto): `PEOR_CALIFICACION_RCC_ULT12M`, `GENERO`, `ESTADO_CIVIL`, `TIPO_VIVIENDA`, `NIVEL_EDUCATIVO`. Con pandas 3 su tipo es `str`, no `object`: detectarlas con `pd.api.types.is_numeric_dtype`.
