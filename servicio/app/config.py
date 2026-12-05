from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# servicio/app/config.py -> la carpeta que contiene backend/ y frontend/
_RAIZ = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Configuración del servicio. Se lee de variables de entorno `DL_*`."""

    model_config = SettingsConfigDict(env_prefix="DL_", validate_assignment=True)

    datos_path: Path = _RAIZ / "frontend" / "public" / "datos.json"
    # Solo loopback: el servicio es local, para una persona.
    host: Literal["127.0.0.1"] = "127.0.0.1"
    puerto: int = 8000
    modelo_ollama: str = "qwen3:0.6b"
    ollama_url: str = "http://127.0.0.1:11434"
    # Plazo de cada lectura de la respuesta de Ollama (segundos) y llamadas simultáneas al modelo: con
    # más peticiones a la vez el chat responde por palabras clave y plantilla en vez de esperar.
    ollama_timeout_clasificar: float = Field(default=15.0, gt=0, allow_inf_nan=False)
    ollama_timeout_redactar: float = Field(default=30.0, gt=0, allow_inf_nan=False)
    ollama_concurrencia: int = Field(default=2, ge=1)
    origenes_cors: list[str] = Field(
        default_factory=lambda: [
            "http://127.0.0.1:5173",
            "http://127.0.0.1:4173",
            "tauri://localhost",
            "http://tauri.localhost",
        ]
    )

    @field_validator("origenes_cors")
    @classmethod
    def _solo_origenes_concretos(cls, origenes: list[str]) -> list[str]:
        for o in origenes:
            if o == "*" or not o.startswith(("http://", "https://", "tauri://")):
                raise ValueError(f"Origen CORS no permitido: {o!r}")
        return origenes
