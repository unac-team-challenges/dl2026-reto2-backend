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
    assert!(rango(tasas(&FORMA, &CLIENTES, 0.2, 0.9)) < rango(tasas(&FORMA, &CLIENTES, 0.2, 1.0)));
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
