# 500 · Código reproducible y material del pitch (filas 341–344 y 360–363)

- **Estado:** hecho por el investigador; para revisión (R19: orden 341 → 344 → 342 → 343, luego 362, 360, 361, 363)
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Rama:** `feat/investigacion-341-metadatos-envio` (desde `origin/exp/17-valor-informacion`, local)
- **Scripts:** `modelo/pipeline.py` (`enviar`, `regenerar`, `prueba`), `scripts/validar_envio.py`, `modelo/experimentos/pitch_campana.py`, `modelo/experimentos/pitch_explicar.py`

## Código

| Fila | Qué hace | Cómo se usa |
|---|---|---|
| 341 | `enviar` deja `envio-NN.json` junto al CSV: comando (nivel, forma, γ), nivel usado, semillas, md5 del CSV, commit y si había cambios sin commitear, sha256 de `entrenamiento.csv`, `prueba.csv` y el mapa, versiones de Python, LightGBM, pandas y numpy | Automático al correr `enviar` |
| 344 | `regenerar` lee el `.json`, rehace el CSV en una carpeta temporal y compara el md5 con el registrado y con el CSV de al lado. Avisa si cambiaron los datos o las versiones. Código de salida 1 si difiere | `pipeline.py regenerar envios/envio-NN.json` |
| 342 | `validar_envio.py`: además del formato, reglas de sentido. Tasas en [0.03, 0.6]; en cada fila, la columna `SOW_ENT` = 100 % es la más baja (hallazgo 3); con `--nivel`, media ponderada por clientes de prueba = nivel ± 0.0015; `--contra` imprime el mayor cambio por perfil | `validar_envio.py envios/x.csv --nivel 0.205 --contra envios/envio-03.csv` |
| 343 | `pipeline.py prueba`: la regla de perfiles coincide con el mapa en ≥ 99.99 % | Da 99.9985 % de 68 248 registros |

**Tolerancia de `--nivel`:** con contraste γ la media ponderada es exactamente el nivel. Con la forma v1 (envíos 01 y 02) se aleja 0.00086 y 0.00093. Por eso es 0.0015.

### Prueba que pide R19: los 5 envíos con el mismo md5

Comandos (los de R16 más los de 01 y 02), con el código de esta rama:

```bash
scripts/correr.sh investigador .venv/bin/python modelo/pipeline.py enviar <dir>/envio-01.csv
scripts/correr.sh investigador .venv/bin/python modelo/pipeline.py enviar <dir>/envio-02.csv 0.200
scripts/correr.sh investigador .venv/bin/python modelo/pipeline.py enviar <dir>/envio-03.csv 0.200 019 0.90
scripts/correr.sh investigador .venv/bin/python modelo/pipeline.py enviar <dir>/envio-04.csv 0.195 019 1.05
scripts/correr.sh investigador .venv/bin/python modelo/pipeline.py enviar <dir>/envio-05.csv 0.205 019 1.00
scripts/correr.sh investigador .venv/bin/python modelo/pipeline.py regenerar <dir>/envio-NN.json   # para cada uno
```

Resultado (3 dic). El `pipeline.py` de `regenerar` es el de `3ccf237`, igual al de la punta de la rama:

| Envío | md5 en `envios/` | md5 regenerado | `regenerar` |
|---|---|---|---|
| `envio-01` | `3fa952157ee39a26155a559c38022e73` | igual | REPRODUCIDO (código 0) |
| `envio-02` | `923eed8c74835a000d9e9b3d2a258f7f` | igual | REPRODUCIDO (código 0) |
| `envio-03` | `5b6a92bd0d6d7671d3525d3e67e1594d` | igual | REPRODUCIDO (código 0) |
| `envio-04` | `8ac6e21e58454aa8eed63b44fa7987e9` | igual | REPRODUCIDO (código 0) |
| `envio-05` | `f35700cc3c6f3caf978b485ba58cf167` | igual | REPRODUCIDO (código 0) |

Los `.json` de 01–05 no se commitean desde aquí: el investigador no toca `envios/`. El revisor los crea con los comandos de arriba apuntando a `envios/`. El CSV se reescribe con el mismo md5.

`validar_envio.py` con las reglas nuevas, `--nivel` del comando y `--contra envios/envio-03.csv`: los 5 dan `OK`. Con un nivel mal declarado (`envio-03 --nivel 0.21`) da `MAL` y código 1. `--prueba` cubre los casos nuevos.

## Pitch

### 362 · A quién llamar primero

Con cada final, los perfiles se ordenan por tasa estimada. Desembolsos esperados = tasa × clientes de prueba del perfil.

- **Top 5 en las 3 finales:** P16, P11, P17, P12 y P06. Las 3 finales coinciden: el orden no depende del nivel ni de γ.
- Llamando a esos 5 perfiles (24.0 % de los clientes) se espera captar **31.6–32.8 %** de los desembolsos de octubre.
- La columna `SOW_ENT` = 100 % (P05, P10, P15, P20) va al final: 30.8 % de los clientes y 15.8 % de los desembolsos esperados.

### 363 · Curva de ganancia con agosto como prueba

Forma 019 del pliegue `lomo_ago` (entrenada sin ver agosto, 9 semillas) frente a las tasas reales de agosto:

| Llamando al | Modelo 019 | Orden perfecto (tasas reales) | Azar |
|---|---|---|---|
| 10 % de los clientes | 14.5 % de los desembolsos | 14.5 % | 10 % |
| 25 % | 34.3 % | 34.3 % | 25 % |
| 50 % | 63.7 % | 64.1 % | 50 % |

Correlación de rangos (Spearman) entre la forma predicha y la tasa real de agosto: **0.968**.

**¿Agosto es representativo? (duda posible del revisor)** La misma medida en los 4 meses, cada uno con la forma 019 entrenada sin verlo (`pitch_campana.py`, función `robustez`):

| Mes | Modelo: 25 % de clientes → % de desembolsos | Orden perfecto | Spearman | Top 5 compartidos con el real |
|---|---|---|---|---|
| Mayo | 34.1 % | 34.1 % | 0.983 | 4/5 |
| Junio (contraste bajo) | 33.2 % | 33.5 % | 0.899 | 3/5 |
| Julio (nivel atípico) | 33.5 % | 33.9 % | 0.962 | 4/5 |
| Agosto | 34.3 % | 34.3 % | 0.968 | 4/5 |

El modelo queda a ≤ 0.4 puntos del orden perfecto en los 4 meses, julio incluido. El top 5 de octubre es el mismo con la forma v1 (`envio-01`, `envio-02`) que con 019: la prioridad de campaña no depende de la elección de forma, ni del nivel, ni de γ. Para el negocio, el orden de prioridad del modelo es casi el perfecto. Lo incierto es el nivel del mes, no a quién llamar.

### 360 · De dónde sale cada tasa

`pitch_explicar.py` rehace la forma 019 desde la caché de la ficha 200 (LightGBM sin julio, semillas 0–2) y **reproduce `envio-03`, `04` y `05` a 6 decimales** (diferencia 0). Por perfil (envío 05):

- **fm**: forma de LightGBM;
- **r̄**: histórica relativa media;
- **ā**: residuo por composición;
- **forma 019** = 0.5 · fm + 0.5 · fm · ā;
- **tasa** = nivel · forma^γ normalizada.

El residuo ā va de 0.953 (P20) a 1.045 (P12). El modelo y la historia casi coinciden; la corrección por perfil es de ±5 %. Tabla completa en `datos/cache/pitch_explicar_360.csv` y en el log.

### 361 · Cuánto confiar en cada perfil (IC 90 %)

σ² = t(1−t)/n (azar de octubre) + (τ·t)² (error episódico de la forma, τ = 0.05 fijado antes, ficha 010) + (s·t)² (nivel, posterior del ranking).

**Cobertura** con el nivel real conocido:

| Mes | IC 90 % | Solo azar binomial |
|---|---|---|
| Mayo | 100 % | 95 % |
| Junio | 85 % | 55 % |
| Agosto | 100 % | 90 % |
| Julio (prueba limpia) | 90 % | 70 % |

Con solo el azar binomial, junio queda en 55 %. Sumando el término episódico τ, la cobertura llega a 85–100 %: el IC es honesto, algo amplio en los meses normales.

**IC de octubre (envío 05):** ±0.023 a ±0.030 en los perfiles de tasa alta (por ejemplo, P16: 0.298, entre 0.269 y 0.328) y ±0.011 a ±0.015 en la columna 100 (P10: 0.094, entre 0.083 y 0.105). La mayor parte del ancho viene del término episódico τ (en P16: sd 0.015, frente a 0.0076 del nivel y 0.0068 del azar binomial).

## Decisión y por qué

- **Código:** listo para revisión. No cambia ningún envío: los 5 se rehacen con el mismo md5.
- **Pitch:** tres mensajes con números verificados:
  1. el orden de los perfiles es casi perfecto (agosto, ρ 0.968);
  2. el nivel no se predice, se cubre (fichas 200 y R18);
  3. cada tasa tiene un IC honesto.
- **Siguen en la cola:** 368 (guion) y 401.
