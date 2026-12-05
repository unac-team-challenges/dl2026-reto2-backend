import contextlib

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import chat, escenarios, evidencia, historia, perfiles, plan, salud
from app.config import Settings
from app.dominio.datos import cargar_datos
from app.errores import DatosNoDisponibles, registrar_errores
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
    # Si los datos faltan o no son válidos el servicio arranca igual; `obtener_datos` reintenta por petición.
    app.state.datos = None
    with contextlib.suppress(DatosNoDisponibles):
        app.state.datos = cargar_datos(settings.datos_path)
    registrar_errores(app)
    app.add_middleware(MiddlewareAcceso)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origenes_cors,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        expose_headers=["X-Request-ID"],
    )
    for modulo in (salud, plan, perfiles, escenarios, historia, evidencia, chat):
        app.include_router(modulo.router, prefix=PREFIJO)
    return app


def ejecutar() -> None:
    """`uv run python -m app.main`: arranca en 127.0.0.1 con la configuración de `DL_*`."""
    import uvicorn

    settings = Settings()
    # access_log=False: uvicorn registraría la query string; el middleware propio no.
    uvicorn.run(create_app(settings), host=settings.host, port=settings.puerto, access_log=False)


if __name__ == "__main__":
    ejecutar()
