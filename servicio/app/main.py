from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import salud
from app.config import Settings
from app.errores import registrar_errores
from app.logging import MiddlewareAcceso, configurar_logging

PREFIJO = "/api/v1"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    configurar_logging()
    app = FastAPI(
        title="Data League 2026 · Reto 2 · Servicio local",
        version="1.0.0",
        description=(
            "Consulta de los datos del plan de llamadas y chat con candado de cifras. "
            "Solo escucha en 127.0.0.1."
        ),
    )
    app.state.settings = settings
    registrar_errores(app)
    app.add_middleware(MiddlewareAcceso)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origenes_cors,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        expose_headers=["X-Request-ID"],
    )
    app.include_router(salud.router, prefix=PREFIJO)
    return app


def ejecutar() -> None:
    """`uv run python -m app.main`: arranca en 127.0.0.1 con la configuración de `DL_*`."""
    import uvicorn

    settings = Settings()
    # access_log=False: uvicorn registraría la query string; el middleware propio no.
    uvicorn.run(create_app(settings), host=settings.host, port=settings.puerto, access_log=False)


if __name__ == "__main__":
    ejecutar()
