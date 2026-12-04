# R11 · Terna optimizada perfil por perfil sobre los octubres simulados del ABC

- **Estado:** cerrada · no pasa (sobreajuste); los finales no cambian y no se sube nada
- **Autor (rol):** revisor, a pedido del humano («cambios grandes a nivel máquina») · **Fecha:** 2026-12-04
- **Script:** `modelo/experimentos/revision_terna_libre.py`

## Idea

Kaggle toma la mejor de las 3 finales. Hasta hoy, las finales se eligieron sobre una rejilla de nivel × γ con la forma 019 (R03). Aquí cada una de las 3 finales puede mover sus 20 tasas por separado, para minimizar E[min_k MAE privado_k] sobre los octubres simulados del posterior: R25 (9 observaciones) filtrado además por el envío 10 (0.008768 ± EPS).

## Regla fijada antes de correr (vie 04 dic 2026 12:53:26 -05, hora de `date`)

1. Los sorteos se parten en A y B (pares e impares). Se optimiza por descenso por coordenadas (rejilla de ±0.02 en pasos de 0.0005), partiendo de 03 + 04 + 05, **solo con A**, y se mide en B. Después, al revés: se optimiza con B y se mide en A.
2. **Cambia los finales** solo si la terna libre gana ≥ **0.0001** frente a 03 + 04 + 05 **en las dos mitades de validación** (A→B y B→A). Entonces se sube la terna optimizada con todos los sorteos (3 envíos) y se proponen como finales.
3. Si gana en una mitad sola o menos de 0.0001, no se sube nada.

## Resultado

Posterior: 1 098 sorteos; 1 097 son compatibles con el envío 10. Comando: `scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_terna_libre.py`.

| Dirección | Ajuste (03+04+05 → libre) | Validación (03+04+05 → libre) | Ganancia en validación | Máx \|Δ\| por tasa |
|---|---|---|---|---|
| A→B | 0.01044 → 0.01022 | 0.01034 → 0.01035 | **−0.00002** | 0.0075 |
| B→A | 0.01034 → 0.01022 | 0.01044 → 0.01040 | **+0.00003** | 0.0060 |

## Lectura

- Con 60 grados de libertad, la terna libre baja 0.0001–0.0002 en la mitad de ajuste, pero en la otra mitad la ganancia es ruido (−0.00002 / +0.00003). Es sobreajuste a los octubres simulados.
- La rejilla nivel × γ de R03 ya captura lo que el posterior sabe de octubre. Lo demás es la deriva de cada perfil, que el ranking no informa (R24).
- **Regla 3:** no cambian los finales y no se genera envío.
