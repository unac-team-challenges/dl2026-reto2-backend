# 009 · La forma es estable salvo un "contraste" episódico por mes

- **Estado:** hallazgo (2 dic). Base de las fichas 010 y 011.
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/microtests_forma.py` y caché `cache_oof.py`; cálculos de τ y γ descritos abajo

## Qué se midió

1. **Varianza de la forma entre meses frente al azar binomial** (tasa del perfil / nivel del mes). Sin julio: 1.14× lo esperado por azar. Con julio: 1.45×.
2. **τ (error relativo de forma de v1 más allá del binomial), por mes objetivo:** mayo ≈ 0, junio ≈ 0.07, agosto ≈ 0. En mayo y agosto v1 ya está en el límite estadístico; junio fue un mes "raro".
3. **Correlación de los desvíos de forma entre meses:** junio vs julio = −0.67. Junio comprime la forma (los perfiles altos bajan y P05, P10 y P20 suben); julio la estira.
4. **Contraste γ por mes** (forma_mes ∝ forma_otros^γ, en log): mayo 1.01, **junio 0.87**, **julio 1.10**, agosto 1.01. Con γ, el residuo de junio baja de 0.073 a 0.057.
5. **Septiembre (prueba):** la forma LightGBM difiere de la histórica en 1.6 % (sd relativa), menos que en los meses de validación (2.0–2.8 %). No hay cambio de composición llamativo.

## Implicaciones

- La validación `mae_nivel_real` de v1 (0.0072) está a ~0.0013 del piso (0.0059). Ningún ajuste de forma puede pasar el umbral de 0.002 de `validacion.md`: ese umbral es inalcanzable para la forma.
- El error que queda en octubre lo dominan dos números desconocidos y comunes a todos los perfiles: **nivel T** y **contraste γ**. Por eso la palanca es cómo cubrirlos con los 3 envíos finales (ficha 011), no afinar la forma.
- El contraste no depende del nivel (junio tiene nivel normal y γ = 0.87). Por eso P2 (ficha 003) falló.
