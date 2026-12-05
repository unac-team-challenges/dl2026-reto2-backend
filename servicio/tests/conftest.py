import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

RUTA_FIXTURE = Path(__file__).parent / "fixtures" / "datos_prueba.json"


@pytest.fixture
def settings() -> Settings:
    # Puerto 9 (discard): nada responde, así las pruebas no dependen de un Ollama encendido.
    return Settings(datos_path=RUTA_FIXTURE, ollama_url="http://127.0.0.1:9")


@pytest.fixture
def cliente(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))


class ServidorPrueba(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):  # el cliente corta a propósito: sin ruido
        pass


@pytest.fixture
def servidor():
    """Ollama falso. `GET` responde `codigo`/`cuerpo` tras `pausa`; `POST` (p. ej. `/api/chat`) responde
    `post["codigo"]`/`post["cuerpo"]` tras `post["pausa"]`, o cierra la conexión sin responder si
    `post["cerrar"]`."""
    estado = {
        "codigo": 200,
        "cuerpo": b'{"models": []}',
        "pausa": 0.0,
        "cabeceras": {},
        "visitas": [],
        "post": {"codigo": 200, "cuerpo": b"{}", "pausa": 0.0, "cerrar": False},
    }
    soltar = threading.Event()

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            estado["ruta"] = self.path
            estado["visitas"].append(self.path)
            soltar.wait(estado["pausa"])
            self.send_response(estado["codigo"])
            for k, v in estado["cabeceras"].items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(estado["cuerpo"])

        def do_POST(self):
            estado["visitas"].append(self.path)
            post = estado["post"]
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            soltar.wait(post["pausa"])
            if post["cerrar"]:
                self.close_connection = True
                return
            self.send_response(post["codigo"])
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(post["cuerpo"])))
            self.end_headers()
            self.wfile.write(post["cuerpo"])

        def log_message(self, *a):
            pass

    s = ServidorPrueba(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_port}", estado
    soltar.set()
    s.shutdown()
    s.server_close()
