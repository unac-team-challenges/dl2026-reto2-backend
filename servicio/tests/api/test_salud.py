import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def test_salud_sin_datos_ni_ollama_reporta_false(tmp_path):
    app = create_app(Settings(datos_path=tmp_path / "no_existe.json", ollama_url="http://127.0.0.1:1"))
    r = TestClient(app).get("/api/v1/salud")
    assert r.status_code == 200
    assert r.json() == {"servicio": "ok", "datos": False, "ollama": False}


def test_salud_con_datos_validos_reporta_datos_true(cliente):
    assert cliente.get("/api/v1/salud").json() == {"servicio": "ok", "datos": True, "ollama": False}


def test_cors_solo_origenes_permitidos(cliente):
    def preflight(origen: str):
        return cliente.options(
            "/api/v1/salud",
            headers={"Origin": origen, "Access-Control-Request-Method": "GET"},
        )

    assert "access-control-allow-origin" not in preflight("http://evil.example").headers
    permitido = preflight("http://127.0.0.1:5173")
    assert permitido.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"


def test_todos_los_origenes_de_la_lista_estan_permitidos(settings):
    assert set(settings.origenes_cors) == {
        "http://127.0.0.1:5173",
        "http://127.0.0.1:4173",
        "tauri://localhost",
        "http://tauri.localhost",
    }


@pytest.mark.parametrize("origen", sorted(Settings().origenes_cors))
def test_cada_origen_permitido_recibe_su_cabecera(cliente, origen):
    r = cliente.options(
        "/api/v1/salud", headers={"Origin": origen, "Access-Control-Request-Method": "GET"}
    )
    assert r.headers["access-control-allow-origin"] == origen


def test_origen_ajeno_no_recibe_cabecera_en_get(cliente):
    r = cliente.get("/api/v1/salud", headers={"Origin": "http://evil.example"})
    assert r.status_code == 200
    assert "access-control-allow-origin" not in r.headers


def test_salud_vive_sin_datos(tmp_path):
    app = create_app(Settings(datos_path=tmp_path / "no_existe.json", ollama_url="http://127.0.0.1:1"))
    r = TestClient(app).get("/api/v1/salud")
    assert r.status_code == 200
    assert r.json()["servicio"] == "ok"
