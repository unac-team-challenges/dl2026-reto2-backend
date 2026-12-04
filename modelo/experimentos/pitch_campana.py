"""Filas 362 y 363 (pitch): a quién llamar primero y cuánto se gana frente al azar. Solo agregados por perfil.

362: con cada final (envio-03, 04, 05) ordena los perfiles por tasa estimada; desembolsos esperados = tasa × clientes
     de prueba del perfil (mapa). Imprime % de clientes, % de desembolsos esperados y acumulados, y cuánto se parece el
     orden entre las 3 finales (qué perfiles están en el top 5 de las tres).
363: prueba honesta con agosto (pliegue lomo_ago de 019, 9 semillas, caché de la ficha 200): ordena los perfiles por la
     forma predicha y mide qué % de los desembolsos REALES de agosto se capta llamando a los perfiles en ese orden,
     frente al azar (proporcional) y al orden perfecto (tasas reales).

Uso: scripts/correr.sh investigador .venv/bin/python modelo/experimentos/pitch_campana.py
Salida: datos/cache/pitch_campana_362.csv y pitch_campana_363.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metodos_externos as M  # noqa: E402

FINALES = ("03", "04", "05")


def campana():
    n = pd.read_csv(f"{M.P.DATOS}/mapa_perfiles_reto2.csv").ID_PERFIL.value_counts()
    tops, tablas = [], {}
    for e in FINALES:
        t = pd.read_csv(f"envios/envio-{e}.csv").set_index("ID_PERFIL").TASA_ESTIMADA
        d = pd.DataFrame({"tasa": t, "pct_clientes": n.reindex(t.index) / n.sum()})
        d["desemb_esperados"] = d.tasa * n.reindex(t.index)
        d["pct_desemb"] = d.desemb_esperados / d.desemb_esperados.sum()
        d = d.sort_values("tasa", ascending=False)
        d["acum_clientes"] = d.pct_clientes.cumsum()
        d["acum_desemb"] = d.pct_desemb.cumsum()
        d["lift_acum"] = d.acum_desemb / d.acum_clientes
        tablas[e] = d
        tops.append(set(d.index[:5]))
    comun = sorted(set.intersection(*tops))
    out = pd.concat({e: d.drop(columns="desemb_esperados") for e, d in tablas.items()}, names=["envio", "perfil"])
    out.to_csv(Path(M.P.DATOS) / "cache" / "pitch_campana_362.csv")
    pd.set_option("display.width", 200)
    print("362 · prioridad de campaña con envio-05 (las otras finales en el CSV):")
    print(tablas["05"].drop(columns="desemb_esperados").round(3).to_string())
    print(f"top 5 en las 3 finales: {comun}")
    for e in FINALES:
        d = tablas[e]
        k = int((d.acum_clientes <= 0.25 + 1e-9).sum())
        print(f"envio-{e}: llamando a los {k} primeros perfiles ({d.acum_clientes.iloc[k - 1]:.1%} de los clientes) "
              f"se espera {d.acum_desemb.iloc[k - 1]:.1%} de los desembolsos")


def ganancia():
    D = M.Datos(tuple(range(9)))
    mod, _, T = M.PLIEGUES["lomo_ago"]
    p = D.p[mod]
    fm, a = M.forma_019(D, "lomo_ago", p)
    f = 0.5 * fm + 0.5 * fm * a.mean(1)
    tm = D.mes[T]
    n = np.bincount(D.k[tm], minlength=20).astype(float)
    real = D.gm(D.y, tm)
    filas = []
    for nombre, orden in (("modelo_019", np.argsort(-f)), ("perfecto", np.argsort(-real))):
        acum_c = np.cumsum(n[orden]) / n.sum()
        acum_d = np.cumsum((real * n)[orden]) / (real * n).sum()
        for i, k in enumerate(orden):
            filas.append(dict(orden=nombre, paso=i + 1, perfil=M.PERF[k], acum_clientes=acum_c[i], acum_desemb=acum_d[i]))
    g = pd.DataFrame(filas)
    g.to_csv(Path(M.P.DATOS) / "cache" / "pitch_campana_363.csv", index=False)
    print("\n363 · agosto como prueba (forma 019 entrenada sin ver agosto):")
    for corte in (0.10, 0.25, 0.50):
        fila = {}
        for nombre in ("modelo_019", "perfecto"):
            x = g[g.orden == nombre]
            fila[nombre] = np.interp(corte, np.r_[0, x.acum_clientes], np.r_[0, x.acum_desemb])
        print(f"  llamando al {corte:.0%} de los clientes: modelo {fila['modelo_019']:.1%} de los desembolsos reales, "
              f"perfecto {fila['perfecto']:.1%}, azar {corte:.0%}")
    rho = pd.Series(f).rank().corr(pd.Series(real).rank())
    print(f"  correlación de rangos (Spearman) entre forma predicha y tasa real de agosto: {rho:.3f}")


def robustez():
    """Duda del revisor: ¿agosto es representativo? Misma medida en los 4 meses (lomo y julio, 9 semillas), y el top 5
    también con las formas v1 (envio-01, envio-02)."""
    D = M.Datos(tuple(range(9)))
    M.PLIEGUES.setdefault("julio", ("E", [M.MAY, M.JUN, M.AGO], M.JUL))
    print("\n363b · los 4 meses (forma 019 sin ver el mes):")
    for nombre in ("lomo_may", "lomo_jun", "lomo_ago", "julio"):
        mod, _, T = M.PLIEGUES[nombre]
        fm, a = M.forma_019(D, nombre, D.p[mod])
        f = 0.5 * fm + 0.5 * fm * a.mean(1)
        tm = D.mes[T]
        n = np.bincount(D.k[tm], minlength=20).astype(float)
        real = D.gm(D.y, tm)
        cap = {}
        for k, orden in (("modelo", np.argsort(-f)), ("perfecto", np.argsort(-real))):
            ac, ad = np.cumsum(n[orden]) / n.sum(), np.cumsum((real * n)[orden]) / (real * n).sum()
            cap[k] = np.interp(0.25, np.r_[0, ac], np.r_[0, ad])
        top_m, top_r = set(np.argsort(-f)[:5]), set(np.argsort(-real)[:5])
        rho = pd.Series(f).rank().corr(pd.Series(real).rank())
        print(f"  {T[:7]}: 25 % de clientes → modelo {cap['modelo']:.1%} · perfecto {cap['perfecto']:.1%} · "
              f"Spearman {rho:.3f} · top 5 compartidos {len(top_m & top_r)}/5")
    for e in ("01", "02"):
        t = pd.read_csv(f"envios/envio-{e}.csv").set_index("ID_PERFIL").TASA_ESTIMADA
        print(f"  top 5 de envio-{e} (forma v1): {sorted(t.sort_values(ascending=False).index[:5])}")


if __name__ == "__main__":
    campana()
    ganancia()
    robustez()
