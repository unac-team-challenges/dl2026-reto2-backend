"""Escribe `servicio/openapi.json`, el contrato que el frontend usa para generar sus tipos.

    uv run python scripts/exportar_openapi.py              # regenera el archivo
    uv run python scripts/exportar_openapi.py --comprobar  # sale con 1 si está desactualizado

No arranca el servidor ni necesita `datos.json` ni Ollama: solo describe las rutas.
"""

import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_OPENAPI = RAIZ / "openapi.json"
MENSAJE_DESACTUALIZADO = (
    "openapi.json está desactualizado: regenera con: uv run python scripts/exportar_openapi.py"
)


def generar() -> str:
    """El contrato como texto estable: claves ordenadas, sangría 2, UTF-8 y salto final."""
    sys.path.insert(0, str(RAIZ))  # para correrlo como `python scripts/...` desde `servicio/`
    from app.config import Settings
    from app.main import create_app

    app = create_app(Settings(datos_path=RAIZ / "no-existe" / "datos.json"))
    return json.dumps(app.openapi(), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--comprobar", action="store_true", help="no escribe: falla si el archivo difiere")
    args = parser.parse_args(argv)

    nuevo = generar()
    if args.comprobar:
        actual = RUTA_OPENAPI.read_text(encoding="utf-8") if RUTA_OPENAPI.exists() else None
        if actual != nuevo:
            print(MENSAJE_DESACTUALIZADO)
            return 1
        return 0
    RUTA_OPENAPI.write_text(nuevo, encoding="utf-8", newline="\n")
    print(f"escrito {RUTA_OPENAPI}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
