//! Núcleo de cálculo del MVP (issue #47): funciones puras, sin interfaz ni dependencias.
//! Lo comparten la web (WASM), Tauri y, más adelante, la CLI y el MCP. Lee los mismos datos que
//! `mvp/exportar.py` escribe en `datos.json`.

/// Tasa por perfil: `nivel · forma^γ`, normalizada a media 1 ponderada por clientes y recortada a [0, 1].
/// Es la fórmula de `pipeline.py enviar` y de `mvp/generar.py`.
pub fn tasas(forma: &[f64], clientes: &[u32], nivel: f64, gamma: f64) -> Vec<f64> {
    assert_eq!(
        forma.len(),
        clientes.len(),
        "forma y clientes deben tener un valor por perfil"
    );
    let x: Vec<f64> = forma.iter().map(|f| f.powf(gamma)).collect();
    let total: f64 = clientes.iter().map(|&n| n as f64).sum();
    let media = x
        .iter()
        .zip(clientes)
        .map(|(v, &n)| v * n as f64)
        .sum::<f64>()
        / total;
    x.iter()
        .map(|v| (nivel * v / media).clamp(0.0, 1.0))
        .collect()
}

/// Un paso del plan: el perfil `perfil` (índice desde 0) se llama en la fracción `parte` de sus clientes.
#[derive(Debug, Clone, PartialEq)]
pub struct Paso {
    pub perfil: usize,
    pub parte: f64,
    /// Fracción acumulada de todos los clientes llamados hasta este paso.
    pub acum_clientes: f64,
    /// Fracción acumulada de la demanda esperada captada hasta este paso.
    pub acum_demanda: f64,
}

#[derive(Debug, Clone, PartialEq)]
pub struct Plan {
    /// Perfiles de mayor a menor tasa; los que no se llaman llevan `parte` 0.
    pub pasos: Vec<Paso>,
    /// Clientes que se espera reciban crédito (suma de clientes × tasa).
    pub demanda: f64,
    /// Fracción de la demanda esperada que capta el plan.
    pub captado: f64,
    /// Fracción de los clientes que se llaman.
    pub llamados: f64,
    /// Clientes sin interés esperado a los que no se llama: Σ clientes no llamados × (1 − tasa) (M2).
    pub no_molestados: f64,
}

/// A quién llamar primero si se puede llamar a la fracción `capacidad` (0–1) de los clientes.
/// Se llama por perfil, de mayor a menor tasa; el último perfil se llama en parte.
pub fn plan(tasas: &[f64], clientes: &[u32], capacidad: f64) -> Plan {
    assert_eq!(
        tasas.len(),
        clientes.len(),
        "tasas y clientes deben tener un valor por perfil"
    );
    let n: Vec<f64> = clientes.iter().map(|&c| c as f64).collect();
    let total: f64 = n.iter().sum();
    let demanda: f64 = tasas.iter().zip(&n).map(|(t, c)| t * c).sum();
    let mut orden: Vec<usize> = (0..tasas.len()).collect();
    orden.sort_by(|&a, &b| tasas[b].total_cmp(&tasas[a]).then(a.cmp(&b)));

    let mut resta = capacidad.clamp(0.0, 1.0) * total;
    let (mut llamados, mut captados, mut no_molestados) = (0.0, 0.0, 0.0);
    let pasos = orden
        .into_iter()
        .map(|i| {
            let parte = if n[i] > 0.0 {
                (resta / n[i]).clamp(0.0, 1.0)
            } else {
                0.0
            };
            resta -= parte * n[i];
            llamados += parte * n[i];
            captados += parte * n[i] * tasas[i];
            no_molestados += (1.0 - parte) * n[i] * (1.0 - tasas[i]);
            Paso {
                perfil: i,
                parte,
                acum_clientes: llamados / total,
                acum_demanda: captados / demanda,
            }
        })
        .collect();
    Plan {
        pasos,
        demanda,
        captado: captados / demanda,
        llamados: llamados / total,
        no_molestados,
    }
}

#[cfg(test)]
#[path = "lib_pruebas.rs"]
mod pruebas;
