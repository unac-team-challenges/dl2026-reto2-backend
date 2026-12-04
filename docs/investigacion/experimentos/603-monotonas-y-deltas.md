# 603 · Restricciones monótonas (fila 305) y variables de cambio del panel (fila 307) sobre 019

- **Estado:** descartada (ninguna cumple la regla fijada antes)
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/investigacion-score-noche`
- **Script:** `modelo/experimentos/reentrenar603.py` (salidas en `datos/cache/reent603_*.npz`, `reent603.csv` y `reent603_medir.log`)

## Hipótesis

Las dos ideas del catálogo 300 que cambian el modelo de cliente y nunca se corrieron (quedaron "sin correr" en R18):

- **`mono` (305):** LightGBM monótono en `AVANCE_CUO_TOT` y `SOW_ENT`. El signo se toma de la correlación en los meses de ajuste de cada modelo: salió +1 y −1 en los 5. Regulariza la forma dentro del perfil.
- **`delta` (307):** variables de cambio m−1 → m del mismo cliente, con el enlace de la ficha 018: Δ `SALDO_VIGENTE`, Δ `SALCAP_TOT_RCC`, Δ `NROENT_TOT_RCC`, Δ `SOW_ENT`, Δ `NRO_DESEMBOLSOS_ENT_ULT60M`, Δ `NROENT_DIR_CONSUMO_RCC_3M` y `ENLAZADO`. Quien busca crédito cambia antes de desembolsar. Enlace: 79.7 / 80.7 / 80.4 % (jun / jul / ago), igual que la 018.

## Cómo se midió

- Los mismos 5 modelos (A–E) y semillas 0–8 de la ficha 200. Forma 019 con las p nuevas. Los 6 pliegues de la ficha 400 y julio como prueba limpia.
- **Control:** sin cambios, la semilla 0 reproduce las probabilidades de la ficha 200 en los 5 modelos (máx |Δp| = 0).
- **Regla en el docstring antes de correr** (21:11, hora de `date`; commit `a4ac608`):
  - `mono`: R11 (Δ5 ≤ −0.0003, gana ≥ 5 de 6 en cada trío, Δ julio ≤ 0).
  - `delta`: media de {`lomo_jun`, `lomo_ago`, `adel_ago_hueco`} ≤ −0.0003, gana los 3 en cada trío, Δ julio ≤ 0, y `lomo_may` y `adel_jun` sin empeorar más de +0.0001 (mayo no tiene deltas).

```bash
scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py entrenar control 0
scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py entrenar mono
scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py entrenar delta
scripts/correr.sh investigador .venv/bin/python -u modelo/experimentos/reentrenar603.py medir
```

## Resultado (Δ de `mae_nivel_real` frente a 019, 9 semillas; negativo = mejor)

| Brazo | lomo_may | lomo_jun | lomo_ago | adel_jun | adel_ago_hueco | julio | Regla |
|---|---|---|---|---|---|---|---|
| `mono` | +0.00004 | +0.00036 | −0.00022 | +0.00037 | −0.00029 | −0.00008 | Δ5 +0.00005; gana 4 / 4 / 3 de 6 por trío → **no pasa** |
| `delta` | +0.00295 | −0.00021 | +0.00123 | 0.00000 | +0.00142 | +0.00016 | Δ3 +0.00081; gana 1 de 3 en cada trío → **no pasa** |

## Decisión y por qué

- **`mono`: descartada.** Mejora agosto y julio en los 3 tríos, pero empeora junio también en los 3. Ese patrón (gana en meses de γ ≥ 1, pierde en junio, γ 0.87) se parece al de subir el contraste, que la terna ya cubre; no se midió el γ de la forma `mono`. No llega ni a candidata a mezcla (Δ5 > −0.0001).
- **`delta`: descartada.** Empeora 4 de 6 pliegues. Las deltas del panel no generalizan entre meses, como pasaba con `LAG1` en la ficha 018: la relación con el mes anterior cambia de un mes a otro.
