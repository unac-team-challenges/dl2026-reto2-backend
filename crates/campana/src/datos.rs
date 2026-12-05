//! Contrato `datos.json` (versión 1) que escribe `mvp/exportar.py`. Se valida al leer para que
//! el núcleo nunca reciba vectores de largo distinto (sus `assert!` harían `panic`).

use serde::Deserialize;
use std::{collections::BTreeMap, path::Path};

#[derive(Deserialize)]
pub struct Matriz {
    pub filas: Vec<String>,
    pub columnas: Vec<String>,
}

#[derive(Debug, Deserialize)]
pub struct Escenario {
    pub forma: String,
    pub nivel: f64,
    pub gamma: f64,
    pub mae_publico: f64,
    pub mae_privado: f64,
    /// ¿Lo marcamos como final en Kaggle?
    #[serde(rename = "final")]
    pub final_: bool,
}

#[derive(Deserialize)]
pub struct Procedencia {
    pub md5: String,
    pub commit: String,
}

/// MAE privado del 1.er puesto y del 10.º (corte de clasificación).
#[derive(Deserialize)]
pub struct Kaggle {
    pub privado_primero: f64,
    pub privado_decimo: f64,
}

#[derive(Deserialize)]
pub struct Datos {
    pub version: u32,
    pub perfiles: Vec<String>,
    pub matriz: Matriz,
    pub clientes: Vec<u32>,
    pub formas: BTreeMap<String, Vec<f64>>,
    pub escenarios: BTreeMap<String, Escenario>,
    pub por_defecto: String,
    pub kaggle: Kaggle,
    pub historia: BTreeMap<String, Vec<f64>>,
    pub procedencia: BTreeMap<String, Procedencia>,
}

const REGENERA: &str = "corre .venv/bin/python mvp/exportar.py";

pub fn cargar(ruta: &Path) -> Result<Datos, String> {
    let texto = std::fs::read_to_string(ruta)
        .map_err(|e| format!("no puedo leer {} ({e}): {REGENERA}", ruta.display()))?;
    leer(&texto).map_err(|e| format!("{}: {e}; {REGENERA}", ruta.display()))
}

pub fn leer(texto: &str) -> Result<Datos, String> {
    let d: Datos = serde_json::from_str(texto).map_err(|e| format!("JSON inválido: {e}"))?;
    let n = d.perfiles.len();
    let celdas = d.matriz.filas.len() * d.matriz.columnas.len();
    if d.version != 1 {
        return Err(format!("versión {} del contrato; se esperaba 1", d.version));
    }
    if d.clientes.len() != n || celdas != n {
        return Err(format!("{n} perfiles, pero clientes o matriz no cuadran"));
    }
    if d.formas
        .values()
        .chain(d.historia.values())
        .any(|v| v.len() != n)
    {
        return Err(format!(
            "alguna forma o mes de historia no tiene {n} valores"
        ));
    }
    let incompleto = |(k, e): &(&String, &Escenario)| {
        !d.formas.contains_key(&e.forma) || !d.procedencia.contains_key(*k)
    };
    // Sin esto el núcleo divide entre una demanda 0 y la CLI imprime «NaN %»
    let malo =
        |(_, e): (&String, &Escenario)| !(e.nivel > 0.0 && e.nivel <= 1.0 && e.gamma.is_finite());
    let forma_mala = d
        .formas
        .values()
        .flatten()
        .any(|f| !f.is_finite() || *f < 0.0);
    if forma_mala || d.escenarios.iter().any(malo) || d.clientes.iter().all(|&c| c == 0) {
        return Err("nivel, γ, forma o clientes fuera de rango".into());
    }
    if let Some((k, _)) = d.escenarios.iter().find(incompleto) {
        return Err(format!(
            "al escenario {k} le falta su forma o su procedencia"
        ));
    }
    Ok(d)
}

#[cfg(test)]
#[path = "datos_pruebas.rs"]
mod pruebas;
