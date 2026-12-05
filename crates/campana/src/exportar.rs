//! Lista de llamada en CSV para el marcador. Solo devuelve la ruta y el SHA-256: la lista nunca
//! entra al contexto de un agente. Nunca sobrescribe un archivo (nada se borra).

use crate::comandos::calcular;
use crate::datos::Datos;
use sha2::{Digest, Sha256};
use std::{fs::File, io::Write, path::Path};

pub fn csv(d: &Datos, esc: Option<&str>, capacidad: f64) -> Result<String, String> {
    let (t, p) = calcular(d, esc, capacidad)?;
    let mut s = String::from("paso,perfil,fila,columna,tasa,clientes,parte,a_llamar\n");
    for (k, paso) in p.pasos.iter().enumerate().filter(|(_, s)| s.parte > 0.0) {
        let i = paso.perfil;
        let (f, c) = d.posicion(i);
        let n = d.clientes[i];
        let llamar = (paso.parte * n as f64).round();
        s += &format!(
            "{},{},\"{f}\",\"{c}\",{:.6},{n},{:.6},{llamar}\n",
            k + 1,
            d.perfiles[i],
            t[i],
            paso.parte
        );
    }
    Ok(s)
}

pub fn exportar(
    d: &Datos,
    esc: Option<&str>,
    capacidad: f64,
    salida: &Path,
) -> Result<String, String> {
    let texto = csv(d, esc, capacidad)?;
    let mut f = File::create_new(salida).map_err(|e| match e.kind() {
        std::io::ErrorKind::AlreadyExists => {
            format!("{} ya existe: elige otra ruta", salida.display())
        }
        _ => format!("no puedo crear {}: {e}", salida.display()),
    })?;
    f.write_all(texto.as_bytes())
        .map_err(|e| format!("no puedo escribir {}: {e}", salida.display()))?;
    let ruta = salida
        .canonicalize()
        .unwrap_or_else(|_| salida.to_path_buf());
    let hash: String = Sha256::digest(texto.as_bytes())
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    Ok(format!("{}\nsha256 {hash}\n", ruta.display()))
}

#[cfg(test)]
mod pruebas {
    use super::*;

    #[test]
    fn sha256_conocido() {
        // Vector de prueba de FIPS 180-2 para "abc".
        let h: String = Sha256::digest(b"abc")
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        assert!(h.starts_with("ba7816bf8f01cfea414140de5dae2223"));
    }
}
