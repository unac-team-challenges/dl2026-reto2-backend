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
