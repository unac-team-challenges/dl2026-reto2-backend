# 011 · Trío de envíos finales que cubre nivel y contraste

- **Estado:** microtest OK → para el revisor y el humano (decisión de los 3 envíos finales)
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/nivel_contraste_abc.py [sd_gamma] [tau_max]` (~30 s, 1 hilo)

## Hipótesis

Kaggle puntúa la **mejor** de las finales elegidas (práctica estándar de Kaggle; **confirmarlo en la pestaña Rules de la competencia**). Si T y γ de octubre son inciertos, tres envíos que los cubran bajan el MAE privado esperado del mejor de los tres.

Modelo: p_k = T · f_k^γ (normalizada) · exp(η_k). Priors: γ ~ N(1, 0.10), según los γ medidos (ficha 009); τ ~ U(0, 0.08). Condicionado a los 2 MAE públicos observados. Candidatos: L × g(γ_env), con L entre 0.1875 y 0.215 y γ_env entre 0.85 y 1.10.

## Resultado

E[MAE privado del mejor de 3]. Control anti-optimismo: el trío se elige en la mitad A de los sorteos y se mide en la mitad B.

| Prior (sd γ, τ máx) | 3 × (0.200, γ 1) | Trío de nivel (0.1925 / 0.200 / 0.21) | Mejor trío nivel + contraste (medido en B) |
|---|---|---|---|
| 0.10, 0.08 (base) | 0.01148 | 0.01027 | **0.01011** — (0.200, 0.90) (0.195, 1.10) (0.205, 1.05) |
| 0.05, 0.08 | 0.01111 | 0.00994 | 0.00992 (solo nivel: 0.1925 / 0.200 / 0.2075) |
| 0.15, 0.08 | 0.01183 | 0.01057 | 0.01013 |
| 0.10, 0.04 | 0.00939 | 0.00840 | 0.00801 |

- El **trío de niveles** gana entre 0.0010 y 0.0013 en todos los priors. Es la mejora más grande y estable del proyecto hasta ahora: unas 10 veces cualquier ajuste de forma.
- Agregar el contraste suma entre 0 y 0.0004 más, según cuánto varíe γ.
- Un envío de sondeo de contraste (0.200, γ_env = 0.9) mejora el mejor envío **individual** en +0.0001 a +0.0006. No cambia mucho el trío.

## Decisión y propuesta

1. **Finales mínimos (robusto):** la forma de v1 con niveles **0.1925, 0.200 y 0.21**. Reemplaza el plan de `README.md` (0.200, 0.2025 y variante P3): ese plan, aproximado como (0.200, 0.2025, 0.205) en `nivel_abc.py`, da 0.0121 frente a 0.0103.
2. **Opcional (prior base):** (0.200, γ 0.90), (0.195, γ 1.10), (0.205, γ 1.05). Envío = L · f^γ / media ponderada (f^γ), con pesos = clientes de prueba por perfil.
3. Para el revisor: generar los CSV con `pipeline.py enviar … L` y, para γ ≠ 1, reescalar la forma (hace falta una opción nueva en `pipeline.py`). Pasar el validador.
4. **Riesgo:** el resultado depende de que Kaggle use la mejor de las finales elegidas. Si usara otra regla, conviene un solo nivel, 0.200.
