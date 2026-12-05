use super::*;

/// Contrato mínimo sintético: 2 perfiles en una matriz de 1 × 2.
const MINI: &str = r#"{
  "version": 1, "perfiles": ["P01", "P02"],
  "matriz": {"filas": ["baja"], "columnas": ["a", "b"]},
  "clientes": [10, 30], "formas": {"f": [2.0, 0.6666666666666666]},
  "escenarios": {"e1": {"forma": "f", "nivel": 0.2, "gamma": 1.0, "nombre": "x",
                       "mae_publico": 0.01, "mae_privado": 0.005, "final": true}},
  "por_defecto": "e1", "kaggle": {"privado_primero": 0.004, "privado_decimo": 0.005}, "historia": {"2025-05": [0.3, 0.1]},
  "evidencia": {}, "procedencia": {"e1": {"md5": "m", "commit": "c"}}
}"#;

#[test]
fn lee_el_contrato_y_calcula_tasas() {
    let d = leer(MINI).expect("contrato válido");
    let (k, e) = d.escenario(None).expect("por defecto");
    assert_eq!(k, "e1");
    let t = d.tasas(e);
    assert!((t[0] - 0.4).abs() < 1e-12 && (t[1] - 0.4 / 3.0).abs() < 1e-12);
    assert_eq!(d.posicion(1), ("baja", "b"));
    assert_eq!(d.perfil("p02"), Ok(1));
}

#[test]
fn errores_listan_lo_valido() {
    let d = leer(MINI).expect("contrato válido");
    let e = d.escenario(Some("envio-99")).expect_err("debe fallar");
    assert!(e.contains("válidos: e1"), "{e}");
    let e = d.perfil("P99").expect_err("debe fallar");
    assert!(e.contains("válidos: P01, P02"), "{e}");
}

#[test]
fn rechaza_largos_distintos_y_otra_version() {
    let corto = MINI.replace("[10, 30]", "[10]");
    assert!(leer(&corto).is_err());
    assert!(leer(&MINI.replace("\"version\": 1", "\"version\": 2")).is_err());
}

#[test]
fn archivo_faltante_dice_como_regenerarlo() {
    let e = cargar(Path::new("/no/existe/datos.json"))
        .err()
        .expect("debe fallar");
    assert!(e.contains("mvp/exportar.py"), "{e}");
}
