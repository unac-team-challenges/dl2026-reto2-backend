# Fuentes y discrepancias

Información recopilada el **2 de diciembre de 2026**. Si una fuente cambia, actualizar el archivo afectado y esta lista.

## Fuentes

| Fuente | Enlace | Qué se tomó |
|---|---|---|
| Sitio oficial | <https://data-league-2026.web.app/> | Requisitos, talleres, FAQ, premios, retos. |
| Repo de la organización del evento | <https://github.com/isdextre/dataleague-2026> (commit `1d861cc`, 30 nov 2026) | README, plantillas de envío, diccionario. |
| Bases oficiales (PDF) | `BASES-DATATHON/Bases oficiales Data League 2026.pdf` en ese repo | Equipos, fechas, reglas de envío, día presencial. |
| Guía 01 (PDF) | `GUIAS/01-Bienvenidos-DataLeague-2026.pdf` | Horario de la semana, matriz de perfiles, formato del envío. |
| Guía 02 (PDF) | `GUIAS/02-base-de-datos.pdf` | Filas por corte, tasas de `TARGET`, problemas de calidad. |
| Kaggle, reto 2 | <https://www.kaggle.com/competitions/data-league-2026-reto-2-perfiles-con-mayor-demanda> | Descripción, métrica, reparto 6/14 perfiles, archivos, cierre exacto, máximo 3 envíos finales, reglas de código. |
| LinkedIn del evento | <https://www.linkedin.com/company/data-league-hackathon/posts/> | Jurados de semifinal y final (revisado el 3 dic 2026). |
| Instagram @dataleague.pe | <https://www.instagram.com/dataleague.pe/> | 11 publicaciones (11–29 nov). La final es un pitch. Sin rúbrica. |
| Página del evento en Luma | <https://luma.com/z5g74m6o> | Descripción del evento, perfiles recomendados, dirección del local, enlace al grupo de WhatsApp. |

## Lo que se buscó y no se encontró (3 dic 2026)

- **Rúbrica de semifinal o final:** no aparece en el sitio, las bases, las guías, Kaggle, LinkedIn ni en búsquedas web.
- **Foros de Kaggle** de los 3 retos: sin publicaciones.
- **Repo de la organización:** sin cambios desde el 30 nov (commit `1d861cc`).
- **Instagram @dataleague.pe:** 11 publicaciones revisadas; ninguna trae rúbrica.
- Según LinkedIn, los anuncios van por el **grupo de WhatsApp** de participantes. Ahí es donde hay que vigilar la rúbrica.

## Notas

- Las competencias de Kaggle del evento son **solo por invitación**. Para unirse, cada integrante necesita el enlace de invitación que dio la organización.

## Discrepancias encontradas

| Tema | Lo que dice cada fuente | Qué hacemos |
|---|---|---|
| Fecha de publicación de bases | Las bases dicen "Lun 1 dic", pero el 1 de diciembre de 2026 es martes. La guía 01 dice "Lun. 30 nov.: base por Drive, enunciado y bases". Kaggle abrió el 30 nov. | Irrelevante: ya está publicado. |
| Tamaño de equipo | Bases: 2 a 4. Sitio: también individual. Kaggle: hasta 10. | Rigen las bases: 2 a 4. |
| Cortes del diccionario | Diccionario: "6 cortes: may-25 a oct-25". Guía 02: 5 cortes (may–sep). | Octubre es lo que se predice; los archivos traen 5 cortes. |
| Decimales | Bases: "probabilidades con 6 decimales". Plantilla oficial: `0.5`. | Escribimos siempre 6 decimales; `validar_envio.py` lo exige. |
| Mapa de perfiles | Kaggle trae `mapa_perfiles_reto2.csv`; el GitHub de la organización no. | Descargar de Kaggle. |
| Rúbrica de semifinal y final | No publicada ("se publicarán próximamente"). | Ver [`evento/evaluacion.md`](evento/evaluacion.md). |
