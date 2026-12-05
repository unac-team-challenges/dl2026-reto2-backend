"""Carga y validación de `datos.json` (contrato `version: 1`, escrito por `mvp/exportar.py`)."""

import json
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from app.dominio.calculo import tasas as calcular_tasas
from app.errores import DatosNoDisponibles


class _Modelo(BaseModel):
    # Campos nuevos y aditivos del exportador no deben romper el servicio.
    # NaN e infinitos no son datos válidos: se rechazan al cargar, no al calcular.
    # Modo estricto: "10" no es un entero ni "no" un booleano (un entero JSON sí vale como float).
    model_config = ConfigDict(extra="ignore", allow_inf_nan=False, strict=True)


NoNegativo = Annotated[float, Field(ge=0)]


class Matriz(_Modelo):
    filas: list[str]
    columnas: list[str]


class EscenarioDatos(_Modelo):
    forma: str
    nivel: float
    gamma: float
    nombre: str
    mae_publico: float
    mae_privado: float
    final: bool


class KaggleDatos(_Modelo):
    privado_primero: float
    privado_decimo: float


class MesEvidencia(_Modelo):
    nivel: float
    modelo: float
    perfecto: float
    spearman: float


class ReglaDatos(_Modelo):
    p05: float
    mediana: float
    p95: float
    real: float


class LineaBase(_Modelo):
    modelo: float
    historica: float


class Evidencia(_Modelo):
    capacidad: float
    meses: dict[str, MesEvidencia]
    prediccion: dict[str, float]
    regla: ReglaDatos
    linea_base: LineaBase | None = None  # el exportador aún no la escribe


class Procedencia(_Modelo):
    md5: str
    commit: str


class Datos(_Modelo):
    version: int
    perfiles: list[str]
    matriz: Matriz
    clientes: list[Annotated[int, Field(ge=0)]]
    formas: dict[str, list[NoNegativo]]
    escenarios: dict[str, EscenarioDatos]
    por_defecto: str
    historia: dict[str, list[float]]
    kaggle: KaggleDatos
    evidencia: Evidencia
    procedencia: dict[str, Procedencia]

    @model_validator(mode="after")
    def _coherente(self) -> "Datos":
        n = len(self.perfiles)
        if n == 0 or len(set(self.perfiles)) != n:
            raise ValueError("perfiles debe tener al menos uno y sin repetidos")
        if sum(self.clientes) <= 0:
            raise ValueError("clientes debe sumar más de cero")
        if len(self.clientes) != n:
            raise ValueError("clientes debe tener un valor por perfil")
        for nombre, forma in self.formas.items():
            if len(forma) != n:
                raise ValueError(f"la forma {nombre} debe tener un valor por perfil")
        for mes, tasas in self.historia.items():
            if len(tasas) != n:
                raise ValueError(f"la historia de {mes} debe tener un valor por perfil")
        if self.por_defecto not in self.escenarios:
            raise ValueError("por_defecto no está entre los escenarios")
        for clave, e in self.escenarios.items():
            if e.forma not in self.formas:
                raise ValueError(f"el escenario {clave} usa una forma que no existe")
            try:  # que ningún escenario falle al calcular después
                calcular_tasas(self.formas[e.forma], self.clientes, e.nivel, e.gamma)
            except ValueError:
                raise ValueError(f"el escenario {clave} no se puede calcular") from None
        return self


def _recortar(texto: str) -> str:
    return texto[:200]


def cargar_datos(ruta: Path) -> Datos:
    """Lee y valida `datos.json`. Cualquier fallo es `DatosNoDisponibles` (503), sin volcar el contenido."""
    try:
        crudo = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise DatosNoDisponibles("No se encontró datos.json: genéralo con mvp/exportar.py.") from None
    except (OSError, ValueError, RecursionError):
        raise DatosNoDisponibles("datos.json no se puede leer como JSON.") from None
    version = crudo.get("version") if isinstance(crudo, dict) else None
    if type(version) is not int or version != 1:
        visible = version if type(version) is int and len(str(abs(version))) <= 6 else None
        texto = f"la versión {visible}" if visible is not None else "una versión no reconocida"
        raise DatosNoDisponibles(_recortar(f"datos.json trae {texto}; se esperaba la versión 1."))
    try:
        return Datos.model_validate(crudo)
    except ValidationError as e:
        # Solo el primer segmento del `loc`: más allá hay claves del archivo.
        campos = sorted({str(err["loc"][0]) if err["loc"] else "(contenido)" for err in e.errors()})
        raise DatosNoDisponibles(
            _recortar(f"datos.json no cumple el contrato (campos: {', '.join(campos)}).")
        ) from None
