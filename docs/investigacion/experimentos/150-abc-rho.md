# 150 · Modelo de octubre "ρ" (columna SOW_ENT = 100 % × κ) frente al contraste γ

- **Estado:** cerrado por el revisor (3 dic). El revisor ya subió los envíos 04 y 05 y midió un factor de Bayes γ frente a columna 100 de 1.06–1.08: con envíos no se separan. La corrida larga del ABC se detuvo; aquí queda solo lo medido.
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Script:** `modelo/experimentos/abc_rho.py`. El modo `calibrar` (segundos) genera `datos/cache/abc_rho.csv`. El ABC completo (modelos nulo, γ, κ, γκ y variantes, con números aleatorios comunes, estrategias de trío, VOI de sondas y cruce entre modelos) funciona, pero solo corrió como prueba de humo: `datos/cache/abc_rho_humo.csv`, unos 150 aceptados por modelo, **no concluyente**.

## Hipótesis

El contraste de octubre se parece más a un multiplicador κ de la columna 100 (R9.3) que a un exponente γ de toda la forma. Si es así, el prior de κ debe estar calibrado con los meses de validación, y el oráculo de κ debería valer al menos lo mismo que el de γ.

## Cómo se midió

- κ real de cada pliegue = ρ real / ρ implícito de la forma 019 (ρ = tasa de la columna 100 / tasa del resto, con pesos de clientes del mes objetivo).
- Oráculos con nivel real: el mejor γ (rejilla 0.70–1.30), el mejor κ (misma rejilla) y los dos juntos. Forma 019, 3 tríos de semillas. Es un oráculo dentro de la muestra: mide cuánto vale la palanca, no si se puede aprender.

## Resultado

| Pliegue | κ real (019) | MAE 019 | Oráculo γ | Oráculo κ | Oráculo γ+κ |
|---|---|---|---|---|---|
| lomo_may | 0.965 | 0.00456 | 0.00454 | **0.00439** | 0.00436 |
| lomo_jun | 1.130 | 0.00973 | 0.00810 | **0.00782** | 0.00776 |
| lomo_ago | 0.982 | 0.00530 | **0.00503** | 0.00507 | 0.00500 |
| adel_jun | 1.136 | 0.00984 | **0.00785** | 0.00801 | 0.00785 |
| adel_ago_hueco | 0.964 | 0.00655 | 0.00599 | **0.00585** | 0.00585 |

- El κ real tiene media 1.035 y desviación 0.085 en los 5 pliegues. Con un valor por mes distinto (mayo, junio, agosto) da media 1.025 y desviación 0.09. **El prior N(1, 0.08) está bien calibrado.** κ varía igual de los 3 tríos de semillas (±0.002).
- El oráculo de κ gana al de γ en 3 de 5 pliegues. Con los dos juntos casi no se gana más que con el mejor de los dos. Las dos palancas son casi intercambiables, lo que coincide con el factor de Bayes ≈ 1 del revisor.
- La prueba de humo del ABC no permite sacar conclusiones: su dispersión de Monte Carlo es mayor que las diferencias.

## Decisión

Cerrado por el revisor. γ y κ explican igual los MAE públicos y valen casi lo mismo como oráculo. Si se reabre, el script ya está listo:

```bash
OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/abc_rho.py 150 1 2 3
```

Esa corrida tarda unos 12 minutos por semilla con un hilo.
