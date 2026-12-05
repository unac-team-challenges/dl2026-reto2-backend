from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# servicio/app/config.py -> la carpeta que contiene backend/ y frontend/
_RAIZ = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Configuración del servicio. Se lee de variables de entorno `DL_*`."""

    model_config = SettingsConfigDict(env_prefix="DL_")

    datos_path: Path = _RAIZ / "frontend" / "public" / "datos.json"
    # Solo loopback: el servicio es local, para una persona.
    host: Literal["127.0.0.1"] = "127.0.0.1"
    puerto: int = 8000
    modelo_ollama: str = "qwen3:0.6b"
    ollama_url: str = "http://127.0.0.1:11434"
    origenes_cors: list[str] = Field(
        default_factory=lambda: [
            "http://127.0.0.1:5173",
            "http://127.0.0.1:4173",
            "tauri://localhost",
            "http://tauri.localhost",
        ]
    )
