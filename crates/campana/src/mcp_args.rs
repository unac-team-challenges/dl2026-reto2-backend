//! Argumentos de las herramientas MCP; el esquema JSON sale de `schemars` vía rmcp.

use rmcp::schemars;
use serde::Deserialize;

#[derive(Deserialize, schemars::JsonSchema)]
pub struct PlanArgs {
    /// % de los clientes que se puede llamar (0–100). Por defecto 25.
    pub capacidad: Option<f64>,
    /// Escenario, p. ej. envio-06 (el por defecto).
    pub escenario: Option<String>,
}

#[derive(Deserialize, schemars::JsonSchema)]
pub struct PerfilArgs {
    /// Perfil P01–P20.
    pub perfil: String,
    pub escenario: Option<String>,
}

#[derive(Deserialize, schemars::JsonSchema)]
pub struct ExportarArgs {
    pub capacidad: Option<f64>,
    pub escenario: Option<String>,
    /// Ruta del CSV nuevo; si ya existe, falla (no sobrescribe).
    pub salida: String,
}
