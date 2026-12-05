r"""Candado de cifras: el texto del LLM solo pasa si cada número sale del resultado de la consulta.

Reglas (decididas en P1, ver el diseño del chatbot local):

- Se extraen todos los números del texto (el signo no cuenta). Cada uno debe coincidir con algún número del
  resultado, a los decimales con que aparece en el texto: coincide si la distancia es de media unidad de su
  último decimal (así «34 %» vale para 33,7 y «34,0 %» para 34). No se aceptan valores derivados.
- Separador de miles: `\d{1,3}([. ]\d{3})+` (también `1,200,000`) es UN solo número: «120.000» y «120 000»
  valen 120000 y deben estar en el resultado tal cual; no se leen como «120» y «0». Un grupo que empieza en 0
  («0.123») y cualquier coma o punto seguido de 1–2 o 4+ dígitos, o de 3 dígitos con coma, es decimal
  («34,5», «0.34», «0,123»). Ambigüedad conocida: «3 120» (espacio) se lee 3120.
- Escala: sin `%` el número se compara con los valores tal cual. Con `%` o «por ciento» solo vale una
  fracción del resultado por 100 (un `float` en 0–1: `captado` 0.337 -> «33,7 %») o un porcentaje
  explícito (una cadena del resultado con «34 %»). Los conteos (`no_molestados` 41.0, `clientes`) y las
  fracciones sin multiplicar («0,25 %» con capacidad 0.25) no valen con `%`.
- Se ignoran años `20xx` (y fechas `2025-05`), perfiles `Pnn` y ordinales («1.º», «2.ª», «3.er»).
- Se rechazan números, fracciones y ordinales en palabras («veinte», «treintaicuatro», «cien», «mitad»,
  «un tercio», «cuarto lugar», «segundo», «decena», «par de», «centenar»); «un/una/uno» y «primero» no.
  «por ciento» se quita antes de buscar esas palabras (así «34 por ciento» pasa si 34 está).
- Se rechazan frases prohibidas: «ganamos», «somos 1.º», «llegamos al piso de azar» y el simulador ABC.
- Un texto sin cifras pasa; un texto con cifras y un resultado sin números no.
- Los números del resultado se leen de listas, dicts y modelos anidados, de números, y de cadenas con
  cifras («envio-06», «Escenario 03»).
- Texto normalizado antes de revisar (NFKC, sin caracteres invisibles): los dígitos de ancho completo o de
  otras escrituras (٣٧) se leen como cifras y no esconden nada. Las expresiones son lineales (sin
  cuantificadores anidados), así que un texto largo no causa ReDoS.
"""

import re
import unicodedata
from typing import Any

from pydantic import BaseModel

# NFKC convierte º y ª en «o» y «a». El `(?<!\d)` y el tope de tres cifras evitan el tiempo cuadrático.
_ORDINALES = re.compile(r"(?<!\d)\d{1,3}\.?(?:[oa]\b|°|er\b|ro\b|ra\b)", re.IGNORECASE)
_ANIOS = re.compile(r"\b20\d{2}(?:-\d{2})?\b")
_PERFILES = re.compile(r"\bP\d{1,3}\b", re.IGNORECASE)
# Miles («120.000», «120 000», «1,200,000») o entero; luego decimales (`,`/`.`) y «%»/«por ciento».
_NUMERO = re.compile(
    r"(?<!\d)(?:([1-9]\d{0,2}(?:[. ]\d{3})+|[1-9]\d{0,2}(?:,\d{3}){2,})(?!\d)|(\d+))"
    r"(?:[.,](\d+))?(\s{0,3}(?:%|por\s{1,3}ciento))?",
    re.IGNORECASE,
)
_POR_CIENTO = re.compile(r"\bpor\s+ciento\b")

_PALABRAS_NUMERO = (
    r"cero|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieci\w+"
    r"|veinte|veinti\w+|trein\w+|cuarent\w+|cincuent\w+|sesent\w+|setent\w+|ochent\w+|novent\w+"
    r"|cien|cientos?|(?:dos|tres|cuatro|seis|sete|ocho|nove)cient[oa]s|quinient[oa]s|mil|millon|millones"
    r"|docenas?|decenas?|centenar(?:es)?|millar(?:es)?|par(?:es)?\s+de|mitad|doble|triple|cuadruple"
    r"|tercio|tercios|tercer[oa]?s?|cuart[oa]s?|quint[oa]s?|sext[oa]s?|septim[oa]s?|octav[oa]s?"
    r"|noven[oa]s?|decim[oa]s?|segund[oa]s?|ambos|ambas"
)
_EN_PALABRAS = re.compile(r"\b(?:" + _PALABRAS_NUMERO + r")\b")

_PROHIBIDAS = re.compile(
    r"\bganamos\b|\bhemos\s+ganado\b"
    r"|\bsomos\s+(?:el\s+|los\s+)?(?:1(?:\.?\s?(?:o|a|er|ro))?\b|primer\w*|numero\s*(?:1|uno)\b)"
    r"|\bllegamos\s+al\s+piso\b"
    r"|\babc\b|\bsimulador\b"
)


def _limpiar(texto: str) -> str:
    """NFKC y sin caracteres de formato invisibles (espacios de ancho cero, marcas bidi)."""
    return "".join(c for c in unicodedata.normalize("NFKC", texto) if unicodedata.category(c) != "Cf")


def _plano(texto: str) -> str:
    """Minúsculas y sin acentos, para buscar palabras y frases."""
    sin_acentos = "".join(c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c))
    return sin_acentos.casefold()


def _numeros(texto: str) -> list[tuple[float, int, bool]]:
    """(valor, decimales escritos, ¿lleva %?) de cada número, sin ordinales, años ni perfiles."""
    for ignorar in (_ORDINALES, _ANIOS, _PERFILES):
        texto = ignorar.sub(" ", texto)
    salida = []
    for m in _NUMERO.finditer(texto):
        entero = re.sub(r"[. ,]", "", m[1]) if m[1] else m[2]
        salida.append((float(f"{entero}.{m[3]}" if m[3] else entero), len(m[3] or ""), bool(m[4])))
    return salida


def _valores(resultado: Any) -> tuple[list[float], list[float]]:
    """(valores tal cual, valores válidos con `%`) del resultado, recorrido sin recursión.

    Con `%` valen las fracciones (`float` en 0–1) por 100 y los porcentajes explícitos de las cadenas.
    """
    crudos: list[float] = []
    con_porcentaje: list[float] = []
    pila = [resultado]
    while pila:
        x = pila.pop()
        if isinstance(x, BaseModel):
            pila.append(x.model_dump())
        elif isinstance(x, dict):
            pila.extend(x.keys())
            pila.extend(x.values())
        elif isinstance(x, list | tuple | set | frozenset):
            pila.extend(x)
        elif isinstance(x, bool):
            continue
        elif isinstance(x, int | float):
            if x == x and abs(x) != float("inf"):
                crudos.append(abs(float(x)))
                if isinstance(x, float) and 0 <= abs(x) <= 1:
                    con_porcentaje.append(abs(x) * 100)
        elif isinstance(x, str):
            for v, _, porcentaje in _numeros(_limpiar(x)):
                crudos.append(v)
                if porcentaje:
                    con_porcentaje.append(v)
    return crudos, con_porcentaje


def verificar(texto: str, resultado: BaseModel | list[BaseModel]) -> bool:
    """`True` si el texto puede mostrarse: sin frases prohibidas y con cada cifra presente en `resultado`."""
    texto = _limpiar(texto)
    plano = _POR_CIENTO.sub(" ", _plano(texto))
    if _PROHIBIDAS.search(plano) or _EN_PALABRAS.search(plano):
        return False
    numeros = _numeros(texto)
    if not numeros:
        return True
    crudos, con_porcentaje = _valores(resultado)
    for n, decimales, porcentaje in numeros:
        margen = 0.5 * 10**-decimales + 1e-9
        if not any(abs(v - n) <= margen for v in (con_porcentaje if porcentaje else crudos)):
            return False
    return True
