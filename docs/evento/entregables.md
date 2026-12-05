# Qué hay que entregar

## 1. Envío a Kaggle (obligatorio, hasta vie 4 dic, 6:00 pm)

Archivo CSV con exactamente este formato:

```csv
ID_PERFIL,TASA_ESTIMADA
P01,0.183412
P02,0.201977
...
P20,0.124300
```

| Regla | Valor |
|---|---|
| Columnas | `ID_PERFIL`, `TASA_ESTIMADA` (en ese orden) |
| Filas | 20, una por perfil, de `P01` a `P20` |
| `TASA_ESTIMADA` | Decimal entre 0 y 1 (0.25 = 25 %), con 6 decimales |
| Plantilla oficial | `plantilla_envio_reto2.csv` (todas las tasas en 0.5) |

Antes de subir, validar el archivo:

```bash
python3 scripts/validar_envio.py envios/<archivo>.csv
```

Después de subir, registrarlo en [`../../envios/registro.md`](../../envios/registro.md).

## 2. Selección final en Kaggle (vie 4 dic, antes de las 6:00 pm)

- Marcar como máximo 3 envíos en la pestaña *Submissions* de Kaggle.
- Cada uno debe tener su código reproducible: un tag `envio-NN` en `main` (ver [`../metodologia/envios.md`](../metodologia/envios.md)).

## 3. Día presencial (sáb 5 dic; estamos en la semifinal)

Quedamos 12.º en el privado, fuera del corte del 10.º. Estamos en la semifinal porque, según el equipo, se ampliaron los cupos (sin confirmación escrita en el repo).

- Trabajo en la fase de construcción (9:00 am – 3:00 pm).
- Semifinal técnica ante 3 jurados.
- Si pasamos a la final: presentación ejecutiva y preguntas en la Gran Final.

Lo que ya se sabe de la presentación:

| Qué | Detalle | Fuente |
|---|---|---|
| Duración del pitch | **7 minutos**, con hilo Problema → Solución → Impacto. | Taller de storytelling, 27 nov ([`storytelling.md`](storytelling.md)) |
| MVP | Hay que construir un **MVP** (producto mínimo viable) en la fase de construcción. | Administrador, jue 3 dic ([`evaluacion.md`](evaluacion.md)) |
| Fase inicial | **Solo diapositivas** sobre el modelo. | Administrador, jue 3 dic |
| Rúbrica | Llega el **vie 4 dic**, junto con las bases. | Administrador, jue 3 dic |

La plantilla y el archivo de la presentación **no están publicados**. Actualizar aquí cuando llegue la rúbrica.
