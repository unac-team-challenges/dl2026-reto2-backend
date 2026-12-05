from app.errores import ErrorDeDominio


def test_error_de_dominio_se_responde_con_respuesta_error(cliente):
    class Roto(ErrorDeDominio):
        codigo = "roto"
        status = 418

    @cliente.app.get("/roto")
    def roto():
        raise Roto("algo se rompió")

    r = cliente.get("/roto")
    assert r.status_code == 418
    assert r.json() == {"detalle": "algo se rompió", "codigo": "roto"}


def test_validacion_devuelve_respuesta_error_sin_eco_del_valor(cliente):
    @cliente.app.get("/numero")
    def numero(n: int):
        return n

    r = cliente.get("/numero", params={"n": "SECRETO123"})
    assert r.status_code == 422
    cuerpo = r.json()
    assert set(cuerpo) == {"detalle", "codigo"}
    assert cuerpo["codigo"] == "validacion"
    assert "n" in cuerpo["detalle"]
    assert "SECRETO123" not in r.text


def test_ruta_inexistente_usa_respuesta_error(cliente):
    r = cliente.get("/no-existe")
    assert r.status_code == 404
    assert set(r.json()) == {"detalle", "codigo"}
