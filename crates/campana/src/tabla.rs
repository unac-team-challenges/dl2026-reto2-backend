//! Formato de salida: tabla Markdown con columnas alineadas, legible en la terminal y válida
//! para un agente MCP.

/// Fracción (0–1) como porcentaje con un decimal: `0.337` → `33.7 %`.
pub fn pct(x: f64) -> String {
    format!("{:.1} %", 100.0 * x)
}

pub fn markdown(cabecera: &[&str], filas: &[Vec<String>]) -> String {
    let ancho: Vec<usize> = (0..cabecera.len())
        .map(|j| {
            filas
                .iter()
                .map(|f| f[j].chars().count())
                .chain([cabecera[j].chars().count(), 3])
                .max()
                .unwrap_or(3)
        })
        .collect();
    let linea = |celdas: Vec<String>| {
        let c: Vec<String> = celdas
            .iter()
            .zip(&ancho)
            .map(|(s, &w)| format!("{s}{}", " ".repeat(w - s.chars().count())))
            .collect();
        format!("| {} |\n", c.join(" | "))
    };
    let mut s = linea(cabecera.iter().map(|c| c.to_string()).collect());
    s += &linea(ancho.iter().map(|&w| "-".repeat(w)).collect());
    for f in filas {
        s += &linea(f.clone());
    }
    s
}

#[cfg(test)]
mod pruebas {
    use super::*;

    #[test]
    fn porcentaje_con_un_decimal() {
        assert_eq!(pct(0.33749), "33.7 %");
        assert_eq!(pct(1.0), "100.0 %");
    }

    #[test]
    fn tabla_alineada_con_acentos() {
        let t = markdown(&["a", "γ"], &[vec!["xyz".into(), "1".into()]]);
        assert_eq!(t, "| a   | γ   |\n| --- | --- |\n| xyz | 1   |\n");
    }
}
