# Cómo nos evalúan (rúbrica)

La evaluación tiene tres filtros. Solo el primero tiene criterio numérico publicado.

## Filtro 1: ranking privado de Kaggle (hasta vie 4 dic)

| Aspecto | Detalle |
|---|---|
| Métrica | **MAE** (error absoluto medio). Menor es mejor. |
| Cálculo | Por cada perfil evaluado: `|TASA_ESTIMADA − tasa real|`. Luego el promedio de esos errores. |
| Ejemplo oficial | Estimar 0.25 cuando la real es 0.20 da un error de 0.05 (5 puntos porcentuales) en ese perfil. |
| Ranking público | **6 perfiles** (30 %). Es el que se ve durante la competencia. |
| Ranking privado (final) | **14 perfiles** reservados (70 %). Se revela el vie 4 dic, 7:00 pm. |
| Quién pasa | Los **10 mejores del ranking privado** del Reto 2 que cumplan las bases. |

Fórmula:

```text
MAE = (1 / n) · Σ |tasa_estimada_p − tasa_real_p|     (n = 14 en el ranking privado)
```

Consecuencia práctica: con solo 6 perfiles en el ranking público, ese puntaje es muy ruidoso. Elegir los envíos finales por validación local, no solo por el ranking público.

## Filtro 2: semifinal técnica (sáb 5 dic)

- Una sala por reto, 3 jurados por sala.
- Antes, de 9:00 am a 3:00 pm, hay una fase de construcción con mentores.
- **Los criterios y pesos no están publicados.** El sitio dice que "se publicarán próximamente".

## Filtro 3: Gran Final (sáb 5 dic)

- 5 jurados + 1 jurado sorpresa.
- Presentación ejecutiva y preguntas.
- **Los criterios y pesos no están publicados.**

## Cómo prepararnos mientras no haya rúbrica

Esto es criterio del equipo, no una regla oficial. Se basa en el formato anunciado (semifinal "técnica", final "ejecutiva"):

| Fase | Qué conviene tener listo |
|---|---|
| Semifinal técnica | Código reproducible de punta a punta, validación temporal explicada, MAE local frente a MAE de Kaggle, decisiones de calibración. |
| Gran Final | Historia de negocio: qué perfiles llamar primero, cuántos clientes y por qué. Gráficos simples. Respuestas a preguntas sobre riesgo y uso responsable de datos. |

Actualizar este archivo en cuanto la organización publique la rúbrica.
