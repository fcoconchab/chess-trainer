# Pruebas v2.7.1 (vuelves a jugar el momento)

Chromium con perfil de iPhone. 31 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | 38 errores, 4 mates del Taller y 15 posiciones normales | **OK** | (38, 4, 15) |
| Datos | en las normales, lo que jugó en la partida está entre las buenas | **OK** | [] |
| Datos | los 4 mates son mate y lo que jugó no lo era | **OK** | [] |
| Datos | Stockfish completo coincide con la tabla en 268 jugadas | **OK** | [] |
| A ciegas | tanda de 6: 4 con error y 2 normales | **OK** | [True, True, False, False, True, True] |
| A ciegas | la pregunta es idéntica en las dos clases | **OK** |  |
| A ciegas | antes de responder nada delata la jugada, la buena ni el error | **OK** | [] |
| A ciegas | el orden cambia: no se aprende dónde van las normales | **OK** | ['010111', '011011', '011101', '011110'] |
| A ciegas | resultado: 6 de 6 y barra de resueltas | **OK** |  |
| Respuesta | repetir tu jugada en las 42: castigo en el tablero, qué pasó, la buena, la señal y tu tiempo real | **OK** | [] |
| Respuesta | cada clase de jugada recibe el veredicto de la tabla (153 jugadas) | **OK** | [] |
| Respuesta | ninguna explicación pasa de 460 letras | **OK** | [] |
| Respuesta | Repetir deja jugar la buena y no cambia tu avance | **OK** |  |
| Respuesta | la que fallaste vuelve mañana y sale en el resultado | **OK** |  |
| Tres aciertos | mismo día no suma; 1 día, 3 días y resuelta; fallar no borra lo ganado | **OK** | [[1, False, 0.2, False], [1, False, 0.2, False], True, [2, False, 2.2, False], [2, False, 0.2, False], [3, True, 104145851.6, False], False] |
| Tres aciertos | resuelta no vuelve a salir y se cuenta | **OK** | {'out': [[1, False, 0.2, False], [1, False, 0.2, False], True, [2, False, 2.2, False], [2, False, 0.2, False], [3, True, 104145851.6, False], False], 'done': 1, |
| Partida nueva | deja 1 o 2 posiciones normales donde jugó bien | **OK** | [(35, 'd4', ['d2d4', 'd1e2', 'd2d3', 'd1g4'])] |
| Partida nueva | una jugada mala que no está guardada: la juzga el motor y muestra el castigo | **OK** | ('b5a6', 'Ahí se te vaQué pasóSu peón de b7 se come tu alfil.La buenaPeón a d4 (d4). Es la mejor, según el motor.SeñalSu peón de b7 cubre a6.rival⏱ 5 sEn la par |
| Partida nueva | una buena que no está guardada también se acepta | **OK** | b1a3 |
| Partida nueva | motor caído: lo dice, deja probar otra y no cuenta | **OK** | Te toca. ¿Qué juegas?Es una posición de tu partida. Tómate tu tiempo.No pude comprobar esa jugada ahora. Prueba otra: no cuenta. |
| Partida nueva | salir mientras responde no rompe la pantalla | **OK** |  |
| General | sin errores en consola | **OK** | [] |
| Pantallas | sin desborde ni botones cortados; en iPhone normal Siguiente queda a la vista | **OK** | [] |
| Avance de la 2.7.0 | 2 aciertos siguen siendo 2, con 3 queda resuelta y llegan los 4 mates | **OK** | [['cc184227384064:15', 2, 0, 2], ['cc184227384064:17', 3, 1, 2], ['cc184522493316:94', 0, 0, 0], ['cc184528118990:55', 0, 0, 0], ['cc184528118990:57', 0, 0, 0], |
| Avance de la 2.7.0 | abrir de nuevo no agrega nada | **OK** |  |
| Paso 2.6.3 → actual | Actualizar carga la 2.7.2 con todo el progreso idéntico | **OK** |  |
| Paso 2.6.3 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.6.3 → actual | sin errores en consola | **OK** | [] |
| Paso 2.7.0 → actual | Actualizar carga la 2.7.2 con todo el progreso idéntico | **OK** |  |
| Paso 2.7.0 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.7.0 → actual | sin errores en consola | **OK** | [] |
