# 604 · Banco de 9 variables y manipulaciones de datos sobre 019: ninguna pasa la criba

- **Estado:** descartada (3 dic, 22:11 PET) · la cola de modelo queda cerrada
- **Autor (rol):** investigador (arnés y regla) · revisor (enmienda, corrida y lectura, R28)
- **Rama / PR:** `exp/34-banco604` · issue #34
- **Script:** `modelo/experimentos/banco604.py` (salidas en `datos/cache/b604_*` y `datos/cache/b604_criba.csv`)

## Hipótesis

Cambios al modelo de cliente que no estaban en las fichas 014, 240, 400, 018 ni 603: percentiles por mes, valores relativos al perfil, valores del mes anterior y trayectorias del panel, peso por cliente, un modelo por mes, quitar las variables inestables y **entrenamiento por fases** (`fases`: todos los meses y luego 100 árboles más solo con el mes más reciente).

## Regla

- Regla del investigador, fijada antes de correr (21:15; commit `4e6e2be` a las 21:16:53).
- **Enmienda del revisor**, commiteada antes de entrenar (`40bcd4e`, 22:06:56). En las variantes del panel, la regla ya no exige `lomo_may` ni `adel_jun` ≤ +0.0001: mayo no tiene mes anterior y septiembre sí (R26). Solo afloja la regla; no la endurece.
- **Criba (semilla 0 frente a 019 con la semilla 0):** pasa a 9 semillas si Δ5 ≤ −0.0001 (en las del panel, la media de `lomo_jun`, `lomo_ago` y `adel_ago_hueco`) y Δ julio ≤ +0.0002.

```bash
scripts/correr.sh revisor bash -c 'printf "%s\n" rank_mes rel_perfil lag_valores perfil_prev tray2 peso_cliente por_mes \
    sin_inestables fases | DL_HILOS=3 xargs -P 3 -I{} .venv/bin/python -u modelo/experimentos/banco604.py entrenar {} 0'
scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/banco604.py criba
```

## Resultado (Δ de `mae_nivel_real` frente a 019, semilla 0; negativo = mejor)

| Variante | lomo_may | lomo_jun | lomo_ago | adel_jun | adel_ago_hueco | julio | Criterio | ¿A 9 semillas? |
|---|---|---|---|---|---|---|---|---|
| `tray2` (panel) | +0.00023 | −0.00014 | 0.00000 | 0.00000 | 0.00000 | −0.00052 | −0.00005 | No |
| `rel_perfil` | +0.00026 | −0.00054 | +0.00040 | −0.00037 | +0.00047 | +0.00007 | +0.00004 | No |
| `sin_inestables` | −0.00002 | +0.00023 | +0.00003 | 0.00000 | +0.00003 | +0.00028 | +0.00005 | No |
| `por_mes` | +0.00011 | +0.00017 | +0.00020 | 0.00000 | +0.00025 | +0.00017 | +0.00015 | No |
| `fases` | +0.00032 | +0.00005 | +0.00068 | 0.00000 | +0.00070 | −0.00034 | +0.00035 | No |
| `rank_mes` | +0.00039 | +0.00025 | +0.00109 | +0.00006 | +0.00088 | +0.00051 | +0.00053 | No |
| `perfil_prev` (panel) | +0.00223 | −0.00096 | +0.00136 | 0.00000 | +0.00150 | +0.00064 | +0.00063 | No |
| `peso_cliente` (panel) | +0.00077 | −0.00082 | +0.00145 | 0.00000 | +0.00150 | +0.00197 | +0.00071 | No |
| `lag_valores` (panel) | +0.00315 | −0.00005 | +0.00140 | 0.00000 | +0.00152 | +0.00068 | +0.00096 | No |

Para comparar, en la misma criba: `mono` +0.00013 y `delta` +0.00078 (ficha 603).

## Lectura

1. **Ninguna pasa la criba**, ni con la regla enmendada. La mejor, `tray2`, queda a la mitad del umbral (−0.00005 frente a −0.0001).
2. **`tray2` es más débil de lo que parece.** Sus ceros exactos en `lomo_ago`, `adel_ago_hueco` y `adel_jun` no son un error: los modelos C y D se ajustan solo con mayo y junio, donde no hay mes m−2, así que sus variables quedan vacías y el modelo es idéntico a 019. Solo aprende de las filas de agosto. Su julio (−0.00052) es una sola cifra con una semilla.
3. **`fases` (entrenamiento por fases) empeora agosto en +0.0007.** Ajustarse más al mes reciente sobreajusta a su deriva. Es lo mismo que mostró la ficha 014 con los pesos por mes.
4. **Las variables del panel ganan en junio y pierden en el resto.** Es el mismo patrón que la 018 y la 603: la relación con el mes anterior cambia de un mes a otro.
5. **`sin_inestables` no cambia nada útil.** Las 5 variables que quita son distintas en cada modelo, una señal de que la inestabilidad medida es ruido.

## Decisión

- **Descartada. No se genera envío.** Nada tiene siquiera un «tal vez» local: subirla daría un público dentro del ruido de 06 (±0.0004, R25) y no cambiaría la terna.
- **Cola de modelo cerrada.** Con esto se midieron todas las propuestas que podían mover el score. Lo que queda es pitch (065, 364–365, 367) o mantenimiento después del cierre (345–352).
