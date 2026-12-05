import json
import logging

from fastapi.testclient import TestClient

from app.logging import FormatoJson
from app.main import create_app


def _registros_de_acceso(caplog):
    return [r for r in caplog.records if r.name == "servicio.acceso"]


def _cliente_con_ruta_post(cliente):
    app = cliente.app

    @app.post("/prueba")
    def prueba(cuerpo: dict):
        return {"ok": True}

    return cliente


def test_log_no_incluye_cuerpo(cliente, caplog):
    _cliente_con_ruta_post(cliente)
    caplog.set_level(logging.DEBUG, logger="servicio")  # un acceso.debug con el cuerpo sí se capturaría
    r = cliente.post("/prueba", json={"mensaje": "SECRETO123"})
    assert r.status_code == 200
    registros = _registros_de_acceso(caplog)
    assert registros
    for registro in registros:
        assert "SECRETO123" not in json.dumps(registro.__dict__, default=str)
        assert "SECRETO123" not in FormatoJson().format(registro)
    assert "SECRETO123" not in caplog.text


def test_log_no_incluye_cuerpo_en_error_de_validacion(cliente, caplog):
    _cliente_con_ruta_post(cliente)
    caplog.set_level(logging.DEBUG, logger="servicio")
    r = cliente.post("/prueba", json=["SECRETO123"])
    assert r.status_code == 422
    assert "SECRETO123" not in caplog.text
    assert "SECRETO123" not in r.text


def test_log_lleva_id_de_peticion(cliente, caplog):
    with caplog.at_level(logging.INFO):
        r = cliente.get("/api/v1/salud")
    id_respuesta = r.headers["x-request-id"]
    assert id_respuesta
    (registro,) = _registros_de_acceso(caplog)
    linea = json.loads(FormatoJson().format(registro))
    assert linea["id_peticion"] == id_respuesta
    assert (linea["metodo"], linea["ruta"], linea["estado"]) == ("GET", "/api/v1/salud", 200)
    assert linea["ms"] >= 0


def test_el_id_no_se_toma_del_cliente(cliente):
    r = cliente.get("/api/v1/salud", headers={"X-Request-ID": "inyectado\nfalso"})
    assert r.headers["x-request-id"] != "inyectado\nfalso"


def test_log_no_incluye_la_query(cliente, caplog):
    caplog.set_level(logging.DEBUG, logger="servicio")
    cliente.get("/api/v1/salud?token=SECRETO123")
    registros = _registros_de_acceso(caplog)
    assert registros
    for registro in registros:
        assert "SECRETO123" not in json.dumps(registro.__dict__, default=str)
        assert "SECRETO123" not in FormatoJson().format(registro)
    assert "SECRETO123" not in caplog.text


def test_un_500_deja_linea_de_acceso_id_y_respuesta_error_sin_filtrar_el_detalle(settings, caplog):
    app = create_app(settings)

    @app.get("/roto")
    def roto():
        raise RuntimeError("SECRETO123")

    caplog.set_level(logging.DEBUG, logger="servicio")
    r = TestClient(app, raise_server_exceptions=False).get("/roto?token=SECRETO123")
    assert r.status_code == 500
    assert r.json() == {"detalle": "Error interno.", "codigo": "error_interno"}
    assert r.headers["x-request-id"]
    (registro,) = _registros_de_acceso(caplog)
    linea = json.loads(FormatoJson().format(registro))
    assert (linea["metodo"], linea["ruta"], linea["estado"]) == ("GET", "/roto", 500)
    assert linea["id_peticion"] == r.headers["x-request-id"]
    for rec in caplog.records:
        assert "SECRETO123" not in json.dumps(rec.__dict__, default=str)
        assert "SECRETO123" not in FormatoJson().format(rec)
    assert "SECRETO123" not in caplog.text
    assert "SECRETO123" not in r.text
