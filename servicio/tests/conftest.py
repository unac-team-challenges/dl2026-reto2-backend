from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

RUTA_FIXTURE = Path(__file__).parent / "fixtures" / "datos_prueba.json"


@pytest.fixture
def settings() -> Settings:
    return Settings(datos_path=RUTA_FIXTURE)


@pytest.fixture
def cliente(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))
