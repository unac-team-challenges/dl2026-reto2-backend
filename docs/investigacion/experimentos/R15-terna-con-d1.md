# R15 · ¿Cambiar un final por D1 (envío 11)? Terna bajo octubres «tipo 019» y «tipo D1»

- **Estado:** en curso
- **Autor (rol):** revisor · **Fecha:** 2026-12-04
- **Scripts:** `modelo/experimentos/revision_d1_bf.py` (ABC) y `revision_terna_d1.py` (ternas)

## Antecedente

ABC con 11 observaciones públicas (R13): factor de Bayes D1/019 = 39/34 = **1.15**. Con las 12 observaciones (36 sorteos), la terna 03 + 04 + 05 es la mejor si octubre es tipo 019 (0.00879) pero queda 31.ª de 56 si es tipo D1 (0.01124). 04 + 05 + 11 da 0.00891 / 0.01036. Punto de equilibrio: P(tipo D1) ≈ 0.12. Muy pocos sorteos para decidir.

## Regla fijada antes del ABC grande (vie 04 dic 2026 13:35:04 -05, hora de `date`)

ABC con las 12 observaciones, EPS 0.0005, verdades 019 y D1, 6 semillas cada una (lotes 900). Para cada terna candidata se calcula E[mejor de 3] bajo cada verdad, en las mitades A y B.

Se propone al humano **cambiar los finales** por la terna T* solo si se cumplen todas estas condiciones:

1. Al menos **100 sorteos por verdad**.
2. Bajo verdad 019, T* pierde **≤ 0.0002** frente a 03 + 04 + 05, en A y en B.
3. Bajo verdad D1, T* gana **≥ 0.0004**, en A y en B.
4. El punto de equilibrio p* (la P(tipo D1) que iguala las dos ternas) es **≤ 0.25**.

T* es la terna que minimiza el máximo arrepentimiento entre las dos verdades, elegida en A. Si no se cumplen las 4 condiciones, los finales no cambian.
