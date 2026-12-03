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

## 3. Día presencial (sáb 5 dic, solo si clasificamos)

- Trabajo en la fase de construcción (9:00 am – 3:00 pm).
- Semifinal técnica ante 3 jurados.
- Si pasamos: presentación ejecutiva y preguntas en la Gran Final.

El formato de la presentación (duración, plantilla, archivo) **no está publicado**. Actualizar aquí cuando se publique.
