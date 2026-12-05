import random
import time

import pytest
from pydantic import BaseModel

from app.chat.candado import verificar
from app.chat.intenciones import PLANTILLAS, Intencion
from app.dominio.consulta import (
    consultar_escenarios,
    consultar_evidencia,
    consultar_historia,
    consultar_perfil,
    consultar_plan,
)
from app.dominio.datos import cargar_datos
from app.schemas.consultas import FilaPlan, ResultadoPlan
from tests.conftest import RUTA_FIXTURE


class R(BaseModel):
    captado: float = 0.337
    llamados: float = 0.25
    clientes: int = 120
    no_molestados: float = 41.0
    perfil: str = "P16"
    escenario: str = "06"
    tasas: dict[str, float] = {"2025-05": 0.4123}
    filas: list[dict] = [{"x": [0.5, {"y": 7}]}]


@pytest.fixture
def r():
    return R()


# ----------------------------------------------------------------- cifras


@pytest.mark.parametrize(
    "texto",
    [
        "Captas el 34 % de la demanda.",  # 0.337 -> 33.7 -> 34
        "Captas el 33,7 % de la demanda.",
        "Captas el 33.7% de la demanda.",
        "Llamas al 25 % y a 120 clientes.",
        "Se evita molestar a 41 clientes (41,0 en total).",
        "Tasa de 41,2 % en mayo.",  # clave 2025-05 ignorada, 0.4123 -> 41.2
        "Un valor de 0,4123 y otro de 0,34.",
        "Anidado: 7 y 0,5.",
        "El escenario 06 va bien.",
        "Sin cifras, solo palabras.",
        "",
    ],
)
def test_cifras_del_resultado_pasan(r, texto):
    assert verificar(texto, r) is True


@pytest.mark.parametrize(
    "texto",
    [
        "Captas el 37 % de la demanda.",
        "Captas el 33,8 % de la demanda.",
        "Llamas a 121 clientes.",
        "Hay 99 clientes.",
        "Tasa de 0,99.",
        "Captas el 34 % y el 52 %.",  # una buena y una inventada
        "Se evita molestar a 4,1 clientes.",
    ],
)
def test_cifra_inventada_falla(r, texto):
    assert verificar(texto, r) is False


def test_porcentaje_coincide_con_fraccion_o_con_valor_en_porcentaje():
    assert verificar("el 34 %", R(captado=0.34)) is True  # fracción
    assert verificar("el 34 %", R(captado=0.5, llamados=34.0)) is True  # ya en porcentaje
    assert verificar("el 34,0 %", R(captado=0.34)) is True  # los decimales del texto no obligan a otra cifra
    assert verificar("el 34,0 %", R(captado=0.337)) is False  # 33,7 no es 34,0
    assert verificar("el 0,34", R(captado=0.34)) is True  # sin % solo vale el valor tal cual
    assert verificar("el 34", R(captado=0.34, llamados=0.5, clientes=1)) is False


def test_sin_cifras_en_el_resultado_cualquier_numero_falla():
    class Vacio(BaseModel):
        nombre: str = "nada"

    assert verificar("Hay 3 cosas.", Vacio()) is False
    assert verificar("Nada que contar.", Vacio()) is True


def test_el_signo_no_cuenta():
    class S(BaseModel):
        spearman: float = -0.35

    assert verificar("Spearman de 0,35.", S()) is True


# ----------------------------------------------------------------- lo que se ignora


@pytest.mark.parametrize(
    "texto",
    [
        "P16 va primero.",
        "p3 y P20 van después.",
        "En 2026 el perfil P16 quedó en el lugar 0.",
        "Datos de 2025-05 y 2025-06.",
        "Queda en el 1.º lugar.",
        "Quedó 2.ª y luego 3.er puesto, 4º también.",
        "Quedó 1.° en el privado.",
    ],
)
def test_perfiles_anios_y_ordinales_no_cuentan(texto):
    class Vacio(BaseModel):
        x: int = 0

    assert verificar(texto, Vacio()) is True


def test_anio_dentro_de_una_cifra_mala_igual_falla():
    class Vacio(BaseModel):
        x: int = 0

    assert verificar("En 2026 hay 55 clientes.", Vacio()) is False


# ----------------------------------------------------------------- números en palabras


@pytest.mark.parametrize(
    "texto",
    [
        "veinte perfiles",
        "Treinta y cuatro por ciento",
        "Hay DOS opciones",
        "Cuarenta clientes",
        "dieciséis perfiles",
        "casi cien clientes",
        "cerca de mil",
        "la MITAD de los clientes",
    ],
)
def test_numeros_en_palabras_se_rechazan(r, texto):
    assert verificar(texto, r) is False


def test_articulos_no_son_numeros(r):
    assert verificar("Una lista y un perfil, uno por uno.", r) is True


# ----------------------------------------------------------------- frases prohibidas


@pytest.mark.parametrize(
    "texto",
    [
        "¡Ganamos!",
        "GANAMOS el reto",
        "Somos 1.º en Kaggle.",
        "somos el primero",
        "Somos primeros",
        "Somos número 1",
        "Llegamos al piso de azar.",
        "llegamos al piso del azar",
        "El simulador ABC da bandas.",
        "según el ABC",
        "bandas del simulador",
    ],
)
def test_frases_prohibidas(r, texto):
    assert verificar(texto, r) is False


def test_frases_prohibidas_con_acentos_y_espacios_raros(r):
    assert verificar("Gánamos", r) is False  # los acentos no sirven para esquivar la frase
    assert verificar("somos\n\n  1.º", r) is False
    assert verificar("hemos ganado", r) is False


def test_palabras_parecidas_inocuas_pasan(r):
    assert verificar("El alfabeto abecedario no es el ABCD.", r) is True


# ----------------------------------------------------------------- estructuras y entradas raras


def test_listas_y_dicts_anidados_se_recorren(r):
    assert verificar("Hay 7.", r) is True
    assert verificar("Hay 8.", r) is False


def test_lista_de_modelos_como_resultado_escenarios():
    d = cargar_datos(RUTA_FIXTURE)
    rs = consultar_escenarios(d)
    assert verificar(PLANTILLAS[Intencion.escenarios](rs), rs) is True
    assert verificar("error privado 0,9999", rs) is False


@pytest.mark.parametrize(
    "texto",
    ["３４ %", "٣٤ %", "²", "①", "１２０", "​34​ %", "34 %", "💥" * 100, "\x00\x01 34"],
)
def test_unicode_raro_no_revienta_y_digitos_exoticos_se_leen(r, texto):
    resultado = verificar(texto, r)
    assert isinstance(resultado, bool)


def test_digitos_de_otra_escritura_no_esconden_cifras_inventadas(r):
    assert verificar("٣٧ %", r) is False  # 37 en dígitos arábigos orientales
    assert verificar("３７ %", r) is False  # ancho completo
    assert verificar("３４ %", r) is True  # 34 en ancho completo sí existe


def test_espacio_duro_entre_cifra_y_porcentaje(r):
    assert verificar("34 %", r) is True


# ----------------------------------------------------------------- rendimiento (sin ReDoS)


@pytest.mark.parametrize(
    "texto",
    [
        "a" * 10_000,
        "1" * 10_000,
        "1," * 5_000,
        "1" * 5_000 + "," + "1" * 5_000,
        "1" + " " * 10_000 + "x",
        "1 " * 5_000,
        "somos " * 1_600,
        "ganamo" * 1_600,
        "P" * 10_000,
        "1." * 5_000 + "º",
        " " * 10_000,
        "ñ́" * 5_000,
        "34 % de la demanda. " * 500,
    ],
)
def test_texto_de_10000_caracteres_es_rapido(r, texto):
    t = time.perf_counter()
    assert isinstance(verificar(texto, r), bool)
    assert time.perf_counter() - t < 1.0


# ----------------------------------------------------------------- las plantillas pasan su propio candado


@pytest.fixture(scope="module")
def d():
    return cargar_datos(RUTA_FIXTURE)


def test_cada_plantilla_pasa_el_candado_con_su_resultado(d):
    casos = {
        Intencion.plan: consultar_plan(d, 0.25, None),
        Intencion.perfil: consultar_perfil(d, "P02", None),
        Intencion.escenarios: consultar_escenarios(d),
        Intencion.historia: consultar_historia(d, "P03"),
        Intencion.evidencia: consultar_evidencia(d),
    }
    for intencion, resultado in casos.items():
        assert verificar(PLANTILLAS[intencion](resultado), resultado), intencion


def test_plantilla_de_plan_pasa_con_valores_aleatorios_y_redondeos_en_la_mitad():
    azar = random.Random(7)
    for _ in range(300):
        filas = [
            FilaPlan(
                paso=k + 1, perfil=f"P{k + 1:02d}", parte=round(azar.random(), 4),
                tasa=round(azar.random(), 4), clientes_a_llamar=azar.randint(0, 5000),
            )
            for k in range(20)
        ]
        resultado = ResultadoPlan(
            escenario="envio-06", capacidad=azar.choice([0.285, 0.125, 0.005, 0.25, round(azar.random(), 3)]),
            captado=round(azar.random(), 4), llamados=round(azar.random(), 4),
            no_molestados=round(azar.random() * 1e5, 1), filas=filas,
        )
        assert verificar(PLANTILLAS[Intencion.plan](resultado), resultado)


def test_cifra_inventada_sobre_plantilla_real_falla(d):
    resultado = consultar_plan(d, 0.25, None)
    texto = PLANTILLAS[Intencion.plan](resultado).replace("25 %", "26 %", 1)
    assert verificar(texto, resultado) is False
