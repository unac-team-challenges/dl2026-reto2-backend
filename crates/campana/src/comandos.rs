//! Los comandos devuelven texto: la CLI lo imprime y el MCP lo devuelve tal cual, así ambos
//! dan las mismas cifras con el mismo formato.

use crate::datos::Datos;
use crate::tabla::{markdown, pct};
use nucleo::Plan;

/// Tasas y plan del escenario; `capacidad` en % de los clientes (0–100).
pub fn calcular(d: &Datos, esc: Option<&str>, capacidad: f64) -> Result<(Vec<f64>, Plan), String> {
    if !(0.0..=100.0).contains(&capacidad) {
        return Err(format!(
            "capacidad {capacidad} fuera de rango: usa un % entre 0 y 100"
        ));
    }
    let (_, e) = d.escenario(esc)?;
    let t = d.tasas(e);
    let p = nucleo::plan(&t, &d.clientes, capacidad / 100.0);
    Ok((t, p))
}

pub fn plan(d: &Datos, esc: Option<&str>, capacidad: f64) -> Result<String, String> {
    let (nombre, _) = d.escenario(esc)?;
    let (t, p) = calcular(d, esc, capacidad)?;
    let filas: Vec<Vec<String>> = (p.pasos.iter().enumerate())
        .take_while(|(_, s)| s.parte > 0.0)
        .map(|(k, s)| {
            let (f, c) = d.posicion(s.perfil);
            let n = d.clientes[s.perfil];
            vec![
                (k + 1).to_string(),
                d.perfiles[s.perfil].clone(),
                format!("{f} · {c}"),
                pct(t[s.perfil]),
                n.to_string(),
                pct(s.parte),
            ]
        })
        .collect();
    let cab = [
        "paso",
        "perfil",
        "fila · columna",
        "tasa",
        "clientes",
        "parte",
    ];
    Ok(format!(
        "Plan {nombre} con {capacidad} % de capacidad ({} de {} perfiles)\n\n{}\n\
         - Captado: {} de la demanda esperada\n- Veces sobre el azar: {:.2}\n\
         - Clientes no molestados: {:.0}\n- Créditos captados por el plan: {:.0}\n",
        filas.len(),
        p.pasos.len(),
        markdown(&cab, &filas),
        pct(p.captado),
        if p.llamados > 0.0 {
            p.captado / p.llamados
        } else {
            0.0
        },
        p.no_molestados,
        p.captado * p.demanda
    ))
}

pub fn perfil(d: &Datos, nombre: &str, esc: Option<&str>) -> Result<String, String> {
    let i = d.perfil(nombre)?;
    let (k, _) = d.escenario(esc)?;
    let (t, p) = calcular(d, esc, 25.0)?;
    let (f, c) = d.posicion(i);
    let (paso, s) = (p.pasos.iter().enumerate())
        .find(|(_, s)| s.perfil == i)
        .ok_or("el plan no incluye el perfil")?;
    let llamada = match s.parte {
        0.0 => "no se llama".to_string(),
        1.0 => "se llama completo".to_string(),
        x => format!("se llama al {}", pct(x)),
    };
    let historia: Vec<String> = d
        .historia
        .iter()
        .map(|(m, v)| format!("{m} {}", pct(v[i])))
        .collect();
    let pr = &d.procedencia[k];
    Ok(format!(
        "{} ({k})\n1. Matriz: fila {f}, columna {c}\n2. Tasa estimada: {}\n\
         3. Plan al 25 %: paso {} de {}, {llamada}\n4. Tasa real por mes: {}\n\
         5. Procedencia: md5 {} · commit {}\n",
        d.perfiles[i],
        pct(t[i]),
        paso + 1,
        p.pasos.len(),
        historia.join(" · "),
        pr.md5,
        pr.commit
    ))
}
