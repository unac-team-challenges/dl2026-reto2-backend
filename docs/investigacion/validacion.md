# Protocolo de validación

Toda idea se mide así antes de entrar a la cola de revisión.

## Esquema

- **Objetivos:** mayo, junio y agosto. Cada uno se predice con los otros 3 meses. Julio solo es fuente, nunca objetivo (es atípico).
- **Métrica:** MAE sobre los 20 perfiles, igual que Kaggle.
- **Dos números por idea:**

| Número | Qué mide | Cuándo manda |
|---|---|---|
| `mae_nivel_real` | Calidad de la **forma**: se usa el nivel real del mes | **Manda ahora**, porque el nivel de octubre ya está fijado (~0.200) |
| `mae` | Forma + regla de nivel local | Solo para ideas sobre el nivel |

- Comando: `scripts/correr.sh <rol> .venv/bin/python modelo/pipeline.py validar`.

## Umbrales

| Diferencia promedio contra v1 | Decisión |
|---|---|
| Mejora de más de 0.002 y mismo signo en los 3 meses | Pasa a la cola de revisión |
| Mejora de 0.0005 a 0.002 | Solo como candidata a mezcla o a envío final de cobertura |
| Menos de 0.0005, o signo distinto entre meses | Ruido: se descarta |

El ruido entre semillas y entre meses es de ±0.002.

**Límite (ficha 009, 2 dic):** v1 está a ~0.0013 del piso de ruido, así que ningún ajuste de forma puede mejorar 0.002. Para la forma se usa el **bootstrap pareado** de `modelo/experimentos/microtests_forma.py`: Δ contra v1 con IC 90 % y P(mejor). Para pasar a revisión, el IC 90 % no debe cruzar 0 y el mismo signo debe darse en los 3 meses. Las decisiones de nivel y de envíos finales se miden con el ABC de las fichas 010 y 011. Con 6 perfiles, el ranking público no distingue diferencias de forma menores a ~0.002.

## Referencias actuales (v1, forma = 0.5 LightGBM + 0.5 histórica)

| | Mayo | Junio | Agosto | Promedio |
|---|---|---|---|---|
| `mae_nivel_real` | 0.0049 | 0.0105 | 0.0061 | **0.0072** |
| `mae` (nivel = media sin julio) | 0.0083 | 0.0124 | 0.0130 | 0.0112 |
| Línea base (tasa histórica) | 0.0409 | 0.0422 | 0.0251 | 0.0361 |

Piso de ruido: 0.0058.
