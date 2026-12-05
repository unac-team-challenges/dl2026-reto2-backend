//! `campana`: el plan de llamadas en la terminal y como servidor MCP, con el mismo núcleo que la
//! web (crates/nucleo) y el mismo contrato `datos.json`.

mod comandos;
mod consulta;
mod datos;
mod escenarios;
mod exportar;
mod mcp;
mod mcp_args;
mod salida;
mod tabla;

use clap::{Parser, Subcommand};
use std::{path::PathBuf, process::ExitCode};

#[derive(Parser)]
#[command(
    version,
    about = "Plan de llamadas de la campaña (Data League 2026, Reto 2)"
)]
struct Cli {
    /// Contrato que escribe mvp/exportar.py.
    #[arg(long, global = true, default_value = "../frontend/public/datos.json")]
    datos: PathBuf,
    #[command(subcommand)]
    comando: Comando,
}

#[derive(Subcommand)]
enum Comando {
    /// Orden de llamada y 4 KPI.
    Plan {
        /// % de los clientes que se puede llamar (0–100).
        #[arg(long, default_value_t = 25.0)]
        capacidad: f64,
        #[arg(long)]
        escenario: Option<String>,
    },
    /// Por qué un perfil está donde está, en 5 líneas.
    Perfil {
        perfil: String,
        #[arg(long)]
        escenario: Option<String>,
    },
    /// Una fila por escenario, ordenada por MAE privado.
    Escenarios,
    /// Escribe la lista en CSV (sin sobrescribir) e imprime la ruta y el SHA-256.
    Exportar {
        #[arg(long, default_value_t = 25.0)]
        capacidad: f64,
        #[arg(long)]
        escenario: Option<String>,
        #[arg(long)]
        salida: PathBuf,
    },
    /// Servidor MCP por stdio.
    Mcp,
}

fn correr(cli: Cli) -> Result<String, String> {
    if let Comando::Mcp = cli.comando {
        return mcp::servir(cli.datos).map(|_| String::new());
    }
    let d = datos::cargar(&cli.datos)?;
    match cli.comando {
        Comando::Plan {
            capacidad,
            escenario,
        } => comandos::plan(&d, escenario.as_deref(), capacidad),
        Comando::Perfil { perfil, escenario } => {
            comandos::perfil(&d, &perfil, escenario.as_deref())
        }
        Comando::Escenarios => escenarios::escenarios(&d),
        Comando::Exportar {
            capacidad,
            escenario,
            salida,
        } => exportar::exportar(&d, escenario.as_deref(), capacidad, &salida),
        Comando::Mcp => unreachable!("se atiende arriba"),
    }
}

fn main() -> ExitCode {
    match correr(Cli::parse()) {
        Ok(texto) => {
            print!("{texto}");
            ExitCode::SUCCESS
        }
        Err(e) => {
            eprintln!("error: {e}");
            ExitCode::FAILURE
        }
    }
}
