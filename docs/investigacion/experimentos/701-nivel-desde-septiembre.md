# 701 · ¿El corte de septiembre anuncia el nivel de octubre? ¿El mapa difiere de `perfil()`?

- **Estado:** descartada (nivel) · hallazgo (mapa)
- **Autor (rol):** investigador, por encargo del revisor · **Fecha:** 2026-12-04
- **Rama / PR:** `exp/score-viernes` (local)
- **Script:** `modelo/experimentos/nivel_septiembre.py`

## Hipótesis

1. Si alguna variable de septiembre se aparta de los meses normales como lo hizo julio, octubre podría no ser un mes de nivel ≈ 0.200.
2. Si la media de alguna variable de un corte sigue a la tasa de ese corte en mayo–agosto, la recta daría un nivel de octubre mejor que la constante.
3. Si el mapa oficial y `perfil()` reparten distinto, la forma entrenada en mayo–agosto estaría mal asignada en la prueba.

## Cómo se midió

Regla fijada en el docstring antes de correr (vie 4 dic, 11:45 PET, hora de `date`).

```bash
PYTHONPATH=. scripts/correr.sh investigador /home/josue/dataleague/.venv/bin/python modelo/experimentos/nivel_septiembre.py
```

- **Deriva:** media de cada variable numérica y su tasa de nulos por corte (mayo–septiembre). z de julio y de septiembre frente a mayo, junio y agosto.
- **Nivel:** recta nivel ~ media de la variable con 3 cortes, predicción del 4.º (dejar uno fuera). Contra la búsqueda entre unas 50 variables: nulo por permutación de los 4 niveles (24 órdenes). Pasa solo con p ≤ 0.05 y con el error de julio por debajo de la mitad del de la constante.
- **Mapa:** `perfil()` contra `mapa_perfiles_reto2.csv` en la prueba, y reparto de perfiles de septiembre frente a mayo–agosto.

## Resultado

| Prueba | Resultado |
|---|---|
| Septiembre se parece a julio | No: corr(z_jul, z_sep) entre variables = **−0.03**. Las variables donde julio se aparta (`MTOUSO_TARJETA_RCC` z 1.50) quedan normales en septiembre (z −0.06) |
| Nulos de las variables RCC en julio (z ≈ 77) | Artefacto: 2 nulos en julio frente a 1 en los demás meses, sobre ~68 000. No explica nada |
| Deriva propia de septiembre | `SALDO_COEF_VAR_ENT_ULT6M` z 3.44 y `PEOR_ATRASO_RCC` z 1.84. Ninguna se relaciona con el nivel (ver abajo) |
| Nivel, constante (dejar uno fuera) | EMA 0.0491 (may 0.0383, jun 0.0376, jul 0.0982, ago 0.0222) |
| Nivel, mejor variable (`MTOUSO_TARJETA_RCC`) | EMA 0.0444 (may 0.0008, jun 0.0163, jul 0.0881, ago 0.0725) |
| Nulo por permutación | **p = 0.50**: la mejor de ~50 variables gana por azar la mitad de las veces. **No pasa** |
| Octubre con esa recta (solo informativo) | 0.1956, dentro del rango que cubre la terna (0.195–0.205) |
| `perfil()` = mapa | 0.999985 de 68 248 registros (1 distinto, `AVANCE_CUO_TOT` nulo). Confirma el hallazgo 1 |
| Reparto de perfiles | La columna 100 baja mes a mes: P05 8.35 % → 7.38 % (×0.91 frente a la media sin julio), P10 ×0.93. Suben P11 ×1.08, P14 ×1.08 y P18 ×1.07 |

## Decisión y por qué

- **Nivel: descartada.** Con 4 cortes, ninguna media de variable anuncia la tasa del corte mejor que el azar (p = 0.50), y julio no lo ve ninguna. Septiembre no se parece a julio. Esto refuerza que octubre es un mes normal y que 0.200 sigue siendo el nivel. Coincide con la ficha 200 (9 cuantificadores) y la 602 (tendencia).
- **Mapa: sin cambios.** El mapa oficial es `perfil()`. El reparto cambia entre perfiles (la columna 100 se encoge), pero eso no mueve la tasa de cada perfil. La forma 019 ya corrige la composición dentro de cada perfil con LightGBM.
- **La terna no cambia por esta ficha.**
