//! Dónde puede escribir el servidor MCP. Un agente solo elige el nombre del archivo, nunca la carpeta:
//! así una instrucción inyectada no puede dejar archivos fuera de la carpeta de exportaciones.

use std::path::PathBuf;

/// Carpeta de exportaciones del MCP: `CAMPANA_EXPORTAR` o `<temporal>/campana`. Se crea si falta.
pub fn carpeta() -> Result<PathBuf, String> {
    let dir = std::env::var_os("CAMPANA_EXPORTAR")
        .map(PathBuf::from)
        .unwrap_or_else(|| std::env::temp_dir().join("campana"));
    std::fs::create_dir_all(&dir).map_err(|e| format!("no puedo crear {}: {e}", dir.display()))?;
    Ok(dir)
}

/// Valida un nombre simple (`lista-octubre.csv`): letras, números, `-`, `_` y un solo `.csv` final.
pub fn nombre_seguro(nombre: &str) -> Result<&str, String> {
    let base = nombre.strip_suffix(".csv").unwrap_or("");
    let ok = !base.is_empty()
        && base.len() <= 80
        && base
            .chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '_');
    if ok {
        Ok(nombre)
    } else {
        Err(format!(
            "nombre no válido «{nombre}»: usa solo letras, números, - o _ y termina en .csv \
             (sin carpetas)"
        ))
    }
}

#[cfg(test)]
mod pruebas {
    use super::nombre_seguro;

    #[test]
    fn acepta_nombres_simples() {
        assert!(nombre_seguro("lista-octubre_25.csv").is_ok());
    }

    #[test]
    fn rechaza_carpetas_y_extensiones_raras() {
        for malo in [
            "../x.csv",
            "/etc/x.csv",
            "a/b.csv",
            "x.csv.sh",
            ".csv",
            "x",
            "x..csv",
            "~/x.csv",
            "c:\\x.csv",
        ] {
            assert!(nombre_seguro(malo).is_err(), "{malo}");
        }
    }
}
