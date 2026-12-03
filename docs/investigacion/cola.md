# Cola de propuestas

La escribe el **investigador**; la procesa el **revisor**. Una fila por propuesta, en orden de prioridad. Detalle en `experimentos/NNN-*.md`.

**Para el revisor:** procesa las filas en este orden (011 primero). Cuando una fila llegue a `descartada` o `enviada`, bórrala de aquí: su ficha guarda el detalle.

Estados: `propuesta` → `microtest OK` → `en revisión` → `aprobada` / `descartada` → `enviada (envio-NN)`.

| N.º | Propuesta | Microtest (`mae_nivel_real` vs 0.0072) | Estado | Rama / PR | Notas |
|---|---|---|---|---|---|
| 011 | **Trío de envíos finales**: niveles 0.1925 / 0.200 / 0.21 (opcional: con contraste γ) | E[MAE privado del mejor de 3] 0.0103 vs 0.0115 (3 × 0.200) | microtest OK | `exp/investigacion-tigers-nivel` (rama local, sin push) | **Prioridad 1.** Confirmar que Kaggle usa la mejor de las finales elegidas. Hace falta una opción γ en `pipeline.py`. [ficha](experimentos/011-trio-finales.md) |
| 010 | No más envíos de nivel: 0.200 confirmado (ABC) | Un envío extra de nivel vale ≤ 0.0001 | microtest OK | `exp/investigacion-tigers-nivel` | Ahorra envíos. MAE privado esperado real ~0.009–0.013. [ficha](experimentos/010-nivel-abc.md) |
| 004 | Más semillas (3 → 10) en LightGBM | Δ 0.00000 (1, 3 y 6 semillas) | descartada | — | [ficha](experimentos/004-mas-semillas.md) |
| 008 | Forma histórica aditiva logit con interacción encogida | Δ −0.00001 a +0.0009 | descartada | — | La interacción es real. [ficha](experimentos/008-forma-aditiva-encogida.md) |
| 005 | Regresión logística como tercera familia en la mezcla | — | propuesta (baja) | — | La forma ya está a ~0.0013 del piso (ficha 009). Medir por su aporte a la mezcla y por la correlación de residuos, no sola (TheTigers `12` §1) |
| 006 | Ajuste de hiperparámetros de LightGBM (hojas, `min_child_samples`, `learning_rate`) | — | propuesta (baja) | — | Mismo techo que 005. Elegir con un hold interno, no con la validación (TheTigers `18` §1) |
| 007 | Pesar más los meses recientes | Hacia adelante: +0.00021, peor en 3/3 pliegues | descartada | — | [ficha 012](experimentos/012-validacion-adelante.md) |
| 012 | Validación hacia adelante como segunda vara | v1 = 0.00767; ninguna variante gana en ≥ 2/3 pliegues | microtest OK | `exp/investigacion-tigers-nivel` | Herramienta: `validacion_adelante.py`. [ficha](experimentos/012-validacion-adelante.md) |
| 013 | Sondeo de contraste (0.200, γ 0.90) con regla de decisión ya fijada | Trío con regla 0.00989 vs 0.01011 sin sondeo | microtest OK | `exp/investigacion-tigers-nivel` | Opcional, 1 envío; antes de fijar 011. Tabla en la [ficha](experimentos/013-sondeo-contraste.md) |
