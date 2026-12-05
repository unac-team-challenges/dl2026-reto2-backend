"""Candado de cifras: el texto del LLM solo pasa si cada número sale del resultado de la consulta.

Reglas (decididas en P1, ver el diseño del chatbot local):

- Se extraen todos los números del texto (coma o punto decimal; el signo no cuenta). Cada uno debe coincidir
  con algún número del resultado, a los decimales con que aparece en el texto: coincide si la distancia es
  de media unidad de su último decimal (así «34 %» vale para 33,7 y «34,0 %» para 34). No se aceptan valores
  derivados (sumas, diferencias).
- Escala: un número sin `%` se compara con los valores tal cual. Uno con `%` o «por ciento» se compara con el
  valor tal cual (resultado ya en porcentaje, p. ej. `no_molestados`) o con el valor por 100 (fracción 0–1,
  p. ej. `captado` 0.337 -> «33,7 %»).
- Se ignoran años `20xx` (y fechas `2025-05`), perfiles `Pnn` y ordinales («1.º», «2.ª», «3.er»).
- Se rechazan números escritos en palabras («veinte», «treinta y cuatro», «cien», «mitad»); «un/una/uno» no.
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
_NUMERO = re.compile(r"(\d+)(?:[.,](\d+))?(\s{0,3}(?:%|por ciento))?")

_PALABRAS_NUMERO = (
    "cero dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince "
    "dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro "
    "veinticinco veintiseis veintisiete veintiocho veintinueve treinta cuarenta cincuenta sesenta "
    "setenta ochenta noventa cien ciento cientos doscientos trescientos cuatrocientos quinientos "
    "seiscientos setecientos ochocientos novecientos mil millon millones docena mitad doble triple"
).split()
_EN_PALABRAS = re.compile(r"\b(?:" + "|".join(_PALABRAS_NUMERO) + r")\b")

_PROHIBIDAS = re.compile(
    r"\bganamos\b|\bhemos ganado\b"
    r"|\bsomos\s+(?:el\s+|los\s+)?(?:1(?:\.?\s?(?:o|a|er|ro))?\b|primer\w*|numero\s*(?:1|uno)\b)"
    r"|\bllegamos al piso\b"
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
    return [
        (float(f"{m[1]}.{m[2]}" if m[2] else m[1]), len(m[2] or ""), bool(m[3]))
        for m in _NUMERO.finditer(texto)
    ]


def _valores(resultado: Any) -> list[float]:
    """Todos los números del resultado, recorrido sin recursión."""
    valores: list[float] = []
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
                valores.append(abs(float(x)))
        elif isinstance(x, str):
            valores.extend(v for v, _, _ in _numeros(_limpiar(x)))
    return valores


def verificar(texto: str, resultado: BaseModel | list[BaseModel]) -> bool:
    """`True` si el texto puede mostrarse: sin frases prohibidas y con cada cifra presente en `resultado`."""
    texto = _limpiar(texto)
    plano = _plano(texto)
    if _PROHIBIDAS.search(plano) or _EN_PALABRAS.search(plano):
        return False
    numeros = _numeros(texto)
    if not numeros:
        return True
    valores = _valores(resultado)
    for n, decimales, porcentaje in numeros:
        margen = 0.5 * 10**-decimales + 1e-9
        if not any(abs(v - n) <= margen for v in valores) and not (
            porcentaje and any(abs(v * 100 - n) <= margen for v in valores)
        ):
            return False
    return True
