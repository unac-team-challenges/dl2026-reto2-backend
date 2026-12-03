# Reto 2: Identifica los perfiles con mayor demanda

Competencia en Kaggle: <https://www.kaggle.com/competitions/data-league-2026-reto-2-perfiles-con-mayor-demanda>

## El problema

Un banco ficticio quiere saber en qué perfiles de clientes enfocar su campaña de crédito de consumo. Si sabe qué perfiles tienen más demanda, puede llamar primero a esos clientes y no molestar a quienes no están interesados.

## Lo que hay que predecir

Para cada uno de los **20 perfiles**, la **proporción de sus clientes** que recibirá un desembolso de crédito de consumo **en octubre de 2025**, en **cualquier entidad financiera**.

- Entrenar con los cortes de **mayo a agosto de 2025** (`entrenamiento.csv`, tiene `TARGET`).
- Predecir con el corte de **septiembre de 2025** (`prueba.csv`, sin `TARGET`).
- `mapa_perfiles_reto2.csv` indica a qué perfil pertenece cada `ID_REGISTRO` de prueba.

## Los 20 perfiles

Combinan dos características. Filas: avance en el pago de cuotas. Columnas: proporción de la deuda del cliente que está en el banco.

| Avance de cuotas \ Deuda en el banco | 0–25 % | 25–50 % | 50–75 % | 75–<100 % | 100 % |
|---|---|---|---|---|---|
| **< 25 %** | P01 | P02 | P03 | P04 | P05 |
| **25–45 %** | P06 | P07 | P08 | P09 | P10 |
| **45–65 %** | P11 | P12 | P13 | P14 | P15 |
| **≥ 65 %** | P16 | P17 | P18 | P19 | P20 |

Hipótesis del equipo (sin confirmar): las variables son `AVANCE_CUO_TOT` (filas) y `SOW_ENT` (columnas). Para el envío no hace falta: el mapa oficial ya asigna el perfil. Sí sirve para asignar perfiles a los meses de entrenamiento si el mapa solo cubre la prueba. **Verificarlo contra el mapa antes de usarlo.**

## Métrica

MAE entre la tasa estimada y la real de cada perfil. Detalle y reparto público/privado en [`../evento/evaluacion.md`](../evento/evaluacion.md).

## Qué implica para la estrategia

Notas del equipo, no reglas oficiales:

1. **Se evalúan tasas agregadas, no clientes.** Lo que importa es la calibración: el promedio de las probabilidades predichas en cada perfil debe acercarse a la tasa real. Un modelo que ordena bien pero está descalibrado puede tener mal MAE.
2. **La tasa cambia según el mes.** Positivos por corte: mayo 18.2 %, junio 18.2 %, julio 28.4 % (pico), agosto 19.4 %. Septiembre → octubre es desconocido. Hay que decidir cómo tratar el pico de julio.
3. **Validación temporal.** Entrenar con meses anteriores y validar con el último (por ejemplo, entrenar mayo–julio y validar agosto), calculando el MAE por perfil igual que Kaggle.
4. **Ranking público con 6 perfiles.** Es fácil sobreajustarse a él. Elegir los envíos finales por validación local.
5. **Línea base inmediata:** tasa histórica de cada perfil (promedio de los meses de entrenamiento). Sirve para el primer envío y como referencia.
