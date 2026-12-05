"""Clasificador de respaldo por palabras clave: lo usa el chat cuando Ollama no está disponible.

Sin LLM, sin red y con expresiones regulares acotadas (sin cuantificadores anidados). Solo extrae lo que el
mensaje dice; validar perfil, escenario y rango de capacidad contra `datos.json` es del orquestador.
Convenciones: la capacidad sale como fracción 0–1 («25 %» -> 0.25); el perfil, normalizado («p3» -> «P03»);
el escenario, como lo escribe la persona («escenario 06» -> «06») o «envio-NN» si dice «envio 06».

Prioridad: historia, evidencia, escenarios (plural o «compar…»), plan, perfil, escenario suelto y, solo si
no hay ninguna otra intención, ayuda («no necesito ayuda, quiero el plan» es `plan`). «Por qué P16 está
primero en el escenario 06» es `perfil` con los dos parámetros. Con dos perfiles distintos no hay consulta
de comparación: es `escenarios` sin parámetros (nunca se responde por uno solo de los dos).
Capacidad: solo un número de 0 a 100 aislado y con %; un valor fuera de rango o mal escrito («250 %»,
«-10 %», «1e2 %») deja la capacidad sin devolver, jamás un valor mal leído.
"""

import re
import unicodedata

from app.chat.intenciones import ClasificacionIntencion, Intencion

# Más allá de esto no hay pregunta útil; también acota el costo de las expresiones regulares.
MAX_CARACTERES = 2000

_AYUDA = re.compile(r"\bayuda\b|que puedo preguntar|que puedes (?:hacer|responder)|que sabes|como te uso")
_HISTORIA = re.compile(r"\bhistoria\b|mes a mes|por mes|evolucion")
_EVIDENCIA = re.compile(
    r"evidencia|que tan bien|spearman|kaggle|privado|orden perfecto|acierta|precision|confiable"
)
_ESCENARIOS = re.compile(r"\bescenarios\b|\bcompar\w*")
_PLAN = re.compile(r"\bplan\b|capacidad|a quien llam\w*|llam\w* primero")
_ESCENARIO = re.compile(r"\bescenario\b")
_PERFIL = re.compile(r"\bperfil\b")

# Ancla: sin dígito, signo, punto, coma ni «e» pegados antes (-10, +10, 1e2, 0.5.5) ni dígito después
# (del número ni del %).
_CAPACIDAD = re.compile(r"(?<![\d.,\-+eE])(\d{1,3}(?:[.,]\d{1,4})?)(?!\d)\s*(?:%|por\s*ciento)(?!\d)")
_P = re.compile(r"\bp(\d{1,2})\b|\bperfil\s+(\d{1,2})\b")
_ENVIO = re.compile(r"\benvio[\s-]*(\d{1,2})\b")
_ESCENARIO_NUM = re.compile(r"\bescenario\s+(\d{1,2})\b")


def _normalizar(texto: str) -> str:
    sin_acentos = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    return sin_acentos.casefold()


def _capacidad(t: str) -> float | None:
    """Fracción 0–1 del primer «N %»; sin él, o con N fuera de 0–100, `None`."""
    if not (m := _CAPACIDAD.search(t)):
        return None
    porcentaje = float(m.group(1).replace(",", "."))
    return porcentaje / 100 if 0 <= porcentaje <= 100 else None


def _perfil_de(m: re.Match[str]) -> str:
    return f"P{int(m.group(1) or m.group(2)):02d}"


def _perfil(t: str) -> str | None:
    m = _P.search(t)
    return _perfil_de(m) if m else None


def _escenario(t: str) -> str | None:
    if m := _ENVIO.search(t):
        return f"envio-{int(m.group(1)):02d}"
    if m := _ESCENARIO_NUM.search(t):
        return m.group(1)
    return None


def _con(intencion: Intencion, **parametros: str | float | None) -> ClasificacionIntencion:
    return ClasificacionIntencion(
        intencion=intencion, parametros={k: v for k, v in parametros.items() if v is not None}
    )


def clasificar_por_palabras(mensaje: str) -> ClasificacionIntencion:
    """Intención y parámetros del mensaje; sin coincidencia, `fuera_de_alcance`. Nunca lanza."""
    t = _normalizar(mensaje[:MAX_CARACTERES])
    if _HISTORIA.search(t):
        return _con(Intencion.historia, perfil=_perfil(t))
    if _EVIDENCIA.search(t):
        return _con(Intencion.evidencia)
    if _ESCENARIOS.search(t):
        return _con(Intencion.escenarios)
    if _PLAN.search(t):
        return _con(Intencion.plan, capacidad=_capacidad(t), escenario=_escenario(t))
    if _PERFIL.search(t) or _P.search(t):
        if len({_perfil_de(m) for m in _P.finditer(t)}) > 1:
            return _con(Intencion.escenarios)
        return _con(Intencion.perfil, perfil=_perfil(t), escenario=_escenario(t))
    if _ESCENARIO.search(t):
        return _con(Intencion.escenarios)
    if _AYUDA.search(t):
        return _con(Intencion.ayuda)
    return _con(Intencion.fuera_de_alcance)
