//! Dónde puede escribir el servidor MCP. Un agente solo elige el nombre del archivo, nunca la carpeta:
//! así una instrucción inyectada no puede dejar archivos fuera de la carpeta de exportaciones.

// La carpeta es del usuario: no hace falta fijar permisos 0600 a mano; heredan los del perfil.

use std::path::PathBuf;

/// Carpeta de exportaciones del MCP, propia del usuario (nunca el /tmp compartido):
/// `CAMPANA_EXPORTAR`, o `$XDG_DATA_HOME`, `~/.local/share` o `%LOCALAPPDATA%` + `campana/exportaciones`.
pub fn carpeta() -> Result<PathBuf, String> {
    let var = |k: &str| {
        std::env::var_os(k)
            .filter(|v| !v.is_empty())
            .map(PathBuf::from)
    };
    let dir = match var("CAMPANA_EXPORTAR") {
        Some(d) => d,
        None => var("XDG_DATA_HOME")
            .or_else(|| var("HOME").map(|h| h.join(".local/share")))
            .or_else(|| var("LOCALAPPDATA"))
            .ok_or("no encuentro una carpeta del usuario: define CAMPANA_EXPORTAR")?
            .join("campana/exportaciones"),
    };
    std::fs::create_dir_all(&dir).map_err(|e| format!("no puedo crear {}: {e}", dir.display()))?;
    let meta = std::fs::symlink_metadata(&dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    if meta.file_type().is_symlink() {
        return Err(format!(
            "{} es un enlace simbólico: no exporto ahí",
            dir.display()
        ));
    }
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
