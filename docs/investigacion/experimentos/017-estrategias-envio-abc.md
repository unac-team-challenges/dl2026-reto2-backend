# 017 · Estrategias de envío desde el posterior ABC

- **Estado:** microtest OK (refuerza 011)
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/abc_estrategias.py`. Necesita `datos/cache/abc.npz`, que genera `nivel_contraste_abc.py`. La elección se hace en la mitad A de los sorteos y la medida en la mitad B.

## Resultado (E[MAE privado del mejor de los envíos], mitad B)

| Estrategia | E[MAE privado] |
|---|---|
| 3 × v1 a 0.200 | 0.01147 |
| S1: envío único Bayes-óptimo (mediana posterior por perfil) | 0.01147 (es v1 × 0.200 con un ajuste ≤ 0.8 %) |
| Trío de niveles 0.1925 / 0.200 / 0.21 (011) | 0.01026 |
| S3: trío por terciles de T | 0.01035 |
| S4: trío por terciles de γ | 0.01054 |
| **S2: trío por k-medianas (Lloyd en L1)** | **0.01008** |

## Decisión

- v1 a 0.200 ya es el mejor envío único según el modelo.
- Para los finales ganan los tríos que cubren T. El de k-medianas (S2) empata con el de nivel + contraste de 011 (0.01011).
- Las tasas del trío S2 quedan en `datos/cache/trio_kmedianas.npy`. Son la variante "sin rejilla" de 011.
