# 151 · Error de 019 en junio: qué perfiles lo concentran y qué variable lo anticipaba

- **Estado:** cerrado. El **procedimiento** (elegir variables y ajustar β con otros pliegues) queda **descartado**. La variable `SALDO_COEF_VAR_ENT_ULT24M` y el trío fijo quedan como **dirección**, no como microtest. Ver R13 del revisor en `respuestas-revisor.md`.
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Script:** `modelo/experimentos/junio019.py` (unos 4 minutos con un hilo). Usa `datos/cache/rev019.npz` y `revision_019.py`. Salidas: `datos/cache/junio019.csv` y `datos/cache/junio019_sin_fuga.csv` (con `--sin-fuga`), más sus `.log`.

## Auditoría del revisor (R13): la tabla (b) tiene fuga

- **La fuga.** Para el mes evaluado T, β se ajustó con pliegues de otros meses objetivo. Pero la forma 019 de esos pliegues usa T como mes fuente: el `TARGET` de T entra en `comp` y, por el residuo, en β. Mi variante `--sin-fuga` solo quitaba las fuentes posteriores al objetivo, así que no corrige esto.
- **Sin fuga** (`revision_junio.py`, pliegues internos que no tocan T, selección sin ver T):
  - top-3 rehecha: +0.00019 (gana 1/5);
  - top-1 rehecha: −0.00001 (gana 3/5);
  - trío fijo: −0.00061 (4/5);
  - `SALDO_COEF_VAR_ENT_ULT24M` sola: −0.00054 (4/5). Las dos últimas fueron elegidas mirando mayo, junio y agosto.
- **Julio, prueba limpia** (`revision_junio_julio.py`):
  - `SALDO_COEF_VAR_ENT_ULT24M` sola: +0.00034, puesto 40 de 42;
  - el trío: −0.00029, con P = 0.25 frente a 400 tríos al azar. No se distingue de un trío cualquiera.
  - La mejor variable de julio es otra: `NROENT_TOT_RCC`.
- **Consecuencia.** Las cifras de la tabla (b), el nulo por permutación y el "pasa" del procedimiento **no valen**. Se conservan abajo solo como registro. Sí sigue en pie la descomposición (a), que no ajusta nada.

## Hipótesis

El error de 019 en junio se concentra en unos pocos perfiles. Algún cambio de composición dentro del perfil entre los meses fuente y el mes objetivo lo anticipa. Ese cambio se mide solo con variables X: el objetivo es septiembre y sus X se conocen.

## Cómo se midió

1. **(a) Descomposición.** Para cada perfil se calculan su aporte al MAE y z = (real − predicho) / error estándar binomial, con forma 019, nivel real y semillas 0–2.
2. **(b) Rasgos.** Cada variable numérica se estandariza con todo el entrenamiento. Luego se calcula Δ_k = media del perfil k en el objetivo − media de sus medias en los meses fuente, centrada con los pesos de clientes del objetivo.
3. **Modelo del residuo.** El residuo es log(real / (L · f)). Se ajusta con ridge fuerte: λ = 1 fijado antes de ver resultados (encoge cerca de la mitad), λ = 3 como sensibilidad y pesos binomiales. La forma nueva es f · e^{Xβ}, con la misma media ponderada que f.
4. **Anidado por mes objetivo.** Un pliegue se ajusta solo con pliegues de otro mes objetivo. Así, `lomo_jun` y `adel_jun` nunca se entrenan entre sí. La elección de variables ("mejores k") también es anidada en dos niveles.
5. **Vara.** Se usa `mae_nivel_real` en 6 pliegues × 3 tríos de semillas. Criterio del revisor: Δ medio ≤ −0.0003 y gana ≥ 5/6 en los 3 tríos. La columna "gana/5" cuenta solo pliegues distintos (`adel_ago` = `lomo_ago`).
6. **Nulo.** Se repite el procedimiento anidado completo con los perfiles barajados en cada pliegue: 100 permutaciones, trío 0–2.
7. **Fuentes posteriores (`--sin-fuga`, nombre engañoso: no quita la fuga de R13).** El corte m+1 ya ve el desembolso del mes m+1, que es el TARGET del corte m. En `lomo_may` y `lomo_jun`, las fuentes posteriores al objetivo pueden contener el resultado del mes objetivo. La variante sin fuga ajusta solo con `lomo_ago`, `adel_jun` y `adel_ago_hueco`, cuyas fuentes son anteriores al objetivo, como en el envío.

## Resultado (a): el error de junio está repartido, no está en la columna 100

| Pliegue | MAE | E[z²] | Parte de la columna 100 en el MAE | Parte de los 4 peores perfiles |
|---|---|---|---|---|
| lomo_jun | 0.00969 | 3.29 | 20 % | 42 % |
| adel_jun | 0.00982 | 3.67 | 21 % | 42 % |
| lomo_may | 0.00465 | 0.92 | 23 % | 45 % |
| lomo_ago | 0.00520 | 0.73 | 8 % | 44 % |

Peores perfiles de junio (`lomo_jun`):

| Perfil | z | Error relativo |
|---|---|---|
| P20 | +4.2 | +16.9 % |
| P14 | −3.1 | −13.8 % |
| P02 | −2.2 | −8.7 % |
| P08 | −2.1 | −6.9 % |
| P19 | +1.7 | +9.1 % |

`adel_jun` tiene los mismos perfiles. Por la descomposición, la subida de ρ en junio es sobre todo P20 (avance ≥ 65 %, SOW 100 %). La fila de avance alto se abre: P19 y P20 suben, mientras P14 baja. P02 y P08 también bajan.

## Resultado (b): qué variable lo anticipaba (CON FUGA, ver R13; solo registro)

- **Correlación dentro de la muestra (descriptiva).** En `lomo_jun`, la mayor |corr| entre Δ y el residuo es `SALDO_COEF_VAR_ENT_ULT24M` (+0.60). El nulo por permutación del máximo entre 45 variables tiene p95 = 0.64, así que **junio solo no basta para señalar una variable.**
- **Microtests anidados.** λ = 1, Δ = nuevo − 019:

| Propuesta | Δ medio | Gana /6 (3 tríos) | Gana /5 | Solo fuentes anteriores (aún con fuga R13): Δ, gana /6 |
|---|---|---|---|---|
| Δ ANTIGÜEDAD_SF | −0.00005 | 6, 6, 6 | 5 | — |
| Δ NRO_DESEMBOLSOS_ENT_ULT60M | −0.00027 | 5, 5, 5 | 4 | −0.00026, 5 |
| Δ NROENT_TOT_RCC | −0.00015 | 4, 4, 4 | 3 | — |
| Δ INGRESO | −0.00003 | 5, 5, 5 | 4 | — |
| Δ SOW_ENT | +0.00052 | 0 | 0 | — |
| Δ AVANCE_CUO_TOT, MESES_VIG_CREORI_MIN, MONTO_DESEMBOLSADO_ENT, SALCAP_TOT_RCC, EDAD | entre +0.00002 y +0.00012 | ≤ 3 | ≤ 3 | — |
| **Mejor 1 variable, elegida anidada** | **−0.00035** | 5, 5, 5 | 4 | **+0.00005, 4** |
| **Mejores 3, anidadas** | **−0.00046** (λ 3: −0.00033) | 5, 5, 5 | 4 | **−0.00024, 5** |
| Δ SALDO_COEF_VAR_ENT_ULT24M, fija **a posteriori** | −0.00060 | 6, 6, 6 | 5 | −0.00059, 6 |
| Δ mensual MONTO_DESEMBOLSADO_ENT × columna 100 | −0.00023 | 6, 6, 6 | 5 | — |
| Δ mensual de otras 4 variables × columna 100 | +0.00014 a +0.00052 | ≤ 3 | ≤ 3 | — |

- **Nulo del procedimiento anidado.** P(Δ ≤ observado) = 0.00 con mejor 1 y 0.01 con mejores 3. P(pasar la vara del revisor por azar) = 0.01–0.02. Con todos los pliegues, el procedimiento no parece azar.
- **Dónde gana.** Con la mejor variable anidada, la ganancia está en agosto (−0.0006 a −0.0009), y agosto cuenta doble. Además, en `lomo_jun` pierde (+0.00018): para junio elige `NROENT_DIR_CONSUMO_RCC_3M`, no la variable de agosto. Con mejores 3 gana en junio (−0.0005), pero pierde en mayo (+0.0003).
- **Solo fuentes anteriores (no quita la fuga de R13).** Si el ajuste solo usa pliegues sin fuentes posteriores, el procedimiento anidado deja de pasar: +0.00005 con mejor 1 y −0.00024 con mejores 3. La elección de variables cambia en cada pliegue.
- **La variable fija.** `SALDO_COEF_VAR_ENT_ULT24M` gana en 6/6 pliegues, en los 3 tríos y también sin fuga. Pero se eligió viendo todos los pliegues entre 45 variables, así que no es una prueba anidada. La ganancia de agosto deja el MAE por debajo del piso binomial esperado (0.00455 frente a 0.0059). Eso exige cautela.
- **Corrección en septiembre (diagnóstico, sin CSV).** El procedimiento ajustado con los 5 pliegues cambia la forma 019 como mucho un 2.8 % (mejor 1) o un 3.4 % (mejores 3); el cambio medio es de 1.3–1.8 %. El Δ mensual de `MONTO_DESEMBOLSADO_ENT` implica κ = 0.925 para octubre, es decir, la columna 100 bajaría un 7.5 %. El β de ese ajuste va de −3.8 a −15.7 según el pliegue: es frágil.

## Decisión

- **Descartada como corrección de forma.** Al rehacer la selección sin ver el mes evaluado se pierde la ganancia. En julio, la variable "ganadora" empeora (+0.00034). No cambia la terna.
- **Dirección, no microtest.** Con solo 3 meses de selección y julio en contra, la composición dentro del perfil (variabilidad de saldo en la entidad y número de entidades) puede explicar parte del error episódico, pero la variable útil cambia de un mes a otro.
- **Lo que sí queda.** Junio no fue la columna 100: esta explica el 20 % del MAE. El error se reparte entre P20 (+17 %), P19 (+9 %), P14 (−14 %), P02 (−9 %) y P08 (−7 %).
- **Reglas aprendidas (R13).**
  1. Ajustar β solo con pliegues que no toquen el mes evaluado, ni como fuente ni como objetivo.
  2. Toda selección se hace sin ver el mes evaluado. Julio se usa como prueba limpia, con la elección congelada antes de mirarlo.
  3. Si quedan muy pocos meses, reportar el resultado como "dirección".
