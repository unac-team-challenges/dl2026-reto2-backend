//! Servidor MCP por stdio (rmcp 3.12.1). Cada herramienta relee `datos.json`, así un
//! `mvp/exportar.py` nuevo se ve sin reiniciar. Sin red; nada se borra.

use crate::mcp_args::{ExportarArgs, PerfilArgs, PlanArgs};
use crate::{comandos, datos, escenarios, exportar, salida};
use rmcp::handler::server::wrapper::Parameters;
use rmcp::{ServerHandler, ServiceExt, tool, tool_handler, tool_router};
use std::path::PathBuf;

#[derive(Clone)]
pub struct Campana {
    datos: PathBuf,
}

#[tool_router]
impl Campana {
    #[tool(
        description = "Orden de llamada: tabla Markdown (paso, perfil, celda, tasa, clientes, \
        parte) y 4 KPI: % captado, veces sobre el azar, no molestados, créditos esperados."
    )]
    async fn plan_campana(&self, Parameters(a): Parameters<PlanArgs>) -> Result<String, String> {
        let d = datos::cargar(&self.datos)?;
        comandos::plan(&d, a.escenario.as_deref(), a.capacidad.unwrap_or(25.0))
    }

    #[tool(
        description = "Por qué un perfil está donde está: 5 líneas (celda de la matriz, tasa, \
        paso al 25 %, tasa real por mes, md5 y commit del escenario)."
    )]
    async fn explicar_perfil(
        &self,
        Parameters(a): Parameters<PerfilArgs>,
    ) -> Result<String, String> {
        let d = datos::cargar(&self.datos)?;
        comandos::perfil(&d, &a.perfil, a.escenario.as_deref())
    }

    #[tool(
        description = "Tabla Markdown, una fila por escenario ordenada por MAE privado: nivel, \
        γ, % captado al 25 %, MAE público y privado, md5; más el 1.º y el 10.º de Kaggle."
    )]
    async fn comparar_escenarios(&self) -> Result<String, String> {
        escenarios::escenarios(&datos::cargar(&self.datos)?)
    }

    #[tool(
        description = "Escribe la lista de llamada en un CSV nuevo dentro de la carpeta de \
        exportaciones (solo se elige el nombre). Devuelve solo la ruta y el SHA-256, nunca la lista."
    )]
    async fn exportar_lista(
        &self,
        Parameters(a): Parameters<ExportarArgs>,
    ) -> Result<String, String> {
        let d = datos::cargar(&self.datos)?;
        let cap = a.capacidad.unwrap_or(25.0);
        let nombre = salida::nombre_seguro(&a.nombre)?;
        let ruta = salida::carpeta()?.join(nombre);
        exportar::exportar(&d, a.escenario.as_deref(), cap, &ruta)
    }
}

#[tool_handler(
    name = "campana",
    instructions = "Plan de llamadas de la campaña de créditos (Data League 2026, Reto 2). \
        Respuestas cortas en Markdown; las listas grandes van a archivo."
)]
impl ServerHandler for Campana {}

pub fn servir(datos: PathBuf) -> Result<(), String> {
    let rt = tokio::runtime::Builder::new_current_thread()
        .enable_all()
        .build()
        .map_err(|e| format!("no pude iniciar tokio: {e}"))?;
    rt.block_on(async {
        let servicio = Campana { datos }
            .serve(rmcp::transport::stdio())
            .await
            .map_err(|e| format!("MCP: {e}"))?;
        servicio.waiting().await.map_err(|e| format!("MCP: {e}"))?;
        Ok(())
    })
}
