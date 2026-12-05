from typing import Annotated

from fastapi import Query, Request

from app.config import Settings
from app.dominio.datos import Datos, cargar_datos
from app.llm.cliente import ClienteLLM, ClienteOllama

Escenario = Annotated[str | None, Query(description="Escenario; si falta, el escenario por defecto.")]


def obtener_settings(request: Request) -> Settings:
    return request.app.state.settings


def obtener_datos(request: Request) -> Datos:
    """Datos cargados al arrancar. Si faltaron entonces, se reintenta en cada petición hasta que
    aparezcan (leer un archivo ausente es barato), así no hace falta reiniciar. Una vez cargados no se
    releen: si `datos.json` cambia, se reinicia el servicio. Falla con `DatosNoDisponibles` (503)."""
    app = request.app
    if app.state.datos is None:
        app.state.datos = cargar_datos(app.state.settings.datos_path)
    return app.state.datos


def obtener_cliente_llm(request: Request) -> ClienteLLM:
    """Cliente del LLM local (Ollama según `Settings`), creado una vez y reutilizado.

    Dependencia sobrescribible en pruebas con `app.dependency_overrides[obtener_cliente_llm]`.
    """
    app = request.app
    if getattr(app.state, "cliente_llm", None) is None:
        s = app.state.settings
        app.state.cliente_llm = ClienteOllama(s.modelo_ollama, s.ollama_url)
    return app.state.cliente_llm
