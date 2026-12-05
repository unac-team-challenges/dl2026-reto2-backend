# Plan del sábado 5 dic (filas 370 y 371)

Aplica porque estamos en la semifinal (el privado salió el vie 4 dic, 7:00 pm: 12.º; el equipo dice que se ampliaron los cupos, sin confirmación escrita en el repo). Horario del día: [`calendario.md`](calendario.md). Qué se evalúa: [`evaluacion.md`](evaluacion.md).

## Meta para las 3:00 pm

1. **Diapositivas de la semifinal** exportadas en PDF, con el MAE privado real en la diapositiva 7. La semifinal es solo con diapositivas: no depende de la demo.
2. **MVP listo para la final:** `mvp/index.html` abre sin internet y responde en vivo (ficha [700](../investigacion/experimentos/700-mvp.md)).
3. **Dos ensayos cronometrados** del pitch de 7 minutos ([`guion-pitch.md`](guion-pitch.md)).

## Viernes por la noche: comprobar todo sin internet (fila 371)

Después de las 7:00 pm, con el código de `main` **después del release `v1.1.0`**. Ojo: `v1.0.0` no trae `regenerar`, los `.json` de los envíos ni `mvp/` (llegaron con #18, #20 y #22, después de ese release), así que con `v1.0.0` el paso 2 falla (R22). Cada paso debe salir con código 0. El 2 y el 3 se probaron el 3 dic sin red (`unshare -rn`): `regenerar` de `envio-05` dio `REPRODUCIDO` en 25 s.

```bash
scripts/salud.sh                                                       # 1. equipo en OK
for n in 01 02 03 04 05; do                                            # 2. los 5 envíos se rehacen al bit
  scripts/correr.sh revisor .venv/bin/python modelo/pipeline.py regenerar envios/envio-$n.json || break
done
.venv/bin/python mvp/generar.py                                        # 3. MVP: reproduce los 3 finales
python3 scripts/validar_envio.py envios/envio-0{3,4,5}.csv              # 4. los finales pasan el validador
ls datos/entrenamiento.csv datos/prueba.csv datos/mapa_perfiles_reto2.csv   # 5. datos en disco
```

6. Abrir `mvp/index.html` con el wifi apagado y mover los 3 controles.
7. Copiar a una memoria USB y al teléfono: el PDF de las diapositivas, `mvp/index.html` y el guion. Si la laptop falla, el MVP abre en cualquier navegador.
8. Cargar la laptop al 100 % y llevar el cargador.

## Sábado: horario de la fase de construcción (fila 370)

| Hora | Qué | Listo cuando |
|---|---|---|
| 9:00 – 9:20 | `scripts/salud.sh` y los pasos 2–4 de arriba. Conectarse al wifi del evento solo si hace falta | Todo en OK |
| 9:20 – 11:00 | Mejorar el MVP con los mentores. Primero lo que pidan; si no piden nada, ver la lista de abajo | `mvp/generar.py` sigue reproduciendo los finales |
| 11:00 – 12:30 | Diapositivas de la semifinal: MAE privado real, comparación con la predicción registrada (0.0056–0.0166) y lenguaje de riesgo | PDF exportado |
| 12:30 – 13:00 | Almuerzo | |
| 13:00 – 14:15 | Dos ensayos del pitch con cronómetro; uno con preguntas de los jurados (ver el guion) | Menos de 7 min |
| 14:15 – 15:00 | **Congelado:** nada de código nuevo. Copias en USB, laptop cargada | Todo copiado |

Mejoras del MVP en orden, si los mentores no piden otra cosa (cada una ≤ 1 h, todas con datos ya agregados):

1. Mostrar el intervalo del 90 % de cada perfil (fila 360, `pitch_explicar.py`) como banda en la lista de llamada.
2. Agregar la curva comprobada de los 4 meses (fila 363: 33.2–34.3 % de la demanda con el 25 % de los clientes) junto a la estimación de octubre.
3. Botón "imprimir el plan": la lista de llamada para el equipo comercial.

## Qué no hacer el sábado

- No tocar `modelo/pipeline.py` ni reentrenar: los finales ya están en Kaggle y en `main`.
- No subir nada a Kaggle: la competencia cerró el viernes.
- No meter datos de clientes en el MVP ni en las diapositivas: solo agregados por perfil.
- No depender de internet para la demo.

## Si algo falla

| Problema | Respuesta |
|---|---|
| Sin internet | No hace falta: todo corre en local (pasos 2–6) |
| Sin proyector o sin laptop | PDF y `index.html` desde la USB o el teléfono |
| La laptop se calienta | `scripts/salud.sh`; el MVP no usa CPU, así que no hay nada que pausar |
| El MVP no abre | Volver a generarlo: `.venv/bin/python mvp/generar.py` (1 s) |
