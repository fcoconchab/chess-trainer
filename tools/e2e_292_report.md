# Pruebas v2.9.2 (que ninguna explicación sea falsa)

WebKit y Chromium con perfil de iPhone. 93 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Mate en dos · webkit | en las 9 respuestas de los 6 problemas se aceptan todos los mates y solo ellos | **OK** | [] |
| Mate en dos · webkit | «f6f7» y después a1h1: es mate y cuenta | **OK** | Correcto · Qh1# |
| Mate en dos · webkit | «f6g6» y después a1g7: es mate y cuenta | **OK** | Correcto · Qg7# |
| Mate en dos · webkit | sin errores | **OK** | [] |
| Generador de errores · webkit | Bc4: nombra las piezas que caen | **OK** | Bc4? Bxf4 y al final pierdes un alfil por un peón. |
| Generador de errores · webkit | Nbd7: nombra las piezas que caen | **OK** | Nbd7? hxg4 y al final pierdes un alfil por un peón. |
| Generador de errores · webkit | Be3: nombra las piezas que caen | **OK** | Be3? dxe4 y al final pierdes un alfil. |
| Generador de errores · webkit | e6: nombra las piezas que caen | **OK** | e6? Bxd8 y al final pierdes la dama por un alfil. |
| Generador de errores · webkit | Qd2: sin texto, porque el peón se recupera | **OK** | None |
| Datos · webkit | 2.11.0: Como en partida ya no está, y con ella la posición con una sola jugada buena | **OK** |  |
| Datos · webkit | contra 6.g4 enseña el enroque largo y acepta e6 | **OK** | {'n': 'O-O-O', 'alt': ['e6'], 'mal': ['Nb6', 'Qxc3'], 'q': [['Ng4', 'Nc6'], ['Bc5', 'Bg4']]} |
| Datos · webkit | contra 2.Qf3, Nc6 ya no es un error | **OK** | [['Ng4', 'Nc6'], ['Bc5', 'Bg4']] |
| Datos · webkit | los planes con que termina cada variante están medidos con Stockfish y ninguno es inferior | **OK** | al día: 60 variantes, 276 reglas medidas |
| Datos · webkit | ya no recomienda Bb7 y Rb8 (regalan una pieza), ni Na5 contra el Londres con 5.Qb3, ni b5 en 2.Nc3 | **OK** | ['Peón de más. Plan: alfil a e6, c5 contra su peón de d4 y cambiar piezas: en un final el peón extra decide. No lleves el alfil a b7: su torre de b1 se lo come. |
| Datos · webkit | junto a cada plan final recuerda mirar primero qué amenaza su última jugada | **OK** | (58, 0, []) |
| Datos · webkit | la pista «busca el jaque» sale solo donde la solución es un jaque | **OK** | [['n1yeup6e', 'Busca el jaque que obliga.', True], ['n1ubk6vo', 'Busca el jaque que obliga.', True], ['n17ors1', 'Busca el jaque que obliga.', True], ['n1phvrxt |
| Datos · webkit | el Radar que se contradecía ahora nombra siempre la misma jugada (Nxh4) | **OK** | [{"kind":"square","hint":"Toca la pieza en peligro, o dime que ninguna.","none":"Ninguna, todo seguro","answer":"e4","att":["h4"],"why":"Tu peón de e4 está atac |
| Datos · webkit | sin errores | **OK** | [] |
| ¿Es segura? · webkit | la única que has hecho: la señal dice que tu caballo tapaba la diagonal | **OK** | Tu caballo de f3 tapaba la diagonal de su dama de d5 a g2. Al irse, la abriste. |
| ¿Es segura? · webkit | si el castigo es un jaque sin comer, la próxima pregunta por jaques | **OK** | {'Rival': 'Caballo a f4, jaque (Nf4+).', 'Por qué': 'Su dama ya atacaba tu caballo de g5. Nf4+ da jaque y después se lo come.', 'Señal': 'Su caballo de d5 llega |
| ¿Es segura? · webkit | si queda un defensor, no dice que quedó sin defensa | **OK** | Tu caballo de f3 cuidaba d4. Ahora ahí llegan 2 del rival y la cuida solo tu dama de d1. |
| ¿Es segura? · webkit | ninguna dice que es de tu repertorio (15 de 17 ya no lo eran) | **OK** | 0 |
| ¿Es segura? · webkit | sin errores | **OK** | [] |
| La cuenta · webkit | si la línea se corta con un cambio pendiente, no da ninguna cifra | **OK** | [True, ''] |
| La cuenta · webkit | con el cambio completo, la cifra es la final | **OK** | [False, 'Ganas 9 puntos. En total vas 5 puntos arriba.', 4] |
| La cuenta · webkit | si quien acaba de mover todavía gana algo, la cuenta sigue: no dice «pierdes alfil» cuando después lo recuperas | **OK** | {'corta': [True, ''], 'larga': [False, 1, 6, '']} |
| La cuenta · webkit | en el tablero: muestra lo que cayó y no inventa un total | **OK** | [False, 'Pierdes: nada · Él pierde: dama'] |
| La cuenta · webkit | las 2454 líneas de tus posiciones llegan hasta el final de la cuenta; las 26 que se asientan después de 10 jugadas no dan cifras | **OK** | (0, [], 26) |
| La cuenta · webkit | sin errores | **OK** | [] |
| Lo ya guardado · webkit | la tarjeta vieja cambia el relleno por lo que hace la jugada | **OK** | ['Dama come en f7 es mate.', 'Paras su mate: amenazaba dama come en f7 (Qxf7).', 'Su dama de f3 ya atacaba tu peón de f7 antes de que movieras.'] |
| Lo ya guardado · webkit | sin tocar aciertos, fechas ni jugadas | **OK** | {} |
| Lo ya guardado · webkit | el repaso vuelve a cero solo en la jugada que cambió | **OK** |  |
| Lo ya guardado · webkit | y una sola vez: al volver a abrir no se borra lo nuevo | **OK** |  |
| Lo ya guardado · webkit | si cambió la buena de una posición tuya, la tarjeta la sigue y conserva sus aciertos | **OK** | ['Ng4', 'f6', 2, 77, True] |
| Lo ya guardado · webkit | al fallarla: qué pasó, la buena con su porqué y la señal | **OK** | {'Qué pasó': 'Dama come en f7 es mate.', 'La buena': 'Caballo a f6 (Nf6). Paras su mate: amenazaba dama come en f7 (Qxf7).', 'Señal': 'Su dama de f3 ya atacaba  |
| Lo ya guardado · webkit | sin errores | **OK** | [] |
| Partidas nuevas · webkit | una posición perdida o ya ganada no se usa como «sin amenaza» | **OK** | {-700: [], -120: [[None, -120]], 0: [[None, 0]], 250: [[None, 250]], 900: []} |
| Partidas nuevas · webkit | una pareja sí | **OK** | {-120: [[None, -120]], 0: [[None, 0]], 250: [[None, 250]]} |
| Partidas nuevas · webkit | si no se puede explicar con certeza, queda en blanco | **OK** | {'que': 'Responde peón a h4 (h4). Ataca tu alfil de g3.', 'por': '', 'sen': ''} |
| Partidas nuevas · webkit | Dos preguntas: sin porqué cierto, no aparece la fila | **OK** | {} |
| Partidas nuevas · webkit | en pantalla chica, «Ver por qué» sale solo si hay algo que ver | **OK** | False |
| Partidas nuevas · webkit | sin errores | **OK** | [] |
| Respuesta regular · webkit | la señal va después de «Esa vez»: habla de la jugada de la partida, no de la que acabas de hacer | **OK** | ['La buena', 'Esa vez', 'Señal'] |
| Respuesta regular · webkit | la etiqueta no dice «sin defensa» | **OK** |  |
| Respuesta regular · webkit | sin errores | **OK** | [] |
| Mate en dos · chromium | en las 9 respuestas de los 6 problemas se aceptan todos los mates y solo ellos | **OK** | [] |
| Mate en dos · chromium | «f6f7» y después a1h1: es mate y cuenta | **OK** | Correcto · Qh1# |
| Mate en dos · chromium | «f6g6» y después a1g7: es mate y cuenta | **OK** | Correcto · Qg7# |
| Mate en dos · chromium | sin errores | **OK** | [] |
| Generador de errores · chromium | Bc4: nombra las piezas que caen | **OK** | Bc4? Bxf4 y al final pierdes un alfil por un peón. |
| Generador de errores · chromium | Nbd7: nombra las piezas que caen | **OK** | Nbd7? hxg4 y al final pierdes un alfil por un peón. |
| Generador de errores · chromium | Be3: nombra las piezas que caen | **OK** | Be3? dxe4 y al final pierdes un alfil. |
| Generador de errores · chromium | e6: nombra las piezas que caen | **OK** | e6? Bxd8 y al final pierdes la dama por un alfil. |
| Generador de errores · chromium | Qd2: sin texto, porque el peón se recupera | **OK** | None |
| Datos · chromium | 2.11.0: Como en partida ya no está, y con ella la posición con una sola jugada buena | **OK** |  |
| Datos · chromium | contra 6.g4 enseña el enroque largo y acepta e6 | **OK** | {'n': 'O-O-O', 'alt': ['e6'], 'mal': ['Nb6', 'Qxc3'], 'q': [['Ng4', 'Nc6'], ['Bc5', 'Bg4']]} |
| Datos · chromium | contra 2.Qf3, Nc6 ya no es un error | **OK** | [['Ng4', 'Nc6'], ['Bc5', 'Bg4']] |
| Datos · chromium | los planes con que termina cada variante están medidos con Stockfish y ninguno es inferior | **OK** | al día: 60 variantes, 276 reglas medidas |
| Datos · chromium | ya no recomienda Bb7 y Rb8 (regalan una pieza), ni Na5 contra el Londres con 5.Qb3, ni b5 en 2.Nc3 | **OK** | ['Peón de más. Plan: alfil a e6, c5 contra su peón de d4 y cambiar piezas: en un final el peón extra decide. No lleves el alfil a b7: su torre de b1 se lo come. |
| Datos · chromium | junto a cada plan final recuerda mirar primero qué amenaza su última jugada | **OK** | (58, 0, []) |
| Datos · chromium | la pista «busca el jaque» sale solo donde la solución es un jaque | **OK** | [['n1yeup6e', 'Busca el jaque que obliga.', True], ['n1ubk6vo', 'Busca el jaque que obliga.', True], ['n17ors1', 'Busca el jaque que obliga.', True], ['n1phvrxt |
| Datos · chromium | el Radar que se contradecía ahora nombra siempre la misma jugada (Nxh4) | **OK** | [{"kind":"square","hint":"Toca la pieza en peligro, o dime que ninguna.","none":"Ninguna, todo seguro","answer":"e4","att":["h4"],"why":"Tu peón de e4 está atac |
| Datos · chromium | sin errores | **OK** | [] |
| ¿Es segura? · chromium | la única que has hecho: la señal dice que tu caballo tapaba la diagonal | **OK** | Tu caballo de f3 tapaba la diagonal de su dama de d5 a g2. Al irse, la abriste. |
| ¿Es segura? · chromium | si el castigo es un jaque sin comer, la próxima pregunta por jaques | **OK** | {'Rival': 'Caballo a f4, jaque (Nf4+).', 'Por qué': 'Su dama ya atacaba tu caballo de g5. Nf4+ da jaque y después se lo come.', 'Señal': 'Su caballo de d5 llega |
| ¿Es segura? · chromium | si queda un defensor, no dice que quedó sin defensa | **OK** | Tu caballo de f3 cuidaba d4. Ahora ahí llegan 2 del rival y la cuida solo tu dama de d1. |
| ¿Es segura? · chromium | ninguna dice que es de tu repertorio (15 de 17 ya no lo eran) | **OK** | 0 |
| ¿Es segura? · chromium | sin errores | **OK** | [] |
| La cuenta · chromium | si la línea se corta con un cambio pendiente, no da ninguna cifra | **OK** | [True, ''] |
| La cuenta · chromium | con el cambio completo, la cifra es la final | **OK** | [False, 'Ganas 9 puntos. En total vas 5 puntos arriba.', 4] |
| La cuenta · chromium | si quien acaba de mover todavía gana algo, la cuenta sigue: no dice «pierdes alfil» cuando después lo recuperas | **OK** | {'corta': [True, ''], 'larga': [False, 1, 6, '']} |
| La cuenta · chromium | en el tablero: muestra lo que cayó y no inventa un total | **OK** | [False, 'Pierdes: nada · Él pierde: dama'] |
| La cuenta · chromium | las 2454 líneas de tus posiciones llegan hasta el final de la cuenta; las 26 que se asientan después de 10 jugadas no dan cifras | **OK** | (0, [], 26) |
| La cuenta · chromium | sin errores | **OK** | [] |
| Lo ya guardado · chromium | la tarjeta vieja cambia el relleno por lo que hace la jugada | **OK** | ['Dama come en f7 es mate.', 'Paras su mate: amenazaba dama come en f7 (Qxf7).', 'Su dama de f3 ya atacaba tu peón de f7 antes de que movieras.'] |
| Lo ya guardado · chromium | sin tocar aciertos, fechas ni jugadas | **OK** | {} |
| Lo ya guardado · chromium | el repaso vuelve a cero solo en la jugada que cambió | **OK** |  |
| Lo ya guardado · chromium | y una sola vez: al volver a abrir no se borra lo nuevo | **OK** |  |
| Lo ya guardado · chromium | si cambió la buena de una posición tuya, la tarjeta la sigue y conserva sus aciertos | **OK** | ['Ng4', 'f6', 2, 77, True] |
| Lo ya guardado · chromium | al fallarla: qué pasó, la buena con su porqué y la señal | **OK** | {'Qué pasó': 'Dama come en f7 es mate.', 'La buena': 'Caballo a f6 (Nf6). Paras su mate: amenazaba dama come en f7 (Qxf7).', 'Señal': 'Su dama de f3 ya atacaba  |
| Lo ya guardado · chromium | sin errores | **OK** | [] |
| Partidas nuevas · chromium | una posición perdida o ya ganada no se usa como «sin amenaza» | **OK** | {-700: [], -120: [[None, -120]], 0: [[None, 0]], 250: [[None, 250]], 900: []} |
| Partidas nuevas · chromium | una pareja sí | **OK** | {-120: [[None, -120]], 0: [[None, 0]], 250: [[None, 250]]} |
| Partidas nuevas · chromium | si no se puede explicar con certeza, queda en blanco | **OK** | {'que': 'Responde peón a h4 (h4). Ataca tu alfil de g3.', 'por': '', 'sen': ''} |
| Partidas nuevas · chromium | Dos preguntas: sin porqué cierto, no aparece la fila | **OK** | {} |
| Partidas nuevas · chromium | en pantalla chica, «Ver por qué» sale solo si hay algo que ver | **OK** | False |
| Partidas nuevas · chromium | sin errores | **OK** | [] |
| Respuesta regular · chromium | la señal va después de «Esa vez»: habla de la jugada de la partida, no de la que acabas de hacer | **OK** | ['La buena', 'Esa vez', 'Señal'] |
| Respuesta regular · chromium | la etiqueta no dice «sin defensa» | **OK** |  |
| Respuesta regular · chromium | sin errores | **OK** | [] |
| Paso 2.9.1 → actual | Actualizar carga la 2.11.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.9.1 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.9.1 → actual | sin errores en consola | **OK** | [] |
