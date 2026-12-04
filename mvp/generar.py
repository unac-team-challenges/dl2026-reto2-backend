"""Fila 366 (MVP): genera mvp/index.html, una página estática que funciona sin internet.

Muestra las 20 tasas de octubre en la matriz 4 × 5, deja mover el nivel y el contraste γ, y arma la lista
"a quién llamar primero" según cuántos clientes se puedan llamar. Solo usa agregados por perfil: las tasas de los
envíos (envios/*.csv) y el número de clientes de prueba por perfil (mapa). Ningún dato de clientes.

La forma base es la 019 con γ 1, que es envio-05 / 0.205. Con ella, la página reproduce los 3 finales:
  envio-03 = 0.200 · g(f, 0.90) · envio-04 = 0.195 · g(f, 1.05) · envio-05 = 0.205 · g(f, 1.00)
con g(f, γ) = f^γ normalizada a media 1 ponderada por clientes (igual que pipeline.py enviar).

Uso: .venv/bin/python mvp/generar.py   (luego abrir mvp/index.html en el navegador)
Comprobación: el script ejecuta en node la misma función de cálculo que usa la página y exige que reproduzca
envio-03, 04 y 05 con error ≤ 1e-6.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PERF = [f"P{i:02d}" for i in range(1, 21)]
FINALES = {"envio-03": (0.200, 0.90), "envio-04": (0.195, 1.05), "envio-05": (0.205, 1.00)}


def leer(n):
    return pd.read_csv(RAIZ / f"envios/{n}.csv").set_index("ID_PERFIL").TASA_ESTIMADA.reindex(PERF)


def datos():
    n = pd.read_csv(RAIZ / "datos/mapa_perfiles_reto2.csv").ID_PERFIL.value_counts().reindex(PERF)
    forma = leer("envio-05") / FINALES["envio-05"][0]
    return {"perfiles": PERF, "clientes": n.astype(int).tolist(), "forma": forma.round(8).tolist(),
            "finales": {k: {"nivel": v[0], "gamma": v[1]} for k, v in FINALES.items()},
            # comprobado en agosto con la forma 019 (ficha 500, fila 363; verificado por el revisor en R20)
            "agosto": {"pct_clientes": 25, "pct_demanda": 34.3}}


CALC = """
function tasas(D, nivel, gamma) {
  const x = D.forma.map(f => Math.pow(f, gamma));
  const tot = D.clientes.reduce((a, b) => a + b, 0);
  const media = x.reduce((a, v, i) => a + v * D.clientes[i], 0) / tot;
  return x.map(v => Math.min(1, Math.max(0, nivel * v / media)));
}
function plan(D, t, capacidad) {
  // capacidad: fracción de clientes que se pueden llamar. Se llama por perfil, de mayor a menor tasa;
  // el último perfil se llama en parte.
  const tot = D.clientes.reduce((a, b) => a + b, 0);
  const dem = t.reduce((a, v, i) => a + v * D.clientes[i], 0);
  const orden = t.map((v, i) => i).sort((a, b) => t[b] - t[a]);
  let resta = capacidad * tot, llamados = 0, captados = 0;
  const filas = orden.map((i, k) => {
    const n = D.clientes[i], parte = Math.max(0, Math.min(1, resta / n));
    resta -= parte * n; llamados += parte * n; captados += parte * n * t[i];
    return {i, paso: k + 1, parte, acumClientes: llamados / tot, acumDemanda: captados / dem};
  });
  return {filas, demanda: dem, clientes: tot, captado: captados / dem, llamados: llamados / tot};
}
"""

HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>¿A quién llamamos primero en octubre?</title>
<style>
  :root {
    --papel: #EEF1F4; --tinta: #1C2733; --suave: #5B6B7A; --linea: #C9D3DC;
    --frio: #E3ECEF; --hondo: #0F4C5C; --llamar: #E0A100;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--papel); color: var(--tinta);
         font: 16px/1.5 system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif;
         font-variant-numeric: tabular-nums; }
  main { max-width: 1120px; margin: 0 auto; padding: 32px 24px 48px; }
  h1 { font-size: clamp(28px, 4vw, 44px); line-height: 1.1; font-weight: 750; letter-spacing: -0.02em;
       margin: 0 0 8px; max-width: 18ch; }
  .bajada { color: var(--suave); margin: 0 0 28px; max-width: 64ch; }
  .tablero { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(280px, 1fr); gap: 32px; align-items: start; }
  @media (max-width: 860px) { .tablero { grid-template-columns: 1fr; } }

  .matriz { display: grid; grid-template-columns: 112px repeat(5, minmax(0, 1fr)); gap: 6px; }
  .matriz .cab { font-size: 13px; color: var(--suave); align-self: end; padding: 0 4px 4px; line-height: 1.25; }
  .matriz .fila { font-size: 13px; color: var(--suave); align-self: center; line-height: 1.25; }
  .celda { position: relative; aspect-ratio: 1 / 0.82; border-radius: 6px; padding: 10px;
           display: flex; flex-direction: column; justify-content: space-between;
           outline: 3px solid transparent; outline-offset: -3px; transition: outline-color .25s; }
  .celda .id { font-size: 12px; opacity: .75; }
  .celda .tasa { font-size: clamp(15px, 2.4vw, 28px); font-weight: 700; line-height: 1; white-space: nowrap; }
  .celda .tasa small { font-size: .55em; font-weight: 600; margin-left: 1px; }
  .celda .orden { position: absolute; top: 8px; right: 8px; min-width: 24px; height: 24px; border-radius: 12px;
                  background: var(--llamar); color: var(--tinta); font-size: 13px; font-weight: 700;
                  display: none; align-items: center; justify-content: center; padding: 0 6px; }
  .celda.llamada { outline-color: var(--llamar); }
  .celda.llamada .orden { display: flex; }
  .ejes { display: flex; justify-content: space-between; font-size: 13px; color: var(--suave); margin: 10px 0 0 118px; }

  .panel { background: #fff; border: 1px solid var(--linea); border-radius: 10px; padding: 20px; }
  .panel h2 { font-size: 17px; margin: 0 0 12px; }
  .control { margin: 0 0 18px; }
  .control label { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 4px; }
  .control output { font-weight: 700; }
  input[type=range] { width: 100%; accent-color: var(--hondo); }
  .finales { display: flex; gap: 6px; flex-wrap: wrap; margin: 0 0 18px; }
  button { font: inherit; font-size: 14px; border: 1px solid var(--linea); background: var(--papel); color: var(--tinta);
           border-radius: 6px; padding: 6px 10px; cursor: pointer; }
  button[aria-pressed=true] { background: var(--hondo); border-color: var(--hondo); color: #fff; }
  :focus-visible { outline: 3px solid var(--llamar); outline-offset: 2px; }
  .resultado { border-top: 1px solid var(--linea); padding-top: 16px; }
  .grande { font-size: 40px; font-weight: 750; line-height: 1; letter-spacing: -0.02em; }
  .resultado p { margin: 6px 0 0; color: var(--suave); font-size: 14px; }
  .resultado strong { color: var(--tinta); }

  .lista { margin-top: 36px; }
  .lista h2 { font-size: 20px; margin: 0 0 4px; }
  .lista > p { color: var(--suave); margin: 0 0 14px; font-size: 14px; max-width: 70ch; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th { text-align: left; font-weight: 600; color: var(--suave); border-bottom: 1px solid var(--linea); padding: 6px 8px; }
  td { padding: 6px 8px; border-bottom: 1px solid #DDE4EA; }
  td.num, th.num { text-align: right; }
  tr.fuera td { color: #8A97A3; }
  .barra { height: 8px; background: var(--frio); border-radius: 4px; overflow: hidden; min-width: 80px; }
  .barra i { display: block; height: 100%; background: var(--hondo); }
  tr.llamada .barra i { background: var(--llamar); }
  .notas { margin-top: 32px; font-size: 13px; color: var(--suave); max-width: 80ch; }
  .notas p { margin: 0 0 8px; }
  .tabla { overflow-x: auto; }
  @media (max-width: 560px) {
    .matriz { grid-template-columns: 58px repeat(5, minmax(0, 1fr)); gap: 4px; }
    .matriz .cab, .matriz .fila { font-size: 11px; }
    .celda { padding: 6px; aspect-ratio: 1 / 1.1; }
    .celda .orden { top: 4px; right: 4px; min-width: 20px; height: 20px; font-size: 12px; }
    .ejes { margin-left: 62px; }
  }
  @media (prefers-reduced-motion: reduce) { .celda { transition: none; } }
</style>
</head>
<body>
<main>
  <h1>¿A quién llamamos primero en octubre?</h1>
  <p class="bajada">Tasa estimada de clientes que recibirán un crédito de consumo en octubre, en cualquier entidad,
  para cada uno de los 20 perfiles. Elige cuántos clientes puede llamar el equipo y la página marca a qué perfiles
  llamar y en qué orden.</p>

  <div class="tablero">
    <section aria-labelledby="t-matriz">
      <h2 id="t-matriz" class="sr" style="position:absolute;left:-9999px">Matriz de perfiles</h2>
      <div class="matriz" id="matriz"></div>
      <div class="ejes"><span>Menos deuda en el banco</span><span>Toda la deuda en el banco</span></div>
    </section>

    <section class="panel" aria-labelledby="t-plan">
      <h2 id="t-plan">Plan de la campaña</h2>
      <div class="control">
        <label for="capacidad">Clientes que podemos llamar <output id="o-capacidad"></output></label>
        <input id="capacidad" type="range" min="5" max="100" step="5" value="25">
      </div>
      <div class="finales" role="group" aria-label="Escenarios de los envíos finales" id="finales"></div>
      <div class="control">
        <label for="nivel">Tasa media de octubre <output id="o-nivel"></output></label>
        <input id="nivel" type="range" min="0.170" max="0.235" step="0.0025" value="0.205">
      </div>
      <div class="control">
        <label for="gamma">Contraste entre perfiles (γ) <output id="o-gamma"></output></label>
        <input id="gamma" type="range" min="0.80" max="1.20" step="0.05" value="1.00">
      </div>
      <div class="resultado" aria-live="polite">
        <div class="grande" id="r-captado"></div>
        <p id="r-texto"></p>
      </div>
    </section>
  </div>

  <section class="lista" aria-labelledby="t-lista">
    <h2 id="t-lista">Orden de llamada</h2>
    <p>De mayor a menor tasa estimada. El orden depende solo de la forma del modelo: la tasa media y el contraste
    cambian cuántos créditos se esperan, no a quién se llama primero.</p>
    <div class="tabla"><table>
      <thead><tr><th>Paso</th><th>Perfil</th><th>Avance de cuotas</th><th>Deuda en el banco</th>
      <th class="num">Tasa</th><th class="num">Clientes</th><th class="num">Créditos esperados</th>
      <th>Demanda acumulada</th></tr></thead>
      <tbody id="lista"></tbody>
    </table></div>
  </section>

  <section class="notas">
    <p><strong>Comprobado:</strong> en agosto, el mismo modelo, entrenado sin ver agosto, captó el
    <span id="n-agosto"></span> de los créditos reales llamando al 25 % de los clientes. Al azar se capta el 25 %.</p>
    <p><strong>Estimado:</strong> las cifras de octubre de esta página salen de nuestras tasas. La tasa media de octubre
    no se puede predecir desde los datos; por eso los 3 envíos finales cubren 0.195, 0.200 y 0.205.</p>
    <p>Datos: solo las 20 tasas de los envíos y el número de clientes por perfil. Ningún dato de clientes.</p>
  </section>
</main>
<script>
const D = __DATOS__;
__CALC__
const FILAS = ["< 25 %", "25–45 %", "45–65 %", "≥ 65 %"];
const COLS = ["0–25 %", "25–50 %", "50–75 %", "75–<100 %", "100 %"];
const $ = id => document.getElementById(id);
const pct = (x, d = 0) => (100 * x).toFixed(d) + " %";
const fmt = x => Math.round(x).toLocaleString("en-US");

function color(t, lo, hi) {
  const a = [0xE3, 0xEC, 0xEF], b = [0x0F, 0x4C, 0x5C], s = Math.max(0, Math.min(1, (t - lo) / (hi - lo || 1)));
  return "rgb(" + a.map((v, k) => Math.round(v + (b[k] - v) * s)).join(",") + ")";
}

function montar() {
  const m = $("matriz");
  m.append(Object.assign(document.createElement("div"), {className: "cab", textContent: "Avance de cuotas \\\\ deuda en el banco"}));
  COLS.forEach(c => m.append(Object.assign(document.createElement("div"), {className: "cab", textContent: c})));
  FILAS.forEach((f, r) => {
    m.append(Object.assign(document.createElement("div"), {className: "fila", textContent: f}));
    for (let c = 0; c < 5; c++) {
      const i = r * 5 + c, d = document.createElement("div");
      d.className = "celda"; d.id = "c" + i;
      d.innerHTML = `<span class="id">${D.perfiles[i]}</span><span class="tasa"></span><span class="orden"></span>`;
      m.append(d);
    }
  });
  Object.entries(D.finales).forEach(([k, v]) => {
    const b = Object.assign(document.createElement("button"), {type: "button", textContent: k});
    b.title = `Tasa media ${v.nivel.toFixed(3)}, γ ${v.gamma.toFixed(2)}`;
    b.addEventListener("click", () => { $("nivel").value = v.nivel; $("gamma").value = v.gamma; pintar(); });
    $("finales").append(b);
  });
  ["capacidad", "nivel", "gamma"].forEach(id => $(id).addEventListener("input", pintar));
  $("n-agosto").textContent = D.agosto.pct_demanda.toFixed(1) + " %";
}

function pintar() {
  const cap = +$("capacidad").value / 100, nivel = +$("nivel").value, gamma = +$("gamma").value;
  $("o-capacidad").textContent = pct(cap);
  $("o-nivel").textContent = pct(nivel, 1);
  $("o-gamma").textContent = gamma.toFixed(2);
  document.querySelectorAll("#finales button").forEach(b => {
    const v = D.finales[b.textContent];
    b.setAttribute("aria-pressed", Math.abs(v.nivel - nivel) < 1e-9 && Math.abs(v.gamma - gamma) < 1e-9);
  });
  const t = tasas(D, nivel, gamma), p = plan(D, t, cap);
  const lo = Math.min(...t), hi = Math.max(...t);
  const paso = {}; p.filas.forEach(f => paso[f.i] = f);
  t.forEach((v, i) => {
    const d = $("c" + i), f = paso[i], oscuro = (v - lo) / (hi - lo || 1) > 0.55;
    d.style.background = color(v, lo, hi); d.style.color = oscuro ? "#fff" : "var(--tinta)";
    d.querySelector(".tasa").innerHTML = (100 * v).toFixed(1) + "<small>%</small>";
    d.querySelector(".orden").textContent = f.paso;
    d.classList.toggle("llamada", f.parte > 0);
    d.setAttribute("aria-label", `${D.perfiles[i]}: tasa ${pct(v, 1)}` + (f.parte > 0 ? `, llamar en el paso ${f.paso}` : ""));
  });
  const lift = p.captado / Math.max(p.llamados, 1e-9);
  $("r-captado").textContent = pct(p.captado);
  $("r-texto").innerHTML = `de los créditos esperados, llamando al <strong>${pct(p.llamados)}</strong> de los clientes
    (${fmt(p.llamados * p.clientes)} de ${fmt(p.clientes)}). Es <strong>${lift.toFixed(2)} veces</strong>
    lo que se capta al azar. Créditos esperados en total: ${fmt(p.demanda)}.`;
  $("lista").innerHTML = p.filas.map(f => {
    const i = f.i, r = Math.floor(i / 5), c = i % 5, cls = f.parte > 0 ? "llamada" : "fuera";
    return `<tr class="${cls}"><td>${f.paso}</td><td>${D.perfiles[i]}${f.parte > 0 && f.parte < 1 ? " (en parte)" : ""}</td>
      <td>${FILAS[r]}</td><td>${COLS[c]}</td><td class="num">${pct(t[i], 1)}</td><td class="num">${fmt(D.clientes[i])}</td>
      <td class="num">${fmt(t[i] * D.clientes[i])}</td>
      <td><div class="barra" title="${pct(f.acumDemanda)}"><i style="width:${(100 * f.acumDemanda).toFixed(1)}%"></i></div></td></tr>`;
  }).join("");
}
montar(); pintar();
</script>
</body>
</html>
"""

PRUEBA = """
const D = JSON.parse(process.argv[1]);
const esperado = JSON.parse(process.argv[2]);
let peor = 0;
for (const [k, v] of Object.entries(D.finales)) {
  const t = tasas(D, v.nivel, v.gamma);
  t.forEach((x, i) => { peor = Math.max(peor, Math.abs(x - esperado[k][i])); });
}
const p = plan(D, tasas(D, 0.2, 1), 1);
if (Math.abs(p.captado - 1) > 1e-12 || Math.abs(p.llamados - 1) > 1e-12) throw new Error("plan al 100 % no capta todo");
const p0 = plan(D, tasas(D, 0.2, 1), 0.25);
console.log(JSON.stringify({peor, capta_25: p0.captado}));
"""


def comprobar(d):
    """La función de la página reproduce los 3 finales a ≤ 1e-6 (se ejecuta en node). No es exacto al bit: la forma
    sale de envio-05, que ya está redondeado a 6 decimales."""
    if not shutil.which("node"):
        print("aviso: sin node, no se comprobó el cálculo de la página")
        return
    esperado = {k: leer(k).tolist() for k in FINALES}
    out = subprocess.run(["node", "-e", CALC + PRUEBA, json.dumps(d), json.dumps(esperado)],
                         capture_output=True, text=True, check=True).stdout
    r = json.loads(out)
    assert r["peor"] <= 1e-6, f"la página no reproduce los finales: máx |Δ| {r['peor']}"
    print(f"control: la página reproduce envio-03, 04 y 05 (máx |Δ| {r['peor']:.1e}); "
          f"con el 25 % de los clientes capta el {100 * r['capta_25']:.1f} % de la demanda esperada (envio-05)")


if __name__ == "__main__":
    d = datos()
    comprobar(d)
    html = HTML.replace("__DATOS__", json.dumps(d, ensure_ascii=False)).replace("__CALC__", CALC)
    assert not re.search(r"__[A-Z]+__", html)
    salida = Path(__file__).with_name("index.html")
    salida.write_text(html, encoding="utf-8")
    print(f"escrito {salida.relative_to(RAIZ)} ({len(html) // 1024} KB)")
