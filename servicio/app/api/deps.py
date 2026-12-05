from fastapi import Request

from app.chat.orquestador import PuertaLLM
from app.config import Settings
from app.dominio.datos import Datos, cargar_datos
from app.llm.cliente import ClienteLLM, ClienteOllama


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
        app.state.cliente_llm = ClienteOllama(
            s.modelo_ollama,
            s.ollama_url,
            timeout_clasificar=s.ollama_timeout_clasificar,
            timeout_redactar=s.ollama_timeout_redactar,
        )
    return app.state.cliente_llm


def obtener_puerta_llm(request: Request) -> PuertaLLM:
    """Límite de llamadas simultáneas al LLM (`Settings.ollama_concurrencia`), uno para toda la app."""
    return request.app.state.puerta_llm
