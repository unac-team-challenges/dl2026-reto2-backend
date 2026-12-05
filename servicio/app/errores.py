from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as HTTPExceptionStarlette


class RespuestaError(BaseModel):
    """Forma única de todos los errores de la API."""

    detalle: str = Field(description="Explicación legible, en español.")
    codigo: str = Field(description="Identificador estable del error, para el frontend.")

    model_config = {
        "json_schema_extra": {
            "examples": [{"detalle": "El perfil solicitado no existe.", "codigo": "no_encontrado"}],
        },
    }


class ErrorDeDominio(Exception):
    """Error esperado de la lógica del servicio; se responde con `RespuestaError`."""

    codigo = "error"
    status = 500

    def __init__(self, detalle: str):
        super().__init__(detalle)
        self.detalle = detalle


def _respuesta(status: int, detalle: str, codigo: str, headers: dict[str, str] | None = None) -> JSONResponse:
    return JSONResponse(
        RespuestaError(detalle=detalle, codigo=codigo).model_dump(), status_code=status, headers=headers
    )


def _detalle_validacion(error: RequestValidationError) -> str:
    # Sin `input`: el valor recibido (p. ej. el texto de `mensaje`) no se devuelve ni se registra.
    partes = []
    for e in error.errors():
        sitio = ".".join(str(p) for p in e["loc"] if p not in ("body", "query", "path"))
        partes.append(f"{sitio}: {e['msg']}" if sitio else e["msg"])
    return "; ".join(partes) or "Petición inválida."


def registrar_errores(app: FastAPI) -> None:
    @app.exception_handler(ErrorDeDominio)
    async def _dominio(_: Request, e: ErrorDeDominio):
        return _respuesta(e.status, e.detalle, e.codigo)

    @app.exception_handler(RequestValidationError)
    async def _validacion(_: Request, e: RequestValidationError):
        return _respuesta(422, _detalle_validacion(e), "validacion")

    @app.exception_handler(HTTPExceptionStarlette)
    async def _http(_: Request, e: HTTPExceptionStarlette):
        return _respuesta(e.status_code, str(e.detail), f"http_{e.status_code}", dict(e.headers or {}))


class NoEncontrado(ErrorDeDominio):
    codigo = "no_encontrado"
    status = 404


class ParametroInvalido(ErrorDeDominio):
    codigo = "parametro_invalido"
    status = 422


class DatosNoDisponibles(ErrorDeDominio):
    codigo = "datos_no_disponibles"
    status = 503


# Para `responses=` de las rutas de datos: la forma real de los errores (no el 422 por defecto de FastAPI).
RESPUESTAS_ERROR = {
    404: {"model": RespuestaError, "description": "El perfil o el escenario no existe."},
    422: {"model": RespuestaError, "description": "Parámetro inválido (p. ej. capacidad fuera de 0–1)."},
    503: {"model": RespuestaError, "description": "datos.json no está disponible o no es válido."},
}
