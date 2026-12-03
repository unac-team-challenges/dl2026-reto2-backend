# Fuentes externas (papers, proyectos, competencias parecidas)

La llena el investigador. Una fila por fuente, con lo que se puede aprovechar.

**Reglas:**
- Se pueden usar **métodos e ideas** de fuentes públicas.
- **Datos externos en el modelo: no**, mientras la organización no confirme que están permitidos. Las bases y Kaggle no lo dicen.
- Nunca enviar datos ni código del repo a servicios externos. A context7 solo se manda la librería, la versión y una pregunta genérica.

| Fuente | Enlace | Qué aporta | ¿Se probó? |
|---|---|---|---|
| Proyecto TheTigers (equipo, otro reto) | `~/TheTigers/investigacion/16_guia_modelos_para_otros_proyectos.md` | Validación temporal, mezcla de familias, promedio de semillas, medir el ruido | Sí: base de v1 |
| TheTigers: micro-pruebas, curva de semillas, bootstrap pareado, trampas | `~/TheTigers/investigacion/11`, `12`, `18`, `19`, `22` | Bootstrap pareado y regla doble de aceptación; curva de semillas saturada; recencia sin pesos adversariales; medir una familia por su aporte a la mezcla | Sí: 004 y 008 (descartadas); el método está en `microtests_forma.py` |
| TheTigers: envíos diagnósticos, sondeo del LB, validación con hueco | `~/TheTigers/investigacion/30`, `33`, `34`, `agentes/A3`; `borrador/bench/analisis_lb/` | Fijar la regla de decisión antes de enviar; cota triangular \|ΔMAE\| ≤ media de los 6 mayores \|A−B\|; elegir en A y medir en B; encoger las correcciones de nivel | Sí: 010 y 011. Pendiente: 012 y 013 |
| Práctica de Kaggle: la puntuación final es la mejor de las finales elegidas | <https://campus.datacamp.com/courses/winning-a-kaggle-competition-in-python/modeling?ex=12>, <https://community.drivendata.org/t/setting-final-submissions/5150> | Justifica cubrir el nivel con 3 finales distintas (011). **Confirmar en la pestaña Rules de la competencia** | Supuesto de 011 |
| Sondeo del LB: permitido según cada competencia | <https://towardsdatascience.com/how-to-lb-probe-on-kaggle-c0aa21458bfe>, <https://ar5iv.labs.arxiv.org/html/1707.01825> | Algunas competencias lo prohíben. Aquí solo se proponen envíos de modelo completos (nivel o contraste), no sondeos fila por fila | Advertencia para 013 |

