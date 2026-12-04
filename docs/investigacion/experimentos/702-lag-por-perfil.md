# 702 · ¿La tasa del mes anterior de los enlazados (LAG1), por perfil, anuncia el residuo de la forma 019?

- **Estado:** descartada
- **Autor (rol):** investigador, por encargo del revisor · **Fecha:** 2026-12-04
- **Rama / PR:** `exp/score-viernes` (local)
- **Script:** `modelo/experimentos/lag_perfil.py` (regla commiteada en `4e70d01` antes de correr, 11:50 PET por `date`)

## Hipótesis

Los dos primeros de la tabla pública (0.0061 y 0.0066) quedan fuera de lo que la forma 019 logra aun con el nivel y γ perfectos (p05 0.00743, R03). Si su ventaja es una deriva de octubre por perfil, la única información propia que no usamos por perfil es el TARGET de agosto de los clientes de septiembre, enlazados con el panel (ficha 018).

## Cómo se midió

```bash
PYTHONPATH=. scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/lag_perfil.py
```

1. Para m en junio, julio y agosto: forma LAG1 por perfil de los enlazados en m (tasa del perfil en m−1 / tasa de todos los enlazados), y su desvío relativo frente al promedio de los otros dos meses.
2. Residuo de 019 fuera de muestra (LOMO, semillas 0–2, nivel real): real / (019 · nivel) − 1.
3. Pendiente única por el origen, ajustada con los otros 2 meses y encogida: b · max(0, 1 − ee²/b²). Forma nueva: 019 · (1 + b · desvío).
4. Regla: pasa solo si `mae_nivel_real` mejora en los 3 meses, con Δ medio ≤ −0.0003.

Se enlaza el 84–85 % de los clientes de cada mes.

## Resultado

| Mes | b (fuera) | b encogida | corr. en el mes | 019 | 019 + LAG1 | Δ |
|---|---|---|---|---|---|---|
| Junio | −0.056 | 0.000 | −0.63 | 0.00969 | 0.00969 | 0.00000 |
| Julio | −0.311 | −0.273 | −0.08 | 0.01360 | 0.01276 | −0.00084 |
| Agosto | −0.403 | −0.344 | −0.14 | 0.00520 | 0.00615 | **+0.00095** |
| **Media** | | | | | | **+0.00004** |

Con los 3 meses, b = −0.25 (encogida −0.21).

## Decisión y por qué

- **Descartada.** Empeora agosto en +0.00095, y el Δ medio es positivo.
- **Lo aprendido:** la correlación es negativa en los 3 meses (−0.63, −0.08, −0.14). Es una reversión a la media: el perfil que sube su tasa un mes tiende a bajar el siguiente frente a 019. Pero su fuerza cambia tanto entre meses que la pendiente fuera de muestra no sirve. Es el mismo patrón que el `LAG1` por cliente de la ficha 018 (la relación cambia de ×2 a ×10 entre meses).
- **No se entregan factores para septiembre → octubre.** La terna no cambia.
