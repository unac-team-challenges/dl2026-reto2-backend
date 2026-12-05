import pytest
from pydantic import ValidationError

from app.config import Settings


def test_solo_escucha_en_loopback():
    assert Settings().host == "127.0.0.1"
    with pytest.raises(ValidationError):
        Settings(host="0.0.0.0")


def test_lee_variables_de_entorno_con_prefijo_dl(monkeypatch):
    monkeypatch.setenv("DL_PUERTO", "8123")
    monkeypatch.setenv("DL_MODELO_OLLAMA", "otro:1b")
    s = Settings()
    assert (s.puerto, s.modelo_ollama) == (8123, "otro:1b")
