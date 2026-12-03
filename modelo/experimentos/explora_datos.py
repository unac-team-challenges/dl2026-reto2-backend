"""Ficha 170: exploración de datos para la forma, el nivel T y ρ de octubre (subagente D, cola 170–199).

Partes (subcomandos):
  escaneo      control de selección: 42 medias por corte y 79 detectores de panel contra ρ y T (LOO).
  indicadores  R9.4: indicadores agregados por corte (sin TARGET) y detector de desembolso con el panel (deltas
               m−1→m calibrados contra TARGET(m−1), que es conocido). Compara con T y ρ de may–ago y lee septiembre.
  segmentos    ¿qué segmentos explican junio? tasa relativa por perfil×segmento y mes; composición de septiembre.
  panel        transiciones de perfil m−1→m (20×20), tasas de los que cambian de perfil y de recién llegados.
  microtests   correcciones de forma sobre 019 (post-estratificación por perfil×segmento, permanentes/nuevos,
               etc.) en los 6 pliegues de revision_019 con los 3 tríos de semillas. Escribe datos/cache/explora_datos.csv.

Solo usa agregados por perfil de datos/cache/rev019.npz (no reentrena LightGBM).
Uso: OMP_NUM_THREADS=1 nice -n 15 .venv/bin/python modelo/experimentos/explora_datos.py <subcomando>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as P  # noqa: E402
from revision_019 import PLIEGUES, TRIOS, formas  # noqa: E402

PERF = [f"P{i:02d}" for i in range(1, 21)]
MESES = ["2025-05-31", "2025-06-30", "2025-07-31", "2025-08-31", "2025-09-30"]
CLAVE = ["GENERO", "ESTADO_CIVIL", "NIVEL_EDUCATIVO", "INGRESO", "_ANT"]
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)


def base():
    """Los 5 cortes juntos, con perfil P, índice de mes k y `prev` = índice de fila del mismo cliente en m−1."""
    tr, te, _ = P.cargar()
    mapa = pd.read_csv(f"{P.DATOS}/mapa_perfiles_reto2.csv")
    te = te.merge(mapa, on="ID_REGISTRO", validate="one_to_one").rename(columns={"ID_PERFIL": "P"})
    d = pd.concat([tr, te], ignore_index=True)
    d["k"] = d.FECHA.map({f: i for i, f in enumerate(MESES)})
    d["_ANT"] = d["ANTIGÜEDAD_SF"] - d.k
    d["prev"] = np.nan
    for k in range(1, 5):
        a = d[d.k == k - 1].dropna(subset=CLAVE)
        b = d[d.k == k].dropna(subset=CLAVE)
        a = a[~a.duplicated(CLAVE, keep=False)]
        b = b[~b.duplicated(CLAVE, keep=False)]
        m = b.reset_index().merge(a.reset_index()[CLAVE + ["index"]], on=CLAVE, suffixes=("", "_a"))
        d.loc[m["index"].to_numpy(), "prev"] = m["index_a"].to_numpy()
    d["col100"] = (d.SOW_ENT >= 100).astype(int)
    d["P_num"] = d.P.str[1:].astype(float)
    return d


def lag(d, c):
    """Valor de la columna c del mismo cliente en el mes anterior (NaN si no enlaza)."""
    out = pd.Series(np.nan, index=d.index)
    ok = d.prev.notna()
    out[ok] = d.loc[d.prev[ok].astype(int), c].to_numpy()
    return out


def T_rho(d):
    e = d[d.TARGET.notna()]
    T = e.groupby("FECHA").TARGET.mean()
    rho = e[e.col100 == 1].groupby("FECHA").TARGET.mean() / e[e.col100 == 0].groupby("FECHA").TARGET.mean()
    return T, rho


# ---------------------------------------------------------------- 1. indicadores (R9.4)
def indicadores():
    d = base()
    T, rho = T_rho(d)
    g = d.groupby("FECHA")
    ind = pd.DataFrame({
        "T": T, "rho": rho,
        "enl": g.prev.apply(lambda s: s.notna().mean()),
        "cuo0": g.NRO_CUO_PAG_MIN.apply(lambda s: (s == 0).mean()),
        "vig<1": g.MESES_VIG_CREORI_MIN.apply(lambda s: (s < 1).mean()),
        "vig<2": g.MESES_VIG_CREORI_MIN.apply(lambda s: (s < 2).mean()),
        "vig<1_c100": d[d.col100 == 1].groupby("FECHA").MESES_VIG_CREORI_MIN.apply(lambda s: (s < 1).mean()),
        "vig<1_resto": d[d.col100 == 0].groupby("FECHA").MESES_VIG_CREORI_MIN.apply(lambda s: (s < 1).mean()),
        "c100": g.col100.mean(),
        "sow": g.SOW_ENT.mean(),
        "nroent": g.NROENT_TOT_RCC.mean(),
        "ratio3m>100": g.RATIOSALDO_RCC_3M.apply(lambda s: (s > 100).mean()),
        "cmac<3m": (d.SALDO_CMAC_ENTRE_SALDOTOT < d.SALDO_CMAC_ENTRE_SALDOTOT_3M - 1).groupby(d.FECHA).mean(),
        "tarj>0": g.MTOUSO_TARJETA_RCC.apply(lambda s: (s > 0).mean()),
        "avance": g.AVANCE_CUO_TOT.mean(),
        "ncred>1": g.NRO_CREDITOS_ACTUAL_ENT.apply(lambda s: (s > 1).mean()),
    })
    print("== Indicadores por corte (sin TARGET); T y ρ son del TARGET (sep desconocido) ==")
    print(ind.round(4).T.to_string())

    # deltas de panel m−1 → m (solo enlazados)
    for c in ["NROENT_TOT_RCC", "SALCAP_TOT_RCC", "SALDO_VIGENTE", "NRO_CREDITOS_ACTUAL_ENT",
              "NRO_DESEMBOLSOS_ENT_ULT60M", "MONTO_DESEMBOLSADO_ENT", "MESES_VIG_CREORI_MIN", "SOW_ENT",
              "NRO_PRODUCTOS_ENT_ULTTOTAL", "TICKET_PROMEDIO_DESEM_ENT_ULTTOTAL", "NRO_CUO_PAG_MIN"]:
        d[f"L_{c}"] = lag(d, c)
    e = d[d.prev.notna()].copy()
    e["T_prev"] = lag(d, "TARGET")[e.index]
    e["P_prev"] = lag(d, "k")[e.index]  # solo para tener el mes; se usa abajo
    e["c100_prev"] = lag(d, "col100")[e.index]
    det = {
        "ent_desemb": (e.NRO_DESEMBOLSOS_ENT_ULT60M > e.L_NRO_DESEMBOLSOS_ENT_ULT60M),
        "ent_saldo+": (e.SALDO_VIGENTE > e.L_SALDO_VIGENTE * 1.02),
        "ent_ncred+": (e.NRO_CREDITOS_ACTUAL_ENT > e.L_NRO_CREDITOS_ACTUAL_ENT),
        "ent_vignueva": (e.MESES_VIG_CREORI_MIN < e.L_MESES_VIG_CREORI_MIN - 0.5),
        "ent_cuo0": (e.NRO_CUO_PAG_MIN == 0),
        "rcc_nroent+": (e.NROENT_TOT_RCC > e.L_NROENT_TOT_RCC),
        "rcc_salcap+": (e.SALCAP_TOT_RCC > e.L_SALCAP_TOT_RCC * 1.05),
        "sow-": (e.SOW_ENT < e.L_SOW_ENT - 2),
    }
    det["ent_cualquiera"] = det["ent_desemb"] | det["ent_saldo+"] | det["ent_ncred+"] | det["ent_vignueva"]
    det["solo_sistema"] = det["rcc_salcap+"] & ~det["ent_cualquiera"]
    det["sistema_nroent_sin_ent"] = det["rcc_nroent+"] & ~det["ent_cualquiera"]
    filas = []
    for nombre, s in det.items():
        for f, gi in e.groupby("FECHA"):
            ss, t = s[gi.index], gi.T_prev
            filas.append(dict(detector=nombre, mes=f[:7], tasa=ss.mean(),
                              P_det_T1=ss[t == 1].mean(), P_det_T0=ss[t == 0].mean(),
                              precision=t[ss].mean() if ss.any() else np.nan,
                              tasa_c100=ss[gi.c100_prev == 1].mean(), tasa_resto=ss[gi.c100_prev == 0].mean()))
    D = pd.DataFrame(filas)
    print("\n== Detectores m−1→m (enlazados). P_det_T1 = recall contra TARGET(m−1); fila 'mes' = mes m ==")
    print(D.pivot_table(index="detector", columns="mes", values=["tasa", "P_det_T1", "P_det_T0", "precision"]).round(3).to_string())
    print("\n-- razón tasa detector col100 / resto (análogo a ρ del mes m−1) --")
    D["rho_det"] = D.tasa_c100 / D.tasa_resto
    print(D.pivot_table(index="detector", columns="mes", values="rho_det").round(3).to_string())
    print("ρ real por mes:", rho.round(3).to_dict(), "| T:", T.round(4).to_dict())
    # tasa del TARGET entre enlazados del mes m−1 (para comparar con la tasa detectada)
    tprev = e.groupby("FECHA").T_prev.mean()
    print("TARGET(m−1) medio de los enlazados, por mes m:", tprev.round(4).to_dict())
    D.to_csv(Path(P.DATOS) / "cache" / "explora_detectores.csv", index=False)
    ind.to_csv(Path(P.DATOS) / "cache" / "explora_indicadores.csv")


def escaneo():
    """Control de selección: (a) 42 medias por corte (col100/resto y global) contra ρ y T, correlación con 4 puntos;
    (b) 79 detectores de panel (variable sube/baja > 5 % de m−1 a m) con predicción LOO de ρ(m) y T(m) por razón
    constante (jun–ago), frente a la constante de los otros meses. Lee septiembre."""
    d = base()
    T, rho = T_rho(d)
    excl = ("TARGET", "k", "prev", "col100", "P_num", "_ANT")
    num = [c for c in d.columns if d[c].dtype.kind in "fi" and c not in excl]
    a = []
    for c in num:
        g = d.groupby(["FECHA", "col100"])[c].mean().unstack()
        r, m = (g[1] / g[0]).to_numpy(), d.groupby("FECHA")[c].mean().to_numpy()
        a.append(dict(var=c, cor_rho=np.corrcoef(r[:4], rho)[0, 1], cor_T=np.corrcoef(m[:4], T)[0, 1]))
    A = pd.DataFrame(a)
    print(f"(a) {len(A)} variables: |cor ρ|>0.9: {(A.cor_rho.abs() > .9).sum()}, |cor T|>0.9: {(A.cor_T.abs() > .9).sum()} "
          "(al azar con 4 puntos se espera 10 %)")
    print(A.reindex(A.cor_rho.abs().sort_values(ascending=False).index).head(5).round(3).to_string(index=False))
    e = d[d.prev.notna()]
    c100p = lag(d, "col100")[e.index]
    Tj, rj = T.iloc[1:4].to_numpy(), rho.iloc[1:4].to_numpy()

    def loo(v, y):  # predice cada mes con la razón v/y media de los otros dos; devuelve error medio y lectura de sep
        q = v[:3] / y
        return np.mean([abs(v[i] / np.delete(q, i).mean() - y[i]) for i in range(3)]), v[3] / q.mean()
    b = []
    for c in num:
        L = lag(d, c)[e.index]
        for nm, x in (("sube", e[c] > L * 1.05 + 1e-9), ("baja", e[c] < L * 0.95 - 1e-9)):
            r = x.groupby(e.FECHA).mean().to_numpy()
            g = x.groupby([e.FECHA, c100p]).mean().unstack()
            rr = (g[1] / g[0]).to_numpy()
            if np.isnan(rr).any() or (r == 0).any() or (rr == 0).any():
                continue
            eT, pT = loo(r, Tj)
            eR, pR = loo(rr, rj)
            b.append(dict(var=c, dir=nm, errT=eT, sepT=pT, errR=eR, sepR=pR))
    B = pd.DataFrame(b)
    cT = np.mean([abs(np.delete(T.to_numpy(), i + 1).mean() - Tj[i]) for i in range(3)])
    cR = np.mean([abs(np.delete(rho.to_numpy(), i + 1).mean() - rj[i]) for i in range(3)])
    print(f"(b) {len(B)} detectores. Constante LOO: error T {cT:.4f}, ρ {cR:.4f}")
    print("mejores para ρ:\n", B.sort_values("errR").head(6).round(4).to_string(index=False))
    print("mejores para T:\n", B.sort_values("errT").head(4).round(4).to_string(index=False))
    B.to_csv(Path(P.DATOS) / "cache" / "explora_escaneo.csv", index=False)


# ---------------------------------------------------------------- 2. junio: segmentos que se movieron
def junio():
    """Por variable de segmento: cuánto se movió en cada mes la tasa relativa por perfil×segmento frente a los otros
    meses (chi² ponderado, normalizado por celdas) y cuánto cambia la composición de septiembre frente a may–ago."""
    d = base()
    S = segmentos(d)
    e = d[d.TARGET.notna()]
    Tm = e.groupby("FECHA").TARGET.mean()
    filas = []
    for nombre, seg in S.items():
        x = e.assign(s=seg[e.index]).dropna(subset=["s"])
        g = x.groupby(["P", "s", "FECHA"]).TARGET.agg(["sum", "size"]).reset_index()
        g["rate"] = g["sum"] / g["size"]
        rk = x.groupby(["P", "FECHA"]).TARGET.mean()
        g["rk"] = rk.reindex(pd.MultiIndex.from_frame(g[["P", "FECHA"]])).to_numpy()
        g["rel"] = g.rate / g.rk  # tasa del segmento relativa a su perfil en ese mes
        fila = dict(segmento=nombre)
        for m in sorted(x.FECHA.unique()):
            ot = g[g.FECHA != m].groupby(["P", "s"]).rel.mean()
            gm = g[g.FECHA == m].set_index(["P", "s"])
            ok = gm.index.intersection(ot.index)
            gm = gm.loc[ok]
            esp = (gm.rk * ot[ok]).clip(1e-3, 0.999)  # tasa esperada si la relación segmento/perfil no cambia
            z2 = (gm.rate - esp) ** 2 * gm["size"] / (esp * (1 - esp))
            fila[f"z2_{m[5:7]}"] = z2.mean()
        w = d.assign(s=seg).dropna(subset=["s"])
        cmp = w.groupby(["FECHA", "P"]).s.value_counts(normalize=True).unstack(fill_value=0)
        tr_ = cmp[cmp.index.get_level_values(0).isin(MESES[:4])].groupby(level="P").mean()
        if MESES[4] in cmp.index.get_level_values(0):
            sep = cmp.loc[MESES[4]].reindex(tr_.index).fillna(0)
            fila["TV_sep"] = 0.5 * (sep - tr_).abs().sum(axis=1).mean()
        filas.append(fila)
    J = pd.DataFrame(filas).set_index("segmento")
    print("E[z²] por mes: tasa del segmento frente a la esperada con su relación segmento/perfil de los otros meses;"
          " 1 = solo azar. TV_sep = distancia de composición de septiembre a may–ago (media por perfil)")
    print(J.round(3).sort_values("z2_06", ascending=False).to_string())
    J.to_csv(Path(P.DATOS) / "cache" / "explora_junio.csv")


# ---------------------------------------------------------------- 3. panel: transiciones de perfil
def panel():
    d = base()
    Pp = lag(d, "P_num")
    e = d[d.prev.notna()].assign(Pp=Pp)
    M = pd.crosstab(e.Pp, e.P_num, normalize="index")
    print("permanencia en el mismo perfil (diagonal), media por perfil de origen:",
          np.round(np.diag(M.to_numpy()), 3).tolist())
    print("permanencia global por mes:", e.groupby("FECHA").apply(lambda t: (t.Pp == t.P_num).mean()).round(3).to_dict())
    # tasa relativa al perfil del mes: permanentes / cambiaron de perfil / recién llegados
    x = d[(d.k > 0) & d.TARGET.notna()].copy()
    x["tipo"] = np.where(x.prev.isna(), "nuevo", np.where(Pp[x.index] == x.P_num, "permanece", "cambia"))
    rk = x.groupby(["FECHA", "P"]).TARGET.transform("mean")
    x["rel"] = x.TARGET / rk
    print("\ntasa relativa al perfil (media de TARGET / tasa del perfil) por tipo y mes:")
    print(x.pivot_table(index="tipo", columns="FECHA", values="rel", aggfunc="mean").round(3).to_string())
    print("\n… solo columna 100 vs resto (junio = mes raro):")
    print(x.pivot_table(index=["col100", "tipo"], columns="FECHA", values="rel", aggfunc="mean").round(3).to_string())
    a = d[d.k > 0].copy()
    a["tipo"] = np.where(a.prev.isna(), "nuevo", np.where(Pp[a.index] == a.P_num, "permanece", "cambia"))
    print("\ncomposición por mes (todos los clientes):")
    print(pd.crosstab(a.tipo, a.FECHA, normalize="columns").round(3).to_string())
    print("\ncomposición columna 100:")
    print(pd.crosstab(a.tipo[a.col100 == 1], a.FECHA[a.col100 == 1], normalize="columns").round(3).to_string())
    # de dónde vienen los que llegan a la columna 100
    y = e[e.col100 == 1]
    print("\nllegan a col100 desde otra columna (% de col100 enlazados) por mes:",
          y.groupby("FECHA").apply(lambda t: (t.Pp % 5 != 0).mean()).round(4).to_dict())
    print("salen de col100 (% de col100 de m−1 enlazados) por mes:",
          e[e.Pp % 5 == 0].groupby("FECHA").apply(lambda t: (t.col100 == 0).mean()).round(4).to_dict())
    M.round(3).to_csv(Path(P.DATOS) / "cache" / "explora_transiciones.csv")


# ---------------------------------------------------------------- segmentos (sin TARGET; NaN = no definido)
def segmentos(d):
    """Segmentos dentro del perfil. Cortes fijados a priori (sin mirar TARGET); los de panel no existen en mayo."""
    def corta(c, b):
        return pd.cut(d[c], b, right=False, labels=False)

    def q(c, n=5):  # cuantiles globales de la variable (sin TARGET, todos los meses)
        return pd.qcut(d[c], n, labels=False, duplicates="drop")
    S = {
        "vig": corta("MESES_VIG_CREORI_MIN", [0, 4, 6, 12, 24, 1e9]),
        "nroent": d.NROENT_TOT_RCC.clip(upper=4),
        "cuopag": corta("NRO_CUO_PAG_MIN", [0, 2, 5, 10, 20, 1e9]),
        "antsf": q("ANTIGÜEDAD_SF"),
        "edad": corta("EDAD", [0, 30, 40, 50, 200]),
        "ingreso": q("INGRESO"),
        "calif": (d.PEOR_CALIFICACION_RCC_ULT12M == "0.NORMAL").astype(float),
        "vivienda": d.TIPO_VIVIENDA.map({"Familiar": 0, "Propia Cancelada": 1}).fillna(2),
        "tarj": (d.MTOUSO_TARJETA_RCC > 0).astype(float).where(d.MTOUSO_TARJETA_RCC.notna()),
        "ratio3m": corta("RATIOSALDO_RCC_3M", [0, 95, 100, 1e9]),
        "nprod": d.NRO_PRODUCTOS_ENT_ULTTOTAL.clip(upper=3),
        "ndesemb": corta("NRO_DESEMBOLSOS_ENT_ULT60M", [0, 2, 3, 5, 1e9]),
        "convenio": (d.SALDO_CONVENIO_PROM_RCC_ULT12M > 0).astype(float).where(d.SALDO_CONVENIO_PROM_RCC_ULT12M.notna()),
        "pend": corta("MESES_PENDIENTES_MAX", [0, 7, 13, 25, 1e9]),
        "tasa": q("TASA_MAXIMA_ACTUAL_ENT", 4),
        "cmac": (d.SALDO_CMAC_ENTRE_SALDOTOT >= 100).astype(float).where(d.SALDO_CMAC_ENTRE_SALDOTOT.notna()),
    }
    # panel: recién llegado / permanece en el perfil / cambió de perfil; actividad en el sistema m−1→m
    Pp, salp, sowp = lag(d, "P_num"), lag(d, "SALCAP_TOT_RCC"), lag(d, "SOW_ENT")
    enl = d.prev.notna()
    hay = d.k > 0
    S["enl3"] = pd.Series(np.where(~enl, 0, np.where(Pp == d.P_num, 1, 2)), index=d.index).where(hay)
    S["sist"] = pd.Series(np.where(~enl, 0, np.where(d.SALCAP_TOT_RCC > salp * 1.05, 1, 2)), index=d.index).where(hay)
    S["sowbaja"] = pd.Series(np.where(~enl, 0, np.where(d.SOW_ENT < sowp - 2, 1, 2)), index=d.index).where(hay)
    return S


def h_celdas(d, fuentes, seg, kappa=100.0):
    """Tasa relativa media por (perfil, segmento) en los meses fuente, encogida hacia la del perfil (κ clientes)."""
    src = d[d.FECHA.isin(fuentes)]
    Tm = src.groupby("FECHA").TARGET.mean()
    rk = src.groupby(["P", "FECHA"]).TARGET.mean()
    s = src.assign(s=seg[src.index]).dropna(subset=["s"])
    g = s.groupby(["P", "s", "FECHA"]).TARGET.agg(["sum", "size"]).reset_index()
    g["rk"] = rk.reindex(pd.MultiIndex.from_frame(g[["P", "FECHA"]])).to_numpy()
    g["h"] = (g["sum"] + kappa * g.rk) / (g["size"] + kappa) / g.FECHA.map(Tm)
    return g.groupby(["P", "s"]).h.mean(), s.groupby(["P", "s"]).size()


def ajuste(d, fuentes, obj, seg, kappa=100.0):
    """adj_k = Σ_s w_ks(obj)·h_ks / Σ_s w̄_ks(fuentes)·h_ks. 1 si el segmento no existe en el objetivo o fuentes."""
    h, nsrc = h_celdas(d, fuentes, seg, kappa)
    o = d[d.FECHA == obj]
    so = seg[o.index]
    adj = np.ones(20)
    if so.isna().all() or len(h) == 0:
        return adj
    no = o.assign(s=so).dropna(subset=["s"]).groupby(["P", "s"]).size()
    for i, k in enumerate(PERF):
        if k not in h.index.get_level_values(0) or k not in no.index.get_level_values(0):
            continue
        hk, wo, ws = h[k], no[k], nsrc[k]
        hk_o = hk.reindex(wo.index).fillna(hk.mean())  # celda nueva en el objetivo: media del perfil
        adj[i] = (wo * hk_o).sum() / wo.sum() / ((ws * hk.reindex(ws.index)).sum() / ws.sum())
    return adj


def det_rho(d, umbral=1.05):
    """Detector de R9.4: por mes m, P(SALCAP crece > umbral | col100 en m−1) / P(… | resto). NaN en mayo."""
    salp, c100p = lag(d, "SALCAP_TOT_RCC"), lag(d, "col100")
    e = d[d.prev.notna()]
    x = (e.SALCAP_TOT_RCC > salp[e.index] * umbral).astype(float)
    g = x.groupby([e.FECHA, c100p[e.index]]).mean().unstack()
    return (g[1.0] / g[0.0]).reindex(MESES)


def det_perfil(d, umbral=1.05):
    """Por mes m y perfil k (perfil en m−1): P(SALCAP crece > umbral), relativo a la media del mes. NaN en mayo."""
    salp, Pp = lag(d, "SALCAP_TOT_RCC"), lag(d, "P_num")
    e = d[d.prev.notna()]
    x = (e.SALCAP_TOT_RCC > salp[e.index] * umbral).astype(float)
    g = x.groupby([e.FECHA, Pp[e.index]]).mean().unstack()
    g = g.div(x.groupby(e.FECHA).mean(), axis=0)
    g.columns = [f"P{int(c):02d}" for c in g.columns]
    return g.reindex(index=MESES, columns=PERF)


def con_rho(f, nk, c100, rho_obj):
    """Reescala la columna 100 frente al resto para que la ρ implícita de la forma sea rho_obj; conserva la media."""
    a, b = (nk * f)[c100].sum() / nk[c100].sum(), (nk * f)[~c100].sum() / nk[~c100].sum()
    g = f * np.where(c100, rho_obj / (a / b), 1.0)
    return g * (nk * f).sum() / (nk * g).sum()


def microtests():
    d = base()
    C = dict(np.load(Path(P.DATOS) / "cache" / "rev019.npz"))
    S = segmentos(d)
    T, rho = T_rho(d)
    det = det_rho(d)
    detk = det_perfil(d)
    c100 = np.array([int(k[1:]) % 5 == 0 for k in PERF])
    PANEL = {"enl3", "sist", "sowbaja"}
    filas = []
    for clave, (fu, ob) in PLIEGUES.items():
        o = d[d.FECHA == ob]
        assert (o.TARGET.to_numpy() == C[f"{clave}|y"]).all() and (o.P.to_numpy() == C[f"{clave}|P"]).all()
        nk = o.groupby("P").size().reindex(PERF).to_numpy(float)
        real = o.groupby("P").TARGET.mean().reindex(PERF).to_numpy()
        L = o.TARGET.mean()
        adjs = {s: ajuste(d, fu, ob, S[s]) for s in S}
        # ρ objetivo por detector: ρ̂ = det(obj) · media_fuentes(ρ_m / det_m) (solo meses con detector)
        def rho_de(dt):  # ρ̂ = det(obj) · media_fuentes(ρ_m / det_m), solo meses con detector
            q = [rho[m] / dt[m] for m in fu if not np.isnan(dt[m])]
            return dt[ob] * np.mean(q) if q and not np.isnan(dt[ob]) else np.nan
        rho_hat = rho_de(det)
        rho_umb = {u: rho_de(det_rho(d, u)) for u in (1.02, 1.10)} if clave != "lomo_may" else {1.02: np.nan, 1.10: np.nan}
        for t, tri in enumerate(TRIOS):
            fm, _, comp = formas(C, clave, f"{clave}|sj1|po" in C, tri)
            base_f = 0.5 * fm + 0.5 * comp
            V = {"019": base_f, "renorm": base_f * nk.sum() / (nk * base_f).sum()}
            for s, a in adjs.items():
                V[f"adj_{s}"] = 0.5 * fm + 0.5 * comp * a
                V[f"todo_{s}"] = base_f * a
            V["rho_det"] = base_f if np.isnan(rho_hat) else con_rho(base_f, nk, c100, rho_hat)
            V["rho_det_mitad"] = base_f if np.isnan(rho_hat) else con_rho(
                base_f, nk, c100, np.sqrt(rho_hat * con_rho_implicita(base_f, nk, c100)))
            if not np.isnan(rho_hat):  # combinación: composición del panel y luego ρ del detector
                V["combo_enl3_rho"] = con_rho(base_f * adjs["enl3"], nk, c100, rho_hat)
            else:
                V["combo_enl3_rho"] = base_f * adjs["enl3"]
            for u, rh in rho_umb.items():
                V[f"rho_det_{u:.2f}"] = base_f if np.isnan(rh) else con_rho(base_f, nk, c100, rh)
            fd = [m for m in fu if m != MESES[0]]
            if ob != MESES[0] and fd:
                a = (detk.loc[ob] / detk.loc[fd].mean()).to_numpy()
                g = base_f * a
                V["det_perfil"] = g * (nk * base_f).sum() / (nk * g).sum()
                g = base_f * np.sqrt(a)
                V["det_perfil_mitad"] = g * (nk * base_f).sum() / (nk * g).sum()
            else:
                V["det_perfil"] = V["det_perfil_mitad"] = base_f
            for v, f in V.items():
                filas.append(dict(pliegue=clave, trio=t, variante=v, mae=np.abs(f * L - real).mean()))
        print(clave, "ρ̂ detector", round(rho_hat, 4), "ρ real", round(rho[ob], 4),
              "ρ implícita 019", round(con_rho_implicita(base_f, nk, c100), 4), flush=True)
    # envío: ρ implícita de 019 en septiembre y ρ̂ del detector (fuentes jun–ago)
    te = d[d.FECHA == MESES[4]]
    nk = te.groupby("P").size().reindex(PERF).to_numpy(float)
    fm, _, comp = formas(C, "envio", True, (0, 1, 2))
    q = np.mean([rho[m] / det[m] for m in MESES[1:4]])
    print(f"ENVÍO sep: ρ implícita 019 {con_rho_implicita(0.5 * fm + 0.5 * comp, nk, c100):.4f} | ρ̂ detector "
          f"{det[MESES[4]] * q:.4f} (det sep {det[MESES[4]]:.4f}, ρ/det medio {q:.4f}) | det por mes {det.round(4).to_dict()}")
    a = ajuste(d, MESES[:4], MESES[4], S["enl3"])
    print("ENVÍO sep: ajuste enl3 por perfil (×):", np.round(a, 3).tolist())
    f = 0.5 * fm + 0.5 * comp
    g = con_rho(f, nk, c100, det[MESES[4]] * q)
    print("ENVÍO sep: factor rho_det por perfil (×):", np.round(g / f, 3).tolist())
    R = pd.DataFrame(filas)
    R.to_csv(Path(P.DATOS) / "cache" / "explora_datos_detalle.csv", index=False)
    resumen(R)


def con_rho_implicita(f, nk, c100):
    return ((nk * f)[c100].sum() / nk[c100].sum()) / ((nk * f)[~c100].sum() / nk[~c100].sum())


def resumen(R):
    DIST = ["lomo_may", "lomo_jun", "lomo_ago", "adel_jun", "adel_ago_hueco"]
    W = R.pivot_table(index=["variante", "trio"], columns="pliegue", values="mae")
    pl = list(PLIEGUES)
    W["prom6"] = W[pl].mean(axis=1)
    b = W.xs("019", level="variante")
    out = []
    for v in W.index.get_level_values(0).unique():
        x = W.xs(v, level="variante")
        dd = x[pl].sub(b[pl])
        dprom = (x.prom6 - b.prom6)
        out.append(dict(variante=v, prom6=x.prom6.mean(), delta=dprom.mean(),
                        gana=int((dd[DIST].mean() < -1e-7).sum()), pierde=int((dd[DIST].mean() > 1e-7).sum()),
                        gana6=int((dd[pl].mean() < -1e-7).sum()), d_jun=dd[["lomo_jun", "adel_jun"]].mean().mean(),
                        trios_mejor=int((dprom < 0).sum()),
                        **{p: x[p].mean() for p in pl}))
    S = pd.DataFrame(out).sort_values("delta")
    S["cambia_terna"] = (S.delta <= -0.0003) & (S.gana6 >= 5) & (S.trios_mejor == 3)
    S["veredicto"] = np.where((S.delta < -0.0002) & (S.gana >= 4) & (S.trios_mejor == 3), "microtest OK",
                              np.where((S.delta < 0) & (S.gana >= 3), "candidata a mezcla", "descartada"))
    S.loc[S.variante == "019", "veredicto"] = "base"
    S.to_csv(Path(P.DATOS) / "cache" / "explora_datos.csv", index=False)
    print(S.round(5).to_string(index=False))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
