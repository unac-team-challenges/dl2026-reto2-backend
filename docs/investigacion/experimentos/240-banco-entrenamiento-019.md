# 240 · Banco de entrenamiento sobre la base 019: 30 variantes × 6 pliegues

- **Estado:** ninguna pasa; 019 es un óptimo local en el eje de entrenamiento
- **Autor (rol):** investigador · **Fecha:** 2026-12-03
- **Script:** `modelo/experimentos/banco019.py [variante …]` (reusa `banco.py`; ~1–4 min por variante con 4 hilos). Resumen: `banco_resumen.py --md datos/cache/banco019.csv v019 comp_mezcla`

## Hipótesis

Una vez fijada la base 019 (LightGBM sin julio + `comp_mezcla`), cambiar el entrenamiento puede ganar: hiperparámetros, familias, variables, pesos e ideas nuevas.

**Ideas nuevas probadas:**

| Variante | Qué hace |
|---|---|
| `init_perfil_mes` | Desplazamiento logit(tasa del perfil en su mes): el modelo solo aprende la composición dentro del perfil |
| `por_columna`, `por_fila` | Un modelo por columna `SOW_ENT` o por fila `AVANCE_CUO_TOT` |
| `early_julio` | Julio solo para la parada temprana |
| `te_perfil` | Tasa relativa histórica del perfil como variable |
| `peso_perfil` | Todos los perfiles pesan igual |
| `sin_mayo` | Entrena sin mayo |
| `julio_0.25` | Julio con peso 0.25 |

## Cómo se midió

- 1 semilla, 6 pliegues, de los cuales 5 son distintos (R3).
- Base: `v019` con `comp_mezcla` (semilla 0): LOMO 0.00652, adelante 0.00711.
- Como el banco no usa residuos de otros pliegues ni hace selección anidada, no le aplican las reglas 1 y 2 de R13 y R14. Sí aplica el riesgo de elegir el mejor entre 30.

## Resultado (todas las variantes y formas, ordenadas por Δ contra `v019`/`comp_mezcla`)

| Variante | Forma | LOMO | Adelante | Δ vs v1 | Gana (de 6) | Veredicto |
|---|---|---|---|---|---|---|
| `sin_vars_de_perfil` | comp_mezcla | 0.00647 | 0.00703 | -0.00007 | 4 | mezcla |
| `colsample_0.5` | comp_mezcla | 0.00645 | 0.00715 | -0.00001 | 3 | ruido/peor |
| `goss` | comp_mezcla | 0.00647 | 0.00714 | -0.00001 | 2 | ruido/peor |
| `goss` | comp | 0.00659 | 0.00705 | -0.00000 | 4 | mezcla |
| `v019` | comp_mezcla | 0.00652 | 0.00711 | +0.00000 | 0 | ruido/peor |
| `v019` | comp | 0.00659 | 0.00712 | +0.00004 | 4 | ruido/peor |
| `derivadas` | comp_mezcla | 0.00654 | 0.00720 | +0.00005 | 3 | ruido/peor |
| `arboles_200` | comp_mezcla | 0.00659 | 0.00716 | +0.00006 | 1 | ruido/peor |
| `lambda_l1_5` | comp_mezcla | 0.00659 | 0.00720 | +0.00007 | 3 | ruido/peor |
| `derivadas` | comp | 0.00661 | 0.00718 | +0.00008 | 2 | ruido/peor |
| `lr_0.02_x1000` | comp_mezcla | 0.00652 | 0.00727 | +0.00008 | 1 | ruido/peor |
| `te_perfil` | comp | 0.00665 | 0.00716 | +0.00009 | 2 | ruido/peor |
| `extra_trees` | comp_mezcla | 0.00663 | 0.00721 | +0.00010 | 3 | ruido/peor |
| `hojas_31` | comp_mezcla | 0.00660 | 0.00724 | +0.00010 | 2 | ruido/peor |
| `min_hijos_1000` | comp | 0.00661 | 0.00725 | +0.00011 | 2 | ruido/peor |
| `te_perfil` | comp_mezcla | 0.00664 | 0.00723 | +0.00012 | 2 | ruido/peor |
| `min_hijos_1000` | comp_mezcla | 0.00659 | 0.00728 | +0.00012 | 2 | ruido/peor |
| `sin_vars_de_perfil` | comp | 0.00666 | 0.00721 | +0.00012 | 2 | ruido/peor |
| `colsample_0.5` | comp | 0.00664 | 0.00725 | +0.00012 | 2 | ruido/peor |
| `extra_trees` | comp | 0.00668 | 0.00721 | +0.00013 | 2 | ruido/peor |
| `peso_perfil` | comp_mezcla | 0.00650 | 0.00740 | +0.00014 | 3 | ruido/peor |
| `lambda_l1_5` | comp | 0.00670 | 0.00721 | +0.00014 | 2 | ruido/peor |
| `lr_0.02_x1000` | comp | 0.00663 | 0.00729 | +0.00014 | 4 | ruido/peor |
| `max_bin_63` | comp_mezcla | 0.00657 | 0.00736 | +0.00015 | 3 | ruido/peor |
| `sin_demograficas` | comp | 0.00668 | 0.00725 | +0.00015 | 2 | ruido/peor |
| `julio_0.25` | comp_mezcla | 0.00671 | 0.00723 | +0.00015 | 1 | ruido/peor |
| `max_bin_63` | comp | 0.00661 | 0.00734 | +0.00016 | 2 | ruido/peor |
| `julio_0.25` | solo | 0.00679 | 0.00717 | +0.00016 | 1 | ruido/peor |
| `subsample_0.5` | comp | 0.00675 | 0.00721 | +0.00016 | 2 | ruido/peor |
| `subsample_0.5` | comp_mezcla | 0.00670 | 0.00727 | +0.00017 | 1 | ruido/peor |
| `sin_demograficas` | comp_mezcla | 0.00666 | 0.00731 | +0.00017 | 2 | ruido/peor |
| `hojas_31` | comp | 0.00669 | 0.00731 | +0.00019 | 2 | ruido/peor |
| `arboles_200` | comp | 0.00672 | 0.00729 | +0.00019 | 2 | ruido/peor |
| `sin_top5_deriva_extra_trees` | comp_mezcla | 0.00668 | 0.00735 | +0.00020 | 2 | ruido/peor |
| `sin_mayo` | comp | 0.00678 | 0.00726 | +0.00020 | 1 | ruido/peor |
| `sin_top5_deriva_extra_trees` | comp | 0.00674 | 0.00741 | +0.00026 | 2 | ruido/peor |
| `sin_vars_de_perfil` | mezcla | 0.00680 | 0.00737 | +0.00026 | 0 | ruido/peor |
| `peso_perfil` | comp | 0.00658 | 0.00760 | +0.00027 | 1 | ruido/peor |
| `perfil_como_categoria` | comp | 0.00676 | 0.00744 | +0.00028 | 2 | ruido/peor |
| `colsample_0.5` | mezcla | 0.00679 | 0.00742 | +0.00028 | 1 | ruido/peor |
| `solo_rcc_y_perfil` | comp | 0.00666 | 0.00755 | +0.00029 | 2 | ruido/peor |
| `early_julio` | comp_mezcla | 0.00699 | 0.00723 | +0.00029 | 0 | ruido/peor |
| `hojas_7` | comp_mezcla | 0.00680 | 0.00742 | +0.00030 | 1 | ruido/peor |
| `v019` | mezcla | 0.00683 | 0.00741 | +0.00030 | 1 | ruido/peor |
| `colsample_0.5` | solo | 0.00690 | 0.00735 | +0.00031 | 1 | ruido/peor |
| `arboles_200` | mezcla | 0.00684 | 0.00743 | +0.00032 | 0 | ruido/peor |
| `early_julio` | comp | 0.00698 | 0.00730 | +0.00032 | 1 | ruido/peor |
| `hojas_31` | mezcla | 0.00684 | 0.00745 | +0.00033 | 0 | ruido/peor |
| `peso_perfil` | mezcla | 0.00679 | 0.00751 | +0.00033 | 2 | ruido/peor |
| `goss` | mezcla | 0.00677 | 0.00753 | +0.00033 | 1 | ruido/peor |
| `init_nivel_mes` | mezcla | 0.00683 | 0.00748 | +0.00034 | 1 | ruido/peor |
| `lr_0.02_x1000` | mezcla | 0.00682 | 0.00750 | +0.00034 | 0 | ruido/peor |
| `v019` | solo | 0.00694 | 0.00739 | +0.00035 | 1 | ruido/peor |
| `derivadas` | mezcla | 0.00684 | 0.00749 | +0.00035 | 1 | ruido/peor |
| `arboles_200` | solo | 0.00697 | 0.00739 | +0.00036 | 1 | ruido/peor |
| `julio_0.25` | comp | 0.00698 | 0.00740 | +0.00037 | 1 | ruido/peor |
| `julio_0.25` | mezcla | 0.00690 | 0.00748 | +0.00037 | 0 | ruido/peor |
| `solo_rcc_y_perfil` | comp_mezcla | 0.00672 | 0.00769 | +0.00039 | 3 | ruido/peor |
| `max_bin_63` | mezcla | 0.00689 | 0.00754 | +0.00040 | 1 | ruido/peor |
| `init_nivel_mes` | solo | 0.00690 | 0.00753 | +0.00040 | 1 | ruido/peor |
| `lambda_l1_5` | solo | 0.00706 | 0.00739 | +0.00040 | 1 | ruido/peor |
| `peso_perfil` | solo | 0.00694 | 0.00751 | +0.00041 | 2 | ruido/peor |
| `derivadas` | solo | 0.00697 | 0.00748 | +0.00041 | 1 | ruido/peor |
| `hojas_31` | solo | 0.00702 | 0.00746 | +0.00042 | 1 | ruido/peor |
| `sin_vars_de_perfil` | solo | 0.00696 | 0.00752 | +0.00042 | 1 | ruido/peor |
| `lambda_l1_5` | mezcla | 0.00696 | 0.00753 | +0.00043 | 1 | ruido/peor |
| `early_julio` | mezcla | 0.00702 | 0.00747 | +0.00043 | 0 | ruido/peor |
| `sin_demograficas` | mezcla | 0.00693 | 0.00756 | +0.00043 | 0 | ruido/peor |
| `extra_trees` | mezcla | 0.00695 | 0.00755 | +0.00043 | 1 | ruido/peor |
| `hgb` | mezcla | 0.00700 | 0.00750 | +0.00044 | 0 | ruido/peor |
| `extra_trees` | solo | 0.00711 | 0.00740 | +0.00044 | 2 | ruido/peor |
| `subsample_0.5` | mezcla | 0.00696 | 0.00757 | +0.00044 | 0 | ruido/peor |
| `hojas_7` | mezcla | 0.00693 | 0.00760 | +0.00045 | 0 | ruido/peor |
| `te_perfil` | mezcla | 0.00700 | 0.00754 | +0.00045 | 1 | ruido/peor |
| `lr_0.02_x1000` | solo | 0.00700 | 0.00756 | +0.00046 | 1 | ruido/peor |
| `goss` | solo | 0.00700 | 0.00756 | +0.00047 | 2 | ruido/peor |
| `sin_top5_deriva_extra_trees` | mezcla | 0.00696 | 0.00761 | +0.00047 | 1 | ruido/peor |
| `bosque` | mezcla | 0.00705 | 0.00754 | +0.00048 | 0 | ruido/peor |
| `min_hijos_1000` | mezcla | 0.00697 | 0.00764 | +0.00049 | 1 | ruido/peor |
| `max_bin_63` | solo | 0.00703 | 0.00759 | +0.00049 | 1 | ruido/peor |
| `sin_top5_deriva_extra_trees` | solo | 0.00715 | 0.00750 | +0.00051 | 2 | ruido/peor |
| `min_hijos_1000` | solo | 0.00707 | 0.00759 | +0.00052 | 2 | ruido/peor |
| `te_perfil` | solo | 0.00715 | 0.00753 | +0.00052 | 1 | ruido/peor |
| `sin_demograficas` | solo | 0.00715 | 0.00759 | +0.00055 | 1 | ruido/peor |
| `subsample_0.5` | solo | 0.00713 | 0.00762 | +0.00056 | 1 | ruido/peor |
| `hojas_7` | comp | 0.00702 | 0.00775 | +0.00056 | 2 | ruido/peor |
| `hgb` | solo | 0.00731 | 0.00748 | +0.00058 | 1 | ruido/peor |
| `perfil_como_categoria` | comp_mezcla | 0.00712 | 0.00768 | +0.00059 | 2 | ruido/peor |
| `bosque` | solo | 0.00729 | 0.00756 | +0.00061 | 1 | ruido/peor |
| `solo_rcc_y_perfil` | mezcla | 0.00700 | 0.00784 | +0.00061 | 1 | ruido/peor |
| `sin_mayo` | comp_mezcla | 0.00722 | 0.00771 | +0.00065 | 0 | ruido/peor |
| `early_julio` | solo | 0.00747 | 0.00752 | +0.00068 | 1 | ruido/peor |
| `hojas_7` | solo | 0.00721 | 0.00780 | +0.00069 | 0 | ruido/peor |
| `perfil_como_categoria` | mezcla | 0.00734 | 0.00784 | +0.00077 | 2 | ruido/peor |
| `solo_rcc_y_perfil` | solo | 0.00721 | 0.00799 | +0.00078 | 2 | ruido/peor |
| `sin_mayo` | mezcla | 0.00725 | 0.00804 | +0.00083 | 0 | ruido/peor |
| `logistica` | mezcla | 0.00727 | 0.00813 | +0.00088 | 0 | ruido/peor |
| `init_perfil_mes` | mezcla | 0.00739 | 0.00804 | +0.00090 | 1 | ruido/peor |
| `init_perfil_mes` | comp | 0.00756 | 0.00807 | +0.00099 | 1 | ruido/peor |
| `init_perfil_mes` | comp_mezcla | 0.00765 | 0.00821 | +0.00111 | 1 | ruido/peor |
| `perfil_como_categoria` | solo | 0.00787 | 0.00809 | +0.00116 | 2 | ruido/peor |
| `por_fila` | mezcla | 0.00757 | 0.00841 | +0.00117 | 0 | ruido/peor |
| `por_columna` | mezcla | 0.00772 | 0.00869 | +0.00139 | 0 | ruido/peor |
| `init_perfil_mes` | solo | 0.00794 | 0.00858 | +0.00144 | 1 | ruido/peor |
| `por_fila` | comp | 0.00754 | 0.00910 | +0.00150 | 0 | ruido/peor |
| `sin_mayo` | solo | 0.00817 | 0.00867 | +0.00161 | 0 | ruido/peor |
| `por_fila` | comp_mezcla | 0.00780 | 0.00924 | +0.00170 | 0 | ruido/peor |
| `logistica` | solo | 0.00827 | 0.00901 | +0.00182 | 0 | ruido/peor |
| `por_columna` | comp | 0.00778 | 0.00994 | +0.00205 | 0 | ruido/peor |
| `por_fila` | solo | 0.00823 | 0.00952 | +0.00206 | 0 | ruido/peor |
| `hgb` | comp_mezcla | 0.01022 | 0.00782 | +0.00221 | 1 | ruido/peor |
| `logistica` | comp_mezcla | 0.00999 | 0.00813 | +0.00224 | 0 | ruido/peor |
| `bosque` | comp_mezcla | 0.01025 | 0.00790 | +0.00226 | 0 | ruido/peor |
| `por_columna` | comp_mezcla | 0.00837 | 0.01027 | +0.00250 | 0 | ruido/peor |
| `init_nivel_mes` | comp_mezcla | 0.01053 | 0.00818 | +0.00254 | 0 | ruido/peor |
| `por_columna` | solo | 0.00914 | 0.01072 | +0.00312 | 0 | ruido/peor |
| `logistica` | comp | 0.01850 | 0.01120 | +0.00803 | 1 | ruido/peor |
| `bosque` | comp | 0.01881 | 0.01135 | +0.00826 | 1 | ruido/peor |
| `hgb` | comp | 0.01893 | 0.01126 | +0.00828 | 1 | ruido/peor |
| `init_nivel_mes` | comp | 0.01921 | 0.01132 | +0.00844 | 1 | ruido/peor |

## Decisión

- **Ninguna variante pasa**, ni siquiera el umbral de mezcla con margen. La mejor es `sin_vars_de_perfil` (−0.00007, 4/6): ruido.
- Las filas 006, 032, 038, 039, 040 y 044 (pedido de R12) se re-midieron aquí sobre 019: hiperparámetros, `extra_trees`, sin deriva, derivadas. Ninguna suma con la base 019. Lo que ganaban sobre v1 era el mismo mecanismo que 019 ya captura.
- Las ideas nuevas empeoran: `por_columna` +0.0025, `init_perfil_mes` +0.0011, `early_julio` +0.0003, `te_perfil` +0.0001. La forma no mejora con modelos más locales ni con información histórica del perfil como variable.
- **Para el revisor:** no hace falta reproducir con 3 tríos; ninguna llega al umbral de mezcla. El margen que queda no está en el entrenamiento (ver 101, 151 y 170).
