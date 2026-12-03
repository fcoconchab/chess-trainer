# Cambios 2.5.6 · Jugabilidad de mazos y plan

PR 1 del orden acordado en `claude/aperturas-ux-auditoria-v2.5.5.md` y `claude/jugabilidad-auditoria-v2.5.5.md`.

## 1. Las explicaciones ya no desaparecen

- Mazos (Radar, Contar, Motivos, Remates, Mate en 2, Defiende, ¿Es segura?, Escaneo, Castiga, Remontar, Convertir, Ciclos, Mis errores, Visualización), Plan de juego y la sesión diaria: mismo estándar que Aperturas (U4).
- Al responder, las opciones se van y **Siguiente** queda justo bajo la explicación. También avanzas tocando la explicación o con Enter.
- Avance automático solo en ejercicios **consolidados** (3 aciertos limpios seguidos) y con respuesta limpia (1,6 s, como en Aperturas). En lo nuevo o fallado avanzas tú.
- Una posición cuenta como limpia solo si todas sus preguntas salieron a la primera (antes, en Radar, fallar la 1 y acertar la 2 contaba como acierto).
- Plan de juego: el rival responde recién cuando tocas Siguiente. Mate en 2: la segunda pregunta muestra "Jugaste X · respondió Y".
- En preguntas de opciones (Contar, Convertir, plan), si fallas, el título dice cuál era la opción correcta.

## 2. Radar, pregunta 2: jugada real

- "¿Puedes comerte algo gratis?" se responde jugando la captura en el tablero (dos toques o arrastre). "Nada gratis" sigue como botón.
- Correcta: la jugada `take`. Otra captura de la misma pieza vale solo si el motor confirmó que también gana (3 casos: Bxd5 en r881i2m, Nxf7 en r17liotb y r1kfv6fp). Las capturas de la misma pieza que pierden (8) traen su explicación y gastan un intento.
- Tocar primero la pieza rival (el gesto viejo) o jugar algo que no come: solo un aviso, no gasta intento.
- Datos: `data/radar.json`, paso 2 con `kind: "take"`, consigna nueva, `takeAlso` y `takeLose`. Generado y verificado con `tools/radar_256.py` (Stockfish 17.1 lite, prof. 22; informe en `tools/radar_256_report.md`).

## 3. Preguntas de señalar

- Radar 1, ¿Es segura? paso 2, Escaneo, Mis errores sin jugada y la pregunta de señalar del plan: aviso **"Señala, no muevas"** en el panel y borde ámbar en el tablero.
- Arrastrar, tocar una casilla vacía o una pieza que no puede ser la respuesta (por ejemplo, una rival cuando preguntan por las tuyas) solo muestra un aviso y no gasta intento.
- Los intentos fallidos dejan la pregunta a la vista, con el aviso debajo.

## 4. Tablero chico con coordenadas

- `miniBoardHtml` (plan y fichas) muestra a-h y 1-8 como el tablero grande, también con negras abajo.

## 5. Código

- Runner de mazos reescrito en su lugar: una sola definición de `SCREENS.drill`, `drillStep`, `finishStep`, `advance`, `judgeSquare` y `judgeMove`. Eliminados 11 envoltorios (`_finishStep`, `_finishStep24`, `_finishStep24b`, `_finishStep24c`, `_finishStep24d`, `_finishStep252`, `_drillStep`, `_drillStep252`, `_drillScreen`, `_advance252`, `_judgeMove252`). Sin capas nuevas.
- `Board`: el modo señalar responde al soltar (distingue toque de arrastre) y avisa con `onDrag`; el modo jugada avisa con `onMiss`.
- `S.items[id].cs`: aciertos limpios seguidos. Arreglo de paso: la animación de Visualización ya no se salta desde la segunda posición del mazo.

## 6. Verificación

- `python tools/datos.py --check`: OK.
- `python tools/verify_254.py`: OK.
- `python tools/e2e_254.py`: 58 de 58 OK.
- `python tools/e2e_255.py`: 14 de 14 OK (la igualdad con la 2.5.4 ahora excluye RADAR, que cambia a propósito).
- `python tools/e2e_256.py` (nuevo): 50 de 50 OK, incluido el paso real 2.5.5 → 2.5.6 con "Hay una versión nueva", progreso intacto y apertura sin conexión.
- `python tools/radar_256.py --check`: `data/radar.json` coincide con el cálculo del motor.

## 7. Efecto en tu progreso

- Sin migración. Los aciertos seguidos empiezan en 0, así que ningún ejercicio avanza solo hasta que lo aciertes limpio 3 veces seguidas.
- `APP_VERSION` 2.5.6 y caché `ajedrez-v2.5.6`.
