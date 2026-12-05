import time

import pytest

from app.chat.intenciones import Intencion
from app.chat.palabras_clave import clasificar_por_palabras


@pytest.mark.parametrize(
    ("mensaje", "intencion", "parametros"),
    [
        ("plan al 25 %", Intencion.plan, {"capacidad": 0.25}),
        ("Plan al 25%", Intencion.plan, {"capacidad": 0.25}),
        ("plan con 12,5 por ciento", Intencion.plan, {"capacidad": 0.125}),
        ("a quién llamo primero", Intencion.plan, {}),
        ("plan al 30 % con el escenario 06", Intencion.plan, {"capacidad": 0.3, "escenario": "06"}),
        ("plan con envio-03", Intencion.plan, {"escenario": "envio-03"}),
        ("por qué P16 está primero", Intencion.perfil, {"perfil": "P16"}),
        ("explícame el perfil p3", Intencion.perfil, {"perfil": "P03"}),
        ("cómo está el perfil 7", Intencion.perfil, {"perfil": "P07"}),
        ("compara escenarios", Intencion.escenarios, {}),
        ("historia de P03", Intencion.historia, {"perfil": "P03"}),
        ("tasa mes a mes del perfil P05", Intencion.historia, {"perfil": "P05"}),
        ("qué tan bien lo hace el modelo", Intencion.evidencia, {}),
        ("resultado privado en Kaggle", Intencion.evidencia, {}),
        ("qué puedo preguntar", Intencion.ayuda, {}),
        ("ayuda", Intencion.ayuda, {}),
        ("receta de lasaña", Intencion.fuera_de_alcance, {}),
        ("¿llamo a este cliente?", Intencion.fuera_de_alcance, {}),
    ],
)
def test_casos(mensaje, intencion, parametros):
    c = clasificar_por_palabras(mensaje)
    assert c.intencion == intencion
    assert c.parametros == parametros


@pytest.mark.parametrize("mensaje", ["", "   ", "\n\t", "\x00", "ñ" * 10, "💥"])
def test_vacio_o_raro_es_fuera_de_alcance(mensaje):
    assert clasificar_por_palabras(mensaje).intencion == Intencion.fuera_de_alcance


def test_mensaje_gigante_no_revienta_ni_tarda():
    gigante = "plan al 25 % " + "a" * 1_000_000 + " P16 " * 50_000
    t = time.perf_counter()
    c = clasificar_por_palabras(gigante)
    assert time.perf_counter() - t < 1
    assert c.intencion == Intencion.plan
    assert c.parametros["capacidad"] == 0.25


def test_mensaje_patologico_sin_retroceso_catastrofico():
    t = time.perf_counter()
    clasificar_por_palabras("1" * 5000 + "," + "1" * 5000 + " % " * 1000)
    assert time.perf_counter() - t < 1


def test_perfil_en_minusculas_se_normaliza():
    assert clasificar_por_palabras("historia de p16").parametros == {"perfil": "P16"}
