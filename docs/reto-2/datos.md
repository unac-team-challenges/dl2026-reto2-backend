# Datos del Reto 2

**Los datos no se suben a GitHub.** Se guardan en `datos/` (ignorada por git, salvo su `README.md`).

## Cómo obtenerlos

Opción A, Kaggle CLI (cada persona con su propia cuenta y habiendo aceptado las reglas de la competencia):

```bash
kaggle competitions download -c data-league-2026-reto-2-perfiles-con-mayor-demanda -p datos/
unzip -o datos/data-league-2026-reto-2-perfiles-con-mayor-demanda.zip -d datos/
```

Opción B: pestaña *Data* de la competencia en Kaggle, botón *Download All*, y descomprimir en `datos/`.

También hay un enlace de Drive que la organización compartió con los equipos. Si los archivos difieren, manda Kaggle.

## Archivos (137.92 MB en total)

| Archivo | Contenido |
|---|---|
| `entrenamiento.csv` | Cortes de mayo a agosto de 2025, con `TARGET`. |
| `prueba.csv` | Corte de septiembre de 2025, sin `TARGET`. |
| `mapa_perfiles_reto2.csv` | `ID_REGISTRO` de prueba → `ID_PERFIL`. Solo está en Kaggle, no en el GitHub de la organización. |
| `plantilla_envio_reto2.csv` | 20 filas `ID_PERFIL,TASA_ESTIMADA` con valor 0.5. |
| `diccionario.xlsx` | Definición de las 49 variables. |

## Tamaño

| Corte | Conjunto | Filas | `TARGET = 1` | Tasa |
|---|---|---|---|---|
| May 2025 | Entrenamiento | 67 069 | 12 177 | 18.2 % |
| Jun 2025 | Entrenamiento | 68 622 | 12 497 | 18.2 % |
| Jul 2025 | Entrenamiento | 68 525 | 19 460 | 28.4 % |
| Ago 2025 | Entrenamiento | 68 514 | 13 267 | 19.4 % |
| Sep 2025 | Prueba | 68 248 | — | ? |

Total: 340 978 filas (272 730 de entrenamiento, 68 248 de prueba), 49 variables por cliente.

## Variable objetivo

`TARGET = 1`: el cliente desembolsa un crédito **el mes siguiente** al corte, **en cualquier entidad** del sistema financiero.

## Cómo leer los nombres de las variables

| Sufijo | Significa |
|---|---|
| `_ENT` | Solo lo que pasa en el banco del reto ("la entidad"). |
| `_RCC` | Lo que pasa en todo el sistema financiero. La guía oficial advierte que el diccionario no define la sigla RCC. En Perú suele referirse al Reporte Crediticio Consolidado de la SBS; confirmarlo con la organización. |
| `_ULT3M`, `_ULT12M`, `_ULT60M` | Últimos 3, 12 o 60 meses. |
| `_MIN`, `_MAX`, `_PROM`, `_STDDEV` | Mínimo, máximo, promedio, desviación estándar. |

## Variables (diccionario oficial)

| N.º | Variable | Descripción |
|---|---|---|
| 1 | `FECHA` | Fecha de corte (cierre de mes). |
| 2 | `TARGET` | Variable objetivo. |
| 3 | `MESES_PENDIENTES_MAX` | Máximo de meses pendientes por pagar entre los créditos vigentes. |
| 4 | `AVANCE_MONTO_MAX` | Máximo % de avance (amortización) del monto de los créditos vigentes. Tiene valores negativos. |
| 5 | `NRO_CUO_PAG_MIN` | Mínimo de cuotas pagadas entre los créditos vigentes. |
| 6 | `MESES_VIG_CREORI_MIN` | Mínimo de meses de vigencia del crédito original. |
| 7 | `AVANCE_CUO_TOT` | % de avance total en cuotas pagadas respecto al total de cuotas. |
| 8 | `ANTIGUEDAD_PRIMER_DESEM_ENT` | Meses desde el primer desembolso en la entidad. |
| 9 | `NRO_MESES_ACTIVO_ENT_ULT60M` | Meses con crédito activo en la entidad (últimos 60). |
| 10 | `PEOR_CALIFICACION_RCC_ULT12M` | Peor calificación SBS en 12 meses (Normal, CPP, Deficiente, Dudoso, Pérdida). |
| 11 | `ANTIGÜEDAD_SF` | Antigüedad en el sistema financiero, en meses. |
| 12 | `MONTO_DESEMBOLSADO_ENT` | Monto total desembolsado en la entidad (S/). |
| 13 | `TASA_MIN_ENT` | Tasa de interés mínima de sus créditos en la entidad. |
| 14 | `PLAZO_PROM_MESES_ENT` | Plazo promedio en meses de sus créditos en la entidad. |
| 15 | `TASA_MAX_ENT` | Tasa de interés máxima de sus créditos en la entidad. |
| 16–19 | `SALDO_STDDEV_ENT_ULT{6,12,24,60}M` | Desviación estándar del saldo en la entidad (6, 12, 24, 60 meses). |
| 20–22 | `SALDO_COEF_VAR_ENT_ULT{6,12,24}M` | Coeficiente de variación del saldo en la entidad. |
| 23 | `SALDO_COEF_VAR_ENT_ULTTOTAL` | Coeficiente de variación del saldo en toda la historia. |
| 24 | `TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL` | Monto promedio por desembolso en la entidad (S/). |
| 25 | `NRO_DESEMBOLSOS_ENT_ULT60M` | Desembolsos en la entidad (últimos 60 meses). |
| 26 | `NRO_PRODUCTOS_ENT_ULTTOTAL` | Productos distintos que tuvo en la entidad. |
| 27 | `NRO_CREDITOS_ACTUAL_ENT` | Créditos vigentes en la entidad. |
| 28 | `PLAZO_MESES_MIN_ORI` | Plazo mínimo original de los créditos. |
| 29 | `SALDO_VIGENTE` | Saldo vigente en la entidad (S/). |
| 30 | `TASA_MAXIMA_ACTUAL_ENT` | Tasa máxima de los créditos vigentes en la entidad. |
| 31 | `NROENT_USO_TARJ_RCC` | Entidades donde usa tarjeta de crédito. |
| 32 | `NROENT_TOT_RCC` | Entidades con las que tiene deuda. |
| 33 | `SOW_ENT` | *Share of wallet*: % de su deuda que está en la entidad. |
| 34 | `SALCAP_TOT_RCC` | Saldo capital total en el sistema (S/). |
| 35 | `NROENT_DIR_CONSUMO_RCC_3M` | Entidades con deuda directa de consumo (últimos 3 meses). |
| 36 | `MTOUSO_TARJETA_RCC` | Monto usado de tarjetas en el sistema (S/). |
| 37 | `RATIOSALDO_RCC_3M` | Ratio de variación del saldo en el sistema (3 meses). |
| 38 | `PEOR_ATRASO_RCC` | Peor número de días de atraso en el sistema. |
| 39 | `SALDO_CMAC_ENTRE_SALDOTOT` | % del saldo total en cajas municipales. |
| 40 | `SALDO_CMAC_ENTRE_SALDOTOT_3M` | Ídem, promedio de 3 meses. |
| 41 | `PROM_INC_RCC_ULT60M` | Incremento promedio de deuda en el sistema (60 meses). |
| 42 | `INGRESO` | Ingreso mensual declarado (S/). |
| 43 | `GENERO` | M / F. |
| 44 | `EDAD` | 18 a 92 años. |
| 45 | `ESTADO_CIVIL` | Estado civil. |
| 46 | `TIPO_VIVIENDA` | Propia, familiar, alquilada, etc. |
| 47 | `NIVEL_EDUCATIVO` | Nivel educativo. |
| 48 | `SALDO_CONVENIO_PROM_RCC_ULT12M` | Saldo promedio de créditos por convenio (12 meses). |
| 49 | `SALDO_CONSUMO_PROM_RCC_ULT3M` | Saldo promedio de consumo en el sistema (3 meses). |

La tabla omite `ID_REGISTRO`, que identifica cada fila (ejemplo: `DL1000024`).

## Problemas de calidad ya señalados por la organización

| Hallazgo | Cantidad |
|---|---|
| Sin `NIVEL_EDUCATIVO` | 3 957 clientes |
| Sin `TIPO_VIVIENDA` | 28 clientes |
| Sin `INGRESO` | 1 901 clientes |
| "NA" en `ANTIGUEDAD_PRIMER_DESEM_ENT` y `MONTO_DESEMBOLSADO_ENT` | 311 casos |
| `AVANCE_MONTO_MAX` negativo (mínimo −155.22) | 300 casos |
| Peor calificación "Normal" en 12 meses | 96.8 % de los clientes |
| Hombres en entrenamiento | 59 % |

El diccionario dice "6 cortes: may-25 a oct-25", pero los archivos traen 5 (mayo a septiembre). Octubre es lo que se predice.

Los números decimales de la guía oficial usan coma (`90,32`). Revisar el separador decimal real al leer los CSV.
