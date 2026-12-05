import pytest

from app.chat.intenciones import (
    FILAS_ESCENARIOS,
    FILAS_PLAN,
    FRASE_AYUDA,
    FRASE_FUERA_DE_ALCANCE,
    PLANTILLAS,
    ClasificacionIntencion,
    Intencion,
)
from app.dominio.consulta import (
    consultar_escenarios,
    consultar_evidencia,
    consultar_historia,
    consultar_perfil,
    consultar_plan,
)
from app.dominio.datos import cargar_datos
from app.schemas.consultas import FilaPlan, ResultadoEscenario, ResultadoPlan
from tests.conftest import RUTA_FIXTURE


@pytest.fixture(scope="module")
def d():
    return cargar_datos(RUTA_FIXTURE)


def test_intenciones_son_las_siete_y_sin_exportar():
    assert {i.value for i in Intencion} == {
        "plan",
        "perfil",
        "escenarios",
        "historia",
        "evidencia",
        "ayuda",
        "fuera_de_alcance",
    }
    assert "exportar" not in Intencion.__members__


def test_cada_intencion_tiene_plantilla():
    assert set(PLANTILLAS) == set(Intencion)


def test_clasificacion_por_defecto_sin_parametros():
    c = ClasificacionIntencion(intencion=Intencion.ayuda)
    assert c.parametros == {}


def test_clasificacion_rechaza_intencion_inventada():
    with pytest.raises(ValueError):
        ClasificacionIntencion(intencion="exportar")


def test_plantilla_plan_muestra_porcentajes_no_fracciones(d):
    texto = PLANTILLAS[Intencion.plan](consultar_plan(d, 0.25, None))
    assert "25 %" in texto
    assert "0.25" not in texto and "0,25" not in texto
    assert "P01" in texto


def test_plantilla_plan_con_numeros_en_formato_espanol(d):
    r = consultar_plan(d, 0.25, None)
    texto = PLANTILLAS[Intencion.plan](r)
    esperado = f"{r.captado * 100:.1f}".replace(".", ",")
    assert f"{esperado} %" in texto


def test_plantilla_perfil(d):
    texto = PLANTILLAS[Intencion.perfil](consultar_perfil(d, "P01", None))
    assert "P01" in texto and "1 de 4" in texto and "10 clientes" in texto


def test_plantilla_escenarios_recibe_la_lista_ordenada(d):
    texto = PLANTILLAS[Intencion.escenarios](consultar_escenarios(d))
    assert texto.index("06") < texto.index("03")  # 06 tiene menor error privado


def test_plantilla_historia(d):
    texto = PLANTILLAS[Intencion.historia](consultar_historia(d, "P03"))
    assert "P03" in texto and "20 %" in texto and "35 %" not in texto


def test_plantilla_evidencia_no_menciona_bandas_ni_victorias(d):
    texto = PLANTILLAS[Intencion.evidencia](consultar_evidencia(d)).lower()
    assert "60 %" in texto
    for prohibida in ("abc", "simulador", "ganamos"):
        assert prohibida not in texto


def test_frases_fijas():
    assert FRASE_FUERA_DE_ALCANCE.startswith("No puedo responder eso. Puedo ayudarte con:")
    assert "plan" in FRASE_AYUDA and "P16" in FRASE_AYUDA
    assert PLANTILLAS[Intencion.fuera_de_alcance](None) == FRASE_FUERA_DE_ALCANCE
    assert PLANTILLAS[Intencion.ayuda](None) == FRASE_AYUDA


def test_plantilla_de_plan_dice_que_el_captado_es_una_proyeccion(d):
    texto = PLANTILLAS[Intencion.plan](consultar_plan(d, 0.25, None))
    assert "se espera captar el " in texto
    assert "captas" not in texto


def _plan(llamar: list[int]) -> ResultadoPlan:
    filas = [
        FilaPlan(paso=k + 1, perfil=f"P{k + 1:02d}", parte=1.0, tasa=0.5, clientes_a_llamar=n)
        for k, n in enumerate(llamar)
    ]
    return ResultadoPlan(
        escenario="envio-06", capacidad=0.25, captado=0.5, llamados=0.25, no_molestados=1.0, filas=filas
    )


def test_plantilla_de_plan_nombra_solo_las_primeras_filas_con_clientes():
    assert FILAS_PLAN == 3
    texto = PLANTILLAS[Intencion.plan](_plan([0, 10, 20, 30, 40, 50]))
    assert "P02" in texto and "P03" in texto and "P04" in texto
    assert "P01" not in texto  # sin clientes a llamar
    assert "P05" not in texto and "P06" not in texto  # pasa del tope


def test_plantilla_de_plan_sin_filas_no_llama_primero():
    assert "Llama primero" not in PLANTILLAS[Intencion.plan](_plan([0, 0]))
    assert "Llama primero" not in PLANTILLAS[Intencion.plan](_plan([]))


def test_plantilla_de_escenarios_nombra_solo_los_primeros():
    assert FILAS_ESCENARIOS == 5
    rs = [
        ResultadoEscenario(
            id=f"{k:02d}",
            nombre=f"nombre{k}",
            forma="f",
            nivel=1.0,
            gamma=1.0,
            mae_publico=0.1,
            mae_privado=0.1,
            final=False,
        )
        for k in range(1, 9)
    ]
    texto = PLANTILLAS[Intencion.escenarios](rs)
    assert "nombre5" in texto
    assert "nombre6" not in texto
