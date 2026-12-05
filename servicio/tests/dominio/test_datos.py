import json

import pytest

from app.dominio.datos import cargar_datos
from app.errores import DatosNoDisponibles
from tests.conftest import RUTA_FIXTURE


def _variante(tmp_path, **cambios):
    d = json.loads(RUTA_FIXTURE.read_text(encoding="utf-8"))
    d.update(cambios)
    ruta = tmp_path / "datos.json"
    ruta.write_text(json.dumps(d), encoding="utf-8")
    return ruta


def test_carga_el_fixture():
    d = cargar_datos(RUTA_FIXTURE)
    assert d.perfiles == ["P01", "P02", "P03", "P04"]
    assert d.por_defecto == "06"
    assert d.escenarios["06"].final is True


def test_archivo_inexistente(tmp_path):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(tmp_path / "no_existe.json")


def test_json_roto(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text("{no es json", encoding="utf-8")
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(ruta)


def test_version_distinta_de_uno(tmp_path):
    with pytest.raises(DatosNoDisponibles, match="versión"):
        cargar_datos(_variante(tmp_path, version=2))


def test_largo_de_clientes_distinto_al_de_perfiles(tmp_path):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(_variante(tmp_path, clientes=[1, 2, 3]))


def test_por_defecto_inexistente(tmp_path):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(_variante(tmp_path, por_defecto="99"))


def test_escenario_con_forma_inexistente(tmp_path):
    d = json.loads(RUTA_FIXTURE.read_text(encoding="utf-8"))
    d["escenarios"]["03"]["forma"] = "no_existe"
    ruta = tmp_path / "datos.json"
    ruta.write_text(json.dumps(d), encoding="utf-8")
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(ruta)


def test_el_mensaje_no_vuelca_el_contenido(tmp_path):
    with pytest.raises(DatosNoDisponibles) as e:
        cargar_datos(_variante(tmp_path, clientes=["SECRETO123"]))
    assert "SECRETO123" not in e.value.detalle


def _con(tmp_path, editar):
    d = json.loads(RUTA_FIXTURE.read_text(encoding="utf-8"))
    editar(d)
    ruta = tmp_path / "datos.json"
    ruta.write_text(json.dumps(d), encoding="utf-8")  # json.dumps escribe NaN/Infinity tal cual
    return ruta


@pytest.mark.parametrize(
    "editar",
    [
        lambda d: d.update(clientes=[-1, 20, 30, 40]),
        lambda d: d.update(clientes=[0, 0, 0, 0]),
        lambda d: d["formas"].update(fuerte=[float("nan"), 1, 1, 1]),
        lambda d: d["formas"].update(fuerte=[float("inf"), 1, 1, 1]),
        lambda d: d["formas"].update(fuerte=[-1, 1, 1, 1]),
        lambda d: d["formas"].update(fuerte=[0, 0, 0, 0]),
        lambda d: d.update(perfiles=[], clientes=[], formas={"fuerte": [], "plana": []}, historia={}),
        lambda d: d.update(perfiles=["P01", "P01", "P03", "P04"]),
        lambda d: d["escenarios"]["03"].update(nivel=float("nan")),
        lambda d: d["escenarios"]["03"].update(gamma=float("inf")),
        lambda d: (d["escenarios"]["03"].update(gamma=-1), d["formas"].update(fuerte=[0, 1, 1, 1])),
    ],
    ids=["clientes_negativos", "clientes_cero", "forma_nan", "forma_inf", "forma_negativa", "forma_cero",
         "sin_perfiles", "perfiles_repetidos", "nivel_nan", "gamma_inf", "gamma_negativa_con_forma_cero"],
)
def test_datos_semanticamente_invalidos_son_503(tmp_path, editar):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(_con(tmp_path, editar))


def test_version_enorme_no_se_vuelca(tmp_path):
    with pytest.raises(DatosNoDisponibles) as e:
        cargar_datos(_variante(tmp_path, version="V" * 100_000))
    assert "VVVV" not in e.value.detalle
    assert e.value.detalle == "datos.json trae una versión no reconocida; se esperaba la versión 1."


def test_version_entera_enorme_no_se_vuelca(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text('{"version": ' + "9" * 100_000 + "}", encoding="utf-8")
    with pytest.raises(DatosNoDisponibles) as e:
        cargar_datos(ruta)
    assert "9999" not in e.value.detalle
    assert len(e.value.detalle) <= 200


@pytest.mark.parametrize(
    ("version", "texto"),
    [(2, "versión 2;"), (123456, "versión 123456;"), (1234567, "una versión no reconocida"),
     (-5, "versión -5;"), (True, "una versión no reconocida"), (1.0, "una versión no reconocida"),
     ("1", "una versión no reconocida"), (None, "una versión no reconocida")],
)
def test_version_solo_se_muestra_si_es_un_entero_corto(tmp_path, version, texto):
    with pytest.raises(DatosNoDisponibles) as e:
        cargar_datos(_variante(tmp_path, version=version))
    assert texto in e.value.detalle


def test_campos_sin_claves_dinamicas(tmp_path):
    def editar(d):
        d["escenarios"]["SECRETO_CLAVE"] = {"forma": 5}
        d["formas"]["SECRETO_CLAVE"] = ["SECRETO_VALOR"]
        d["historia"]["SECRETO_CLAVE"] = ["SECRETO_VALOR"]
        d["evidencia"]["meses"]["SECRETO_CLAVE"] = {}
        d["procedencia"]["SECRETO_CLAVE"] = {}

    with pytest.raises(DatosNoDisponibles) as e:
        cargar_datos(_con(tmp_path, editar))
    assert "SECRETO" not in e.value.detalle
    for campo in ("escenarios", "formas", "historia", "evidencia", "procedencia"):
        assert campo in e.value.detalle


def test_campos_de_validacion_cruzada_dicen_contenido(tmp_path):
    with pytest.raises(DatosNoDisponibles) as e:
        cargar_datos(_variante(tmp_path, clientes=[1, 2, 3]))
    assert e.value.detalle == "datos.json no cumple el contrato (campos: (contenido))."


def test_el_mensaje_se_trunca_a_200(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text('{"version": 1}', encoding="utf-8")
    with pytest.raises(DatosNoDisponibles) as e:
        cargar_datos(ruta)
    assert 100 < len(e.value.detalle) <= 200


def test_anidamiento_extremo_es_503(tmp_path):
    ruta = tmp_path / "datos.json"
    ruta.write_text("[" * 200_000, encoding="utf-8")
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(ruta)


@pytest.mark.parametrize(
    "editar",
    [
        lambda d: d.update(clientes=["10", 20, 30, 40]),
        lambda d: d.update(clientes=[10.0, 20, 30, 40]),
        lambda d: d.update(clientes=[True, 20, 30, 40]),
        lambda d: d["escenarios"]["03"].update(final="no"),
        lambda d: d["escenarios"]["03"].update(final=0),
        lambda d: d["escenarios"]["03"].update(nivel="0.2"),
        lambda d: d["escenarios"]["03"].update(nivel=True),
        lambda d: d["formas"].update(fuerte=["2", 1, 0.5, 0.25]),
        lambda d: d["kaggle"].update(privado_primero="0.01"),
        lambda d: d.update(perfiles=[1, 2, 3, 4]),
    ],
    ids=["clientes_texto", "clientes_float", "clientes_bool", "final_texto", "final_int", "nivel_texto",
         "nivel_bool", "forma_texto", "kaggle_texto", "perfiles_int"],
)
def test_modo_estricto_no_convierte_tipos(tmp_path, editar):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(_con(tmp_path, editar))


def test_los_enteros_json_valen_como_float(tmp_path):
    def editar(d):
        d["escenarios"]["03"].update(nivel=1, gamma=1)
        d["kaggle"].update(privado_primero=1)

    d = cargar_datos(_con(tmp_path, editar))
    assert d.escenarios["03"].nivel == 1.0


def test_linea_base_es_opcional(tmp_path):
    d = cargar_datos(_con(tmp_path, lambda d: d["evidencia"].pop("linea_base")))
    assert d.evidencia.linea_base is None


def test_con_linea_base_se_lee():
    d = cargar_datos(RUTA_FIXTURE)
    assert d.evidencia.linea_base.modelo == 0.01
    assert d.evidencia.linea_base.historica == 0.02


def _quitar(d, ruta):
    for clave in ruta[:-1]:
        d = d[clave]
    del d[ruta[-1]]


CAMPOS_REQUERIDOS = [
    ("version",), ("perfiles",), ("matriz",), ("matriz", "filas"), ("matriz", "columnas"), ("clientes",),
    ("formas",), ("escenarios",), ("por_defecto",), ("historia",), ("kaggle",), ("evidencia",),
    ("procedencia",),
    *[("escenarios", "03", c) for c in
      ("forma", "nivel", "gamma", "nombre", "mae_publico", "mae_privado", "final")],
    ("kaggle", "privado_primero"), ("kaggle", "privado_decimo"),
    ("evidencia", "capacidad"), ("evidencia", "meses"), ("evidencia", "prediccion"), ("evidencia", "regla"),
    *[("evidencia", "meses", "2025-06", c) for c in ("nivel", "modelo", "perfecto", "spearman")],
    *[("evidencia", "regla", c) for c in ("p05", "mediana", "p95", "real")],
    ("evidencia", "linea_base", "modelo"), ("evidencia", "linea_base", "historica"),
    ("procedencia", "03", "md5"), ("procedencia", "03", "commit"),
]


@pytest.mark.parametrize("ruta", CAMPOS_REQUERIDOS, ids=[".".join(r) for r in CAMPOS_REQUERIDOS])
def test_campo_requerido_faltante_es_503(tmp_path, ruta):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(_con(tmp_path, lambda d: _quitar(d, ruta)))


def test_campos_extra_aditivos_se_aceptan(tmp_path):
    def editar(d):
        d["nuevo"] = {"a": 1}
        d["matriz"]["extra"] = 1
        d["escenarios"]["03"]["extra"] = "x"
        d["kaggle"]["extra"] = 1
        d["evidencia"]["extra"] = 1
        d["evidencia"]["meses"]["2025-06"]["extra"] = 1
        d["evidencia"]["regla"]["extra"] = 1
        d["evidencia"]["linea_base"]["extra"] = 1
        d["procedencia"]["03"]["extra"] = 1

    d = cargar_datos(_con(tmp_path, editar))
    assert d.perfiles == ["P01", "P02", "P03", "P04"]
    assert not hasattr(d, "nuevo")


def test_el_fixture_carga_completo():
    d = cargar_datos(RUTA_FIXTURE)
    assert d.matriz.filas == ["alta", "baja"]
    assert d.clientes == [10, 20, 30, 40]
    assert d.formas["fuerte"] == [2, 1, 0.5, 0.25]
    assert d.escenarios["03"].final is False
    assert d.historia["2025-06"] == [0.5, 0.35, 0.2, 0.15]
    assert d.procedencia["03"].commit == "abc1234"
    assert d.evidencia.regla.mediana == 0.02


@pytest.mark.parametrize(
    "editar",
    [
        lambda d: d["formas"].update(fuerte=[2, 1, 0.5]),
        lambda d: d["formas"].update(plana=[1, 1, 1, 1, 1]),
        lambda d: d["historia"].update({"2025-05": [0.4, 0.3, 0.2]}),
        lambda d: d["historia"].update({"2025-07": [0.4, 0.3, 0.2, 0.1, 0.0]}),
        lambda d: d.update(clientes=[10, 20, 30, 40, 50]),
        lambda d: d.update(perfiles=["P01", "P02", "P03"]),
    ],
    ids=["forma_corta", "forma_larga", "historia_corta", "historia_larga", "clientes_largo",
         "perfiles_corto"],
)
def test_largos_distintos_a_perfiles_son_503(tmp_path, editar):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(_con(tmp_path, editar))


@pytest.mark.parametrize(
    "editar",
    [
        lambda d: d["historia"].update({"2025-05": [float("nan"), 0.3, 0.2, 0.1]}),
        lambda d: d["escenarios"]["03"].update(mae_privado=float("nan")),
        lambda d: d["evidencia"]["meses"]["2025-06"].update(modelo=float("inf")),
    ],
    ids=["historia_nan", "mae_nan", "evidencia_inf"],
)
def test_nan_en_campos_que_el_calculo_no_usa_tambien_es_503(tmp_path, editar):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(_con(tmp_path, editar))


@pytest.mark.parametrize("contenido", ["[]", "null", '"texto"', "42"])
def test_json_raiz_que_no_es_objeto_es_503(tmp_path, contenido):
    ruta = tmp_path / "datos.json"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(ruta)


def test_ruta_que_es_un_directorio_es_503(tmp_path):
    with pytest.raises(DatosNoDisponibles):
        cargar_datos(tmp_path)


def test_se_lee_utf8(tmp_path):
    def editar(d):
        d["matriz"]["filas"] = ["≥ 65 %", "25–45 %"]

    assert cargar_datos(_con(tmp_path, editar)).matriz.filas[0] == "≥ 65 %"
