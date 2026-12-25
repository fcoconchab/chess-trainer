# Cambios 2.9.2 · Que ninguna explicación sea falsa

Fase 2 de la auditoría del 24 de diciembre (F1 a F4, F9 a F15, N8, N9 y N13). No agrega ni quita mazos, aperturas ni pantallas.

## Qué cambia
- **Los textos salen del tablero.** Qué pasó, por qué la buena y la señal se calculan con la posición: quién llega a la casilla, quién la cuida, qué línea estaba tapada y qué cae de verdad de cada lado. Si no hay un hecho claro, la fila no aparece. Ya no salen "Es la mejor, según el motor", "Tenías que mirar qué podía hacer su dama" ni "su amenaza ya no te hace daño".
- **La cuenta del paso a paso llega hasta el final.** Antes cortaba a mitad de un cambio y decía "Cambio parejo" o "vas 3 arriba" una jugada antes de que te comieran algo. Ahora sigue hasta que ninguno de los dos puede ganar nada más: también mira si quien acaba de mover todavía tiene algo por comer. Si eso queda muy lejos (más de 10 jugadas) o la línea no alcanza, no da ninguna cifra.
- **"Ataca" es solo lo que ataca la pieza que se movió.** Si lo que pasa es que otra pieza quedó con el paso libre, lo dice así: "Ahora su alfil de d2 puede comer tu dama de a5".
- **¿Es segura?** 15 explicaciones corregidas y 21 menciones a "tu repertorio" quitadas (la mayoría ya no lo eran). Si el castigo es un jaque, "La próxima" pregunta por jaques.
- **Aperturas.** 208 textos corregidos. Al leerlas a mano aparecieron errores que la auditoría no vio: "pierdes dos peones" cuando en realidad entregas un alfil por un peón, "pierdes un peón" cuando lo recuperas en la jugada siguiente o cuando lo que cae es una pieza entera, "clava tu caballo" sin clavada, "jaque doble" con una sola pieza, y 69 frases que solo decían "aprovecha la debilidad y toma una clara ventaja". Ahora dicen qué pasa. "Igual de buena" queda solo donde la diferencia es de menos de 3 puntos.
- **Mates, Golpes, Defiende, Convertir, Conceptos y Plan de juego.** Leídos a mano completos: 54 textos corregidos. Los más serios: "la torre protege tu peón" con una pieza en medio, "Nf6 ataca la dama" (no la ataca), "su dama no puede defender los dos" (sí los defiende) y un "jaque perpetuo" que no existía: ahí simplemente perdías la dama.
- **Una jugada enseñada cambia:** contra 6.g4 en la Escandinava, en la jugada 10 ahora se enseña enrocar largo (+3,6 contra +2,3 de e6). e6 sigue aceptada. Solo esa posición vuelve a cero en el repaso.
- **Mate en dos** acepta cualquier jugada que da mate.
- **Como en partida** ya no trae la posición donde solo una jugada servía.
- **Partidas nuevas:** las posiciones "sin amenaza" ya no pueden ser partidas perdidas o ganadas de antes.
- **Las tarjetas que ya tenías** se vuelven a escribir al abrir la versión. No cambian tus aciertos ni las fechas.

## En el código
- Bloque "Frases que el tablero puede comprobar": `takeGain`, `canWin`, `firmWin`, `mateNext`, `signalText`, `replyFact`, `lossText`, `whyGood`. `autoTexts`, `threatText` y `whyBest` usan solo eso.
- `settle` sigue hasta una posición tranquila o marca `.open`. `rewriteCards()` corre una vez por versión (`S.txtVer`). `matesIn()` en Mate en dos. `repReset292`.
- Datos: 501 líneas alargadas con Stockfish 19 (`tools/lineas_292.py`), textos de aperturas en `tools/textos_aperturas_292.py`.
- El generador de errores (`tools/errores_261.py`) contaba puntos y los decía como piezas. Ahora nombra las piezas que caen de cada lado y, si no se pierde nada, no escribe texto. `tools/malas_292.py` mide con Stockfish 19 lo que cuesta cada una de las 551 jugadas malas que dicen "pierdes…".

## Verificación
- `tools/verify_textos.py` abre la app, responde cada ejercicio, lee lo que sale en pantalla y lo compara con el tablero usando otro programa. En la 2.9.0 encuentra 1.563 frases o cuentas falsas y 1.473 frases de relleno, en 12.678 textos. En la 2.9.2, cero en 12.734 textos y 33.250 comprobaciones. También revisa las tarjetas que crea el teléfono con las 17 partidas reales (ese archivo no se sube).
- 220 textos al azar leídos a mano contra el tablero, en seis tandas de 20 a 40. Cuatro tandas encontraron 5 frases malas; cada vez se corrigió la causa en todos los textos parecidos, se agregó la regla a la prueba y se sacó una muestra nueva. La última, de 40, salió limpia. Además se leyó completo todo lo escrito a mano.
- `tools/e2e_292.py` en WebKit y Chromium.
- Pruebas anteriores que hubo que actualizar porque comparan textos o datos que cambiaron a propósito: 255, 256, 257, 258, 259, 261, 262, 270 y 290. En la 254 se corrigió una espera de la propia prueba.
- No cubre Castiga su apertura, Remontar ni "Para más adelante": se quitan en la fase 4.
