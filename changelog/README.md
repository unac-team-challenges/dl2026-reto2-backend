# Changelog

Un archivo por cambio. Sirve para que el equipo y el frontend sepan qué cambió en el servicio y en su contrato sin leer el historial de git.

## Regla

- **Cada cambio crea un archivo nuevo** `AAAA-MM-DD-<issue>-<slug>.md` (por ejemplo `2026-12-05-11-servicio-fastapi.md`), copiando [`plantilla.md`](plantilla.md).
- **No se edita un archivo anterior.** Si algo cambia después, otro archivo nuevo lo explica y enlaza al anterior.
- `AAAA-MM-DD` es la fecha del cambio, `<issue>` el número del issue y `<slug>` unas palabras en minúsculas con guiones.

## CI

Si un PR toca `servicio/`, el job `changelog` de `.github/workflows/ci.yml` falla salvo que añada un archivo nuevo en esta carpeta. Para cambios sin efecto visible (por ejemplo, solo formato), un humano pone la etiqueta `sin-changelog` en el PR y vuelve a correr el job.

## Entradas

- [2026-12-05 · #11 · servicio FastAPI](2026-12-05-11-servicio-fastapi.md)
