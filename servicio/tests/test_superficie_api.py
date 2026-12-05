"""El servicio solo ofrece /salud y /chat: el cálculo de plan, perfiles, escenarios, historia y evidencia
lo hace la web con `nucleo.ts` a partir de datos.json."""

import json
import logging

import pytest
from fastapi.testclient import TestClient

from app.api.deps import obtener_datos
from app.config import Settings
from app.main import create_app
from tests.conftest import RUTA_FIXTURE


def test_las_rutas_de_consulta_no_existen(cliente):
    for ruta in ("plan?capacidad=0.5", "perfiles/P01", "escenarios", "historia/P01", "evidencia"):
        assert cliente.get(f"/api/v1/{ruta}").status_code == 404, ruta


def test_405_lleva_cabecera_allow(cliente):
    r = cliente.post("/api/v1/salud")
    assert r.status_code == 405
    assert "GET" in r.headers["allow"]
    assert r.json()["codigo"] == "http_405"


def test_el_log_usa_la_plantilla_de_la_ruta_y_no_el_valor_del_usuario(cliente, caplog):
    caplog.set_level(logging.DEBUG, logger="servicio")
    assert cliente.get("/api/v1/nada/PSECRETO123").status_code == 404
    assert "PSECRETO123" not in " ".join(r.getMessage() + str(r.__dict__) for r in caplog.records)
    lineas = [r for r in caplog.records if getattr(r, "ruta", None)]
    assert lineas and lineas[-1].ruta == "(sin ruta)"


def test_obtener_datos_carga_una_vez_y_no_relee(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text(RUTA_FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
    app = create_app(Settings(datos_path=ruta))

    class Req:
        pass

    req = Req()
    req.app = app
    primero = obtener_datos(req)
    ruta.write_text(json.dumps({"version": 2}), encoding="utf-8")
    assert obtener_datos(req) is primero  # no se relee


def test_datos_que_aparecen_despues_se_cargan_sin_reiniciar(tmp_path):
    ruta = tmp_path / "datos.json"
    c = TestClient(create_app(Settings(datos_path=ruta)))
    assert c.get("/api/v1/salud").json()["datos"] is False
    ruta.write_text(RUTA_FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
    assert c.get("/api/v1/salud").json()["datos"] is True


@pytest.mark.parametrize("version", [2, "x", None])
def test_datos_invalidos_dejan_salud_viva(tmp_path, version):
    ruta = tmp_path / "datos.json"
    ruta.write_text(json.dumps({"version": version}), encoding="utf-8")
    r = TestClient(create_app(Settings(datos_path=ruta))).get("/api/v1/salud")
    assert r.status_code == 200
    assert r.json()["datos"] is False


def test_el_log_enmascara_parametros_de_ruta(cliente, caplog):
    cliente.app.add_api_route("/ejemplo/{perfil}", lambda perfil: {"ok": True})
    caplog.set_level(logging.DEBUG, logger="servicio")
    assert cliente.get("/ejemplo/PSECRETO123").status_code == 200
    lineas = [r for r in caplog.records if getattr(r, "ruta", None)]
    assert lineas[-1].ruta == "/ejemplo/{perfil}"
    assert "PSECRETO123" not in " ".join(r.getMessage() + str(r.__dict__) for r in caplog.records)
