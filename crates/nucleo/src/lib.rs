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
mod pruebas {
    use super::*;

    const FORMA: [f64; 4] = [2.0, 1.0, 0.5, 0.25];
    const CLIENTES: [u32; 4] = [10, 20, 30, 40];

    fn media(t: &[f64]) -> f64 {
        t.iter()
            .zip(CLIENTES)
            .map(|(v, n)| v * n as f64)
            .sum::<f64>()
            / 100.0
    }

    #[test]
    fn la_media_ponderada_es_el_nivel() {
        for gamma in [0.9, 1.0, 1.05] {
            assert!((media(&tasas(&FORMA, &CLIENTES, 0.2, gamma)) - 0.2).abs() < 1e-12);
        }
    }

    #[test]
    fn gamma_menor_acerca_los_perfiles() {
        let rango = |t: Vec<f64>| t[0] - t[3];
        assert!(
            rango(tasas(&FORMA, &CLIENTES, 0.2, 0.9)) < rango(tasas(&FORMA, &CLIENTES, 0.2, 1.0))
        );
    }

    #[test]
    fn recorta_a_uno() {
        assert_eq!(tasas(&FORMA, &CLIENTES, 0.9, 1.0)[0], 1.0);
    }

    #[test]
    fn plan_completo_y_vacio() {
        let t = tasas(&FORMA, &CLIENTES, 0.2, 1.0);
        let todo = plan(&t, &CLIENTES, 1.0);
        assert!((todo.captado - 1.0).abs() < 1e-12 && (todo.llamados - 1.0).abs() < 1e-12);
        assert!(todo.no_molestados.abs() < 1e-9);
        let nada = plan(&t, &CLIENTES, 0.0);
        assert_eq!((nada.captado, nada.llamados), (0.0, 0.0));
        assert!((nada.no_molestados - 80.0).abs() < 1e-9); // 100 clientes × (1 − 0.2)
    }

    #[test]
    fn llama_de_mayor_a_menor_y_el_ultimo_en_parte() {
        let t = tasas(&FORMA, &CLIENTES, 0.2, 1.0);
        let p = plan(&t, &CLIENTES, 0.2); // 20 clientes: los 10 del perfil 0 y la mitad del perfil 1
        let orden: Vec<usize> = p.pasos.iter().map(|s| s.perfil).collect();
        assert_eq!(orden, [0, 1, 2, 3]);
        let partes: Vec<f64> = p.pasos.iter().map(|s| s.parte).collect();
        assert_eq!(partes, [1.0, 0.5, 0.0, 0.0]);
        assert!((p.llamados - 0.2).abs() < 1e-12);
        // media de la forma 0.65; demanda 20; captado 0.2 / 0.65 · (10 · 2 + 10 · 1) / 20 = 6/13
        assert!((p.captado - 6.0 / 13.0).abs() < 1e-12);
    }
}
