//! Habla MCP por stdin/stdout con `campana mcp`, como lo haría Claude Code.

use serde_json::{Value, json};
use std::io::{BufRead, BufReader, Write};
use std::process::{Command, Stdio};

#[test]
fn initialize_list_y_call_plan_campana() {
    let datos = std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../../../frontend/public/datos.json");
    let mut hijo = Command::new(env!("CARGO_BIN_EXE_campana"))
        .arg("--datos")
        .arg(datos)
        .arg("mcp")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()
        .expect("arranca el servidor");
    let mut entrada = hijo.stdin.take().expect("stdin");
    let mensajes = [
        json!({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "prueba", "version": "0"}}}),
        json!({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        json!({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
        json!({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
            "name": "plan_campana", "arguments": {"capacidad": 25, "escenario": "envio-06"}}}),
    ];
    for m in &mensajes {
        writeln!(entrada, "{m}").expect("escribe");
    }
    entrada.flush().expect("flush");

    // Lee hasta la respuesta 3; luego cierra stdin para que el servidor termine.
    let mut respuestas = std::collections::HashMap::new();
    for linea in BufReader::new(hijo.stdout.take().expect("stdout")).lines() {
        let v: Value = serde_json::from_str(&linea.expect("línea")).expect("JSON");
        if let Some(id) = v["id"].as_u64() {
            respuestas.insert(id, v);
        }
        if respuestas.contains_key(&3) {
            break;
        }
    }
    drop(entrada);
    let _ = hijo.wait();

    assert_eq!(respuestas[&1]["result"]["serverInfo"]["name"], "campana");
    let mut nombres: Vec<&str> = respuestas[&2]["result"]["tools"]
        .as_array()
        .expect("tools")
        .iter()
        .filter_map(|t| t["name"].as_str())
        .collect();
    nombres.sort();
    assert_eq!(
        nombres,
        [
            "comparar_escenarios",
            "explicar_perfil",
            "exportar_lista",
            "plan_campana"
        ]
    );
    let r = &respuestas[&3]["result"];
    assert_ne!(r["isError"], true, "{r}");
    let texto = r["content"][0]["text"].as_str().expect("texto");
    assert!(
        texto.contains("- Captado: 33.7 %") && texto.len() < 1024,
        "{texto}"
    );
}
