# 170 · Exploración de datos: ρ de octubre por un detector de panel, y qué no explica junio

- **Estado:** hallazgos + 18 propuestas con microtest. Ninguna cumple la vara para cambiar la terna (≥5/6 pliegues, Δ ≤ −0.0003, 3 tríos). La mejor, `rho_det`, es "candidata a mezcla": no se puede medir en 2 de los 6 pliegues.
- **Revisor (R14):** `rho_det` no aprobada: elegido sin ver el mes, el detector predice ρ peor que la constante (error 0.059 frente a 0.035). SALCAP queda solo como prior débil, ρ ≈ 0.40. Ver [`../respuestas-revisor.md`](../respuestas-revisor.md).
- **Autor (rol):** investigador (subagente D) · **Fecha:** 2026-12-03
- **Script:** `modelo/experimentos/explora_datos.py` con los subcomandos `indicadores`, `escaneo`, `junio`, `panel` y `microtests`. Cada uno tarda menos de 1 min con 1 hilo. No reentrena LightGBM: usa los agregados de `datos/cache/rev019.npz`.
- **Salidas:** `datos/cache/explora_datos.csv` (resumen de microtests), `explora_datos_detalle.csv` (pliegue × trío), `explora_indicadores.csv`, `explora_detectores.csv`, `explora_escaneo.csv`, `explora_junio.csv`, `explora_transiciones.csv`.

## Hipótesis

1. (R9.4) La actividad del banco frente al sistema, vista en los agregados de cada corte o en los cambios del panel de m−1 a m, sigue a ρ (tasa de la columna 100 / resto) y a T.
2. Junio (τ alto) se explica por segmentos cuya tasa dentro del perfil cambió y cuya composición en septiembre es distinta.
3. Los clientes nuevos y los que cambian de perfil tienen tasas distintas. Mezclarlas con la composición del mes objetivo mejora la forma.

## Cómo se midió

- **Base:** forma 019 (`0.5·fm + 0.5·comp`, LightGBM sin julio) con la vara `mae_nivel_real` en los 6 pliegues de `revision_019.py` y los 3 tríos de semillas (0–2, 3–5, 6–8).
  - El prom6 de la base es **0.00688** (media de los 3 tríos). Con el trío 0–2 es 0.00684.
  - "Gana" cuenta los 5 pliegues distintos y "gana6" cuenta los 6.
- **Post-estratificación (MRP):**
  - `h_ks` es la tasa relativa del segmento s dentro del perfil k, promediada en los meses fuente y encogida hacia la del perfil con κ = 100, fijado a priori.
  - `adj_k = Σ_s w_ks(objetivo)·h_ks / Σ_s w̄_ks(fuentes)·h_ks` mide solo el cambio de composición dentro del perfil.
  - Variante `adj_*`: `0.5·fm + 0.5·comp·adj`. Variante `todo_*`: `019·adj`.
  - Los segmentos de panel (`enl3`, `sist`, `sowbaja`) no existen en mayo: ahí adj = 1 y Δ = 0.
- **ρ por detector (`rho_det`):**
  - `det(m)` = P(SALCAP_TOT_RCC crece > 5 % de m−1 a m | columna 100 en m−1) / P(… | resto). Se calcula solo con variables de los cortes m−1 y m, sin TARGET.
  - `ρ̂(objetivo) = det(objetivo) · media_fuentes(ρ_m / det_m)`. Es anidado: usa solo la ρ real de los meses fuente.
  - Se reescala la columna 100 frente al resto para que la ρ implícita de la forma sea ρ̂, conservando la media.
  - Mayo no tiene detector (no hay abril). Por eso los pliegues `lomo_may` y `adel_jun` (fuente solo mayo) quedan con Δ = 0.
- **Control de selección:**
  - 42 medias por corte contra ρ y T.
  - 77 detectores de panel (variable sube o baja más de 5 %), con predicción LOO de ρ(m) y T(m) en jun–ago.

## Resultado

### Hallazgos de datos

| # | Hallazgo | Número |
|---|---|---|
| H1 | La población son clientes con crédito originado hace **≥ 3 meses** | `MESES_VIG_CREORI_MIN` ≥ 3 en el 99.9 %; los recién llegados son casi todos de 3–4 meses (12.4–13.7 % del corte) |
| H2 | Quien desembolsa **sale del panel** el mes siguiente (su crédito nuevo tiene < 3 meses) | TARGET de quienes no reaparecen en m+1: 0.43 / 0.43 / 0.51 / 0.45, frente a 0.12 / 0.12 / 0.23 / 0.13 de quienes reaparecen. Explica el 80 % de enlace y la inestabilidad de LAG1 (ficha 018) |
| H3 | Los detectores "de entidad" (saldo, desembolsos, nº créditos) casi nunca se activan entre enlazados | tasa ≈ 0.1 %. **No se puede calibrar qué parte del desembolso es de la entidad frente al sistema**: quien desembolsa en la entidad ya no está enlazado |
| H4 | Ningún agregado estático por corte sigue a ρ ni a T | 1 de 42 con \|r\| > 0.9 frente a ρ y 0 frente a T; al azar con 4 puntos se espera un 10 % |
| H5 | **El detector SALCAP sigue a ρ, incluido julio** | det = 0.593 / 0.486 / 0.543 (jun/jul/ago) frente a ρ = 0.457 / 0.379 / 0.414. La razón ρ/det se mantiene estable: 0.770 / 0.780 / 0.763. Error LOO 0.0049 frente a 0.035 de la constante; con el umbral 1.10 el error es 0.0019 |
| H6 | Lectura de septiembre (= ρ del TARGET de octubre) | det(sep) = 0.521 → **ρ̂ = 0.402**. La forma 019 implica 0.423 en septiembre, así que el ajuste es columna 100 × 0.958 y resto × 1.008. Los umbrales 1.02–1.25 dan 0.395–0.408 |
| H7 | Ningún detector sigue a T | mejor error LOO 0.025 frente a 0.053 de la constante, con tasas de 0.3 %, que es ruido. **El nivel sigue cerrado**: no hay señal en los datos |
| H8 | Junio no se explica por ningún segmento | E[z²] de la tasa del segmento frente a su relación con el perfil en otros meses ≈ 1 en 17 de 19 variables. Las 2 que se mueven (`cuopag`, `tarj`) lo hacen por celdas diminutas y también en otros meses (cuopag julio 57, tarj agosto 15) |
| H9 | Transiciones: el 72 % sigue en el mismo perfil (P16: 98.5 %, P20: 92 %) | tasa relativa al perfil: permanece 0.93, cambia 1.08–1.10, nuevo 1.10–1.12, estable entre meses. Composición de septiembre (cambia 22.9 %, nuevo 19.0 %) dentro de la tendencia. El ajuste en septiembre es ≈ 1.000 |

### Microtests (Δ frente a 019, media de 3 tríos)

| Variante | prom6 | Δ | Gana (5) | Gana (6) | Δ en junio (lomo/adel) | Tríos mejor | Veredicto |
|---|---|---|---|---|---|---|---|
| `rho_det` (umbral 1.05, fijado antes) | 0.00648 | **−0.00041** | 3 (3 de 3 medibles) | 4 | **−0.00095** (0.00973 → 0.00782 en lomo_jun; adel_jun no medible) | 3 | candidata a mezcla |
| `rho_det_1.10` | 0.00639 | −0.00049 | 3 | 4 | −0.00095 | 3 | candidata a mezcla (sensibilidad) |
| `rho_det_1.02` | 0.00670 | −0.00018 | 1 | 1 | −0.00079 | 3 | descartada (pierde en agosto) |
| `rho_det_mitad` | 0.00664 | −0.00024 | 3 | 4 | −0.00060 | 3 | candidata a mezcla |
| `combo_enl3_rho` | 0.00639 | −0.00049 | 3 | 4 | −0.00092 | 3 | candidata a mezcla |
| `todo_enl3` (nuevo / permanece / cambia) | 0.00675 | −0.00013 | 3 | 4 | −0.00012 | 3 | candidata a mezcla |
| `todo_sist` (actividad en el sistema) | 0.00679 | −0.00010 | 3 | 4 | −0.00007 | 3 | candidata a mezcla |
| `todo_nroent` | 0.00675 | −0.00014 | 3 | 4 | +0.00010 | 3 | candidata (empeora junio) |
| `todo_ndesemb` | 0.00681 | −0.00008 | 4 | 5 | −0.00002 | 3 | candidata a mezcla |
| `todo_nprod` | 0.00685 | −0.00003 | 5 | 6 | −0.00003 | 3 | efecto nulo |
| `todo_tasa` | 0.00672 | −0.00016 | 2 | 3 | +0.00022 | 3 | descartada |
| `todo_tarj` | 0.00703 | +0.00015 | 2 | 2 | −0.00021 | 0 | descartada (gana junio, pierde agosto) |
| otros MRP (vig, cuopag, edad, antsf, ingreso, vivienda, pend, ratio3m, calif, cmac, convenio, sowbaja) | 0.00685–0.00695 | −0.00003 a +0.00007 | ≤ 3 | ≤ 4 | ±0.00008 | — | descartadas / efecto nulo |
| `renorm` (media ponderada de la forma = 1) | 0.00688 | −0.000004 | 4 | 5 | 0 | 3 | efecto nulo |
| `det_perfil` (detector por perfil) | 0.01279 | +0.00591 | 0 | 0 | +0.00472 | 0 | descartada |

## Decisión

- **Ninguna forma cambia la terna** con la vara del revisor. `rho_det` no puede ganar en ≥ 5/6 pliegues porque mayo no tiene detector. En los 3 pliegues donde se puede medir, gana en los 3 y en los 3 tríos, y en `lomo_jun` quita el 20 % del error.
- **Propuesta principal (170):** usar ρ̂ de octubre = **0.40** (rango 0.395–0.408) como prior del ABC o del trío para el multiplicador de la columna 100 de R9.3, en lugar de la media 0.415. Frente a 019, la corrección para octubre es pequeña: columna 100 × 0.958 y resto × 1.008.
- **Riesgos:**
  - Con 3 puntos (jun–ago), esto es una dirección, no una regresión.
  - SALCAP es el mejor de 77 detectores, así que hay riesgo de selección. A favor: R9.4 lo nombraba a priori, era el primer umbral definido (1.05), y los umbrales vecinos dan la misma lectura.
  - El siguiente detector (`SALDO_CMAC baja`) lee 0.467, en sentido contrario.
- El nivel T sigue cerrado: no hay ninguna señal en las variables que siga a julio.
- Composición por segmentos y panel: se descartan como forma principal. Efectos ≤ 0.00014 y casi nulos en septiembre.
- Legalidad: igual que la ficha 018. Solo usa datos de la competencia, y hay que declarar el enlace de registros.
