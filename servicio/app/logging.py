import json
import logging
import time
import uuid
from datetime import UTC, datetime

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

_CAMPOS = ("id_peticion", "metodo", "ruta", "estado", "ms")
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


class MiddlewareAcceso(BaseHTTPMiddleware):
    """Asigna `X-Request-ID` y registra método, ruta, estado y milisegundos. Nunca el cuerpo ni la query."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        id_peticion = uuid.uuid4().hex  # siempre generado aquí: no se confía en el cliente
        inicio = time.perf_counter()
        respuesta = await call_next(request)
        respuesta.headers["X-Request-ID"] = id_peticion
        acceso.info(
            "peticion",
            extra={
                "id_peticion": id_peticion,
                "metodo": request.method,
                "ruta": request.url.path,
                "estado": respuesta.status_code,
                "ms": round((time.perf_counter() - inicio) * 1000, 2),
            },
        )
        return respuesta
