# R05 · ¿Un envío nuevo con otra forma mejora la terna? ¿Qué dice la tabla pública?

- **Estado:** decisión (3 dic, 20:52 PET; hora corregida en R22, decía 21:30) · la terna 03 + 04 + 05 queda cerrada; no se suben más envíos para el modelo
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/19-revision-r21` · issue #19
- **Script:** `modelo/experimentos/revision_cartera.py` (segundos; lee las cachés del ABC de R03 y de la ficha 600)

## Preguntas

1. R03 probó reemplazar un final por un envío nuevo, pero solo con la forma 019 (ganancia ≤ 0.00002). La ficha 600 mostró que el ranking no distingue v1 de 019. ¿Diversificar la **forma** dentro de la terna baja la mejor de 3? Desde las 7:00 pm hay 10 envíos nuevos (día UTC 4 dic): si sirven, este es el momento.
2. ¿Qué dice la tabla pública de Kaggle sobre la clasificación y sobre el puntaje del 1.º?

## Cómo se midió

- **Sorteos:** los 5 883 aceptados del ABC de R03 con la verdad centrada en 019, v1 y mezcla (6 semillas cada una), juntados como en la ficha 600. Cada sorteo vale lo mismo, que equivale a pesar cada verdad por su factor de Bayes.
- **Candidatos:** 210 envíos L · g(f, γ), con f ∈ {019, v1, mezcla}, L de 0.1900 a 0.2125 (paso 0.0025) y γ de 0.85 a 1.15 (paso 0.05). Control: el candidato (019, 0.200, γ 0.90) coincide con `envio-03` (máx |Δ| 4.8e-07, redondeo a 6 decimales).
- **Carteras:** todas las ternas posibles con los 5 envíos subidos y los 40 candidatos preseleccionados en A. Se elige en la mitad A de los sorteos y se mide en la B.
- **Regla fijada en el docstring antes de correr:** se proponen envíos nuevos solo si la mejor cartera gana ≥ 0.0001 en B, con un error estándar pareado menor que la mitad de la ganancia, y sin perder con ninguna de las 3 verdades.

```bash
scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_cartera.py
```

## Resultado 1: la cartera

| | E[MAE privado del mejor], mitad B |
|---|---|
| Terna 03 + 04 + 05 | 0.01030 |
| Mejor cartera (elegida en A): mezcla (0.1975, γ 0.90) + mezcla (0.2075, γ 1.00) + mezcla (0.1975, γ 1.05), los 3 nuevos | 0.01021 |
| Ganancia | **+0.00009 ± 0.00001** |

Ganancia por verdad (mitad B): 019 +0.00002 · v1 +0.00016 · mezcla +0.00011.

**No cumple la regla** (0.00009 < 0.0001). Y la ganancia viene casi toda de suponer que octubre se parece a v1 o a la mezcla: con la verdad centrada en 019 es +0.00002. Esa suposición pesa aquí un tercio por verdad, pero la validación local en los 4 meses prefiere 019 (`mae_nivel_real` 0.0065 frente a 0.0072 de v1). Con un peso realista, la ganancia es menor todavía. Las 8 mejores carteras dan entre +0.00008 y +0.00010: no hay una opción clara, solo ruido alrededor de un 1 % del MAE.

## Resultado 2: la tabla pública (descargada el 3 dic, 20:50 PET)

| Puesto | Equipo | MAE público | Envíos |
|---|---|---|---|
| 1 | DANNY ITHALO | 0.007587 | 10 |
| 2 | JAHMStat | 0.008273 | 10 |
| 3 | Las 4 Sigmas | 0.008451 | 4 |
| 4 | Navi | 0.008744 | 7 |
| **5** | **TheTigers (nosotros)** | **0.008941** | 5 |
| 6 | César Fabrizio Salas Molina | 0.009407 | 8 |
| 7 | SELECT * FROM MVPs | 0.010948 | 7 |
| 8 | AbelRodriguez2801 | 0.013132 | 1 |

1. **Solo hay 8 equipos con envíos, y pasan los 10 mejores del privado** que cumplan las bases. Hoy clasificamos a la semifinal con cualquier puntaje, salvo que entren al menos 3 equipos nuevos antes del cierre (vie 6:00 pm) y nos superen en el privado. Lo que nos puede dejar fuera es **no cumplir las bases** (código en `main`, 3 finales marcados), no el MAE.
2. **El 1.º (0.007587) está en el 9 % más optimista** de lo que nuestra forma lograría en el público si afináramos nivel y γ a la perfección con el ranking (forma 019: mediana 0.00830, p05 0.00743; forma v1: P = 0.06). Hay dos lecturas posibles: tiene una forma mejor en esos 6 perfiles, o usó sus 10 envíos para sondear perfiles públicos. El ranking no permite distinguirlas, y R04 ya mostró que sondear perfiles no mejora el privado. El privado lo dirá el vie a las 7:00 pm.

## Decisión y por qué

- **La terna 03 + 04 + 05 queda cerrada.** La mejor cartera con formas nuevas no cumple la regla fijada antes, y su ganancia depende de una suposición que la validación local no apoya.
- **No se suben más envíos para el modelo.** Los 10 del día UTC 4 dic quedan sin usar, y eso no cuesta nada.
- **Ficha 600 aprobada** (control bit a bit, regla cumplida). Las cifras de 4 meses de la ficha 500 las reprodujo el revisor al dígito; ya están en el guion.
- **El tiempo restante va a cumplir las bases y al sábado:** código de los finales en `main` (ya está: `release: v1.0.0`), marcar 03 + 04 + 05 en Kaggle antes del vie 5:00 pm, MVP (366) y plan del sábado (370–371).
- **Para el humano:** si no se marcan finales, Kaggle suele elegir por puntaje público y tomaría `envio-02`, que rinde peor como terna (R03). Hay que marcarlos a mano.
