"""El contrato `openapi.json` es lo que el frontend usa para generar sus tipos: debe coincidir con la app."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from openapi_spec_validator import validate

from scripts import exportar_openapi
from scripts.exportar_openapi import MENSAJE_DESACTUALIZADO, RUTA_OPENAPI, generar

RAIZ = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def spec() -> dict:
    return json.loads(generar())


def _operaciones(spec: dict):
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            yield ruta, metodo, op


def test_openapi_json_esta_al_dia():
    actual = RUTA_OPENAPI.read_text(encoding="utf-8") if RUTA_OPENAPI.exists() else ""
    assert actual == generar(), MENSAJE_DESACTUALIZADO


def test_operation_id_exactos(spec):
    ids = [op["operationId"] for _, _, op in _operaciones(spec)]
    assert len(ids) == len(set(ids))
    assert set(ids) == {"obtener_salud", "enviar_chat"}


def test_todas_las_rutas_bajo_api_v1(spec):
    assert spec["paths"]
    assert all(ruta.startswith("/api/v1/") for ruta in spec["paths"])


def test_solo_chat_es_post_y_salud_es_get(spec):
    metodos = {(ruta, metodo) for ruta, metodo, _ in _operaciones(spec)}
    assert metodos == {("/api/v1/salud", "get"), ("/api/v1/chat", "post")}


def test_chat_declara_422_y_503_con_RespuestaError(spec):
    respuestas = spec["paths"]["/api/v1/chat"]["post"]["responses"]
    for codigo in ("422", "503"):
        esquema = respuestas[codigo]["content"]["application/json"]["schema"]
        assert esquema == {"$ref": "#/components/schemas/RespuestaError"}, codigo


@pytest.mark.parametrize("nombre", ["RespuestaSalud", "PeticionChat", "RespuestaChat", "RespuestaError"])
def test_ejemplos_en_esquemas_principales(spec, nombre):
    esquema = spec["components"]["schemas"][nombre]
    assert esquema.get("examples") or "example" in esquema


def test_capacidad_documentada_como_fraccion(spec):
    capacidad = spec["components"]["schemas"]["Controles"]["properties"]["capacidad"]
    # Es `float | None`: los límites viven en la rama numérica del `anyOf`.
    numerica = next(r for r in capacidad["anyOf"] if r.get("type") == "number")
    assert numerica["minimum"] == 0
    assert numerica["maximum"] == 1
    assert "fracción" in capacidad["description"].lower()


def test_openapi_valido(spec):
    assert spec["openapi"].startswith("3.")
    validate(spec)  # también comprueba que todo `$ref` resuelve


def test_no_expone_rutas_internas(spec):
    for ruta in spec["paths"]:
        for interna in ("docs-internal", "plan", "perfiles", "escenarios", "historia", "evidencia"):
            assert interna not in ruta


def test_sin_titulos_autogenerados_feos(spec):
    texto = json.dumps(spec)
    assert "Response Enviar" not in texto
    assert "Response Obtener" not in texto


def test_comprobar_sale_con_1_si_difiere(tmp_path, monkeypatch, capsys):
    desactualizado = tmp_path / "openapi.json"
    desactualizado.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(exportar_openapi, "RUTA_OPENAPI", desactualizado)
    assert exportar_openapi.main(["--comprobar"]) == 1
    assert MENSAJE_DESACTUALIZADO in capsys.readouterr().out
    assert desactualizado.read_text(encoding="utf-8") == "{}\n"  # --comprobar no escribe


def test_exportar_escribe_y_luego_comprobar_pasa(tmp_path, monkeypatch):
    destino = tmp_path / "openapi.json"
    monkeypatch.setattr(exportar_openapi, "RUTA_OPENAPI", destino)
    assert exportar_openapi.main([]) == 0
    assert exportar_openapi.main(["--comprobar"]) == 0


def test_el_script_corre_desde_servicio_sin_datos_ni_ollama():
    r = subprocess.run(
        [sys.executable, "scripts/exportar_openapi.py", "--comprobar"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert r.returncode == 0, r.stdout + r.stderr


def test_formato_del_archivo():
    texto = RUTA_OPENAPI.read_text(encoding="utf-8")
    assert texto.endswith("}\n") and not texto.endswith("\n\n")
    assert texto == json.dumps(json.loads(texto), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def test_ejemplo_de_respuesta_chat_es_un_plan_real(spec):
    from app.chat.intenciones import Intencion
    from app.chat.redactor import formatear
    from app.schemas.consultas import ResultadoPlan

    (ejemplo,) = spec["components"]["schemas"]["RespuestaChat"]["examples"]
    assert ejemplo["intencion"] == "plan"
    plan = ResultadoPlan.model_validate(ejemplo["resultado"])
    assert set(ejemplo["resultado"]) == set(ResultadoPlan.model_fields)
    assert len(plan.filas) > 1
    assert ejemplo["respuesta"] == formatear(Intencion.plan, plan)


def test_escenario_de_controles_documenta_06_y_envio_06(spec):
    descripcion = spec["components"]["schemas"]["Controles"]["properties"]["escenario"]["description"]
    assert "«06»" in descripcion and "«envio-06»" in descripcion
