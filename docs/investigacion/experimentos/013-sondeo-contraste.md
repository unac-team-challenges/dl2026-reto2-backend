# 013 · Sondeo de contraste con regla de decisión fijada antes

- **Estado:** microtest OK → para el revisor (cuesta 1 envío; es opcional)
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/nivel_contraste_abc.py` (sección final)

## Qué es

Un envío con la forma de v1 llevada a contraste γ_env = 0.90 y nivel 0.200: tasa = 0.200 · f^0.9 / media ponderada(f^0.9), con pesos = clientes de prueba por perfil. Su MAE público dice si octubre comprime la forma (como junio) o la estira (como julio). Con eso se elige el trío final.

La cota triangular |ΔMAE público| ≤ 0.0079 está por encima de 0.001: el envío es informativo.

## Regla de decisión (fijada antes de subir)

El trío se elige en la mitad A de los sorteos y se mide en la mitad B. Cada par es (nivel, γ_env).

| MAE público del sondeo | γ probable | Trío final | E[MAE privado] |
|---|---|---|---|
| < 0.0077 | 0.90 | (0.205, 0.85) (0.1975, 0.90) (0.205, 1.00) | 0.0092 |
| 0.0077–0.0092 | 0.96 | (0.1975, 1.05) (0.1975, 0.90) (0.2075, 0.95) | 0.0098 |
| 0.0092–0.0105 | 1.01 | (0.1975, 1.10) (0.205, 1.00) (0.195, 0.95) | 0.0104 |
| 0.0105–0.0119 | 1.05 | (0.200, 1.00) (0.205, 1.10) (0.1925, 1.05) | 0.0101 |
| > 0.0119 | 1.09 | (0.200, 1.10) (0.2075, 1.10) (0.1925, 1.10) | 0.0099 |

Con sondeo y regla, E[MAE privado] = **0.00989**. Sin sondeo, con el trío fijo de 011, es 0.01011. Ganancia: +0.0002.

## Decisión

Opcional: la ganancia es pequeña, pero cuesta un solo envío de los ~18 que quedan.

- **Requisito:** confirmar que la competencia no prohíbe sondear el ranking. Aquí se envía un modelo completo, no se sondea perfil por perfil.
- **Si no se hace:** usar el trío de 011.
- Los tríos de la tabla vienen de un ABC con priors supuestos (ficha 011). Son sensibles al prior de γ, pero ninguno es peor que el trío de solo nivel.
