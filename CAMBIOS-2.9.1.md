# Cambios 2.9.1 · No perder tu progreso

Fase 1 de la auditoría del 24 de diciembre (hallazgos P1, P2 y P3). No cambia ejercicios, jugadas ni textos.

## Qué cambia
- **Aviso si no se está guardando.** Antes, si el teléfono no podía guardar, la app seguía en silencio y lo respondido se perdía al cerrarla. Ahora aparece una franja roja en todas las pantallas con el botón "Guardar copia". La copia sale completa, también con lo que respondiste después de la falla. Si vuelve a poder guardar, la franja se va sola.
- **Abre con tu progreso aunque no pueda guardar.** Antes, si fallaba desde el inicio, mostraba la app vacía.
- **Le pide al teléfono que no borre tus datos.** Ajustes, "Tu progreso", dice qué respondió.
- **Recordatorio de copia.** Si pasan 14 días sin guardar una, lo recuerda en Hoy. "Ahora no" lo calla otros 14 días. No sale en los ejercicios. Cerrar el menú de compartir no cuenta como copia.
- **Partidas nuevas después de "Borrar todo" o de cargar una copia antigua.** Decía "el motor no pudo revisarla" y se perdían sus posiciones tranquilas y amenazas. Ahora se revisan completas.

## En el código
- `Store.set` devuelve si quedó guardado y `Store.fail` dice si está fallando. `Store.get` lee siempre el teléfono.
- `defaultState()` trae `norm`, `amz`, `imp.cc` y `copia` (`t`: última copia; `desde`: inicio de la cuenta de 14 días). Se quitaron las creaciones sueltas que solo corrían al abrir.
- `saveCopy()`, `copiaStrip()`, `askKeep()` y `keepPaint()`, antes de "Resultado de un mazo".

## Verificación
- `tools/e2e_291.py`: 81 comprobaciones en WebKit y Chromium, con el motor real y partidas sintéticas. En la 2.9.0 fallan las del aviso, las de la copia y las de partidas nuevas después de borrar.
- Paso real de 2.9.0 a 2.9.1 con el progreso idéntico, en los dos navegadores.
- Las 16 pruebas anteriores pasan completas en Chromium y, ahora también, en WebKit (`MOTOR=webkit`). En WebKit la falta de conexión se prueba apagando el servidor, porque la función de Playwright da un error interno.
- `tools/e2e_271.py`: una comprobación fallaba entre las 00:00 y las 04:00 porque medía la espera de 3 días desde la hora actual. Se corrigió la prueba, no la app.
