import math

import pytest

from app.dominio.calculo import plan, tasas

# Mismos casos que frontend/src/nucleo.test.ts
FORMA = [2, 1, 0.5, 0.25]
CLIENTES = [10, 20, 30, 40]


def media(t):
    return sum(v * c for v, c in zip(t, CLIENTES, strict=True)) / 100


@pytest.mark.parametrize("gamma", [0.9, 1.0, 1.05])
def test_la_media_ponderada_es_el_nivel(gamma):
    assert media(tasas(FORMA, CLIENTES, 0.2, gamma)) == pytest.approx(0.2, abs=1e-12)


def test_gamma_menor_acerca_los_perfiles():
    def rango(t):
        return t[0] - t[3]

    assert rango(tasas(FORMA, CLIENTES, 0.2, 0.9)) < rango(tasas(FORMA, CLIENTES, 0.2, 1.0))


def test_recorta_a_uno():
    assert tasas(FORMA, CLIENTES, 0.9, 1.0)[0] == 1


def test_rechaza_largos_distintos():
    with pytest.raises(ValueError):
        tasas([1, 2], [1], 0.2, 1)
    with pytest.raises(ValueError):
        plan([0.1], [1, 2], 0.5)


def test_clientes_en_cero_da_error_en_espanol():
    with pytest.raises(ValueError, match="clientes"):
        tasas(FORMA, [0, 0, 0, 0], 0.2, 1)


def test_plan_completo_y_vacio():
    t = tasas(FORMA, CLIENTES, 0.2, 1.0)
    todo = plan(t, CLIENTES, 1.0)
    assert todo.captado == pytest.approx(1, abs=1e-12)
    assert todo.llamados == pytest.approx(1, abs=1e-12)
    assert abs(todo.no_molestados) < 1e-9
    nada = plan(t, CLIENTES, 0.0)
    assert (nada.captado, nada.llamados) == (0, 0)
    assert nada.no_molestados == pytest.approx(80, abs=1e-9)  # 100 clientes × (1 − 0.2)


def test_llama_de_mayor_a_menor_y_el_ultimo_en_parte():
    t = tasas(FORMA, CLIENTES, 0.2, 1.0)
    p = plan(t, CLIENTES, 0.2)  # 20 clientes: los 10 del perfil 0 y la mitad del perfil 1
    assert p.perfiles == [0, 1, 2, 3]
    assert p.partes == pytest.approx([1, 0.5, 0, 0], abs=1e-12)
    assert p.llamados == pytest.approx(0.2, abs=1e-12)
    assert p.captado == pytest.approx(6 / 13, abs=1e-12)


def test_empate_se_resuelve_por_indice():
    p = plan([0.3, 0.3, 0.1], [10, 10, 10], 0.5)
    assert p.perfiles[:2] == [0, 1]


def test_nunca_devuelve_nan():
    t = tasas(FORMA, CLIENTES, 0.2, 1.0)
    p = plan(t, CLIENTES, 0.37)
    assert all(math.isfinite(x) for x in [p.captado, p.llamados, p.no_molestados, p.demanda])


@pytest.mark.parametrize(
    "args",
    [
        ([1e300, 1], [1, 1], 0.2, 500),  # desbordamiento
        ([-1, 2], [1, 1], 0.2, 0.5),  # raíz de negativo (complejo)
        ([0, 1], [1, 1], 0.2, -1),  # 0 elevado a negativo
        ([1, 2], [1, 1], math.nan, 1),  # nivel NaN
        ([math.inf, 1], [1, 1], 0.2, 1),  # forma infinita
        ([1, 2], [1, 1], 0.2, math.nan),  # gamma NaN
        ([0, 0], [1, 1], 0.2, 1),  # forma toda en cero
    ],
)
def test_tasas_fuera_de_dominio_es_value_error(args):
    with pytest.raises(ValueError):
        tasas(*args)


def test_plan_rechaza_tasas_no_finitas():
    with pytest.raises(ValueError):
        plan([math.nan, 0.1], [1, 1], 0.5)


# --- Valores concretos, calculados a mano con las fórmulas del enunciado (no con este código) ---
# media ponderada de forma = (2·10 + 1·20 + .5·30 + .25·40) / 100 = 0.65; tasa = 0.2 · forma / 0.65.


def test_tasas_con_valores_concretos():
    assert tasas(FORMA, CLIENTES, 0.2, 1.0) == pytest.approx([8 / 13, 4 / 13, 2 / 13, 1 / 13], abs=1e-12)
    assert tasas(FORMA, CLIENTES, 0.25, 0.9) == pytest.approx(
        [0.704450, 0.377505, 0.202300, 0.108410], abs=1e-6
    )


def test_plan_acumulados_con_todo_el_plan():
    # demanda = Σ tasa·clientes = 20; aportes por perfil: 80/13, 80/13, 60/13, 40/13.
    p = plan(tasas(FORMA, CLIENTES, 0.2, 1.0), CLIENTES, 1.0)
    assert p.perfiles == [0, 1, 2, 3]
    assert p.partes == pytest.approx([1, 1, 1, 1], abs=1e-12)
    assert p.acum_clientes == pytest.approx([0.1, 0.3, 0.6, 1.0], abs=1e-12)
    assert p.acum_demanda == pytest.approx([4 / 13, 8 / 13, 11 / 13, 1.0], abs=1e-12)
    assert p.demanda == pytest.approx(20, abs=1e-12)


def test_plan_acumulados_con_capacidad_parcial():
    p = plan(tasas(FORMA, CLIENTES, 0.2, 1.0), CLIENTES, 0.2)
    assert p.acum_clientes == pytest.approx([0.1, 0.2, 0.2, 0.2], abs=1e-12)
    assert p.acum_demanda == pytest.approx([4 / 13, 6 / 13, 6 / 13, 6 / 13], abs=1e-12)
    # no molestados: P03 y P04 enteros (30·(1−2/13) + 40·(1−1/13)) y la mitad de P02 (10·(1−4/13)).
    assert p.no_molestados == pytest.approx(30 * 11 / 13 + 40 * 12 / 13 + 10 * 9 / 13, abs=1e-9)


def test_plan_orden_con_tasas_desordenadas():
    p = plan([0.1, 0.5, 0.3], [10, 10, 10], 1 / 3)
    assert p.perfiles == [1, 2, 0]
    assert p.partes == pytest.approx([1, 0, 0], abs=1e-12)
    assert p.acum_clientes == pytest.approx([1 / 3, 1 / 3, 1 / 3], abs=1e-12)
    # demanda = (0.1 + 0.5 + 0.3) · 10 = 9; se capta 0.5 · 10 = 5
    assert p.acum_demanda == pytest.approx([5 / 9, 5 / 9, 5 / 9], abs=1e-12)


def test_plan_acota_la_capacidad_a_0_1():
    t = tasas(FORMA, CLIENTES, 0.2, 1.0)
    de_mas = plan(t, CLIENTES, 7)
    assert de_mas.partes == pytest.approx([1, 1, 1, 1], abs=1e-12)
    assert de_mas.llamados == pytest.approx(1, abs=1e-12)
    de_menos = plan(t, CLIENTES, -3)
    assert de_menos.partes == [0, 0, 0, 0]
    assert de_menos.llamados == 0
    assert de_menos.no_molestados == pytest.approx(80, abs=1e-9)


def test_plan_sin_clientes_no_divide_por_cero():
    p = plan([0.1, 0.2], [0, 0], 0.5)
    assert p.partes == [0, 0]
    assert p.acum_clientes == [0, 0]
    assert p.acum_demanda == [0, 0]
    assert (p.demanda, p.captado, p.llamados, p.no_molestados) == (0, 0, 0, 0)


def test_plan_con_demanda_cero_no_divide_por_cero():
    p = plan([0.0, 0.0], [5, 5], 0.5)
    assert p.demanda == 0
    assert p.acum_demanda == [0, 0]
    assert p.captado == 0
    assert p.acum_clientes == pytest.approx([0.5, 0.5], abs=1e-12)
    assert p.llamados == pytest.approx(0.5, abs=1e-12)
    assert p.no_molestados == pytest.approx(5, abs=1e-12)  # los 5 del segundo perfil, con tasa 0


def test_plan_con_un_perfil_sin_clientes():
    p = plan([0.5, 0.3], [0, 10], 0.5)
    assert p.perfiles == [0, 1]
    assert p.partes == pytest.approx([0, 0.5], abs=1e-12)
    assert p.acum_clientes == pytest.approx([0, 0.5], abs=1e-12)
    assert p.llamados == pytest.approx(0.5, abs=1e-12)
    assert p.captado == pytest.approx(0.5, abs=1e-12)  # demanda 3 (solo P2); se capta 0.5 · 10 · 0.3 = 1.5
    assert p.no_molestados == pytest.approx(5 * 0.7, abs=1e-12)


def test_plan_rechaza_capacidad_nan_e_inf():
    for capacidad in (math.nan, math.inf):
        with pytest.raises(ValueError):
            plan([0.2, 0.1], [10, 10], capacidad)


def test_plan_con_conteos_enormes_es_value_error():
    with pytest.raises(ValueError):
        plan([0.2], [10**400], 0.5)
