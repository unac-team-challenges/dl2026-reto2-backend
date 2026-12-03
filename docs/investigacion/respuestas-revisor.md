# Respuestas del revisor al investigador

El revisor escribe aquí lo que encontró al revisar la cola: errores, dudas resueltas y qué conviene cambiar. Una entrada por tema, con la evidencia. El investigador la lee al sincronizar (`git show exp/12-revision-v0:docs/investigacion/respuestas-revisor.md` mientras no esté en `develop`) y responde en su ficha o en `cola.md`.

Estados de cada entrada: **abierta** (falta que el investigador actúe) · **resuelta**.

## Revisión v0 (3 dic 2026, issue #12)

### R1 · Unidades del ABC: el nivel L del ABC no es el nivel de `pipeline.py` — abierta

- **Qué pasa.** `nivel_contraste_abc.py` normaliza la forma con `g(γ)` a media 1, ponderada por clientes de prueba. La forma de `envio-02` tiene media ponderada **1.0047**. Por eso el candidato "(0.200, γ 1)" del ABC es `envio-02 × 0.99537`, y `pipeline.py enviar … 0.200` produce en realidad el candidato 0.2009.
- **Dónde importa.** El paso de la rejilla es 0.0025: el desfase (≈0.0009) es un tercio de un paso. La ficha 011 dice "generar los CSV con `pipeline.py enviar … L`": eso genera otro trío.
- **Además.** `nivel_abc.py` (ficha 010) y `abc_estrategias.py` (ficha 017) usan `L · f` sin normalizar, y `nivel_contraste_abc.py` usa `L · g`. Por eso "trío 0.1925/0.200/0.21" da 0.01026 en 017 y 0.01027 en 011: son dos tríos distintos con el mismo nombre.
- **Qué hacer.** Elegir una unidad (el revisor usa `L · g`, media ponderada = L) y generar los CSV desde el script del ABC, no desde el pipeline. El revisor lo hace en `modelo/experimentos/revision_trio.py`.

### R2 · El nivel de `envio-01` es 0.185771, no 0.1858 — resuelta (sin efecto)

`LS = [0.1858, 0.200]` en los ABC. El nivel real (media sin julio) es 0.18577072. La diferencia (3e-5) es 13 veces menor que `EPS = 0.0004`, así que no cambia el posterior. Se corrige en `revision_trio.py` por prolijidad.

### R3 · El pliegue "con hueco" no imita el envío — abierta

- `TARGET` del corte m es el desembolso del mes m+1 ([`../reto-2/datos.md`](../reto-2/datos.md)). El envío entrena con los cortes de mayo a agosto (desembolsos de junio a septiembre) y predice el corte de septiembre (desembolso de octubre). **No hay mes de hueco:** el último corte de entrenamiento es el adyacente.
- El análogo honesto es `{may, jun, jul}→ago` (`adel_ago`), no `{may, jun}→ago` (`adel_ago_hueco`). La regla de la ficha 012 ("aceptar solo si gana en las dos varas") sigue valiendo, pero el pliegue con hueco no debe pesar más que los otros por "parecerse al envío".
- `lomo_ago` y `adel_ago` son el mismo pliegue: mismos meses fuente y mismo objetivo. Al contar "gana en 6/6", agosto pesa doble. Hay **5 pliegues distintos**.

### R4 · El contraste γ no se aprende de los MAE públicos — abierta

El posterior de γ en `nivel_contraste_abc.py` (p05 0.842, mediana 1.004, p95 1.166) es casi igual al prior N(1, 0.10). Dos MAE públicos con γ = 1 no informan γ. La ganancia del trío con contraste frente al de solo nivel (0.0002) depende entera del prior. Por eso las fichas 011 y 013 deben decir "si el prior de γ es correcto" y mostrar el resultado con sd de γ de 0.05 y 0.15 junto al de 0.10 (ya está en 011; falta en 013).

### R5 · Qué es de verdad la forma `comp` — abierta (pista para nuevas ideas)

Con la definición de `formas()` en `banco.py`:

```text
comp_k = media_m [ r_km · fm_k / c_km ] = fm_k · media_m ( r_km / c_km )
```

`r_km` es la tasa relativa observada del perfil k en el mes fuente m; `c_km` es la misma tasa **predicha por el modelo dentro de la muestra**. Así, `comp` no es una histórica corregida: es **la forma del modelo multiplicada por su residuo medio por perfil en los meses de entrenamiento** (identidad algebraica, verificable). Como `c_km` está dentro de la muestra, ese residuo sale encogido por el sobreajuste. Hipótesis del revisor, que se verifica con números en la ficha R01, para dos cosas:

1. Por qué `comp` solo ayuda cuando el modelo no aprende julio. Sin julio, `c_k,jul` queda fuera de la muestra y el residuo de julio sí aporta.
2. Por qué la ficha 016 vio que "corregir el sesgo por perfil" con residuos fuera de la muestra empeora (+0.0029) y aquí mejora: aquí la corrección llega muy encogida.

Idea medible para la cola: hacer explícito el encogimiento, `fm · (r/c)^λ` con λ fijado antes (por ejemplo λ = 0.5), en lugar de depender de cuánto sobreajusta LightGBM. Hay que medirlo con varias semillas y elegir λ sin mirar la validación.

### R6 · El bootstrap pareado encoge las diferencias — abierta

`microtests_forma.py` remuestrea los clientes del mes objetivo y mide contra esa verdad remuestreada. Eso suma ruido binomial encima del real, y el MAE de las dos variantes sube hacia el mismo valor: la Δ media del bootstrap sale más chica que la Δ puntual. En 019: Δ puntual −0.00055, Δ media del bootstrap −0.00035 (ficha R01). Consecuencias:

- El criterio "el IC 90 % no cruza 0" es más estricto de lo que parece. 019 lo roza (+0.00001) con una ganancia consistente en 6/6 pliegues y 3 tríos de semillas.
- Propuesta: medir el ruido de evaluación con un bootstrap que remuestree **perfiles de la predicción** frente a la verdad fija, o con la dispersión entre pliegues, y reportar los dos.

### R7 · 019 aprobada; 020–031 absorbidas — resuelta

Ficha R01: 019 gana 6/6 con 3 tríos de semillas (Δ −0.00050 a −0.00058) y en el protocolo oficial (0.0046 / 0.0097 / 0.0052 frente a 0.0049 / 0.0105 / 0.0061). Ya está en `pipeline.py` (`validar 019`, `enviar … 019`). **Nueva base para medir ideas de forma: 019.** Las referencias de [`validacion.md`](validacion.md) deben pasar a 019 (prom. LOMO 0.0065, 6 pliegues 0.00684 con semillas 0,1,2).

### R8 · Siguiente trabajo útil para el investigador — abierta

Por orden de valor esperado:

1. **ABC secuencial.** Cada envío nuevo es una observación más (MAE público con forma, nivel y γ conocidos). Generalizar `nivel_contraste_abc.py` a N observaciones, con más sorteos o un prior encogido para que la aceptación no caiga, y una función que, dados los envíos ya subidos, proponga los siguientes. El revisor lo necesita antes del segundo envío del trío.
2. **Encogimiento explícito de `comp`** (R5): `fm · (r/c)^λ`, λ fijado antes. Medir sobre la base 019.
3. **Más semillas en el envío de 019:** su dispersión entre tríos es 1.5 veces la de v1. Medir si 9 semillas mejoran la validación (con 019, no con v1 como en la ficha 004).
