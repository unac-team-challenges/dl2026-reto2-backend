# 200 · Métodos externos: cuantificación con cambio de prior, calibración, Fay-Herriot y MRP sobre 019

- **Estado:** descartada como forma y como nivel (ninguna pasa R11); 2 hallazgos para el pitch
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Script:** `modelo/experimentos/metodos_externos.py` (`entrenar` ~15 min, `analizar` segundos, `autoprueba`). Salidas: `datos/cache/metodos_externos.{npz,csv,log}`

## Hipótesis

La literatura de cuantificación (estimar la proporción de positivos de un conjunto sin etiquetas) y de estimación en áreas pequeñas trae métodos que no se habían probado:

| N.º | Método | Fuente | Qué haría |
|---|---|---|---|
| 200, 201 | EMQ-forma: posteriores ajustadas al prior del mes | Saerens, Latinne y Decaestecker (2002) | Corregir las probabilidades de LightGBM por el cambio de nivel antes de sacar la forma |
| 202 | `comp` en logit (desplazamiento por perfil, tipo BCTS) | Calibración con sesgo por grupo | Residuo por perfil relativo al nivel en logit, no en razón |
| 203 | Fay-Herriot | Fay y Herriot (1979) | Encoger el residuo ā_k − 1 según su varianza binomial |
| 204 | Empírico-Bayes con ruido episódico | Ídem, con varianza entre meses | Encoger el residuo según su estabilidad entre meses |
| 205 | MRP por quintil del puntaje | Gelman y Little (1997) | Histórica posestratificada por perfil × quintil |
| 206, 207, 220, 221 | PACC y EMQ por perfil y por columna | Forman (2008); Bella et al. (2010) | Cuantificar cada grupo por separado |
| 208, 209, 210 | Isotónica, Platt y 019 con clasificador cruzado | Zadrozny y Elkan (2002); Platt (1999) | Calibrar las probabilidades fuera de muestra |
| 211–219 | 9 estimadores de nivel (PCC, EMQ, ACC, PACC, HDy, posestratificación) | González-Castro et al. (2013) para HDy | Estimar el nivel del mes sin etiquetas |

## Cómo se midió

```bash
scripts/salud.sh -q
OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/metodos_externos.py autoprueba
OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/metodos_externos.py analizar
```

- LightGBM sin julio, semillas 0–2, los mismos 5 modelos que los pliegues de 019.
- Probabilidades fuera de muestra con validación cruzada de 2 partes por cliente.
- La `autoprueba` comprueba que EMQ, PACC y HDy recuperan un prior conocido (0.20 → 0.30): 0.3012, 0.3003 y 0.2995.
- Sin selección: cada método se corre con un solo ajuste fijado antes de medir. No le aplica la regla 1 de R14.

## Resultado: forma (`mae_nivel_real`, Δ contra 019)

| Propuesta | lomo_may | lomo_jun | lomo_ago | adel_jun | adel_ago_hueco | Prom. 6 | Δ | Gana (de 5) |
|---|---|---|---|---|---|---|---|---|
| **019** | 0.00465 | 0.00969 | 0.00520 | 0.00982 | 0.00648 | 0.00684 | — | — |
| 202 comp en logit | 0.00473 | 0.01048 | 0.00472 | 0.00980 | 0.00648 | 0.00682 | −0.00001 | 2 |
| 203 Fay-Herriot | 0.00473 | 0.00982 | 0.00533 | 0.01044 | 0.00595 | 0.00693 | +0.00010 | 1 |
| 201 EMQ-forma (todo) | 0.00470 | 0.01049 | 0.00510 | 0.00981 | 0.00670 | 0.00698 | +0.00014 | 2 |
| 205 MRP quintiles | 0.00505 | 0.01011 | 0.00510 | 0.01035 | 0.00620 | 0.00699 | +0.00015 | 2 |
| 200 EMQ-forma (objetivo) | 0.00462 | 0.00990 | 0.00547 | 0.00981 | 0.00670 | 0.00699 | +0.00016 | 2 |
| 210 019 con clasificador cruzado | 0.00477 | 0.00964 | 0.00550 | 0.00993 | 0.00674 | 0.00701 | +0.00018 | 1 |
| 204 EB episódico | 0.00512 | 0.00986 | 0.00595 | 0.01044 | 0.00595 | 0.00722 | +0.00038 | 1 |
| 208 isotónica | 0.00536 | **0.00836** | 0.00736 | **0.00801** | 0.00834 | 0.00747 | +0.00063 | 2 |
| 209 Platt | 0.00553 | **0.00830** | 0.00759 | **0.00803** | 0.00859 | 0.00761 | +0.00077 | 2 |
| 221 PACC por columna | | | | | | 0.01374 | +0.00690 | 0 |
| 206 PACC por perfil | | | | | | 0.01499 | +0.00816 | 0 |
| 207 EMQ por perfil | | | | | | 0.02575 | +0.01891 | 0 |
| 220 EMQ por columna | | | | | | 0.02897 | +0.02213 | 0 |

**Por qué isotónica y Platt ganan solo en junio:** ajustando log(forma) = γ · log(019), su contraste efectivo es **γ 0.93–0.94** en todos los pliegues (0.86 en `adel_jun`). Junio es el mes de contraste bajo (γ 0.87, hallazgo 9). No es una forma nueva: es el contraste γ < 1 que la terna ya cubre con `envio-03` (γ 0.90).

## Resultado: nivel (error absoluto contra la tasa real del mes)

| Estimador | Error medio en may, jun y ago | Error en julio | Septiembre (para octubre) |
|---|---|---|---|
| Regla (media de los meses de ajuste) | 0.0072 | 0.0990 | 0.1858 |
| 219 posestratificación por perfiles | **0.0062** | 0.0982 | 0.1877 |
| 211 PCC con el modelo completo | 0.0076 | 0.1009 | 0.1885 |
| 217 PACC | 0.0092 | 0.0965 | 0.2203 |
| 215 EMQ con Platt | 0.0112 | 0.0921 | 0.2242 |
| 214 EMQ cruzado | 0.0124 | 0.1016 | 0.2177 |
| 218 HDy | 0.0137 | 0.0831 | 0.2325 |
| 216 ACC | 0.0235 | 0.0736 | 0.2472 |
| 213 EMQ completo | 0.0278 | 0.1147 | 0.2114 |

## Decisión y por qué

- **Forma:** ninguna pasa (R11 pide Δ ≤ −0.0003 en ≥ 5 pliegues). La mejor, 202, empata (−0.00001). Se descartan 200–210 y 220–221.
- **Nivel:** ningún cuantificador ve julio (error 0.07–0.11). Confirma el hallazgo 6: las variables no traen el nivel del mes. Los que suben el nivel de septiembre (PACC, HDy, ACC: 0.22–0.25) también se pasan en los meses normales. El nivel sigue cerrado en ~0.200 por el ranking público (R11).
- **Para el pitch:** "probamos 9 estimadores de prevalencia publicados; ninguno anticipa un mes como julio". Es un argumento fuerte ante jurados de riesgo: el nivel no se predice, se cubre.

## Nivel de octubre de cada método frente al posterior del ranking (pedido del revisor, R16–R18)

Posterior del ranking público: mediana **0.2008**, p05–p95 **0.1925–0.2094**. "Corregido" resta a cada método su sesgo medio en los meses normales (pliegues que predicen mayo, junio y agosto). Esa corrección se ajusta con pocos pliegues y no arregla julio.

| Método | Octubre | Sesgo en meses normales | Octubre corregido | ¿En p05–p95? (bruto / corregido) | Corregido − 0.2008 |
|---|---|---|---|---|---|
| Regla (media de los meses de ajuste) | 0.1858 | −0.0025 | 0.1883 | no / no | −0.0125 |
| 212 PCC cruzado | 0.1872 | −0.0095 | 0.1967 | no / **sí** | −0.0041 |
| 219 posestratificación por perfiles | 0.1877 | −0.0021 | 0.1898 | no / no | −0.0110 |
| 211 PCC completo | 0.1885 | −0.0056 | 0.1942 | no / **sí** | −0.0066 |
| 213 EMQ completo | 0.2114 | −0.0278 | 0.2392 | no / no | +0.0384 |
| 214 EMQ cruzado | 0.2177 | −0.0123 | 0.2300 | no / no | +0.0292 |
| 217 PACC | 0.2203 | −0.0062 | 0.2266 | no / no | +0.0258 |
| 215 EMQ con Platt | 0.2242 | +0.0004 | 0.2237 | no / no | +0.0229 |
| 218 HDy | 0.2325 | +0.0104 | 0.2221 | no / no | +0.0213 |
| 216 ACC | 0.2472 | +0.0190 | 0.2282 | no / no | +0.0274 |

- **En bruto, ninguno cae en el intervalo.** Los PCC y la regla quedan por debajo (0.186–0.189); los cuantificadores con ajuste de prior, por encima (0.211–0.247).
- Corregidos, solo los dos PCC entran, pero esos mismos métodos fallan julio por ~0.10. Con R17 y R18 no es una palanca: el nivel queda cubierto por la terna.
