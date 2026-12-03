"""Valida un CSV de envío del Reto 2 antes de subirlo a Kaggle.

Uso:
    python3 scripts/validar_envio.py envios/envio-01.csv [otro.csv ...]
    python3 scripts/validar_envio.py --prueba     # autoprueba, la corre la CI

Reglas: columnas ID_PERFIL,TASA_ESTIMADA; 20 filas P01..P20 sin repetir;
tasa entre 0 y 1 escrita con exactamente 6 decimales.
"""

import csv
import io
import sys

PERFILES = [f"P{i:02d}" for i in range(1, 21)]
COLUMNAS = ["ID_PERFIL", "TASA_ESTIMADA"]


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


def prueba() -> None:
    ok = "ID_PERFIL,TASA_ESTIMADA\n" + "".join(f"{p},0.183412\n" for p in PERFILES)
    assert errores(ok) == [], errores(ok)
    assert errores(ok.replace("0.183412", "0.18", 1))  # pocos decimales
    assert errores(ok.replace("0.183412", "1.500000", 1))  # fuera de rango
    assert errores(ok.replace("P20", "P19"))  # repetido y faltante
    assert errores(ok.replace("TASA_ESTIMADA", "TASA"))  # cabecera
    assert errores(ok.replace("0.183412", "abc", 1))  # no numérico
    print("autoprueba OK")


def main(rutas: list[str]) -> int:
    if rutas == ["--prueba"]:
        prueba()
        return 0
    if not rutas:
        print(__doc__)
        return 2
    fallos = 0
    for ruta in rutas:
        with open(ruta, encoding="utf-8-sig", newline="") as f:
            problemas = errores(f.read())
        print(f"{'OK ' if not problemas else 'MAL'} {ruta}")
        for p in problemas:
            print(f"    - {p}")
        fallos += bool(problemas)
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
