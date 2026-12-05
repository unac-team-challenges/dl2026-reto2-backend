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
    assert verificar("el 34 %", R(captado=0.5, llamados=34.0)) is False  # 34.0 es un conteo, no un porcentaje
    assert (
        verificar("el 34 %", R(captado=0.5, escenario="34 %")) is True
    )  # porcentaje explícito en el resultado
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


# ----------------------------------------------------------------- separadores de miles


@pytest.mark.parametrize(
    "texto",
    [
        "120.000 clientes",
        "120 000 clientes",
        "120.000.000 clientes",
        "120 000 000 clientes",
        "1,200,000 clientes",
        "120\u00a0000 clientes",  # espacio duro
        "120\u202f000 clientes",  # espacio duro fino
        "1.200 clientes",
    ],
)
def test_separador_de_miles_es_un_solo_numero_y_no_deja_pasar_cifras_inventadas(r, texto):
    assert verificar(texto, r) is False  # clientes=120, no 120000


@pytest.mark.parametrize(
    "texto",
    ["120.000 clientes", "120 000 clientes", "120000 clientes", "120\u00a0000 clientes"],
)
def test_miles_coinciden_con_el_valor_completo(texto):
    class G(BaseModel):
        clientes: int = 120_000

    assert verificar(texto, G()) is True
    assert verificar(texto, R()) is False


def test_miles_con_decimales_y_varios_grupos():
    class G(BaseModel):
        x: float = 1234.5
        y: int = 120_000_000

    assert verificar("1.234,5 clientes y 120.000.000", G()) is True
    assert verificar("1.234,5 clientes y 120.000.001", G()) is False


def test_miles_no_son_un_numero_suelto_con_ceros():
    class G(BaseModel):
        a: int = 120
        b: int = 0

    assert verificar("120.000", G()) is False
    assert verificar("120 000", G()) is False


def test_decimales_con_coma_o_punto_siguen_siendo_decimales():
    class G(BaseModel):
        a: float = 34.5
        b: float = 0.34
        c: float = 0.123
        d: float = 0.4123

    assert verificar("34,5", G()) is True
    assert verificar("0.34", G()) is True
    assert verificar("0,123", G()) is True  # tres decimales con coma (Spearman) no son miles
    assert verificar("0.123", G()) is True  # un grupo que empieza en 0 no es de miles
    assert verificar("0,4123", G()) is True
    assert verificar("34,5 y 0,34", G()) is True
    assert verificar("345", G()) is False  # ni «34,5» ni «0.34» se leen como enteros
    assert verificar("36", G()) is False
    assert verificar("0,2", G()) is False


def test_numero_pegado_a_otro_sin_espacio_no_se_esconde():
    class G(BaseModel):
        a: int = 41

    assert verificar("41 %,120 clientes", G()) is False  # la coma no esconde el 120
    assert verificar("120.clientes", G()) is False


# ----------------------------------------------------------------- «por ciento»


def test_por_ciento_con_cifra_pasa_si_la_cifra_esta_en_el_resultado(r):
    assert verificar("Captas el 34 por ciento de la demanda.", r) is True
    assert verificar("Captas el 33,7 por  ciento de la demanda.", r) is True
    assert verificar("Llamas al 25 POR CIENTO.", r) is True
    assert verificar("Captas el 37 por ciento de la demanda.", r) is False


@pytest.mark.parametrize(
    "texto",
    [
        "treinta por ciento",
        "cien por ciento",
        "ciento por ciento",
        "cuarenta y uno por ciento",
        "ciento veinte",
    ],
)
def test_por_ciento_con_palabras_se_rechaza(r, texto):
    assert verificar(texto, r) is False


# ----------------------------------------------------------------- fracciones, ordinales y otras palabras


@pytest.mark.parametrize(
    "texto",
    [
        "un tercio de los clientes",
        "un cuarto de la demanda",
        "tres cuartos",
        "el tercero de la lista",
        "en tercer lugar",
        "en cuarto lugar",
        "el quinto perfil",
        "el sexto, el séptimo, el octavo y el noveno",
        "el décimo perfil",
        "en segundo lugar",
        "la segunda opción",
        "una decena de perfiles",
        "un par de clientes",
        "pares de perfiles",
        "un centenar de clientes",
        "un millar de clientes",
        "veintiún clientes",
        "veintiuno clientes",
        "treintaicuatro clientes",
        "treintaiún clientes",
        "cuarentaicinco clientes",
        "cincuenta y uno",
        "cincuentaidós",
        "sesentaitrés",
        "setentaicuatro",
        "ochentaicinco",
        "noventaiséis",
        "dieciocho clientes",
        "doscientas personas",
        "quinientas personas",
        "ambos perfiles",
        "una docena",
        "el triple",
        "el cuádruple",
        "cero clientes",
        "setecientos clientes",
        "ochocientos clientes",
        "novecientos clientes",
    ],
)
def test_fracciones_ordinales_y_prefijos_en_palabras_se_rechazan(r, texto):
    assert verificar(texto, r) is False


def test_palabras_de_las_plantillas_no_se_rechazan(r):
    assert (
        verificar("Llama primero a P16; el primer perfil y la primera fila. Para ti, por si acaso.", r)
        is True
    )
    assert (
        verificar("Decimal, cuarteto y secundario no son números; tampoco el cuartel ni el ordenador.", r)
        is True
    )


# ----------------------------------------------------------------- escala del porcentaje


def test_con_porcentaje_un_conteo_no_vale():
    class C(BaseModel):
        no_molestados: float = 41.0
        clientes: int = 120
        capacidad: float = 0.25

    assert verificar("41 % de los clientes", C()) is False  # no_molestados=41.0 es un conteo
    assert verificar("120 % de los clientes", C()) is False  # clientes=120 es un conteo
    assert verificar("41 por ciento de los clientes", C()) is False
    assert verificar("41 clientes", C()) is True
    assert verificar("41,0 clientes", C()) is True


def test_con_porcentaje_la_fraccion_cruda_no_vale(r):
    assert verificar("0,25 % de capacidad", r) is False  # llamados=0.25 es 25 %
    assert verificar("0.337 %", r) is False
    assert verificar("0,25 de capacidad", r) is True  # sin % vale tal cual
    assert verificar("25 de capacidad", r) is False  # sin % no se multiplica
    assert verificar("25 %", r) is True


def test_porcentaje_explicito_en_el_resultado_vale_con_porcentaje():
    class G(BaseModel):
        texto: str = "tasa 12,5 %"
        n: float = 7.0

    assert verificar("12,5 %", G()) is True
    assert verificar("12,5 por ciento", G()) is True
    assert verificar("7 %", G()) is False
    assert verificar("12,5", G()) is True  # la cifra de la cadena también vale sin %


def test_cero_y_uno_flotantes_son_fracciones_pero_enteros_no():
    class G(BaseModel):
        a: float = 1.0
        b: float = 0.0
        n: int = 1
        m: int = 0

    class H(BaseModel):
        n: int = 1
        m: int = 0

    assert verificar("100 % y 0 %", G()) is True
    assert verificar("100 %", H()) is False
    assert verificar("0 %", H()) is False
    assert verificar("1 y 0", H()) is True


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


@pytest.mark.parametrize(
    "texto",
    [
        "hemos  ganado",
        "hemos\tganado",
        "hemos\nganado",
        "hemos \n\t ganado",
        "llegamos  al piso de azar",
        "llegamos\tal\npiso",
        "llegamos al  piso",
        "somos\t\tel primero",
        "somos  1.º",
        "hemos\u00a0ganado",  # espacio duro
    ],
)
def test_frases_prohibidas_con_cualquier_espacio_en_blanco(r, texto):
    assert verificar(texto, r) is False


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
        "120 " * 3_000,
        "120.000" * 1_500,
        "1,000," * 1_500,
        "1 000 " * 1_700,
        "por " * 2_500,
        "par" + " " * 10_000 + "x",
        "por" + " " * 10_000 + "ciento",
        "34" + " " * 10_000 + "%",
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
                paso=k + 1,
                perfil=f"P{k + 1:02d}",
                parte=round(azar.random(), 4),
                tasa=round(azar.random(), 4),
                clientes_a_llamar=azar.randint(0, 5000),
            )
            for k in range(20)
        ]
        resultado = ResultadoPlan(
            escenario="envio-06",
            capacidad=azar.choice([0.285, 0.125, 0.005, 0.25, round(azar.random(), 3)]),
            captado=round(azar.random(), 4),
            llamados=round(azar.random(), 4),
            no_molestados=round(azar.random() * 1e5, 1),
            filas=filas,
        )
        assert verificar(PLANTILLAS[Intencion.plan](resultado), resultado)


def test_cifra_inventada_sobre_plantilla_real_falla(d):
    resultado = consultar_plan(d, 0.25, None)
    texto = PLANTILLAS[Intencion.plan](resultado).replace("25 %", "26 %", 1)
    assert verificar(texto, resultado) is False


# ----------------------------------------------------------------- bordes (pruebas de mutación)


def test_tolerancia_es_media_unidad_del_ultimo_decimal_escrito():
    class G(BaseModel):
        x: float = 0.34
        y: float = 34.5

    assert verificar("34,0 %", G()) is True
    assert verificar("34,6 %", G()) is False  # 34,6 está a 0,6 de 34
    assert verificar("33,9 %", G()) is False
    assert verificar("34,05 %", G()) is False  # con dos decimales el margen es 0,005
    assert verificar("34,5 %", G()) is False
    # y = 34.5: «34» y «35» están a media unidad, «33» y «36» no
    assert verificar("34 clientes", G()) is True
    assert verificar("35 clientes", G()) is True
    assert verificar("33 clientes", G()) is False
    assert verificar("36 clientes", G()) is False
    assert verificar("34,5 clientes", G()) is True
    assert verificar("34,4 clientes", G()) is False
    assert verificar("34,6 clientes", G()) is False


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("3\u200b7 clientes", False),  # espacio de ancho cero: se lee 37
        ("3\u200b4 %", True),  # y 34 sí está
        ("\u202e34 %", True),  # marca bidi
        ("ga\u00adnamos", False),  # guion blando
        ("hemos\u200b ganado", False),
        ("llegamos al\u2060 piso", False),
        ("ve\u200binte", False),
        ("\ufeff34 %", True),
    ],
)
def test_caracteres_invisibles_cf_no_esconden_cifras_ni_frases(r, texto, esperado):
    assert verificar(texto, r) is esperado


@pytest.mark.parametrize(
    "texto", ["el triple", "triple de clientes", "setecientos", "SETECIENTAS", "novecientos"]
)
def test_mas_palabras_numero(r, texto):
    assert verificar(texto, r) is False


def test_bool_no_cuenta_como_entero():
    class B(BaseModel):
        si: bool = True
        no: bool = False

    assert verificar("Hay 1 caso.", B()) is False
    assert verificar("Hay 0 casos.", B()) is False
    assert verificar("Sí.", B()) is True


def test_claves_de_dict_cuentan():
    assert verificar("el 42", R(tasas={})) is False
    assert verificar("el 42", R(tasas={}, filas=[{42: "x"}])) is True  # clave entera
    assert verificar("el 6", R(tasas={}, filas=[{"envio-06": 1}])) is True  # clave con cifras
    assert verificar("el 9", R(tasas={"mes 9": 1.0})) is True


@pytest.mark.parametrize("contenedor", [tuple, set, frozenset, list])
def test_tuplas_conjuntos_y_listas_se_recorren(contenedor):
    class G(BaseModel):
        x: object = None

    g = G(x=contenedor([8, 23]))
    assert verificar("8 y 23", g) is True
    assert verificar("24", g) is False


def test_contenedores_anidados_mezclados():
    class G(BaseModel):
        x: object = None

    g = G(x=({"a": frozenset({(77,)})}, [{5}]))
    assert verificar("77 y 5", g) is True
    assert verificar("78", g) is False


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("1234.º lugar", False),  # cuatro dígitos no son ordinal: es la cifra 1234
        ("1000º", False),
        ("12345.o", False),
        ("123.º", True),  # hasta tres dígitos sí es ordinal
        ("12.ª", True),
        ("3.er", True),
        ("2ra", True),
    ],
)
def test_ordinales_con_digitos_largos_son_cifras(texto, esperado):
    class V(BaseModel):
        x: int = 0

    assert verificar(texto, V()) is esperado


def test_signo_negativo_en_fracciones_con_porcentaje():
    class N(BaseModel):
        x: float = -0.34
        y: int = -7

    assert verificar("34 %", N()) is True
    assert verificar("7 clientes", N()) is True
    assert verificar("7 %", N()) is False


def test_decimales_de_texto_y_valores_sin_decimales_en_fracciones():
    class G(BaseModel):
        x: float = 0.5

    assert verificar("50 %", G()) is True
    assert verificar("50,0 %", G()) is True
    assert verificar("50,5 %", G()) is False
    assert verificar("0,5", G()) is True
    assert verificar("0,6", G()) is False


def test_resultado_no_modelo_ni_lista_de_modelos_tambien_se_recorre():
    assert verificar("3", [R(clientes=3, tasas={}, filas=[])]) is True
    assert verificar("4", [R(clientes=3, tasas={}, filas=[])]) is False


def test_ordinal_largo_no_se_parte_para_esconder_su_primer_digito():
    class U(BaseModel):
        x: int = 1

    assert verificar("1234.º lugar", U()) is False  # no es «234.º» más un «1» que sí existe


def test_decimales_largos_no_se_leen_como_miles():
    class G(BaseModel):
        a: float = 1.2345
        b: float = 1.234
        c: float = 120.0

    assert verificar("1.2345", G()) is True
    assert verificar("1,2345", G()) is True
    assert verificar("1,234", G()) is True  # una sola coma con tres dígitos es decimal
    assert verificar("120.0000", G()) is True
    assert verificar("120.0000 y 1,234", G()) is True
    assert verificar("1,234,000", G()) is False  # varios grupos con coma sí son miles
