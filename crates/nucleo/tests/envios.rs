//! Reproduce cada envío de Kaggle desde `datos.json` (lo escribe `mvp/exportar.py`; no está en git).

use std::{fs, path::Path};

fn raiz() -> &'static Path {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .ancestors()
        .nth(2)
        .unwrap()
}

fn numeros(v: &serde_json::Value) -> Vec<f64> {
    v.as_array()
        .unwrap()
        .iter()
        .map(|x| x.as_f64().unwrap())
        .collect()
}

fn datos() -> serde_json::Value {
    let ruta = raiz().join("../frontend/public/datos.json");
    let texto = fs::read_to_string(&ruta).unwrap_or_else(|_| {
        panic!(
            "falta {}: corre .venv/bin/python mvp/exportar.py",
            ruta.display()
        )
    });
    serde_json::from_str(&texto).unwrap()
}

fn clientes(d: &serde_json::Value) -> Vec<u32> {
    numeros(&d["clientes"])
        .into_iter()
        .map(|n| n as u32)
        .collect()
}

fn tasas_de(d: &serde_json::Value, escenario: &str) -> Vec<f64> {
    let e = &d["escenarios"][escenario];
    let forma = numeros(&d["formas"][e["forma"].as_str().unwrap()]);
    nucleo::tasas(
        &forma,
        &clientes(d),
        e["nivel"].as_f64().unwrap(),
        e["gamma"].as_f64().unwrap(),
    )
}

#[test]
fn reproduce_los_envios() {
    let d = datos();
    let escenarios = d["escenarios"].as_object().unwrap();
    assert!(escenarios.len() >= 4, "faltan escenarios en datos.json");
    for nombre in escenarios.keys() {
        let csv = fs::read_to_string(raiz().join(format!("envios/{nombre}.csv"))).unwrap();
        let esperado: Vec<f64> = csv
            .lines()
            .skip(1)
            .map(|l| l.split(',').nth(1).unwrap().parse().unwrap())
            .collect();
        let t = tasas_de(&d, nombre);
        let peor = t
            .iter()
            .zip(&esperado)
            .map(|(a, b)| (a - b).abs())
            .fold(0.0, f64::max);
        assert!(peor <= 1e-6, "{nombre}: máx |Δ| {peor:e}");
    }
}

#[test]
fn plan_al_25_igual_que_la_pagina_actual() {
    // mvp/generar.py: con el 25 % de los clientes capta el 33.7 % de la demanda esperada (forma 019, γ 1)
    let d = datos();
    let p = nucleo::plan(&tasas_de(&d, "envio-05"), &clientes(&d), 0.25);
    assert!((p.captado - 0.337).abs() < 0.0005, "captado {}", p.captado);
    assert!((p.llamados - 0.25).abs() < 1e-12);
}
