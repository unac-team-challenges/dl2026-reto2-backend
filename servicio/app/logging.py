import json
import logging
import time
import uuid
from datetime import UTC, datetime

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.errores import RespuestaError

_CAMPOS = ("id_peticion", "metodo", "ruta", "estado", "ms", "tipo_error")
acceso = logging.getLogger("servicio.acceso")


class FormatoJson(logging.Formatter):
    """Una línea JSON por registro."""

    def format(self, record: logging.LogRecord) -> str:
        linea = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "nivel": record.levelname,
            "evento": record.getMessage(),
        }
        linea.update({c: getattr(record, c) for c in _CAMPOS if hasattr(record, c)})
        return json.dumps(linea, ensure_ascii=False)


def configurar_logging() -> None:
    raiz = logging.getLogger("servicio")
    if not raiz.handlers:
        manejador = logging.StreamHandler()
        manejador.setFormatter(FormatoJson())
        raiz.addHandler(manejador)
    raiz.setLevel(logging.INFO)


def _ruta_sin_valores(request: Request) -> str:
    """La ruta con `{parametro}` en lugar de su valor; `(sin ruta)` si no coincidió con ninguna."""
    if request.scope.get("route") is None:
        return "(sin ruta)"
    ruta = request.url.path
    for nombre, valor in request.scope.get("path_params", {}).items():
        ruta = ruta.replace(str(valor), "{" + nombre + "}")
    return ruta


class MiddlewareAcceso(BaseHTTPMiddleware):
    """Asigna `X-Request-ID` y registra método, ruta, estado y milisegundos. Nunca el cuerpo ni la query."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        id_peticion = uuid.uuid4().hex  # siempre generado aquí: no se confía en el cliente
        inicio = time.perf_counter()
        extra = {}
        try:
            respuesta = await call_next(request)
        except Exception as e:
            # Solo el tipo: ni `str(e)` ni la petición, que pueden contener datos del usuario.
            extra["tipo_error"] = type(e).__name__
            respuesta = JSONResponse(
                RespuestaError(detalle="Error interno.", codigo="error_interno").model_dump(),
                status_code=500,
            )
        respuesta.headers["X-Request-ID"] = id_peticion
        acceso.info(
            "peticion",
            extra={
                "id_peticion": id_peticion,
                "metodo": request.method,
                "ruta": _ruta_sin_valores(request),
                "estado": respuesta.status_code,
                "ms": round((time.perf_counter() - inicio) * 1000, 2),
                **extra,
            },
        )
        return respuesta
