import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import app.llm.cliente as cliente_mod
from app.chat.intenciones import ClasificacionIntencion, Intencion
from app.llm.cliente import MAX_MENSAJE, ClienteFalso, ClienteLLM, ClienteOllama


def _puerto_muerto() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---------------------------------------------------------------- ClienteFalso


def test_cliente_falso_implementa_el_protocolo():
    assert isinstance(ClienteFalso(), ClienteLLM)


def test_cliente_falso_por_defecto_es_fuera_de_alcance_y_disponible():
    f = ClienteFalso()
    assert f.clasificar("hola").intencion == Intencion.fuera_de_alcance
    assert f.disponible() is True
    assert f.redactar("p", "r") == ""


def test_cliente_falso_configurable_y_registra_llamadas():
    clasif = ClasificacionIntencion(intencion=Intencion.plan, parametros={"capacidad": 0.25})
    f = ClienteFalso(clasificacion=clasif, texto="Capta 37 %", disponible=False)
    assert f.clasificar("plan") == clasif
    assert f.redactar("plan", "captado 34 %") == "Capta 37 %"
    assert f.disponible() is False
    assert f.mensajes == ["plan"]
    assert f.redacciones == [("plan", "captado 34 %")]


def test_cliente_falso_puede_fallar():
    f = ClienteFalso(falla=RuntimeError("boom"))
    with pytest.raises(RuntimeError):
        f.clasificar("x")
    with pytest.raises(RuntimeError):
        f.redactar("x", "y")


# ---------------------------------------------------------------- ClienteOllama con dobles


class _Estructurado:
    def __init__(self, salida):
        self.salida = salida
        self.entradas = []

    def invoke(self, mensajes):
        self.entradas.append(mensajes)
        if isinstance(self.salida, Exception):
            raise self.salida
        return self.salida


class _Msg:
    def __init__(self, content):
        self.content = content


class _ChatFalso:
    """Doble de `ChatOllama`: guarda cómo se construyó y qué esquema pidió."""

    ultimo = None
    salida = None
    respuesta = _Msg("Texto redactado")

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.esquema = None
        self.metodo_args = None
        self.estructurado = _Estructurado(type(self).salida)
        self.entradas = []
        type(self).ultimo = self

    def with_structured_output(self, schema, **kwargs):
        self.esquema = schema
        self.metodo_args = kwargs
        return self.estructurado

    def invoke(self, mensajes):
        self.entradas.append(mensajes)
        if isinstance(type(self).respuesta, Exception):
            raise type(self).respuesta
        return type(self).respuesta


@pytest.fixture
def chat(monkeypatch):
    _ChatFalso.salida = None
    _ChatFalso.respuesta = _Msg("Texto redactado")
    monkeypatch.setattr(cliente_mod, "ChatOllama", _ChatFalso)
    return _ChatFalso


def _salida(**campos):
    return cliente_mod._Salida(**campos)


def test_se_construye_segun_la_documentacion(chat):
    ClienteOllama("qwen3:0.6b", "http://127.0.0.1:11434", timeout=7)
    kw = chat.ultimo.kwargs
    assert kw["model"] == "qwen3:0.6b"
    assert kw["base_url"] == "http://127.0.0.1:11434"
    assert kw["temperature"] == 0
    assert kw["client_kwargs"] == {"timeout": 7}


def test_esquema_estructurado_tiene_enum_cerrado_de_intenciones(chat):
    ClienteOllama("m", "http://127.0.0.1:1")
    esquema = chat.ultimo.esquema.model_json_schema()
    assert set(esquema["$defs"]["Intencion"]["enum"]) == {i.value for i in Intencion}
    assert chat.ultimo.metodo_args == {"method": "json_schema"}


def test_clasificar_devuelve_intencion_y_parametros(chat):
    chat.salida = _salida(intencion="plan", capacidad=0.25, perfil=" p16 ", escenario="06")
    c = ClienteOllama("m", "u").clasificar("plan al 25 %")
    assert c.intencion == Intencion.plan
    assert c.parametros == {"capacidad": 0.25, "perfil": "P16", "escenario": "06"}


def test_clasificar_omite_parametros_vacios(chat):
    chat.salida = _salida(intencion="evidencia", perfil="  ", escenario="")
    assert ClienteOllama("m", "u").clasificar("x").parametros == {}


def test_clasificar_acepta_dict_del_modelo(chat):
    chat.salida = {"intencion": "historia", "perfil": "P03"}
    c = ClienteOllama("m", "u").clasificar("historia de P03")
    assert (c.intencion, c.parametros) == (Intencion.historia, {"perfil": "P03"})


@pytest.mark.parametrize(
    "salida",
    [
        {"intencion": "exportar"},
        {"intencion": "inventada", "perfil": "P01"},
        {"intencion": None},
        {},
        {"intencion": "plan", "capacidad": "mucha"},
        None,
        "texto suelto",
        RuntimeError("Ollama se cayó"),
        TimeoutError(),
    ],
)
def test_salida_invalida_o_excepcion_es_fuera_de_alcance(chat, salida):
    chat.salida = salida
    c = ClienteOllama("m", "u").clasificar("lo que sea")
    assert c.intencion == Intencion.fuera_de_alcance
    assert c.parametros == {}


def test_clasificar_manda_solo_el_mensaje_acotado(chat):
    chat.salida = _salida(intencion="ayuda")
    ClienteOllama("m", "u").clasificar("x" * 50_000)
    sistema, humano = chat.ultimo.estructurado.entradas[0]
    assert sistema[0] == "system" and "fuera_de_alcance" in sistema[1]
    assert humano[0] == "human" and len(humano[1]) == MAX_MENSAJE


def test_redactar_manda_pregunta_y_resultado_formateado_y_devuelve_el_texto(chat):
    texto = ClienteOllama("m", "u").redactar("plan al 25 %", "captado: 34 %")
    assert texto == "Texto redactado"
    sistema, humano = chat.ultimo.entradas[0]
    assert "no" in sistema[1].lower() and "número" in sistema[1]
    assert "plan al 25 %" in humano[1] and "captado: 34 %" in humano[1]


def test_redactar_con_contenido_que_no_es_texto_lanza(chat):
    chat.respuesta = _Msg([{"type": "text", "text": "hola"}])
    with pytest.raises(TypeError):
        ClienteOllama("m", "u").redactar("p", "r")


def test_redactar_propaga_el_error_para_que_el_orquestador_use_la_plantilla(chat):
    chat.respuesta = RuntimeError("sin modelo")
    with pytest.raises(RuntimeError):
        ClienteOllama("m", "u").redactar("p", "r")


def test_implementa_el_protocolo(chat):
    assert isinstance(ClienteOllama("m", "u"), ClienteLLM)


# ---------------------------------------------------------------- ClienteOllama real (sin Ollama)


def test_real_con_puerto_muerto_clasifica_fuera_de_alcance_sin_lanzar():
    c = ClienteOllama("qwen3:0.6b", f"http://127.0.0.1:{_puerto_muerto()}", timeout=2)
    assert c.clasificar("plan al 25 %").intencion == Intencion.fuera_de_alcance


def test_real_con_puerto_muerto_redactar_lanza():
    c = ClienteOllama("qwen3:0.6b", f"http://127.0.0.1:{_puerto_muerto()}", timeout=2)
    with pytest.raises(Exception):  # noqa: B017  - el tipo lo decide httpx/ollama
        c.redactar("p", "r")


def test_disponible_false_con_puerto_muerto_y_rapido():
    c = ClienteOllama("m", f"http://127.0.0.1:{_puerto_muerto()}")
    t = time.perf_counter()
    assert c.disponible() is False
    assert time.perf_counter() - t < 3


@pytest.mark.parametrize("url", ["", "no es url", "file:///etc/passwd", "ftp://127.0.0.1", "http://"])
def test_disponible_false_con_urls_raras(url):
    assert ClienteOllama("m", url).disponible() is False


@pytest.fixture
def servidor():
    estado = {"codigo": 200}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            estado["ruta"] = self.path
            self.send_response(estado["codigo"])
            self.end_headers()
            self.wfile.write(b'{"models": []}')

        def log_message(self, *a):
            pass

    s = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_port}", estado
    s.shutdown()
    s.server_close()


def test_disponible_true_si_ollama_responde(servidor):
    url, estado = servidor
    assert ClienteOllama("m", url + "/").disponible() is True
    assert estado["ruta"] == "/api/tags"


def test_disponible_false_si_responde_con_error(servidor):
    url, estado = servidor
    estado["codigo"] = 500
    assert ClienteOllama("m", url).disponible() is False
