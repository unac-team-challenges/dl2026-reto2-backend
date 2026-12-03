# 016 · Posprocesado de la forma: 21 variantes sin reentrenar

- **Estado:** descartadas como mejora sola. 2 candidatas débiles a mezcla.
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/banco_post.py` (~1 min, 1 hilo; usa `datos/cache/oof_v1.npz`). Salida: `datos/cache/banco_post.csv`

## Cómo se midió

- `mae_nivel_real` dejando un mes fuera (LOMO: mayo, junio y agosto).
- Bootstrap pareado de clientes contra v1 (400 réplicas).
- Lo que se aprende (peso, pendiente, sesgo, contraste) se elige **anidado**: con los otros dos meses, nunca con el propio.

## Resultado

| Variante | May | Jun | Ago | Prom. | Δ vs v1 | Meses mejor | IC 90 % Δ | P(mejor) |
|---|---|---|---|---|---|---|---|---|
| `contraste_0.95` | 0.00506 | 0.00940 | 0.00659 | 0.00702 | -0.00014 | 1/3 | [-0.00044, +0.00026] | 0.66 |
| `hist_julio_contraste_corregido` | 0.00491 | 0.01032 | 0.00610 | 0.00711 | -0.00005 | 1/3 | [-0.00015, +0.00008] | 0.68 |
| `columna_100_solo_hist` | 0.00503 | 0.01037 | 0.00602 | 0.00714 | -0.00002 | 2/3 | [-0.00015, +0.00009] | 0.66 |
| `hist_mediana_meses` | 0.00495 | 0.01038 | 0.00609 | 0.00714 | -0.00002 | 1/3 | [-0.00026, +0.00025] | 0.54 |
| `hist_pond_clientes` | 0.00488 | 0.01052 | 0.00605 | 0.00715 | -0.00001 | 3/3 | [-0.00001, +0.00001] | 0.55 |
| `mezcla_geometrica` | 0.00488 | 0.01053 | 0.00607 | 0.00716 | -0.00000 | 2/3 | [-0.00001, +0.00000] | 0.66 |
| `v1` | 0.00489 | 0.01053 | 0.00606 | 0.00716 | +0.00000 | 0/3 | [+0.00000, +0.00000] | 0.00 |
| `mezcla_en_logit` | 0.00488 | 0.01053 | 0.00606 | 0.00716 | +0.00000 | 2/3 | [-0.00000, +0.00000] | 0.64 |
| `bayes_kappa_5000` | 0.00522 | 0.01036 | 0.00593 | 0.00717 | +0.00001 | 2/3 | [-0.00012, +0.00012] | 0.50 |
| `bayes_kappa_20000` | 0.00472 | 0.01096 | 0.00598 | 0.00722 | +0.00007 | 2/3 | [-0.00012, +0.00026] | 0.28 |
| `recorte_rango_hist` | 0.00513 | 0.01051 | 0.00607 | 0.00724 | +0.00008 | 1/3 | [-0.00001, +0.00008] | 0.06 |
| `hist_logit_medio` | 0.00499 | 0.01087 | 0.00606 | 0.00731 | +0.00015 | 1/3 | [+0.00001, +0.00029] | 0.03 |
| `bayes_kappa_60000` | 0.00467 | 0.01126 | 0.00608 | 0.00734 | +0.00018 | 1/3 | [-0.00014, +0.00048] | 0.18 |
| `contraste_anidado` | 0.00506 | 0.01050 | 0.00659 | 0.00739 | +0.00023 | 1/3 | [-0.00009, +0.00049] | 0.14 |
| `peso_inverso_varianza` | 0.00542 | 0.01058 | 0.00624 | 0.00741 | +0.00025 | 0/3 | [-0.00003, +0.00044] | 0.07 |
| `hist_sin_mes_extremo` | 0.00536 | 0.01046 | 0.00644 | 0.00742 | +0.00026 | 1/3 | [-0.00025, +0.00064] | 0.22 |
| `pendiente_lgbm_anidada` | 0.00523 | 0.01049 | 0.00661 | 0.00744 | +0.00028 | 1/3 | [-0.00007, +0.00052] | 0.12 |
| `contraste_0.9` | 0.00593 | 0.00900 | 0.00747 | 0.00747 | +0.00031 | 1/3 | [-0.00037, +0.00086] | 0.24 |
| `contraste_1.05` | 0.00525 | 0.01163 | 0.00629 | 0.00772 | +0.00056 | 0/3 | [+0.00016, +0.00086] | 0.01 |
| `peso_lgbm_anidado` | 0.00636 | 0.01100 | 0.00606 | 0.00781 | +0.00065 | 0/3 | [+0.00017, +0.00065] | 0.00 |
| `contraste_1.1` | 0.00640 | 0.01303 | 0.00726 | 0.00890 | +0.00174 | 0/3 | [+0.00079, +0.00203] | 0.00 |
| `sesgo_perfil_anidado (trampa)` | 0.00961 | 0.01149 | 0.00912 | 0.01007 | +0.00292 | 0/3 | [+0.00128, +0.00289] | 0.00 |

## Decisión

- **Ninguna pasa:** todos los IC cruzan 0 o empeoran.
- **Candidatas a mezcla:** `contraste_0.95` (−0.00014; P 0.66) y `hist_julio_contraste_corregido` (−0.00005; P 0.68). Son coherentes con la ficha 009.
- **La trampa queda confirmada:** corregir el sesgo por perfil con otros meses empeora +0.0029 (igual que TheTigers `14` §6).
- Elegir el peso de LightGBM o el contraste de forma anidada empeora. Los parámetros no viajan entre meses.
