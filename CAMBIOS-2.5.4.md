# Cambios 2.5.4 · Arreglos urgentes U1 a U7

Los siete arreglos urgentes de la auditoría integral v2.5.3. Sin capas nuevas de parches: el runner de aperturas (`lineStep`, `lineJudge`, `lineFinish`) se reescribió en su lugar y se eliminaron los 5 envoltorios que lo modificaban (`_lineStep24`, `_lineJudge24`, `_lineJudge241`, `_lineFinish24`, `_lineFinish252`).

## U1. Tu color en un PGN pegado

- Antes: si tu usuario de Lichess no aparecía en la partida (por ejemplo, un PGN de Chess.com), la app asumía que jugaste con blancas. Una partida de negras se analizaba al revés: resultado invertido y errores del rival contados como tuyos.
- Ahora: Ajustes › "Tus usuarios" guarda Lichess y Chess.com. Si ninguno aparece en una partida pegada, la app pregunta "¿Con qué color jugaste?" en cada una. Si un nombre se repite en todas, ofrece "Soy X" (con un PGN de Chess.com, ese nombre queda guardado como tu usuario de Chess.com).
- `analyzeGame` ya no adivina: sin color, se detiene. `pgnToGames`, `myColorOf`, `importPgn`, `importGames` y `verifyOldGame` usan los dos usuarios (`myNames()`). Pantalla nueva `pgncolor`.
- Pendiente, fuera de alcance: las partidas pegadas desde Chess.com siguen marcadas como origen Lichess, así que su enlace "Abrir en Lichess" no sirve.

## U2. Regla B y rama 5.Qb3 Qb6 (Eslava)

- Regla B corregida: antes de sacar la dama, cuenta d5. Con tu peón de c6 sosteniendo d5, `Qb6`. Si ya cambiaron en d5 y su caballo está en c3, `Bc8` (Qb6 pierde un peón por `Nxd5`). Si su dama llega a b3 antes de tu `Bf5`, `dxc4`. Textos actualizados en la trampa de la Eslava, la situación típica "Regla B", `esl_qb3`, `esl_catalan` y `ob_g3`.
- Rama nueva `esl_nc3_5qb3` (la Eslava pasa a 23 ramas): 1.d4 d5 2.c4 c6 3.Nc3 Nf6 4.e3 Bf5 5.Qb3 Qb6 6.Qxb6 axb6 7.cxd5 Nxd5 8.Nxd5 cxd5 9.Nf3 Nc6. Termina en jugada tuya.
- `lon_main` 9.e4: el texto dice ahora la amenaza real (e5 atacaría a la vez su alfil de d6 y su caballo de f6).
- `sc_2nc3`: el final recomendaba Be7 o Bd6, imposibles con el caballo en e7. Ahora: liberar el alfil con Nec6, reforzar e5 con f6 o Qd6, y b5.
- `sc_nf3_3` y `sc_2nc3` siguen terminando en jugada del rival. No entran aquí: necesitan jugadas tuyas nuevas verificadas, con explicación, errores y alternativas. El runner nuevo las muestra bien (ver U4).

## U3. Pistas, "Ver jugada" y re-pregunta

- Pista en dos niveles: primero qué pieza mover, después la casilla de origen marcada.
- Desde el segundo fallo (o la segunda pista) aparece "Ver jugada": flecha y porqué, y la juegas tú en el tablero.
- Al fallar, el tablero sigue activo con el motivo corto. Ya no hay botón Reintentar.
- Lo que fallaste o resolviste con ayuda vuelve al final de la rama, antes del resumen, y otra vez mañana en el repaso. La re-pregunta no cambia el repaso. En el resumen, lo resuelto con ayuda aparece como "(con ayuda)".
- Examen sigue igual: sin pistas, el fallo se corrige solo y se explica al final.

## U4. Avance manual

- Tras acertar: botón grande "Siguiente", toque en cualquier parte del panel o Enter. En Guiado las opciones se van al responder, así "Siguiente" queda justo bajo la explicación (a la vista sin scroll incluso en un iPhone SE).
- El avance automático solo ocurre si la posición está consolidada (caja 3 o más del repaso por jugada: la acertaste limpio en tres repasos espaciados) y la respondes limpio. El texto del ajuste "Avance automático" lo explica.
- La jugada del rival y su porqué quedan visibles arriba de tu pregunta. Antes se borraban a los 0,9 s.
- Si la rama termina con jugada del rival, se muestra esa jugada con su porqué y el botón "Ver resultado".
- Repaso por jugada: el contador n/total cuenta bien (antes mezclaba las jugadas de la rama con las vencidas).

## U5. Service worker

- Antes: primero la red y sin límite de tiempo. Con señal mala la app quedaba en blanco esperando.
- Ahora: abre al instante desde la copia guardada y se actualiza en segundo plano. Cuando se publica una versión nueva aparece "Hay una versión nueva de la app" con el botón Actualizar. Al volver a la app desde segundo plano, revisa si hay versión nueva.
- La instalación salta la caché HTTP de GitHub Pages (10 min) para guardar justo la versión recién publicada. Solo se guardan respuestas completas y sin redirecciones.
- Regla para las próximas versiones: el caché del service worker se llama `ajedrez-v` + `APP_VERSION`. El aviso depende de eso.

## U6. Contraste en modo oscuro

- Color de acción propio (`--cta`). En modo oscuro pasa de #1A2418 a #56744E: texto 4,67:1, botón contra el fondo 3,42:1 y contra las tarjetas 3,02:1 (antes 1,1:1: el botón casi no se veía). Aplica a botones principales, racha, chips y jugadas seleccionadas, barra de progreso. En modo claro no cambia nada.

## U7. Sin nombre de rama durante la práctica

- Bajo el tablero solo queda "Juegas con blancas/negras" y las últimas jugadas. El nombre de la rama (que a veces dice tu jugada) aparece en el resumen.

## Verificación

- `python tools/verify_254.py` (Stockfish 17.1 prof. 22): estructura de todo `DATA.REP` (397 posiciones con jugada tuya: legalidad, turnos, transposiciones, final en jugada tuya en londres/eslava/otras_b, sin raya larga) y motor en las 5 jugadas nuevas, 10 errores y 2 alternativas de `esl_nc3_5qb3`, más las afirmaciones de Regla B, `sc_2nc3` y `lon_main` 9.e4. Todo OK.
- `python tools/e2e_254.py` (Chrome con perfil de iPhone): 58 pruebas, todo OK. Runner (pistas, Ver jugada, re-pregunta, avance manual y automático, repaso), Examen, Guiado, rama que termina con el rival, color del PGN, contraste en oscuro, service worker con red lenta y con versión nueva, y el paso real de la 2.5.3 a la 2.5.4.
- Prueba local con 8 partidas reales de Chess.com (no se suben al repositorio): sin usuario, las 8 piden color; con el usuario, color y resultado correctos en las 8, y los errores detectados caen solo en tus jugadas.

## Efecto en datos

- Sin migración. Ajuste nuevo `chesscomUser` (vacío al empezar). El repaso por jugada conserva su calendario.
- `APP_VERSION` 2.5.4 y caché del service worker `ajedrez-v2.5.4`.
