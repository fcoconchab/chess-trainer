# Cambios 2.11.0 · Quitar lo que sobra y aceptar las jugadas buenas

Fase 4 de la auditoría del 24 de diciembre (C5, F7, F8, N5, D2, D3 y D5; F5, F6 y F16 se resuelven quitando esos mazos). No agrega mazos, aperturas ni ejercicios.

## Qué cambia
- **Táctica queda en seis entradas:** ¿Es segura?, Dos preguntas, Radar, Golpes tácticos, Mates y Defiende. Cuenta los cambios ahora sale dentro de Radar, y los mates en dos dentro de Mates. Convertir la ventaja pasó a Finales.
- **Se fueron:** Castiga su apertura, Remontar, Escaneo, Ciclos, la sesión mezclada, Como en partida, "Anotar solo el resultado", siete mazos que no tenían ejercicios, el Nivel y las diez aperturas de "Para más adelante". **Tu historial de todo eso sigue guardado** y sale en tu copia.
- **Una jugada buena ya no cuenta como fallo.** Para cada posición donde la app te pide jugar hay una lista completa, hecha con Stockfish 19, de las jugadas que pierden menos de 6 puntos. No depende del motor del teléfono.
  - Defiende las da por correctas, y la explicación las nombra.
  - En Plan de juego, Golpes, Mates y Conceptos: "Qe2 es buena, pero busca la del plan". No gasta intento. A la segunda aparece "Ver la respuesta".
  - En Aperturas: "no es mala, pero no es la de tu repertorio". No cuenta como fallo ni te dice cuál era.
  - Las que pierden de 6 a 10 puntos dicen "sirve" y tampoco cuentan como fallo. La excepción son las opciones malas de las aperturas: todas pierden 6 o más, traen su explicación y sí cuentan.
  - Siete opciones "malas" de las aperturas perdían menos de 6 puntos. Ahora son alternativas y en su lugar hay una opción que sí es mala.
- **Lo que ya sabes de una apertura se pregunta sin opciones** desde tres aciertos seguidos, para que no salga por descarte.
- **Repasar unas pocas jugadas ya no cuenta como una vuelta completa** de la variante.
- **Poner una posición** acepta coronar un peón (corona dama).
- **Más fácil de tocar y leer:** todo lo que se toca mide 44 px o más, ninguna letra baja de 11 px, y el globo rojo y "Borrar todo" se leen en modo oscuro.

## En el código
- `data/buenas.json` (`tools/buenas_2110.py`, medidas en `tools/buenas_2110_datos.json`): posición → "buenas/regulares". `valeDe()` la consulta; `otraBuena()`, `avisoOtra()`, `verMove()`, `judgeMal()` y `judgeMano()` son el camino nuevo.
- `tools/ajustes_2110.py`: soluciones de Defiende, alternativas del plan y opciones malas de aperturas que no eran malas. `momentos_270.py` y `amenazas_280.py` respetan la misma medida.
- Se borraron `castiga.json`, `remontar.json`, `escaneo.json`, `nada.json` y `mas-adelante/`. El estado conserva `cycles`, `lines`, `items` y `branches`.

## Verificación
- `data/buenas.json`: 690 posiciones y 7.351 jugadas buenas, medidas con Stockfish 19. Las opciones de aperturas que quedaron cerca del corte se midieron otra vez, más a fondo.
- `tools/e2e_2110.py` en WebKit y Chromium. Prueba todas las jugadas legales en todas las posiciones donde la app pide mover: ninguna que pierda menos de 6 puntos cuenta como fallo, y las que pierden 15 o más sí. Se corre sin el motor del teléfono.
- `tools/verify_textos.py`: 0 frases falsas en 13.526 textos.
- Paso real desde la 2.9.0 con el progreso de verdad, en los dos motores: nada perdido, incluidos los aciertos de los mazos que se fueron.
- Pruebas anteriores que hubo que actualizar porque prueban algo que se quitó o cambió a propósito: 254, 255, 256, 257, 258, 259, 261, 262, 263, 264, 271, 290, 292 y 2100.
