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
