"""Escenarios del MVP (issue #48): qué envíos muestra la app y con qué puntajes de Kaggle.

Cada escenario es un envío atado a un commit (tag envio-NN). Con γ = 1, su forma se reconstruye del CSV, así que
también entran los modelos que no marcamos como finales. Puntajes: tabla de Kaggle del 4 dic, 19:00 PET
(envios/registro.md, sección «Resultado privado»).
"""

POR_DEFECTO = "envio-06"

# nombre: (forma, nivel, γ, descripción, MAE público, MAE privado, ¿final marcado?)
ESCENARIOS = {
    "envio-06": ("019", 0.200, 1.00, "Centro del modelo", 0.008674, 0.004181, False),
    "envio-08": ("F52", 0.200, 1.00, "Centro + ajuste de la columna 100 %", 0.008723, 0.004204, False),
    "envio-10": ("C3", 0.200, 1.00, "Centro, mezcla de 4 formas", 0.008768, 0.004288, False),
    "envio-07": ("F33", 0.200, 1.00, "Centro + residuo sin el mes atípico", 0.008851, 0.004298, False),
    "envio-03": ("019", 0.200, 0.90, "Perfiles más parecidos entre sí", 0.009714, 0.005530, True),
    "envio-05": ("019", 0.205, 1.00, "Octubre con más demanda", 0.009284, 0.007942, True),
    "envio-11": ("d1", 0.200, 1.00, "Sigue al mes más reciente (panel)", 0.008250, 0.006989, True),
}

# Mejor puntaje privado del reto (1.º puesto) y corte de clasificación (10.º), para dar contexto en la app
PRIVADO_PRIMERO, PRIVADO_DECIMO = 0.004308, 0.005250
