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
