//! Búsquedas sobre el contrato ya validado: escenario, perfil, tasas y celda de la matriz.

use crate::datos::{Datos, Escenario};

impl Datos {
    /// Escenario pedido, o el por defecto; si no existe, el error lista los válidos.
    pub fn escenario<'a>(
        &'a self,
        nombre: Option<&'a str>,
    ) -> Result<(&'a str, &'a Escenario), String> {
        let k = nombre.unwrap_or(&self.por_defecto);
        let validos = self
            .escenarios
            .keys()
            .cloned()
            .collect::<Vec<_>>()
            .join(", ");
        self.escenarios
            .get(k)
            .map(|e| (k, e))
            .ok_or_else(|| format!("no existe el escenario '{k}'; válidos: {validos}"))
    }

    pub fn tasas(&self, e: &Escenario) -> Vec<f64> {
        nucleo::tasas(&self.formas[&e.forma], &self.clientes, e.nivel, e.gamma)
    }

    /// Índice del perfil (acepta `p16` o `P16`); si no existe, el error lista los válidos.
    pub fn perfil(&self, nombre: &str) -> Result<usize, String> {
        let p = nombre.to_uppercase();
        self.perfiles.iter().position(|x| *x == p).ok_or_else(|| {
            format!(
                "no existe el perfil '{nombre}'; válidos: {}",
                self.perfiles.join(", ")
            )
        })
    }

    /// Fila y columna de la matriz: el perfil i está en la fila i / columnas y la columna i % columnas.
    pub fn posicion(&self, i: usize) -> (&str, &str) {
        let c = self.matriz.columnas.len();
        (&self.matriz.filas[i / c], &self.matriz.columnas[i % c])
    }
}
