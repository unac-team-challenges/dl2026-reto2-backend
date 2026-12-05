import threading
import time

import pytest
from fastapi.testclient import TestClient

from app.api.deps import obtener_cliente_llm
from app.config import Settings
from app.llm.cliente import ClienteFalso
from app.main import create_app
from tests.conftest import RUTA_FIXTURE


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
    r = cliente.options("/api/v1/salud", headers={"Origin": origen, "Access-Control-Request-Method": "GET"})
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


def _con_cliente(settings, cliente_llm) -> TestClient:
    app = create_app(settings)
    app.dependency_overrides[obtener_cliente_llm] = lambda: cliente_llm
    return TestClient(app)


@pytest.mark.parametrize("disponible", [True, False])
def test_salud_informa_ollama_segun_el_cliente(settings, disponible):
    r = _con_cliente(settings, ClienteFalso(disponible=disponible)).get("/api/v1/salud")
    assert r.json() == {"servicio": "ok", "datos": True, "ollama": disponible}


def test_salud_con_cliente_que_lanza_reporta_false(settings):
    class Roto(ClienteFalso):
        def disponible(self):
            raise RuntimeError("SECRETO123")

    r = _con_cliente(settings, Roto()).get("/api/v1/salud")
    assert (r.status_code, r.json()["ollama"]) == (200, False)


def test_salud_con_ollama_real_falso_mira_el_modelo(servidor):
    url, estado = servidor
    estado["cuerpo"] = b'{"models": [{"name": "qwen3:0.6b"}]}'
    for modelo, esperado in (("qwen3:0.6b", True), ("no-existe:1b", False)):
        app = create_app(Settings(datos_path=RUTA_FIXTURE, ollama_url=url, modelo_ollama=modelo))
        assert TestClient(app).get("/api/v1/salud").json()["ollama"] is esperado


def test_un_chat_colgado_no_deja_a_salud_sin_responder(settings):
    soltar, entro = threading.Event(), threading.Event()

    class Colgado(ClienteFalso):
        def clasificar(self, mensaje):
            entro.set()
            soltar.wait(10)
            return super().clasificar(mensaje)

    http = _con_cliente(settings, Colgado())
    chat = threading.Thread(target=http.post, args=("/api/v1/chat",), kwargs={"json": {"mensaje": "hola"}})
    chat.start()
    try:
        assert entro.wait(5)
        t = time.perf_counter()
        r = http.get("/api/v1/salud")
        assert r.status_code == 200 and r.json()["ollama"] is True
        assert time.perf_counter() - t < 2
    finally:
        soltar.set()
        chat.join(5)


def test_descripcion_de_salud_dice_que_mira_el_modelo():
    op = create_app(Settings()).openapi()["paths"]["/api/v1/salud"]["get"]
    assert "modelo" in op["description"] and "se conecta después" not in op["description"]
