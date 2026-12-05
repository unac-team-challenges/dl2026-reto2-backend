import json
import logging

from app.logging import FormatoJson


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
    with caplog.at_level(logging.DEBUG):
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
    with caplog.at_level(logging.DEBUG):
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
