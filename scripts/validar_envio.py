"""Valida un CSV de envío del Reto 2 antes de subirlo a Kaggle.

Uso:
    python3 scripts/validar_envio.py envios/envio-01.csv [otro.csv ...]
    python3 scripts/validar_envio.py envios/x.csv --nivel 0.200      # media ponderada por clientes de prueba
    python3 scripts/validar_envio.py envios/x.csv --contra envios/envio-03.csv   # mayor cambio por perfil
    python3 scripts/validar_envio.py --prueba     # autoprueba, la corre la CI

Reglas de formato: columnas ID_PERFIL,TASA_ESTIMADA; 20 filas P01..P20 sin repetir;
tasa entre 0 y 1 escrita con exactamente 6 decimales.
Reglas de sentido (fila 342): tasas en [0.03, 0.6]; en cada fila de avance, la columna SOW_ENT = 100 %
(P05, P10, P15, P20) es la tasa más baja (hallazgo 3); con --nivel, la media ponderada por los clientes de
prueba de cada perfil (mapa) es el nivel ± 0.0015 (exacta con contraste γ; hasta ~0.001 con la forma v1).
"""

import argparse
import collections
import csv
import io
import sys

PERFILES = [f"P{i:02d}" for i in range(1, 21)]
COLUMNAS = ["ID_PERFIL", "TASA_ESTIMADA"]
RANGO = (0.03, 0.6)
TOL_NIVEL = 0.0015
MAPA = "datos/mapa_perfiles_reto2.csv"


def errores(texto: str) -> list[str]:
    filas = list(csv.reader(io.StringIO(texto)))
    if not filas or filas[0] != COLUMNAS:
        return [f"la cabecera debe ser {','.join(COLUMNAS)}"]
    out = []
    vistos = []
    for n, fila in enumerate(filas[1:], start=2):
        if len(fila) != 2:
            out.append(f"línea {n}: se esperaban 2 columnas")
            continue
        perfil, tasa = fila
        vistos.append(perfil)
        if perfil not in PERFILES:
            out.append(f"línea {n}: perfil desconocido {perfil!r}")
        try:
            valor = float(tasa)
        except ValueError:
            out.append(f"línea {n}: {tasa!r} no es un número")
            continue
        if not 0 <= valor <= 1:
            out.append(f"línea {n}: {tasa} fuera de [0, 1]")
        if len(tasa.partition(".")[2]) != 6:
            out.append(f"línea {n}: {tasa} debe tener 6 decimales (usa f'{{x:.6f}}')")
    if sorted(vistos) != PERFILES:
        faltan = sorted(set(PERFILES) - set(vistos))
        repetidos = sorted({p for p in vistos if vistos.count(p) > 1})
        out.append(f"perfiles: faltan {faltan}, repetidos {repetidos}")
    return out


def tasas(texto: str) -> dict[str, float]:
    return {r["ID_PERFIL"]: float(r["TASA_ESTIMADA"]) for r in csv.DictReader(io.StringIO(texto))}


def sentido(t: dict[str, float], nivel: float | None = None, clientes: dict[str, int] | None = None) -> list[str]:
    """Reglas de sentido sobre un envío con formato correcto."""
    out = [f"{p}: {v} fuera de [{RANGO[0]}, {RANGO[1]}]" for p, v in t.items() if not RANGO[0] <= v <= RANGO[1]]
    for f in range(4):
        fila = [f"P{f * 5 + c + 1:02d}" for c in range(5)]
        if min(fila, key=t.__getitem__) != fila[4]:
            out.append(f"fila {f + 1}: {fila[4]} (SOW_ENT 100 %) no es la tasa más baja de {fila[0]}–{fila[4]}")
    if nivel is not None and clientes:
        media = sum(t[p] * clientes[p] for p in t) / sum(clientes[p] for p in t)
        if abs(media - nivel) > TOL_NIVEL:
            out.append(f"media ponderada {media:.6f} lejos del nivel {nivel} (tolerancia {TOL_NIVEL})")
    return out


def contra(t: dict[str, float], otro: dict[str, float]) -> str:
    d = {p: t[p] - otro[p] for p in t}
    p = max(d, key=lambda k: abs(d[k]))
    return f"mayor cambio {p} {d[p]:+.6f} · media |Δ| {sum(map(abs, d.values())) / len(d):.6f}"


def prueba() -> None:
    ok = "ID_PERFIL,TASA_ESTIMADA\n" + "".join(f"{p},0.183412\n" for p in PERFILES)
    assert errores(ok) == [], errores(ok)
    assert errores(ok.replace("0.183412", "0.18", 1))  # pocos decimales
    assert errores(ok.replace("0.183412", "1.500000", 1))  # fuera de rango
    assert errores(ok.replace("P20", "P19"))  # repetido y faltante
    assert errores(ok.replace("TASA_ESTIMADA", "TASA"))  # cabecera
    assert errores(ok.replace("0.183412", "abc", 1))  # no numérico
    bien = {p: (0.10 if p in ("P05", "P10", "P15", "P20") else 0.20) for p in PERFILES}
    n = {p: 1000 for p in PERFILES}
    assert sentido(bien, 0.18, n) == [], sentido(bien, 0.18, n)
    assert sentido({**bien, "P05": 0.25})  # columna 100 no es la más baja (perfiles cruzados)
    assert sentido({**bien, "P01": 0.70})  # fuera de rango
    assert sentido(bien, 0.20, n)  # media 0.18 lejos del nivel declarado
    assert contra({**bien, "P07": 0.21}, bien).startswith("mayor cambio P07 +0.010000")
    print("autoprueba OK")


def leer(ruta: str) -> str:
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return f.read()


def main(argv: list[str]) -> int:
    if argv == ["--prueba"]:
        prueba()
        return 0
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("rutas", nargs="*")
    ap.add_argument("--nivel", type=float)
    ap.add_argument("--mapa", default=MAPA)
    ap.add_argument("--contra")
    a = ap.parse_args(argv)
    if not a.rutas:
        print(__doc__)
        return 2
    clientes = None
    if a.nivel is not None:
        with open(a.mapa, encoding="utf-8-sig", newline="") as f:
            clientes = collections.Counter(r["ID_PERFIL"] for r in csv.DictReader(f))
    otro = tasas(leer(a.contra)) if a.contra else None
    fallos = 0
    for ruta in a.rutas:
        texto = leer(ruta)
        problemas = errores(texto)
        if not problemas:
            problemas = sentido(tasas(texto), a.nivel, clientes)
        print(f"{'OK ' if not problemas else 'MAL'} {ruta}")
        for p in problemas:
            print(f"    - {p}")
        if otro is not None and not errores(texto):
            print(f"    {contra(tasas(texto), otro)} (frente a {a.contra})")
        fallos += bool(problemas)
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
