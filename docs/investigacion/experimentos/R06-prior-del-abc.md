# R06 · ¿La terna 03 + 04 + 05 depende del prior del ABC?

- **Estado:** decisión (3 dic, 21:07 PET) · la terna no cambia; la predicción del privado se amplía hacia arriba
- **Autor (rol):** revisor · **Fecha:** 2026-12-03
- **Rama / PR:** `exp/21-revision-r22` · issue #21
- **Script:** `modelo/experimentos/revision_prior.py` (12 procesos de 1 hilo, ~7 min con la CPU compartida; luego `--juntar`). Cachés: `datos/cache/rev_prior_{tau15,ancho}_{1..6}.npz`

## Duda

En R03, el posterior de τ (la deriva propia de cada perfil en octubre) fue p05 / mediana / p95 = 0.008 / 0.043 / 0.075, con prior U(0, 0.08). El prior solo da 0.004 / 0.040 / 0.076: **el ranking público casi no informó τ**, y su p95 toca el tope. La terna y la predicción del privado podían depender de un supuesto que nadie midió.

## Cómo se midió

- Es el ABC de R03: verdad centrada en 019, las mismas 5 observaciones, el mismo EPS y las semillas 1001–1006. Solo cambia el prior.

| Escenario | τ | γ |
|---|---|---|
| base (R03, cachés sin recalcular) | U(0, 0.08) | N(1, 0.10) |
| `tau15` | U(0, 0.15) | N(1, 0.10) |
| `ancho` | U(0, 0.15) | N(1, 0.15) |

- **Regla fijada en el docstring antes de correr:**
  1. Si el p95 de τ en `tau15` es < 0.12, los datos acotan τ por arriba.
  2. La terna se mantiene si en cada escenario queda a ≤ 0.0001 (mitad B) de la mejor terna elegida en A.
  3. Si no, se usa la terna de menor arrepentimiento máximo entre escenarios.

```bash
scripts/correr.sh revisor bash -c 'for e in tau15 ancho; do for s in 1 2 3 4 5 6; do
    .venv/bin/python -u modelo/experimentos/revision_prior.py --guardar $e $s & done; done; wait'
scripts/correr.sh revisor .venv/bin/python -u modelo/experimentos/revision_prior.py --juntar
```

## Resultado

| Escenario | Aceptados | T p05 / med / p95 | τ p05 / med / p95 | Mejor terna (A) | B de 03 + 04 + 05 | 2.ª terna (B) |
|---|---|---|---|---|---|---|
| base | 2 069 | 0.1925 / 0.2008 / 0.2094 | 0.008 / 0.043 / 0.075 | **03 + 04 + 05** | 0.01025 | 02 + 04 + 05: 0.01040 |
| `tau15` | 1 363 | 0.1911 / 0.2006 / 0.2115 | 0.010 / 0.051 / 0.119 | **03 + 04 + 05** | 0.01236 | 01 + 03 + 05: 0.01245 |
| `ancho` | 1 209 | 0.1892 / 0.2009 / 0.2125 | 0.009 / 0.053 / 0.121 | **03 + 04 + 05** | 0.01273 | 01 + 03 + 05: 0.01283 |

**Arrepentimiento máximo** entre los 3 escenarios: 03 + 04 + 05 = 0 (es la mejor en los 3). La siguiente, 01 + 04 + 05, queda en 0.00019.

MAE privado de la terna (la mejor de las 3), según el prior:

| Escenario | p05 | p25 | Mediana | p75 | p95 | Media |
|---|---|---|---|---|---|---|
| base (predicción registrada) | 0.0056 | 0.0076 | 0.0096 | 0.0123 | 0.0166 | 0.0102 |
| `tau15` | 0.0058 | 0.0081 | 0.0108 | 0.0146 | 0.0240 | 0.0122 |
| `ancho` | 0.0061 | 0.0083 | 0.0111 | 0.0157 | 0.0254 | 0.0128 |

## Lectura

1. **La terna no depende del prior.** Es la mejor en los 3 escenarios y su arrepentimiento es 0. La regla 2 se cumple.
2. **τ apenas queda acotado.** El p95 en `tau15` es 0.119, justo bajo la vara de 0.12, frente a 0.143 del prior. El ranking descarta las derivas más grandes, pero poco: la deriva de octubre sigue siendo la incógnita que domina el error.
3. **La predicción registrada del privado era optimista en la cola alta.** Con un prior más ancho, la mediana sube de 0.0096 a 0.0108–0.0111 y el p95 de 0.0166 a 0.024–0.025. No se reescribe la predicción, que ya estaba registrada: se agrega este rango en `envios/registro.md` para leer el privado del vie.
4. **Ninguna decisión de envío cambia.** Esto cierra la última duda de supuestos del ABC que quedaba sin medir.

## Otras revisiones de esta tanda (R22)

- **601 (reemplazar un final): reproducida al dígito.** Dos detalles de método que no cambian la decisión:
  - La ficha titula «mejor −0.00004», pero ese es el mejor medido en B. Su regla elige en A, y el elegido (sale 05, entra mezcla 0.2050 γ 1.05) da −0.00003.
  - «La mejor terna elegida en A es 03 + 04 + 05» depende de la preselección (los 30 mejores como envío único). R05 preseleccionó por mejora dentro de la terna y encontró carteras mejores en A (+0.00009 en B), aunque bajo su vara.
- **602 (κ y nivel por tendencia): reproducida al dígito.** No pasa ninguna vara.
- **Horas de «regla fijada antes de correr»** que no coincidían con git, corregidas con la hora real:

| Archivo | Decía | Hora real |
|---|---|---|
| `kappa_pcc.py` | 22:40 | antes de las 21:04 (commit) |
| `finales_envio_nuevo.py` | 21:00 | antes de las 20:54 (commit) |
| `revision_cartera.py` (R05) | 21:00 | ≈ 20:49 |
| Ficha R05 y README | 21:30 | 20:52 |

  Las reglas se escribieron antes de correr; solo las horas estaban mal. **Desde ahora, la hora se toma de `date`, no se estima.**
- **MVP (366): aprobado.** Las cifras se reprodujeron con código propio (33.69 % de la demanda con el 25 % de los clientes; top 5 P06, P11, P12, P16, P17). La página se abre sin ventana (Brave), sin errores de JS y sin enlaces externos. `mvp/index.html` queda fuera de git.
- **Plan del sábado (370–371): aprobado con una corrección.** `regenerar` sin red reproduce `envio-05` (mismo md5, `unshare -rn`). Pero el plan pedía hacerlo con el código de `main` en `v1.0.0`, y `v1.0.0` no trae `regenerar`, los `.json` ni `mvp/`. Corregido: hace falta un release `v1.1.0` antes del congelamiento (vie 3:00 pm).
