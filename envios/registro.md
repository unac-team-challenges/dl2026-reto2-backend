# Registro de envíos a Kaggle

Una fila por envío. Instrucciones en [`../docs/metodologia/envios.md`](../docs/metodologia/envios.md).

| N.º | Fecha y hora | Archivo | Tag / commit | Qué cambió | MAE local | MAE público | ¿Final? |
|---|---|---|---|---|---|---|---|
| 01 | 2026-12-02 21:41 (PET) | `envio-01.csv` | `envio-01` / `30c7ed7` | Forma 0.5 LightGBM (3 semillas) + 0.5 histórica; nivel 0.1858 (media sin julio) | 0.0112 (prom. may/jun/ago) | 0.015700 | |
| 02 | 2026-12-02 21:49 (PET) | `envio-02.csv` | `envio-02` / `2e232c9` | Misma forma que 01; nivel fijo 0.200 (prueba del nivel de octubre) | — (nivel elegido por el ranking) | **0.008941** (1.º) | No: mejor público de su día, pero peor como terna (R03) |
| 03 | 2026-12-03 01:09 (PET) | `envio-03.csv` | `envio-03` / `59291ef` | Forma 019 (LightGBM sin julio + histórica corregida por composición), nivel 0.200 y contraste γ 0.90 en unidades del ABC. Primer envío del trío de finales; sirve de sondeo de contraste (ficha R01) | `mae_nivel_real` 0.0046 / 0.0097 / 0.0052 (may/jun/ago) | 0.009714 | **Sí: marcado en Kaggle el 3 dic, 22:12 (3/3, comprobado con el filtro «Selected»)** (R03/R08) |
| 04 | 2026-12-03 01:27 (PET) | `envio-04.csv` | `envio-04` / `98b69cb` | Forma 019, nivel 0.195, γ 1.05 (unidades del ABC). Cobertura del trío (fichas R01 y R02) | `mae_nivel_real` 0.0046 / 0.0097 / 0.0052 | 0.010141 | No: **desmarcado el 4 dic, 14:42**; lo reemplaza el 11 (R15: 220 ternas, 3 escenarios de octubre) |
| 05 | 2026-12-03 01:27 (PET) | `envio-05.csv` | `envio-05` / `98b69cb` | Forma 019, nivel 0.205, γ 1.00 (unidades del ABC). Cobertura del trío (fichas R01 y R02) | `mae_nivel_real` 0.0046 / 0.0097 / 0.0052 | 0.009284 | **Sí: marcado en Kaggle el 3 dic, 22:12 (3/3, comprobado con el filtro «Selected»)** (R03/R08) |
| 06 | 2026-12-03 21:15 (PET) | `envio-06.csv` | `envio-06` / `892ac37` | Forma 019, nivel 0.200, γ 1.00: el centro del modelo, a pedido del humano para ver su puntaje (issue #23). **Predicción registrada antes de subir** (posterior de la ficha 600, 5 883 sorteos): público p05 / mediana / p95 = 0.0079 / 0.0087 / 0.0095, P(< 0.008941) 0.67; E[MAE privado] como envío único 0.0114. No cambia la terna (R03: un envío 019 nuevo gana ≤ 0.00002) | `mae_nivel_real` 0.0046 / 0.0097 / 0.0052 | **0.008674** (mejor público propio; dentro de lo predicho: mediana 0.0087) | No: con la 6.ª observación la terna 03 + 04 + 05 sigue 1.ª de 20 (R23) |
| 07 | 2026-12-03 21:34 (PET) | `envio-07.csv` | `envio-07` / `d0da258` | Apuesta de forma (issue #28, R25): F33_sin_fuente_mas_atipica (residuo sin junio, el mes con γ más lejos de 1), 9 semillas, nivel 0.200, γ 1.00 como 06. **Predicción antes de subir:** público p05 / mediana / p95 = 0.0079 / 0.0088 / 0.0097. md5 `8f5df1ceb02458b7041059e40f1325df` | banco 400 (9 semillas) | **0.008851** (predicho 0.0088; peor que 06) | No (regla en `revision_apuestas.py`) |
| 08 | 2026-12-03 21:34 (PET) | `envio-08.csv` | `envio-08` / `d0da258` | Apuesta de forma (issue #28, R25): F52_col100_sin_atipica (lo mismo, solo en la columna 100), 9 semillas, nivel 0.200, γ 1.00 como 06. **Predicción antes de subir:** público p05 / mediana / p95 = 0.0082 / 0.0087 / 0.0092. md5 `3ebcef76f5b2aba4c102f6a16f21646b` | banco 400 (9 semillas) | **0.008723** (predicho 0.0087; peor que 06) | No (regla en `revision_apuestas.py`) |
| 09 | 2026-12-03 21:34 (PET) | `envio-09.csv` | `envio-09` / `d0da258` | Apuesta de forma (issue #28, R25): F03_mediana (mediana del residuo entre meses), 9 semillas, nivel 0.200, γ 1.00 como 06. **Predicción antes de subir:** público p05 / mediana / p95 = 0.0078 / 0.0087 / 0.0096. md5 `98f66cc0c45584e580f60da2d901de9e` | banco 400 (9 semillas) | **0.009056** (predicho 0.0087; peor que 06) | No (regla en `revision_apuestas.py`) |
| 10 | 2026-12-04 12:48 (PET) | `envio-10.csv` | `envio-10` / `0e910c5` | Mezcla C3 (R10, issue #42): media de las formas 019, F33, F52 y F03_mediana (9 semillas), nivel 0.200, γ 1.00, a pedido del humano («tal vez»). **Predicción antes de subir:** público p05 / mediana / p95 = 0.00857 / 0.00881 / 0.00904; P(< 06) 0.29; E[MAE privado] solo 0.01146 (06: 0.01147). md5 `b4f54720857fde24d2a4c09d3e4bd30d` | Δ medio −0.00018 frente a 019 (9 semillas; inflado por selección, R10) | **0.008768** (dentro de lo predicho; peor que 06 por 0.000094) | No: con C3 la terna empeora en la mitad B (−0.0001 a −0.0004, R10) |
| 11 | 2026-12-04 13:11 (PET) | `envio-11.csv` | `envio-11` / `dce04ba` | Apuesta drástica D1 (R13, ficha 707): LightGBM solo con el corte de agosto + LAG1 del panel (TARGET de julio enlazado); aplicado a septiembre con LAG1 = TARGET de agosto; nivel 0.200. **Predicción antes de subir:** público 0.00642 / 0.01103 / 0.01528; P(< 06) 0.21; E[MAE privado] solo 0.01320. md5 `8a6443047786ecd72315bb7f7f319f6b` | julio→agosto +0.00420 frente a 019 (707) | **0.008250** (mejor público propio; percentil 16 de lo predicho) | **Sí: marcado por el humano en Kaggle el 4 dic, 14:42 (finales 03 + 05 + 11, R15)** |
| 12 | 2026-12-04 13:26 (PET) | `envio-12.csv` | `envio-12` / `abb4fca` | D1e9 (R14, ficha 708): ½ D1 + ½ 019, ambos con 9 semillas, nivel 0.200. **Predicción antes de subir:** público 0.00679 / 0.00795 / 0.00877; P(< 0.008250) 0.65; E[MAE privado] solo 0.01196. md5 `c5d1098ecc2247af15d789ec4a3bfa39` | ago→jun −0.00026, jun→ago +0.00083, jul→ago +0.00070 frente a 019 (708) | **0.008264** (dentro de lo predicho, sobre la mediana; igual al 11) | No: con ella la terna empeora (R14) |

## Regeneración de 01–05 con su `.json` (filas 341 y 344, 3 dic)

Los envíos 01–05 son anteriores a la fila 341. Su `.json` se creó el 3 dic **regenerándolos** con el código del commit `a0161d0`, y los 5 CSV salieron con el mismo md5. El campo `commit` del `.json` es el del código que los reproduce; el commit con el que se subió cada uno es el de su tag (tabla de arriba). Comando exacto de cada uno:

> En este repo público no están esos commits ni los tags `envio-NN`: son del repo de trabajo original, privado durante la competencia. La reproducción se comprueba por md5; el 5 dic se volvieron a reproducir aquí 03, 05 y 06; el 11 se reprodujo al bit el 4 dic en el repo original.

| Envío | Comando (`.venv/bin/python modelo/pipeline.py …`) |
|---|---|
| 01 | `enviar envios/envio-01.csv` (sin nivel: usa la media sin julio, 0.185771) |
| 02 | `enviar envios/envio-02.csv 0.200` |
| 03 | `enviar envios/envio-03.csv 0.200 019 0.90` |
| 04 | `enviar envios/envio-04.csv 0.195 019 1.05` |
| 05 | `enviar envios/envio-05.csv 0.205 019 1.00` |
| 06 | `enviar envios/envio-06.csv 0.200 019 1.00` (con `.json` desde el inicio) |
| 07–09 | `.venv/bin/python modelo/experimentos/revision_apuestas.py generar` (no usa `pipeline.py`; el md5 se comprueba volviendo a correrlo) |
| 10 | `.venv/bin/python -u modelo/experimentos/revision_mezcla.py generar` (dos corridas dan el mismo md5 que el CSV del tag) |
| 11 | `PYTHONPATH=. .venv/bin/python modelo/experimentos/apuestas_d.py d1 <carpeta>` tras `.venv/bin/python modelo/experimentos/revision_019.py entrenar`, que escribe la caché `datos/cache/rev019.npz` (~10 min) (escribe `<carpeta>/D1.csv`; md5 igual al del tag) |
| 12 | `PYTHONPATH=. .venv/bin/python modelo/experimentos/d1x.py enviar9 <carpeta>` (escribe `<carpeta>/D1e9.csv`; md5 igual al del tag) |

Comprobación de un solo comando (sale con código 1 si el CSV no se reproduce):

```bash
for n in 01 02 03 04 05; do .venv/bin/python modelo/pipeline.py regenerar envios/envio-$n.json; done
```

## Finales definitivos (4 dic, 14:42 PET)

**03 + 05 + 11**, marcados por el humano en la web de Kaggle. 04 sale y entra 11 (D1, panel reciente). Motivo: [R15](../docs/investigacion/experimentos/R15-terna-con-d1.md). Con los 12 públicos, el ABC da factor de Bayes 1.75 (octubre intermedio) y 1.54 (tipo D1) frente a 019. Entre las 220 ternas posibles, 03 + 05 + 11 es 1.ª en valor esperado (prior igual y escéptico) y en peor caso (0.01108 frente a 0.01200 de 03 + 04 + 05). Es una decisión de cobertura, no una mejora probada en local (fichas 708 y 710).

Envíos del día UTC 4 dic: 7 de 10 (06–12). Los 3 restantes no se usaron: ningún candidato pasaba una regla.

## Predicción registrada del ranking privado (fila 322, 3 dic 11:50 PET)

Se escribió antes de que Kaggle revele el privado (vie 4 dic, 7:00 pm), para poder contrastarla después. Viene del posterior del ABC de R03 (2 069 sorteos, 5 observaciones públicas):

```bash
.venv/bin/python modelo/experimentos/revision_prerregistro.py
```

Terna propuesta entonces: `envio-03` + `envio-04` + `envio-05` (cambiada el 4 dic por 03 + 05 + 11; ver arriba). La nota es la mejor de las 3.

| | Valor |
|---|---|
| MAE privado de la terna (p05 / p25 / mediana / p75 / p95) | 0.0056 / 0.0076 / **0.0096** / 0.0123 / 0.0166 · media 0.0102 |
| P(es la mejor en privado) | `envio-03` 0.25 · `envio-04` 0.31 · `envio-05` 0.45 |

Qué final debería ganar según cómo sea octubre:

| Escenario | Final más probable |
|---|---|
| Nivel bajo (T < 0.199) | `envio-04` (0.64) |
| Nivel medio (0.199–0.203) | `envio-05` (0.42) o `envio-03` (0.34) |
| Nivel alto (T > 0.203) | `envio-05` (0.81) |
| Contraste bajo (γ < 0.97, tipo junio) | `envio-03` (0.55) |
| Contraste alto (γ > 1.03) | `envio-05` (0.52) o `envio-04` (0.46) |

Si el MAE privado de la terna queda fuera de 0.0056–0.0166, el modelo generativo del ABC no describía bien octubre.

**Sensibilidad al prior (R22, ficha [R06](../docs/investigacion/experimentos/R06-prior-del-abc.md), 3 dic 21:07).** La predicción de arriba no se cambia. El prior de τ de ese ABC era U(0, 0.08), y el ranking casi no lo informa. Con un prior más ancho (τ hasta 0.15, γ con desviación 0.15), la terna sigue siendo la mejor, pero el MAE privado esperado sube:

| Prior | p05 | Mediana | p95 |
|---|---|---|---|
| τ ~ U(0, 0.08) (registrado) | 0.0056 | 0.0096 | 0.0166 |
| τ ~ U(0, 0.15) | 0.0058 | 0.0108 | 0.0240 |
| τ ~ U(0, 0.15), γ ~ N(1, 0.15) | 0.0061 | 0.0111 | 0.0254 |

Un MAE privado entre 0.0166 y 0.025 indicaría una deriva de octubre mayor que la del prior original, no un error de la terna.

## Resultado privado (Kaggle, vie 4 dic 2026, 19:00 PET)

Tabla privada publicada tras el cierre. Pasaban los 10 primeros (10.º: 0.005250; 1.º: 0.004308). Los finales marcados fueron 03 + 05 + 11: puesto 12.º con 0.005530.

Tabla privada leída en Kaggle el 5 dic (sin sesión iniciada): **16 equipos**, es decir, 12.º de 16. 1.º Navi 0.004308; 9.º 0.004885; 10.º Los migajeros de tokens 0.005250 (el corte); **11.º Team Markowitz 0.005263**, a 0.000013 del corte; 12.º nosotros (TheTigers) 0.005530; 13.º Los CSV 0.005876; 14.º 0.008795; 15.º 0.010213; 16.º 0.012085.

| Envío | Público | Privado | Final |
|---|---|---|---|
| 06 | 0.008674 | **0.004181** | No |
| 08 | 0.008723 | 0.004204 | No |
| 10 | 0.008768 | 0.004288 | No |
| 07 | 0.008851 | 0.004298 | No |
| 12 | 0.008264 | 0.004408 | No |
| 09 | 0.009056 | 0.004880 | No |
| 04 | 0.010141 | 0.005212 | No |
| 02 | 0.008941 | 0.005392 | No |
| 03 | 0.009714 | 0.005530 | Sí |
| 11 | 0.008250 | 0.006989 | Sí |
| 05 | 0.009284 | 0.007942 | Sí |
| 01 | 0.015700 | 0.012186 | No |

El centro del modelo (06) habría sido 1.º. El MVP lo muestra por defecto y usa estos puntajes (`mvp/escenarios.py`).
