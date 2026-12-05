import uvicorn

from app.main import ejecutar


def test_ejecutar_arranca_en_loopback_sin_log_de_acceso_de_uvicorn(monkeypatch):
    # El access log de uvicorn escribe la query string; el middleware propio ya registra lo necesario.
    llamadas = []
    monkeypatch.setattr(uvicorn, "run", lambda *a, **kw: llamadas.append(kw))
    ejecutar()
    (kw,) = llamadas
    assert kw["host"] == "127.0.0.1"
    assert kw["access_log"] is False
