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

| Saerens, Latinne y Decaestecker (2002), "Adjusting the outputs of a classifier to new a priori probabilities" (EMQ) | <https://doi.org/10.1162/089976602753284446> | Ajustar probabilidades y estimar la prevalencia de un conjunto sin etiquetas | Sí: ficha 200 (200, 201, 207, 213–215, 220). No pasa |
| Forman (2008), "Quantifying counts and costs via classification" (ACC); Bella et al. (2010) (PACC) | <https://doi.org/10.1007/s10618-008-0097-y> | Cuantificación ajustada por la matriz de confusión | Sí: ficha 200 (206, 216, 217, 221). No pasa |
| González-Castro, Alaiz-Rodríguez y Alegre (2013), "Class distribution estimation based on the Hellinger distance" (HDy) | <https://doi.org/10.1016/j.ins.2012.05.028> | Prevalencia por mezcla de histogramas | Sí: ficha 200 (218). No ve julio |
| Fay y Herriot (1979); Gelman y Little (1997) (MRP) | <https://doi.org/10.1080/01621459.1979.10482505> | Estimación en áreas pequeñas: encogimiento y posestratificación | Sí: ficha 200 (203–205, 219). Solo 219 sirve para el nivel en meses normales |
| Zadrozny y Elkan (2002) (isotónica); Platt (1999) | <https://doi.org/10.1145/775047.775151> | Calibración de probabilidades | Sí: ficha 200 (208, 209). Equivalen a γ 0.93–0.94 (320) |
| Búsqueda de soluciones rivales (4 dic, 12:00): Kaggle `kernels list --competition`, web abierta y GitHub | <https://data-league-2026.web.app/> | No hay notebooks públicos de la competencia ni repositorios o posts con soluciones del reto 2. La página oficial solo trae requisitos y aliados | No aplica (nada que probar) |
| CatBoost (Prokhorenkova et al., 2018) y XGBoost (Chen y Guestrin, 2016) como familia alternativa a LightGBM | <https://arxiv.org/abs/1706.09516>, <https://arxiv.org/abs/1603.02754> | Boosting ordenado con categóricas nativas (CatBoost) y otro sesgo de árbol (XGBoost); diversidad para la mezcla de formas | Sí: banco 705 |
