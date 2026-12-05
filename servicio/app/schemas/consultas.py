"""Modelos de salida de las consultas. Las cifras ya vienen redondeadas para mostrar."""

from pydantic import BaseModel, Field

from app.dominio.datos import KaggleDatos, LineaBase, MesEvidencia, ReglaDatos


class FilaPlan(BaseModel):
    paso: int = Field(description="Orden de llamada, desde 1.")
    perfil: str
    parte: float = Field(description="Fracción de los clientes del perfil a llamar (0–1).")
    tasa: float = Field(description="Tasa de interés esperada del perfil (0–1).")
    clientes_a_llamar: int


class ResultadoPlan(BaseModel):
    escenario: str
    capacidad: float = Field(description="Fracción de clientes que se puede llamar (0–1).")
    captado: float = Field(description="Fracción de la demanda captada (0–1).")
    llamados: float = Field(description="Fracción de clientes llamados (0–1).")
    no_molestados: float = Field(description="Clientes sin interés esperado a los que no se llama.")
    filas: list[FilaPlan]

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "escenario": "envio-06", "capacidad": 0.25, "captado": 0.62, "llamados": 0.25,
                "no_molestados": 41.0,
                "filas": [{"paso": 1, "perfil": "P16", "parte": 1.0, "tasa": 0.41, "clientes_a_llamar": 120}],
            }],
        },
    }


class ResultadoPerfil(BaseModel):
    perfil: str
    escenario: str
    tasa: float
    posicion: int = Field(description="Lugar del perfil al ordenar por tasa (1 = el primero a llamar).")
    total_perfiles: int
    clientes: int
    forma: float
    historia: dict[str, float] = Field(description="Tasa real del perfil por mes de entrenamiento.")


class ResultadoEscenario(BaseModel):
    id: str
    nombre: str
    forma: str
    nivel: float
    gamma: float
    mae_publico: float
    mae_privado: float
    final: bool


class ResultadoHistoria(BaseModel):
    perfil: str
    meses: dict[str, float]


class ResultadoEvidencia(BaseModel):
    capacidad: float
    meses: dict[str, MesEvidencia]
    prediccion: dict[str, float]
    regla: ReglaDatos
    linea_base: LineaBase | None = None
    kaggle: KaggleDatos
