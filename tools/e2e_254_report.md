# Pruebas de extremo a extremo (suite U1 a U7 de la 2.5.4) sobre la versión 2.6.1

Chrome con perfil de iPhone (390×844, táctil). 58 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| General | recorre pantallas, fichas, planes y una sesión sin errores | **OK** | [] |
| Runner | U7: sin nombre de la rama bajo el tablero | **OK** | Juegas con negras1. d4 |
| Runner | la jugada del rival y su porqué quedan visibles en tu pregunta | **OK** | d4 El blanco abre ocupando el centro. |
| Runner | Pista disponible desde el inicio, Ver jugada todavía no | **OK** |  |
| Runner | fallo: motivo corto y el tablero sigue activo (sin Reintentar) | **OK** | e5? dxe5 y regalas el peón central sin compensación. Ver el castigo |
| Runner | con un fallo todavía no aparece Ver jugada | **OK** |  |
| Runner | U3: Ver jugada aparece desde el segundo fallo | **OK** |  |
| Runner | pista nivel 1: qué pieza mover | **OK** | Pista: mueve un peón. |
| Runner | botón cambia a Otra pista | **OK** |  |
| Runner | pista nivel 2: marca la casilla de origen | **OK** | 1 |
| Runner | Ver jugada: flecha y explicación, y hay que jugarla | **OK** | Es d5. Ocupas el centro de frente, igual que en la Escandinava. Juégala tú en el tablero. |
| Runner | acierto con ayuda: vuelve al final de la rama y mañana | **OK** | d5Ocupas el centro de frente, igual que en la Escandinava.Vuelve al final de la rama y otra vez mañana. |
| Runner | U4: posición fallada no avanza sola (2,6 s) | **OK** |  |
| Runner | U4: tocar el panel avanza | **OK** |  |
| Runner | rival 2.c4 visible en la pregunta | **OK** | c4 Gambito de Dama: el blanco ataca tu peón central de d5. |
| Runner | U4: posición consolidada avanza sola | **OK** | 1.7 s |
| Runner | acierto limpio muestra tiempo y meta 15 s | **OK** | Nf6Desarrollas el caballo defendiendo d5 y controlando e4.⏱ 0 s · meta 15 s |
| Runner | U4: posición nueva no avanza sola (2,6 s) | **OK** |  |
| Runner | Enter avanza (teclado) | **OK** |  |
| Runner | también es buena: sin penalización y sigue la pregunta | **OK** | f6 también es buena según el motor. Tu repertorio desarrolla primero con Nc6. No cuenta como fallo. Para seguir la línea, juega Nc6. |
| Runner | U3: re-pregunta lo fallado al final, en su posición | **OK** | Antes de terminar · lo que fallaste (1 de 1) |
| Runner | última re-pregunta ofrece Ver resultado | **OK** |  |
| Runner | resumen: puntaje 8/9 y lo fallado | **OK** | Regla B: 5.Qb3 con c6 sosteniendo d5 (5...Qb6) · 8/9 |
| Runner | resumen: plan de medio juego y Jugar desde aquí | **OK** |  |
| Runner | repaso: la fallada vuelve a caja 0 y mañana | **OK** | {'box': 0, 'due': 1797976675580, 'n': 1, 'ok': 0, 'f': 1, 'slow': 0, 'last': 1797890275580} |
| Runner | repaso: la consolidada sube a caja 4, la nueva a caja 1 | **OK** | (4, 1) |
| Runner | la re-pregunta no cambia el repaso | **OK** |  |
| Modos | Examen: sin pistas y sin el porqué del rival | **OK** | d4 Piensa qué amenaza antes de responder. |
| Modos | Examen: fallo muestra Era d5 y sigue solo | **OK** |  |
| Modos | Examen: termina sin re-pregunta con 8/9 | **OK** | Regla B: 5.Qb3 con c6 sosteniendo d5 (5...Qb6) · 8/9 |
| Modos | Guiado: 3 opciones, la errada queda marcada y hay pista | **OK** | 3 |
| Modos | Guiado: tras acertar, las opciones se van y Siguiente queda a la vista | **OK** | {'n': 0, 'bottom': 657, 'h': 844} |
| Modos | iPhone SE: tras acertar, panel y Siguiente a la vista sin scroll | **OK** | {'panelTop': 444, 'nextBottom': 642, 'h': 667, 'scroll': 0} |
| Modos | Repaso: cuenta 1/2 y 2/2 y termina 2/2 | **OK** | ('Te toca. Jugada 2 · 1/2', 'Te toca. Jugada 3 · 2/2', {'pct': 100, 'ok': 2, 'total': 2}) |
| Modos | rama que termina con el rival: muestra su jugada y Ver resultado | **OK** | h3 Le quita la casilla g4 a tus piezas. |
| Modos | y luego el resumen | **OK** |  |
| U1 PGN | analyzeGame no adivina el color | **OK** | no sé con qué color jugaste |
| U1 PGN | pgnToGames sin usuarios: color desconocido (antes: blancas) | **OK** | [None, None] |
| U1 PGN | pgnToGames con usuario: blancas y negras | **OK** | ['w', 'b'] |
| U1 PGN | sin usuario: pregunta el color y propone Soy TestUser | **OK** | ('¿Con qué color jugaste?', ['Soy TestUser'], True) |
| U1 PGN | Soy TestUser: marca blancas en una y negras en otra y guarda el usuario | **OK** | (['w:true', 'b:false', 'w:false', 'b:true'], 'TestUser') |
| U1 PGN | partidas guardadas con tu color y resultado | **OK** | ['wg', 'bg'] |
| U1 PGN | con tu usuario de Chess.com guardado no pregunta | **OK** | bp |
| U1 PGN | partida sin tu usuario: sin atajo Soy X | **OK** |  |
| U1 PGN | elegir Con negras a mano | **OK** | be |
| U1 PGN | Ajustes muestra Tus usuarios con Chess.com | **OK** | TestUser |
| General | sin errores en consola (modo claro) | **OK** | [] |
| U6 oscuro | botón principal: texto 4,5:1 o más | **OK** | 4.68 |
| U6 oscuro | botón principal se distingue del fondo y de las tarjetas (3:1) | **OK** | fondo 3.52 · tarjeta 3.25 |
| U6 oscuro | racha (día hecho) se distingue de la tarjeta (3:1) | **OK** | 3.25 |
| U6 oscuro | sin errores en consola (modo oscuro) | **OK** | [] |
| U5 SW | primera visita: sin aviso de versión nueva | **OK** |  |
| U5 SW | con la red lenta abre al instante desde la copia guardada | **OK** | 0.4 s (red: 8 s) |
| U5 SW | versión nueva publicada: aparece Hay una versión nueva | **OK** |  |
| U5 SW | Actualizar recarga con la versión nueva y sin aviso | **OK** | 9.9.9 |
| U5 SW | sin errores en consola (service worker) | **OK** | [] |
| U5 SW | de la 2.5.3 a la 2.6.1: carga la nueva, sin aviso falso, solo caché nuevo | **OK** | ('2.5.3', '2.6.1', False, ['ajedrez-v2.6.1']) |
| U5 SW | después del cambio ya abre desde la copia guardada | **OK** | 0.3 s |
