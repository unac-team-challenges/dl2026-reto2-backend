# 014 · Banco de entrenamiento: 42 variantes × 6 pliegues

- **Estado:** 13 variantes con microtest OK (un solo mecanismo); el resto, candidatas a mezcla o descartadas
- **Autor (rol):** investigador · **Fecha:** 2026-12-02
- **Script:** `modelo/experimentos/banco.py [variante …]` (~35 s por variante con 4 hilos; el bosque aleatorio tarda 265 s). Resumen: `banco_resumen.py [--md]`. Datos: `datos/cache/banco.csv`.

## Cómo se midió

- **Pliegues:** LOMO (may, jun, ago) y hacia adelante ({may}→jun, {may, jun}→ago con hueco, {may–jul}→ago). Todo con 1 semilla.
- **Ojo:** `lomo_ago` y `adel_ago` usan los mismos meses. En la práctica hay **5 pliegues independientes**, y agosto cuenta doble.
- **Cuatro formas por variante:**

| Forma | Qué es |
|---|---|
| `mezcla` | 0.5 modelo + 0.5 histórica (como v1) |
| `solo` | Solo el modelo |
| `comp` | **Histórica corregida por composición:** cada mes fuente se multiplica, por perfil, por (composición predicha del mes objetivo / composición predicha de ese mes) |
| `comp_mezcla` | 0.5 modelo + 0.5 `comp` |

- Δ = promedio de los 6 pliegues menos v1-`mezcla` (v1: LOMO 0.00717, adelante 0.00766).
- **Veredicto:** pasa = Δ < −0.0003 y gana ≥ 5/6 · mezcla = Δ < 0 y gana ≥ 4/6.

## Resultado (todas las combinaciones de variante y forma, ordenadas por Δ)

| Variante | Forma | LOMO | Adelante | Δ vs v1 | Gana (de 6) | Veredicto |
|---|---|---|---|---|---|---|
| `sin_julio_en_lgbm` | comp_mezcla | 0.00652 | 0.00711 | -0.00060 | 6 | pasa |
| `init_sin_julio` | comp_mezcla | 0.00652 | 0.00719 | -0.00056 | 6 | pasa |
| `sin_julio_en_lgbm` | comp | 0.00659 | 0.00712 | -0.00056 | 4 | mezcla |
| `sin_julio_min_hijos_500` | comp | 0.00658 | 0.00719 | -0.00053 | 4 | mezcla |
| `sin_julio_min_hijos_500` | comp_mezcla | 0.00655 | 0.00723 | -0.00053 | 5 | pasa |
| `sin_julio_hojas_15` | comp_mezcla | 0.00661 | 0.00721 | -0.00050 | 5 | pasa |
| `sin_julio_sin_top5_deriva` | comp_mezcla | 0.00656 | 0.00731 | -0.00048 | 6 | pasa |
| `sin_julio_sin_top5_deriva` | comp | 0.00661 | 0.00728 | -0.00047 | 4 | mezcla |
| `sin_julio_antig_relativa` | comp_mezcla | 0.00659 | 0.00733 | -0.00046 | 5 | pasa |
| `init_sin_julio` | comp | 0.00673 | 0.00722 | -0.00044 | 4 | mezcla |
| `iguala_init` | comp_mezcla | 0.00680 | 0.00721 | -0.00041 | 6 | pasa |
| `iguala_derivadas` | comp_mezcla | 0.00671 | 0.00730 | -0.00041 | 5 | pasa |
| `peso_iguala_meses` | comp_mezcla | 0.00677 | 0.00728 | -0.00039 | 6 | pasa |
| `sin_top5_deriva` | comp_mezcla | 0.00680 | 0.00730 | -0.00037 | 6 | pasa |
| `extra_trees` | comp_mezcla | 0.00687 | 0.00723 | -0.00036 | 5 | pasa |
| `init_nivel_mes` | comp_mezcla | 0.00684 | 0.00727 | -0.00036 | 6 | pasa |
| `iguala_hojas_15` | comp_mezcla | 0.00685 | 0.00726 | -0.00036 | 5 | pasa |
| `iguala_init` | solo | 0.00699 | 0.00714 | -0.00035 | 4 | mezcla |
| `iguala_derivadas` | solo | 0.00686 | 0.00730 | -0.00033 | 4 | mezcla |
| `sin_julio_antig_relativa` | comp | 0.00679 | 0.00738 | -0.00033 | 4 | mezcla |
| `peso_iguala_meses` | solo | 0.00694 | 0.00725 | -0.00032 | 4 | mezcla |
| `iguala_hojas_15` | solo | 0.00703 | 0.00719 | -0.00031 | 5 | pasa |
| `sin_julio_en_lgbm` | mezcla | 0.00683 | 0.00741 | -0.00030 | 3 | ruido/peor |
| `extra_trees` | solo | 0.00710 | 0.00716 | -0.00029 | 4 | mezcla |
| `sin_top5_deriva` | comp | 0.00689 | 0.00737 | -0.00029 | 4 | mezcla |
| `iguala_init` | comp | 0.00686 | 0.00741 | -0.00028 | 4 | mezcla |
| `iguala_derivadas` | comp | 0.00684 | 0.00745 | -0.00027 | 4 | mezcla |
| `iguala_init` | mezcla | 0.00688 | 0.00742 | -0.00027 | 5 | mezcla |
| `init_nivel_mes` | comp | 0.00690 | 0.00740 | -0.00027 | 4 | mezcla |
| `peso_iguala_meses` | comp | 0.00687 | 0.00743 | -0.00027 | 4 | mezcla |
| `sin_julio_hojas_15` | mezcla | 0.00685 | 0.00746 | -0.00026 | 4 | mezcla |
| `init_sin_julio` | mezcla | 0.00683 | 0.00748 | -0.00026 | 3 | ruido/peor |
| `extra_trees` | comp | 0.00695 | 0.00737 | -0.00026 | 4 | mezcla |
| `sin_julio_en_lgbm` | solo | 0.00694 | 0.00739 | -0.00025 | 4 | mezcla |
| `sin_top5_deriva` | solo | 0.00703 | 0.00729 | -0.00025 | 4 | mezcla |
| `sin_julio_hojas_15` | comp | 0.00690 | 0.00748 | -0.00023 | 4 | mezcla |
| `iguala_hojas_15` | mezcla | 0.00692 | 0.00748 | -0.00022 | 5 | mezcla |
| `sin_julio_min_hijos_500` | mezcla | 0.00689 | 0.00752 | -0.00022 | 4 | mezcla |
| `solo_rcc_y_perfil` | comp_mezcla | 0.00694 | 0.00747 | -0.00021 | 4 | mezcla |
| `sin_julio_antig_relativa` | mezcla | 0.00690 | 0.00751 | -0.00021 | 4 | mezcla |
| `julio_peso_0.5` | comp_mezcla | 0.00701 | 0.00741 | -0.00021 | 5 | mezcla |
| `peso_iguala_meses` | mezcla | 0.00692 | 0.00751 | -0.00020 | 4 | mezcla |
| `init_sin_julio` | solo | 0.00690 | 0.00753 | -0.00020 | 5 | mezcla |
| `iguala_derivadas` | mezcla | 0.00691 | 0.00754 | -0.00019 | 4 | mezcla |
| `sin_top5_deriva` | mezcla | 0.00691 | 0.00755 | -0.00018 | 4 | mezcla |
| `sin_julio_sin_top5_deriva` | mezcla | 0.00688 | 0.00759 | -0.00018 | 3 | ruido/peor |
| `init_nivel_mes` | solo | 0.00712 | 0.00736 | -0.00018 | 4 | mezcla |
| `bosque_aleatorio` | comp_mezcla | 0.00707 | 0.00742 | -0.00018 | 3 | ruido/peor |
| `sin_julio_sin_top5_deriva` | solo | 0.00696 | 0.00753 | -0.00017 | 2 | ruido/peor |
| `solo_rcc_y_perfil` | comp | 0.00692 | 0.00759 | -0.00016 | 4 | mezcla |
| `init_nivel_mes` | mezcla | 0.00697 | 0.00754 | -0.00016 | 4 | mezcla |
| `sin_julio_hojas_15` | solo | 0.00707 | 0.00745 | -0.00016 | 4 | mezcla |
| `sin_julio_min_hijos_500` | solo | 0.00700 | 0.00752 | -0.00016 | 4 | mezcla |
| `extra_trees` | mezcla | 0.00700 | 0.00754 | -0.00015 | 4 | mezcla |
| `julio_peso_0.5` | solo | 0.00717 | 0.00738 | -0.00014 | 4 | mezcla |
| `solo_rcc_y_perfil` | mezcla | 0.00694 | 0.00764 | -0.00013 | 4 | mezcla |
| `sin_julio_antig_relativa` | solo | 0.00701 | 0.00758 | -0.00012 | 2 | ruido/peor |
| `iguala_hojas_15` | comp | 0.00702 | 0.00756 | -0.00012 | 4 | mezcla |
| `variables_derivadas` | comp_mezcla | 0.00714 | 0.00747 | -0.00011 | 3 | ruido/peor |
| `julio_peso_0.5` | mezcla | 0.00705 | 0.00758 | -0.00010 | 4 | mezcla |
| `objetivo_l2` | comp_mezcla | 0.00722 | 0.00742 | -0.00009 | 2 | ruido/peor |
| `lambda_l2_20` | comp_mezcla | 0.00715 | 0.00752 | -0.00008 | 2 | ruido/peor |
| `min_hijos_2000` | comp_mezcla | 0.00720 | 0.00747 | -0.00008 | 4 | mezcla |
| `hgb_sklearn` | comp_mezcla | 0.00723 | 0.00745 | -0.00008 | 5 | mezcla |
| `hgb_sklearn` | mezcla | 0.00713 | 0.00759 | -0.00005 | 4 | mezcla |
| `variables_derivadas` | mezcla | 0.00709 | 0.00764 | -0.00005 | 5 | mezcla |
| `julio_peso_0.5` | comp | 0.00720 | 0.00754 | -0.00005 | 2 | ruido/peor |
| `solo_rcc_y_perfil` | solo | 0.00729 | 0.00746 | -0.00005 | 3 | ruido/peor |
| `bosque_aleatorio` | mezcla | 0.00715 | 0.00759 | -0.00004 | 2 | ruido/peor |
| `hojas_15` | mezcla | 0.00712 | 0.00763 | -0.00004 | 4 | mezcla |
| `min_hijos_500` | comp_mezcla | 0.00721 | 0.00755 | -0.00004 | 2 | ruido/peor |
| `sin_vars_de_perfil` | comp_mezcla | 0.00730 | 0.00746 | -0.00004 | 3 | ruido/peor |
| `objetivo_l2` | mezcla | 0.00715 | 0.00760 | -0.00004 | 4 | mezcla |
| `hojas_15` | comp_mezcla | 0.00725 | 0.00751 | -0.00004 | 2 | ruido/peor |
| `peso_adversarial` | comp | 0.00706 | 0.00770 | -0.00004 | 2 | ruido/peor |
| `min_hijos_2000` | mezcla | 0.00712 | 0.00764 | -0.00003 | 4 | mezcla |
| `lambda_l2_20` | mezcla | 0.00710 | 0.00768 | -0.00002 | 5 | mezcla |
| `hojas_31` | mezcla | 0.00714 | 0.00765 | -0.00002 | 4 | mezcla |
| `variables_derivadas` | comp | 0.00723 | 0.00756 | -0.00002 | 2 | ruido/peor |
| `hojas_31` | comp_mezcla | 0.00727 | 0.00753 | -0.00002 | 2 | ruido/peor |
| `variables_derivadas` | solo | 0.00728 | 0.00752 | -0.00001 | 2 | ruido/peor |
| `colsample_0.4` | comp_mezcla | 0.00722 | 0.00758 | -0.00001 | 3 | ruido/peor |
| `v1` | comp_mezcla | 0.00728 | 0.00753 | -0.00001 | 3 | ruido/peor |
| `lambda_l2_20` | comp | 0.00721 | 0.00760 | -0.00001 | 2 | ruido/peor |
| `colsample_0.4` | mezcla | 0.00713 | 0.00768 | -0.00001 | 5 | mezcla |
| `min_hijos_2000` | solo | 0.00745 | 0.00737 | -0.00001 | 4 | mezcla |
| `objetivo_l2` | solo | 0.00745 | 0.00737 | -0.00001 | 3 | ruido/peor |
| `sin_vars_de_perfil` | mezcla | 0.00723 | 0.00760 | -0.00000 | 3 | ruido/peor |
| `min_hijos_500` | mezcla | 0.00715 | 0.00769 | -0.00000 | 3 | ruido/peor |
| `v1` | mezcla | 0.00717 | 0.00766 | +0.00000 | 0 | ruido/peor |
| `arboles_150` | comp_mezcla | 0.00729 | 0.00754 | +0.00000 | 3 | ruido/peor |
| `goss` | comp_mezcla | 0.00726 | 0.00758 | +0.00000 | 3 | ruido/peor |
| `objetivo_l2` | comp | 0.00723 | 0.00762 | +0.00001 | 2 | ruido/peor |
| `logistica_binned` | comp_mezcla | 0.00692 | 0.00793 | +0.00001 | 5 | ruido/peor |
| `logistica_binned` | comp | 0.00707 | 0.00782 | +0.00003 | 4 | ruido/peor |
| `bosque_aleatorio` | comp | 0.00707 | 0.00783 | +0.00003 | 4 | ruido/peor |
| `min_hijos_20` | mezcla | 0.00722 | 0.00768 | +0.00003 | 1 | ruido/peor |
| `arboles_150` | mezcla | 0.00721 | 0.00769 | +0.00004 | 2 | ruido/peor |
| `path_smooth_100` | mezcla | 0.00717 | 0.00774 | +0.00004 | 1 | ruido/peor |
| `min_hijos_20` | comp_mezcla | 0.00734 | 0.00757 | +0.00004 | 3 | ruido/peor |
| `min_hijos_500` | comp | 0.00728 | 0.00764 | +0.00004 | 2 | ruido/peor |
| `lambda_l2_20` | solo | 0.00742 | 0.00750 | +0.00004 | 3 | ruido/peor |
| `goss` | comp | 0.00728 | 0.00764 | +0.00004 | 2 | ruido/peor |
| `lr_0.02_x1000` | mezcla | 0.00718 | 0.00774 | +0.00004 | 1 | ruido/peor |
| `arboles_900` | mezcla | 0.00721 | 0.00771 | +0.00004 | 3 | ruido/peor |
| `path_smooth_100` | comp_mezcla | 0.00728 | 0.00764 | +0.00005 | 3 | ruido/peor |
| `sin_vars_de_perfil` | comp | 0.00730 | 0.00762 | +0.00005 | 2 | ruido/peor |
| `hojas_127` | mezcla | 0.00722 | 0.00771 | +0.00005 | 2 | ruido/peor |
| `goss` | mezcla | 0.00719 | 0.00775 | +0.00005 | 1 | ruido/peor |
| `min_hijos_2000` | comp | 0.00732 | 0.00763 | +0.00006 | 2 | ruido/peor |
| `dart` | comp | 0.00722 | 0.00774 | +0.00006 | 2 | ruido/peor |
| `hgb_sklearn` | solo | 0.00751 | 0.00745 | +0.00006 | 5 | ruido/peor |
| `colsample_0.4` | comp | 0.00725 | 0.00771 | +0.00006 | 2 | ruido/peor |
| `v1` | comp | 0.00734 | 0.00762 | +0.00006 | 2 | ruido/peor |
| `min_hijos_20` | comp | 0.00739 | 0.00757 | +0.00006 | 2 | ruido/peor |
| `antig_relativa` | mezcla | 0.00722 | 0.00775 | +0.00007 | 3 | ruido/peor |
| `lr_0.02_x1000` | comp_mezcla | 0.00730 | 0.00767 | +0.00007 | 3 | ruido/peor |
| `min_hijos_500` | solo | 0.00743 | 0.00755 | +0.00007 | 3 | ruido/peor |
| `max_bin_31` | mezcla | 0.00720 | 0.00778 | +0.00007 | 2 | ruido/peor |
| `arboles_150` | comp | 0.00728 | 0.00771 | +0.00008 | 2 | ruido/peor |
| `sin_demograficas` | mezcla | 0.00724 | 0.00776 | +0.00008 | 2 | ruido/peor |
| `hojas_31` | comp | 0.00732 | 0.00769 | +0.00009 | 2 | ruido/peor |
| `hojas_15` | solo | 0.00752 | 0.00749 | +0.00009 | 3 | ruido/peor |
| `colsample_0.4` | solo | 0.00745 | 0.00756 | +0.00009 | 2 | ruido/peor |
| `peso_reciente_2x` | comp | 0.00729 | 0.00774 | +0.00010 | 2 | ruido/peor |
| `v1` | solo | 0.00748 | 0.00755 | +0.00010 | 2 | ruido/peor |
| `path_smooth_100` | comp | 0.00735 | 0.00771 | +0.00011 | 2 | ruido/peor |
| `is_unbalance` | comp | 0.00730 | 0.00777 | +0.00012 | 2 | ruido/peor |
| `peso_adversarial` | comp_mezcla | 0.00729 | 0.00777 | +0.00012 | 2 | ruido/peor |
| `hojas_127` | comp | 0.00729 | 0.00778 | +0.00012 | 2 | ruido/peor |
| `goss` | solo | 0.00745 | 0.00763 | +0.00012 | 2 | ruido/peor |
| `perfil_como_categoria` | mezcla | 0.00727 | 0.00782 | +0.00013 | 2 | ruido/peor |
| `hojas_31` | solo | 0.00755 | 0.00754 | +0.00013 | 2 | ruido/peor |
| `hojas_15` | comp | 0.00732 | 0.00777 | +0.00013 | 2 | ruido/peor |
| `hgb_sklearn` | comp | 0.00728 | 0.00781 | +0.00013 | 2 | ruido/peor |
| `perfil_como_categoria` | comp | 0.00732 | 0.00778 | +0.00013 | 2 | ruido/peor |
| `max_bin_31` | comp_mezcla | 0.00733 | 0.00777 | +0.00013 | 2 | ruido/peor |
| `path_smooth_100` | solo | 0.00750 | 0.00762 | +0.00014 | 2 | ruido/peor |
| `perfil_como_categoria` | comp_mezcla | 0.00736 | 0.00777 | +0.00015 | 2 | ruido/peor |
| `peso_reciente_2x` | mezcla | 0.00724 | 0.00789 | +0.00015 | 1 | ruido/peor |
| `peso_reciente_2x` | comp_mezcla | 0.00734 | 0.00780 | +0.00015 | 2 | ruido/peor |
| `lr_0.02_x1000` | solo | 0.00749 | 0.00765 | +0.00015 | 2 | ruido/peor |
| `hojas_127` | comp_mezcla | 0.00734 | 0.00780 | +0.00016 | 2 | ruido/peor |
| `arboles_900` | comp_mezcla | 0.00734 | 0.00781 | +0.00016 | 2 | ruido/peor |
| `lr_0.02_x1000` | comp | 0.00737 | 0.00779 | +0.00017 | 2 | ruido/peor |
| `sin_demograficas` | comp_mezcla | 0.00747 | 0.00771 | +0.00017 | 3 | ruido/peor |
| `peso_adversarial` | mezcla | 0.00726 | 0.00792 | +0.00017 | 1 | ruido/peor |
| `sin_vars_de_perfil` | solo | 0.00757 | 0.00763 | +0.00018 | 3 | ruido/peor |
| `arboles_150` | solo | 0.00762 | 0.00759 | +0.00019 | 1 | ruido/peor |
| `arboles_900` | comp | 0.00736 | 0.00786 | +0.00019 | 2 | ruido/peor |
| `perfil_como_categoria` | solo | 0.00746 | 0.00776 | +0.00019 | 2 | ruido/peor |
| `sin_demograficas` | comp | 0.00742 | 0.00781 | +0.00020 | 2 | ruido/peor |
| `bosque_aleatorio` | solo | 0.00783 | 0.00741 | +0.00020 | 3 | ruido/peor |
| `logistica_binned` | mezcla | 0.00716 | 0.00808 | +0.00020 | 2 | ruido/peor |
| `max_bin_31` | solo | 0.00754 | 0.00770 | +0.00021 | 2 | ruido/peor |
| `min_hijos_20` | solo | 0.00759 | 0.00769 | +0.00023 | 2 | ruido/peor |
| `antig_relativa` | comp_mezcla | 0.00747 | 0.00782 | +0.00023 | 2 | ruido/peor |
| `max_bin_31` | comp | 0.00741 | 0.00791 | +0.00024 | 2 | ruido/peor |
| `sin_demograficas` | solo | 0.00769 | 0.00771 | +0.00028 | 2 | ruido/peor |
| `antig_relativa` | comp | 0.00758 | 0.00784 | +0.00030 | 2 | ruido/peor |
| `arboles_900` | solo | 0.00757 | 0.00790 | +0.00031 | 2 | ruido/peor |
| `dart` | comp_mezcla | 0.00728 | 0.00825 | +0.00035 | 2 | ruido/peor |
| `hojas_127` | solo | 0.00765 | 0.00802 | +0.00042 | 1 | ruido/peor |
| `antig_relativa` | solo | 0.00773 | 0.00794 | +0.00042 | 2 | ruido/peor |
| `dart` | mezcla | 0.00741 | 0.00840 | +0.00049 | 2 | ruido/peor |
| `peso_reciente_2x` | solo | 0.00777 | 0.00809 | +0.00051 | 2 | ruido/peor |
| `peso_adversarial` | solo | 0.00791 | 0.00814 | +0.00061 | 2 | ruido/peor |
| `logistica_binned` | solo | 0.00799 | 0.00866 | +0.00090 | 0 | ruido/peor |
| `is_unbalance` | comp_mezcla | 0.00888 | 0.00995 | +0.00200 | 2 | ruido/peor |
| `dart` | solo | 0.00914 | 0.00985 | +0.00208 | 1 | ruido/peor |
| `is_unbalance` | mezcla | 0.00898 | 0.01023 | +0.00219 | 2 | ruido/peor |
| `is_unbalance` | solo | 0.01367 | 0.01477 | +0.00680 | 0 | ruido/peor |

## Lectura

1. **Un solo mecanismo explica todo lo que pasa: que LightGBM no aprenda el nivel de julio.** Da lo mismo la vía: sacar julio, igualar la tasa de los meses o usar `init_score` = logit(nivel del mes). Es la lección 1 de TheTigers: "predice la anomalía, no el valor".
2. **Ese efecto solo aparece con `comp_mezcla`.** Con la mezcla de v1, sacar julio da −0.0003 y gana 3/6. La corrección por composición y el LightGBM sin julio se refuerzan entre sí.
3. **Mejor variante:** `sin_julio_en_lgbm` + `comp_mezcla`. Δ −0.00060 (−8 %), gana 6/6; LOMO 0.00652, adelante 0.00711. Las combinaciones (`init_sin_julio`, `sin_julio_hojas_15`, …) empatan: no se suman.
4. **Hiperparámetros y familias** (hojas, `min_child_samples`, árboles, DART, GOSS, HGB, bosque, logística): todo es ruido, salvo `extra_trees` (−0.00036 con `comp_mezcla`).
5. **La deriva adversarial está en las antigüedades** (el panel envejece +1 por mes; ver 018). Quitarlas ayuda un poco (−0.00037). Volverlas relativas al mes ayuda igual.

## Para el revisor (filas 019–031 de `cola.md`)

1. Reproducir `sin_julio_en_lgbm` + `comp_mezcla` con 3 o más semillas y los 6 pliegues. Agregar el bootstrap pareado.
2. **El envío necesita un cambio en `pipeline.py`:** la forma `comp` usa predicciones del modelo sobre los meses de entrenamiento (dentro de la muestra) y sobre septiembre. Ver `formas()` en `banco.py`.
3. Con la nueva forma, volver a correr `nivel_contraste_abc.py`, cambiando `f` por la forma nueva × 0.2. El trío de la ficha 011 se recalcula con esa forma.
