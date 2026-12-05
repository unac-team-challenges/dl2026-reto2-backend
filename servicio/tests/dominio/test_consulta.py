import math

import pytest

from app.dominio.consulta import (
    consultar_escenarios,
    consultar_evidencia,
    consultar_historia,
    consultar_perfil,
    consultar_plan,
)
from app.dominio.datos import cargar_datos
from app.errores import NoEncontrado, ParametroInvalido
from tests.conftest import RUTA_FIXTURE


@pytest.fixture(scope="module")
def d():
    return cargar_datos(RUTA_FIXTURE)


def test_plan_a_la_mitad(d):
    r = consultar_plan(d, 0.5, None)
    assert r.llamados == pytest.approx(0.5, abs=1e-3)
    assert r.capacidad == 0.5
    assert [f.perfil for f in r.filas][0] == "P01"
    assert sum(f.clientes_a_llamar for f in r.filas) == 50


def test_plan_sin_escenario_usa_el_por_defecto(d):
    assert consultar_plan(d, 0.25, None).escenario == "06"
    assert consultar_plan(d, 0.25, "03").escenario == "03"


def test_plan_escenario_desconocido(d):
    with pytest.raises(NoEncontrado):
        consultar_plan(d, 0.25, "99")


@pytest.mark.parametrize("capacidad", [-0.1, 1.1, 25, 101, math.nan, math.inf])
def test_plan_capacidad_invalida(d, capacidad):
    with pytest.raises(ParametroInvalido):
        consultar_plan(d, capacidad, None)


def test_plan_extremos_validos(d):
    assert consultar_plan(d, 0.0, None).llamados == 0
    assert consultar_plan(d, 1.0, None).llamados == pytest.approx(1, abs=1e-3)


def test_perfil(d):
    r = consultar_perfil(d, "P01", None)
    assert r.posicion == 1
    assert r.total_perfiles == 4
    assert r.clientes == 10
    assert set(r.historia) == {"2025-05", "2025-06"}
    assert consultar_perfil(d, "P04", None).posicion == 4


def test_perfil_desconocido(d):
    with pytest.raises(NoEncontrado):
        consultar_perfil(d, "P99", None)
    with pytest.raises(NoEncontrado):
        consultar_perfil(d, "p01", None)


def test_escenarios_ordenados_por_mae_privado(d):
    r = consultar_escenarios(d)
    assert [e.id for e in r] == ["06", "03"]
    assert r[0].mae_privado < r[1].mae_privado


def test_historia(d):
    r = consultar_historia(d, "P01")
    assert r.meses == {"2025-05": 0.4, "2025-06": 0.5}
    with pytest.raises(NoEncontrado):
        consultar_historia(d, "P99")


def test_evidencia(d):
    r = consultar_evidencia(d)
    assert r.capacidad == 0.25
    assert r.meses["2025-06"].modelo == 0.6
    assert r.kaggle.privado_decimo == 0.02


def test_si_el_calculo_falla_es_datos_no_disponibles(d):
    from app.errores import DatosNoDisponibles

    roto = d.model_copy(update={"clientes": [0, 0, 0, 0]})  # model_copy no revalida
    with pytest.raises(DatosNoDisponibles):
        consultar_plan(roto, 0.5, None)
    with pytest.raises(DatosNoDisponibles):
        consultar_perfil(roto, "P01", None)


def test_404_no_repite_el_valor_recibido(d):
    with pytest.raises(NoEncontrado) as e:
        consultar_perfil(d, "PSECRETO123", None)
    assert "PSECRETO123" not in e.value.detalle
    assert e.value.detalle == "El perfil solicitado no existe."
    with pytest.raises(NoEncontrado) as e:
        consultar_historia(d, "PSECRETO123")
    assert e.value.detalle == "El perfil solicitado no existe."
    with pytest.raises(NoEncontrado) as e:
        consultar_plan(d, 0.5, "ESECRETO123")
    assert "ESECRETO123" not in e.value.detalle
    assert e.value.detalle == "El escenario solicitado no existe."


@pytest.mark.parametrize("escenario", ["", " ", "   "])
def test_escenario_vacio_no_es_el_por_defecto(d, escenario):
    with pytest.raises(NoEncontrado):
        consultar_plan(d, 0.5, escenario)
    with pytest.raises(NoEncontrado):
        consultar_perfil(d, "P01", escenario)


@pytest.mark.parametrize(
    "capacidad", [True, False, 10**400, -(10**400)], ids=["True", "False", "enorme", "enorme_negativo"]
)
def test_plan_capacidad_bool_o_enorme(d, capacidad):
    with pytest.raises(ParametroInvalido):
        consultar_plan(d, capacidad, None)


def test_menos_cero_se_normaliza(d):
    r = consultar_plan(d, -0.0, None)
    assert math.copysign(1, r.capacidad) == 1.0
    assert r.capacidad == 0.0


def test_evidencia_sin_linea_base(d):
    sin = d.model_copy(update={"evidencia": d.evidencia.model_copy(update={"linea_base": None})})
    assert consultar_evidencia(sin).linea_base is None


# --- Valores concretos, calculados a mano con las fórmulas (escenario 06: nivel .25, γ .9, forma fuerte) ---


def test_plan_filas_con_valores_concretos(d):
    r = consultar_plan(d, 0.5, None)
    assert [(f.paso, f.perfil, f.parte, f.tasa, f.clientes_a_llamar) for f in r.filas] == [
        (1, "P01", 1.0, 0.7044, 10),
        (2, "P02", 1.0, 0.3775, 20),
        (3, "P03", 0.6667, 0.2023, 20),
        (4, "P04", 0.0, 0.1084, 0),
    ]
    assert (r.escenario, r.capacidad) == ("06", 0.5)
    assert (r.captado, r.llamados, r.no_molestados) == (0.7456, 0.5, 43.6)


def test_plan_escenario_03_con_valores_concretos(d):
    r = consultar_plan(d, 0.25, "03")
    assert [(f.perfil, f.parte, f.tasa, f.clientes_a_llamar) for f in r.filas] == [
        ("P01", 1.0, 0.6154, 10),
        ("P02", 0.75, 0.3077, 15),
        ("P03", 0.0, 0.1538, 0),
        ("P04", 0.0, 0.0769, 0),
    ]
    assert (r.captado, r.llamados, r.no_molestados) == (0.5385, 0.25, 65.8)


def test_plan_redondea_cifras_con_cuatro_decimales(d):
    r = consultar_plan(d, 0.25371, None)  # captado 0.513885…, llamados 0.25371, no molestados 62.476…
    assert (r.captado, r.llamados, r.no_molestados) == (0.5139, 0.2537, 62.5)
    assert r.capacidad == 0.25371
    assert r.filas[1].clientes_a_llamar == 15  # 15.371 clientes


def test_plan_clientes_a_llamar_se_redondea_al_mas_cercano(d):
    assert consultar_plan(d, 0.2563, None).filas[1].clientes_a_llamar == 16  # 15.63 clientes
    assert consultar_plan(d, 0.2563, None).filas[1].parte == 0.7815


def test_plan_paso_empieza_en_uno_y_cubre_todos(d):
    assert [f.paso for f in consultar_plan(d, 0.5, None).filas] == [1, 2, 3, 4]


def test_perfil_p03_con_valores_concretos(d):
    r = consultar_perfil(d, "P03", None)
    assert r.model_dump() == {
        "perfil": "P03", "escenario": "06", "tasa": 0.2023, "posicion": 3, "total_perfiles": 4,
        "clientes": 30, "forma": 0.5, "historia": {"2025-05": 0.2, "2025-06": 0.2},
    }
    r = consultar_perfil(d, "P03", "03")
    assert (r.escenario, r.tasa, r.posicion) == ("03", 0.1538, 3)


def test_perfil_p02_y_p04(d):
    p2 = consultar_perfil(d, "P02", None)
    assert (p2.tasa, p2.posicion, p2.clientes, p2.forma) == (0.3775, 2, 20, 1.0)
    assert p2.historia == {"2025-05": 0.3, "2025-06": 0.35}
    p4 = consultar_perfil(d, "P04", None)
    assert (p4.tasa, p4.posicion, p4.clientes, p4.forma) == (0.1084, 4, 40, 0.25)
    assert p4.historia == {"2025-05": 0.1, "2025-06": 0.15}


def _con_forma_plana(d):
    e03 = d.escenarios["03"].model_copy(update={"forma": "plana"})
    return d.model_copy(update={"escenarios": {"03": e03}})


def test_perfil_forma_se_redondea_y_sigue_a_su_escenario(d):
    formas = {"fuerte": [2, 1, 1 / 3, 0.25], "plana": [1, 1, 1, 1]}
    otro = d.model_copy(update={"formas": formas})
    assert consultar_perfil(otro, "P03", "03").forma == 0.3333
    assert consultar_perfil(_con_forma_plana(d), "P03", "03").forma == 1.0


def test_perfil_con_empate_se_ordena_por_indice(d):
    plano = _con_forma_plana(d)
    posiciones = [consultar_perfil(plano, p, "03").posicion for p in d.perfiles]
    assert posiciones == [1, 2, 3, 4]
    assert consultar_perfil(plano, "P01", "03").tasa == 0.2


def test_perfil_historia_en_orden_de_mes(d):
    revuelto = d.model_copy(update={"historia": dict(reversed(d.historia.items()))})
    assert list(consultar_perfil(revuelto, "P01", None).historia) == ["2025-05", "2025-06"]
    assert list(consultar_historia(revuelto, "P01").meses) == ["2025-05", "2025-06"]


def test_escenarios_con_todos_sus_campos(d):
    primero = consultar_escenarios(d)[0]
    assert primero.model_dump() == {
        "id": "06", "nombre": "Escenario de prueba 06", "forma": "fuerte", "nivel": 0.25, "gamma": 0.9,
        "mae_publico": 0.0111, "mae_privado": 0.0151, "final": True,
    }
    assert consultar_escenarios(d)[1].id == "03"


def test_escenarios_empatados_se_ordenan_por_id(d):
    base = d.escenarios["03"]
    muchos = d.model_copy(update={"escenarios": {
        "x": base.model_copy(update={"mae_privado": 0.3}),
        "b": base.model_copy(update={"mae_privado": 0.1}),
        "a": base.model_copy(update={"mae_privado": 0.1}),
        "c": base.model_copy(update={"mae_privado": 0.2}),
    }})
    assert [e.id for e in consultar_escenarios(muchos)] == ["a", "b", "c", "x"]


def test_historia_de_p03_es_su_columna(d):
    r = consultar_historia(d, "P03")
    assert (r.perfil, r.meses) == ("P03", {"2025-05": 0.2, "2025-06": 0.2})
    assert consultar_historia(d, "P04").meses == {"2025-05": 0.1, "2025-06": 0.15}
    assert consultar_historia(d, "P02").meses == {"2025-05": 0.3, "2025-06": 0.35}


def test_evidencia_completa(d):
    r = consultar_evidencia(d)
    assert r.capacidad == 0.25
    assert r.meses["2025-06"].model_dump() == {"nivel": 0.2, "modelo": 0.6, "perfecto": 0.7, "spearman": 0.9}
    assert list(r.meses) == ["2025-06"]
    assert r.prediccion == {"03": 0.0202}
    assert r.regla.model_dump() == {"p05": 0.01, "mediana": 0.02, "p95": 0.03, "real": 0.02}
    assert r.linea_base.model_dump() == {"modelo": 0.01, "historica": 0.02}
    assert r.kaggle.model_dump() == {"privado_primero": 0.01, "privado_decimo": 0.02}
