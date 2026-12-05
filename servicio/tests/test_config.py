import pytest
from pydantic import ValidationError

from app.config import Settings

ORIGENES_POR_DEFECTO = [
    "http://127.0.0.1:5173",
    "http://127.0.0.1:4173",
    "tauri://localhost",
    "http://tauri.localhost",
]


def test_solo_escucha_en_loopback():
    assert Settings().host == "127.0.0.1"
    with pytest.raises(ValidationError):
        Settings(host="0.0.0.0")


def test_lee_variables_de_entorno_con_prefijo_dl(monkeypatch):
    monkeypatch.setenv("DL_PUERTO", "8123")
    monkeypatch.setenv("DL_MODELO_OLLAMA", "otro:1b")
    s = Settings()
    assert (s.puerto, s.modelo_ollama) == (8123, "otro:1b")


def test_el_host_tampoco_se_puede_reasignar():
    s = Settings()
    with pytest.raises(ValidationError):
        s.host = "0.0.0.0"


@pytest.mark.parametrize("valor", ['["*"]', '["ftp://x"]', '["http://ok", "*"]', '["localhost:5173"]'])
def test_origenes_cors_rechaza_comodin_y_esquemas_ajenos(monkeypatch, valor):
    monkeypatch.setenv("DL_ORIGENES_CORS", valor)
    with pytest.raises(ValidationError):
        Settings()


def test_origenes_cors_por_defecto_son_validos(monkeypatch):
    assert Settings().origenes_cors == ORIGENES_POR_DEFECTO
    monkeypatch.setenv("DL_ORIGENES_CORS", '["https://ok.example", "tauri://localhost"]')
    assert Settings().origenes_cors == ["https://ok.example", "tauri://localhost"]


def test_plazos_y_concurrencia_del_llm_por_defecto():
    s = Settings()
    assert (s.ollama_timeout_clasificar, s.ollama_timeout_redactar, s.ollama_concurrencia) == (15.0, 30.0, 2)


@pytest.mark.parametrize("campo", ["ollama_timeout_clasificar", "ollama_timeout_redactar"])
@pytest.mark.parametrize("valor", [0, -1, float("nan"), float("inf")])
def test_plazos_del_llm_deben_ser_positivos_y_finitos(campo, valor):
    with pytest.raises(ValidationError):
        Settings(**{campo: valor})


@pytest.mark.parametrize("valor", [0, -1])
def test_concurrencia_del_llm_al_menos_uno(valor):
    with pytest.raises(ValidationError):
        Settings(ollama_concurrencia=valor)
