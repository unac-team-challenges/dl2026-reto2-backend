//! Comparación de escenarios: misma tabla para `campana escenarios` y `comparar_escenarios`.

use crate::comandos::calcular;
use crate::datos::Datos;
use crate::tabla::{markdown, pct};

/// Una fila por escenario, del mejor al peor MAE privado.
pub fn escenarios(d: &Datos) -> Result<String, String> {
    let mut orden: Vec<_> = d.escenarios.iter().collect();
    orden.sort_by(|a, b| a.1.mae_privado.total_cmp(&b.1.mae_privado));
    let mut filas = Vec::new();
    for (k, e) in orden {
        let (_, p) = calcular(d, Some(k), 25.0)?;
        let marca = if e.final_ { " (final)" } else { "" };
        filas.push(vec![
            format!("{k}{marca}"),
            format!("{:.3}", e.nivel),
            format!("{:.2}", e.gamma),
            pct(p.captado),
            format!("{:.6}", e.mae_publico),
            format!("{:.6}", e.mae_privado),
            d.procedencia[k].md5.chars().take(8).collect(),
        ]);
    }
    let cab = [
        "escenario",
        "nivel",
        "γ",
        "captado al 25 %",
        "MAE público",
        "MAE privado",
        "md5",
    ];
    Ok(format!(
        "{}\nKaggle privado: 1.er puesto {:.6} · corte del 10.º {:.6}\n",
        markdown(&cab, &filas),
        d.kaggle.privado_primero,
        d.kaggle.privado_decimo
    ))
}
