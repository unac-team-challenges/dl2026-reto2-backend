# 018 · Los meses son el mismo panel de clientes, con ID nuevo

- **Estado:** hallazgo de datos (corrige el hallazgo 2) · las variables de panel probadas no mejoran la forma
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/panel_lag.py` (~1.5 min, 4 hilos)

## Hallazgo

- **Pista:** la validación adversarial (septiembre frente al entrenamiento) señala como variables con más deriva a las de antigüedad (`ANTIGÜEDAD_SF`, `MESES_VIG_CREORI_MIN`, `ANTIGUEDAD_PRIMER_DESEM_ENT`…).
- **Cómo se enlaza:** clave exacta (`GENERO`, `ESTADO_CIVIL`, `NIVEL_EDUCATIVO`, `INGRESO`, `ANTIGÜEDAD_SF` − índice del mes). Se enlaza el **~80 %** de cada mes con el anterior: jun 79.7 %, jul 80.7 %, ago 80.4 %, **sep 81.0 %**.
- **Control:** la misma clave sin desplazar la antigüedad enlaza solo el 1.2 %.
- **Conclusión:** el ID cambia cada mes, pero los clientes son casi los mismos. El hallazgo 2 de `hallazgos.md` era incorrecto.

## Microtests

| Variante (pliegues con lag disponible: LOMO jun/jul/ago + adelante jul y ago) | Mezcla | Solo modelo |
|---|---|---|
| v1 | **0.01129** | 0.01120 |
| + `LAG1` (TARGET del mes anterior) + `ENLAZADO` | 0.01184 | 0.01216 |
| + deltas de 9 variables frente al mes anterior | 0.01139 | 0.01143 |

**La relación con el mes anterior no es estable**:

| Mes | P(T \| LAG1 = 0) | P(T \| LAG1 = 1) | Razón |
|---|---|---|---|
| junio | 0.159 | 0.314 | ×2 |
| julio | 0.250 | 0.476 | ×1.9 |
| agosto | 0.060 | 0.626 | **×10** |

Por eso el modelo con `LAG1` entrenado en meses anteriores falla. Los enlazados tienen una tasa del mes anterior más baja que los no enlazados: el enlace no es al azar.

## Decisión y propuestas para el revisor (cola 064–066)

- No usar `LAG1` ni las deltas en el modelo con este diseño.
- **064:** `LAG1` con interacción por mes, o entrenar solo con agosto, que es el par más reciente (como septiembre → octubre). No hay forma de validarlo hacia adelante. Riesgo alto.
- **065:** usar el panel para la presentación: estabilidad, rotación de clientes y transición entre perfiles.
- **066:** estimar el nivel de octubre con la mezcla de enlazados (`LAG1` de septiembre, media 0.132) y no enlazados. Con la relación de agosto da ~0.15, lejos del 0.200 del ranking. **No usar sin entender antes por qué agosto se comporta tan distinto.**
- Legalidad: solo usa datos de la competencia. Aun así, hay que confirmar que enlazar registros no choca con ninguna regla, y declararlo.
