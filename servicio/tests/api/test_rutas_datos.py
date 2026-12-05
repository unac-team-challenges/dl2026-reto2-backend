import json
import logging
import shutil

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.logging import FormatoJson
from app.main import create_app
from tests.conftest import RUTA_FIXTURE

RUTAS = [
    "/api/v1/plan?capacidad=0.5",
    "/api/v1/perfiles/P01",
    "/api/v1/escenarios",
    "/api/v1/historia/P01",
    "/api/v1/evidencia",
]


def _error_ok(r, status: int, codigo: str):
    assert r.status_code == status
    assert set(r.json()) == {"detalle", "codigo"}
    assert r.json()["codigo"] == codigo


@pytest.mark.parametrize("ruta", RUTAS)
def test_cada_ruta_responde_200_con_el_fixture(cliente, ruta):
    assert cliente.get(ruta).status_code == 200


def test_plan_devuelve_el_resultado_de_la_consulta(cliente):
    cuerpo = cliente.get("/api/v1/plan", params={"capacidad": 0.5, "escenario": "03"}).json()
    assert cuerpo["escenario"] == "03"
    assert cuerpo["capacidad"] == 0.5
    assert cuerpo["llamados"] == pytest.approx(0.5)


def test_plan_sin_escenario_usa_el_por_defecto(cliente):
    assert cliente.get("/api/v1/plan?capacidad=0.5").json()["escenario"] == "06"


@pytest.mark.parametrize("capacidad", ["abc", "", "25", "1.5", "-0.1", "nan", "inf"])
def test_capacidad_invalida_es_422_con_respuesta_error(cliente, capacidad):
    r = cliente.get("/api/v1/plan", params={"capacidad": capacidad})
    assert r.status_code == 422
    assert set(r.json()) == {"detalle", "codigo"}
    assert capacidad == "" or capacidad not in r.text


def test_capacidad_es_obligatoria(cliente):
    _error_ok(cliente.get("/api/v1/plan"), 422, "validacion")


def test_perfil_inexistente_es_404_con_codigo(cliente):
    _error_ok(cliente.get("/api/v1/perfiles/P99"), 404, "no_encontrado")
    _error_ok(cliente.get("/api/v1/historia/P99"), 404, "no_encontrado")


def test_escenario_inexistente_es_404(cliente):
    _error_ok(cliente.get("/api/v1/plan?capacidad=0.5&escenario=zzz"), 404, "no_encontrado")
    _error_ok(cliente.get("/api/v1/perfiles/P01?escenario=zzz"), 404, "no_encontrado")


def test_post_al_plan_es_405_con_respuesta_error(cliente):
    _error_ok(cliente.post("/api/v1/plan?capacidad=0.5"), 405, "http_405")


def test_error_de_validacion_no_devuelve_el_valor_recibido(cliente):
    r = cliente.get("/api/v1/plan?capacidad=SECRETO123")
    assert r.status_code == 422
    assert "SECRETO123" not in r.text


def test_los_logs_no_incluyen_la_query(cliente, caplog):
    caplog.set_level(logging.DEBUG, logger="servicio")
    cliente.get("/api/v1/plan?capacidad=0.5&escenario=SECRETO123")
    cliente.get("/api/v1/plan?capacidad=SECRETO123")
    registros = [r for r in caplog.records if r.name == "servicio.acceso"]
    assert len(registros) == 2
    for registro in registros:
        assert "SECRETO123" not in json.dumps(registro.__dict__, default=str)
        assert "SECRETO123" not in FormatoJson().format(registro)
    assert "SECRETO123" not in caplog.text


@pytest.fixture
def sin_datos(tmp_path):
    return Settings(datos_path=tmp_path / "no_existe.json")


@pytest.mark.parametrize("ruta", RUTAS)
def test_sin_datos_cada_ruta_es_503(sin_datos, ruta):
    _error_ok(TestClient(create_app(sin_datos)).get(ruta), 503, "datos_no_disponibles")


def test_sin_datos_el_arranque_no_se_rompe_y_salud_vive(sin_datos):
    app = create_app(sin_datos)
    assert app.state.datos is None
    r = TestClient(app).get("/api/v1/salud")
    assert (r.status_code, r.json()["datos"]) == (200, False)


def test_si_el_archivo_aparece_despues_no_hace_falta_reiniciar(sin_datos):
    c = TestClient(create_app(sin_datos))
    assert c.get("/api/v1/escenarios").status_code == 503
    assert c.get("/api/v1/salud").json()["datos"] is False
    shutil.copy(RUTA_FIXTURE, sin_datos.datos_path)
    assert c.get("/api/v1/escenarios").status_code == 200
    assert c.get("/api/v1/salud").json()["datos"] is True


def test_datos_con_version_distinta_son_503_y_salud_false(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text(json.dumps({**json.loads(RUTA_FIXTURE.read_text()), "version": 2}))
    c = TestClient(create_app(Settings(datos_path=ruta)))
    _error_ok(c.get("/api/v1/escenarios"), 503, "datos_no_disponibles")
    assert c.get("/api/v1/salud").json()["datos"] is False
