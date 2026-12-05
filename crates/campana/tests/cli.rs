//! Ejecuta el binario contra el `datos.json` real (lo escribe `mvp/exportar.py`; no está en git).

use std::{path::PathBuf, process::Command};

fn datos() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../frontend/public/datos.json")
}

fn campana(args: &[&str]) -> (bool, String, String) {
    let o = Command::new(env!("CARGO_BIN_EXE_campana"))
        .arg("--datos")
        .arg(datos())
        .args(args)
        .output()
        .expect("el binario arranca");
    let txt = |b: Vec<u8>| String::from_utf8(b).expect("UTF-8");
    (o.status.success(), txt(o.stdout), txt(o.stderr))
}

/// Primer "NN.N %" de la línea que empieza con `prefijo`.
fn porcentaje(texto: &str, prefijo: &str) -> f64 {
    let linea = texto
        .lines()
        .find(|l| l.starts_with(prefijo))
        .expect(prefijo);
    let num = linea[prefijo.len()..].split(" %").next().expect("tiene %");
    num.trim().parse().expect("número")
}

#[test]
fn plan_06_al_25_capta_33_7() {
    let (ok, out, err) = campana(&["plan", "--escenario", "envio-06", "--capacidad", "25"]);
    assert!(ok, "{err}");
    assert!(
        (porcentaje(&out, "- Captado:") - 33.7).abs() <= 0.05,
        "{out}"
    );
    assert!(out.len() < 1024, "salida de {} bytes", out.len());
}

#[test]
fn escenarios_ordenados_por_privado_con_06_en_33_7() {
    let (ok, out, err) = campana(&["escenarios"]);
    assert!(ok, "{err}");
    let fila = out
        .lines()
        .find(|l| l.starts_with("| envio-06"))
        .expect("fila envio-06");
    let captado: f64 = fila
        .split('|')
        .nth(4)
        .and_then(|c| c.trim().strip_suffix(" %"))
        .and_then(|c| c.parse().ok())
        .expect("columna captado");
    assert!((captado - 33.7).abs() <= 0.05, "{fila}");
    let privado: Vec<f64> = out
        .lines()
        .filter(|l| l.starts_with("| envio-"))
        .map(|l| {
            l.split('|')
                .nth(6)
                .and_then(|c| c.trim().parse().ok())
                .expect("MAE privado")
        })
        .collect();
    assert!(privado.windows(2).all(|w| w[0] <= w[1]), "{out}");
}

#[test]
fn errores_legibles() {
    let (ok, _, err) = campana(&["perfil", "P99"]);
    assert!(!ok && err.contains("válidos: P01"), "{err}");
    let (ok, _, err) = campana(&["plan", "--escenario", "envio-99"]);
    assert!(!ok && err.contains("envio-06"), "{err}");
    let o = Command::new(env!("CARGO_BIN_EXE_campana"))
        .args(["--datos", "/no/existe.json", "escenarios"])
        .output()
        .expect("arranca");
    assert!(String::from_utf8_lossy(&o.stderr).contains("mvp/exportar.py"));
}

#[test]
fn exportar_da_ruta_y_hash_y_no_sobrescribe() {
    let dir = std::env::temp_dir().join(format!("campana-{}", std::process::id()));
    std::fs::create_dir_all(&dir).expect("carpeta temporal");
    let salida = dir.join("lista.csv");
    let s = salida.to_str().expect("ruta UTF-8");
    let (ok, out, err) = campana(&["exportar", "--capacidad", "25", "--salida", s]);
    assert!(ok, "{err}");
    assert_eq!(out.lines().count(), 2, "solo ruta y hash: {out}");
    assert!(
        out.lines()
            .nth(1)
            .is_some_and(|l| l.starts_with("sha256 ") && l.len() == 71)
    );
    let (ok, _, err) = campana(&["exportar", "--salida", s]);
    assert!(!ok && err.contains("ya existe"), "{err}");
    let _ = std::fs::remove_dir_all(&dir); // solo la carpeta temporal de esta prueba
}
