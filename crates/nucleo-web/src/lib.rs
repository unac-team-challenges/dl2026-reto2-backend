//! Puente WASM del núcleo (issue #48): expone `tasas` y `plan` al navegador con arreglos planos.
//! Sin lógica propia: todo el cálculo vive en `nucleo`.

use wasm_bindgen::prelude::*;

#[wasm_bindgen]
pub fn tasas(forma: &[f64], clientes: &[u32], nivel: f64, gamma: f64) -> Vec<f64> {
    nucleo::tasas(forma, clientes, nivel, gamma)
}

/// El plan en columnas: la posición k es el paso k + 1 (de mayor a menor tasa).
#[wasm_bindgen(getter_with_clone)]
pub struct Plan {
    pub perfiles: Vec<u32>,
    pub partes: Vec<f64>,
    pub acum_clientes: Vec<f64>,
    pub acum_demanda: Vec<f64>,
    pub demanda: f64,
    pub captado: f64,
    pub llamados: f64,
    pub no_molestados: f64,
}

#[wasm_bindgen]
pub fn plan(tasas: &[f64], clientes: &[u32], capacidad: f64) -> Plan {
    let p = nucleo::plan(tasas, clientes, capacidad);
    Plan {
        perfiles: p.pasos.iter().map(|s| s.perfil as u32).collect(),
        partes: p.pasos.iter().map(|s| s.parte).collect(),
        acum_clientes: p.pasos.iter().map(|s| s.acum_clientes).collect(),
        acum_demanda: p.pasos.iter().map(|s| s.acum_demanda).collect(),
        demanda: p.demanda,
        captado: p.captado,
        llamados: p.llamados,
        no_molestados: p.no_molestados,
    }
}
