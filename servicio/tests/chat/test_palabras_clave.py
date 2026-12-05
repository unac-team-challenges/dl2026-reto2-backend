import time

import pytest

from app.chat.intenciones import Intencion
from app.chat.palabras_clave import MAX_CARACTERES, clasificar_por_palabras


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


# ----------------------------------------------------------------- capacidad anclada


@pytest.mark.parametrize(
    "mensaje",
    [
        "plan al 250 %",  # fuera de 0-100: ningún valor antes que uno mal leído
        "plan al 101 %",
        "plan al 1000 %",
        "plan al -10 %",
        "plan al +10 %",
        "plan al 1e2 %",
        "plan al 1e-2 %",
        "plan al 0.5.5 %",
        "plan al 12,56789 %",
        "plan al 10-20 %",
        "plan 25%5",
        "plan al 25 %5",
        "plan al 99999999 por ciento",
    ],
)
def test_capacidad_mal_formada_o_fuera_de_rango_no_se_devuelve(mensaje):
    c = clasificar_por_palabras(mensaje)
    assert c.intencion == Intencion.plan
    assert "capacidad" not in c.parametros


@pytest.mark.parametrize(
    ("mensaje", "capacidad"),
    [
        ("plan al 0 %", 0.0),
        ("plan al 100 %", 1.0),
        ("plan al 100,0 %", 1.0),
        ("plan al 99,9 por ciento", 0.999),
        ("plan al 0,5 %", 0.005),
        ("plan: 25%.", 0.25),
        ("¿plan al 25 %?", 0.25),
        ("plan (25 %)", 0.25),
        ("PLAN AL 25 POR CIENTO", 0.25),
        ("plan al 25 % o al 30 %", 0.25),
    ],
)
def test_capacidad_valida_sale_entre_0_y_1(mensaje, capacidad):
    c = clasificar_por_palabras(mensaje)
    assert c.parametros["capacidad"] == pytest.approx(capacidad)
    assert 0 <= c.parametros["capacidad"] <= 1


@pytest.mark.parametrize("n", range(0, 101, 7))
def test_capacidad_siempre_en_0_1(n):
    assert 0 <= clasificar_por_palabras(f"plan al {n} %").parametros["capacidad"] <= 1


# ----------------------------------------------------------------- perfil antes que escenario, ayuda al final


def test_perfil_con_escenario_es_perfil_con_los_dos_parametros():
    c = clasificar_por_palabras("¿por qué P16 está primero en el escenario 06?")
    assert c.intencion == Intencion.perfil
    assert c.parametros == {"perfil": "P16", "escenario": "06"}


def test_perfil_con_envio():
    c = clasificar_por_palabras("explica el perfil 4 en envio 06")
    assert (c.intencion, c.parametros) == (Intencion.perfil, {"perfil": "P04", "escenario": "envio-06"})


@pytest.mark.parametrize(
    "mensaje",
    [
        "compara P16 con P03",
        "P16 y P03, ¿cuál va primero?",
        "perfil P16 o perfil P03",
    ],
)
def test_dos_perfiles_distintos_es_escenarios_sin_parametros(mensaje):
    c = clasificar_por_palabras(mensaje)
    assert (c.intencion, c.parametros) == (Intencion.escenarios, {})


def test_mismo_perfil_repetido_sigue_siendo_perfil():
    c = clasificar_por_palabras("P16 y otra vez p16, ¿por qué primero?")
    assert (c.intencion, c.parametros) == (Intencion.perfil, {"perfil": "P16"})


def test_solo_escenario_sigue_siendo_escenarios():
    assert clasificar_por_palabras("háblame del escenario 06").intencion == Intencion.escenarios


@pytest.mark.parametrize(
    ("mensaje", "intencion"),
    [
        ("no necesito ayuda, quiero el plan", Intencion.plan),
        ("ayuda con el plan al 25 %", Intencion.plan),
        ("ayúdame con la historia de P03", Intencion.historia),
        ("ayuda: ¿qué tan bien lo hace el modelo?", Intencion.evidencia),
        ("¿qué puedes hacer con el perfil P16?", Intencion.perfil),
        ("ayuda, compara escenarios", Intencion.escenarios),
        ("ayuda", Intencion.ayuda),
        ("necesito ayuda", Intencion.ayuda),
        ("¿qué puedo preguntar?", Intencion.ayuda),
    ],
)
def test_ayuda_solo_si_no_hay_otra_intencion(mensaje, intencion):
    assert clasificar_por_palabras(mensaje).intencion == intencion


# ----------------------------------------------------------------- tope de 2000 caracteres


def test_solo_se_lee_el_mensaje_hasta_el_tope():
    relleno = "a" * (MAX_CARACTERES - 5)
    dentro = f"{relleno} plan"  # termina justo en el tope
    fuera = f"{relleno} plan" + " al 25 %"
    assert len(dentro) == MAX_CARACTERES
    assert clasificar_por_palabras(dentro).intencion == Intencion.plan
    c = clasificar_por_palabras(fuera)  # el «al 25 %» queda después del tope
    assert c.intencion == Intencion.plan
    assert c.parametros == {}


def test_una_palabra_que_cruza_el_tope_no_cuenta():
    relleno = "a" * (MAX_CARACTERES - 3)
    assert clasificar_por_palabras(f"{relleno} plan").intencion == Intencion.fuera_de_alcance
    assert clasificar_por_palabras("plan " + "a" * (MAX_CARACTERES * 2)).intencion == Intencion.plan
    assert clasificar_por_palabras("a" * MAX_CARACTERES + " plan").intencion == Intencion.fuera_de_alcance
