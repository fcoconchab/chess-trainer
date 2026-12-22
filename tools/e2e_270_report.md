# Pruebas v2.7.0 (tus partidas llegan solas)

Chromium con perfil de iPhone. 41 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | momentos_270.py --check reproduce data/ | **OK** | data/momentos.json y data/partidas.json coinciden (38 momentos, 16 partidas) |
| Datos | 38 errores con todas sus jugadas clasificadas, líneas legales y textos | **OK** | [] |
| Datos | 16 partidas, 465 jugadas, 40 errores graves confirmados a profundidad 24 | **OK** |  |
| Datos | sin nombres de rivales en el repositorio | **OK** |  |
| Primer día | 38 momentos y 16 partidas; se ofrecen de a 6, no 38 | **OK** | {'c': 38, 'g': 16, 'due': 38, 'un': 0, 'badge': '6', 'mom': 'Resolver 6'} |
| Primer día | todas las respuestas aceptadas son legales y ninguna es tu error | **OK** | [] |
| Lectura | la primera vez pide el mes anterior y el actual, uno a la vez | **OK** | ['2026/11', '2026/12'] |
| Primer día | al volver a abrir no se duplica nada | **OK** | {'c': 38, 'g': 16} |
| Lectura | no vuelve a preguntar antes de 10 minutos | **OK** | ['2026/11', '2026/12'] |
| Resolver | la pregunta va en palabras | **OK** | ¿Cuál era la jugada correcta?En la partida jugaste Alfil come en f7, jaque. |
| Resolver | acierto: qué pasó, la buena y la señal, con flecha | **OK** | {'dt': ['Jugaste', 'Qué pasó', 'La buena', 'Señal'], 'g': 1, 'see': 'Ver qué pasaba con la tuya', 'ne': False} |
| Resolver | Ver qué pasaba con la tuya juega tu jugada y el castigo | **OK** |  |
| Resolver | acertada vuelve otro día | **OK** |  |
| Partida nueva | mientras trabaja muestra el avance | **OK** |  |
| Lectura | después pide solo el mes en curso | **OK** | ['2026/12'] |
| Partida nueva | se guarda con rival, reloj 600 = 10+0, enroque y Elo; blitz y variantes quedan fuera | **OK** | {'opp': 'RivalUno', 'tc': '10+0', 'n': 18, 'castle': 4, 'elo': 400, 'total': 17} |
| Partida nueva | el motor del teléfono encuentra los errores graves | **OK** | [11, 15, 19, 23, 27] |
| Partida nueva | como máximo 3 momentos, los de mayor pérdida | **OK** | [(11, 35), (15, 38), (23, 37)] |
| Partida nueva | cada momento con tiempo real, tipo y explicación | **OK** | {'ply': 11, 'loss': 35, 'secs': 7, 'san': 'd4', 'played': 'Nd4', 'tipo': 'cae', 'que': 'Su peón de c5 se come tu caballo.', 'por': 'Es la mejor, según el motor. |
| Partida nueva | lo que enseña el teléfono coincide con Stockfish completo a profundidad 20 | **OK** | [] |
| Partida nueva | la partida del plan se marca sola | **OK** |  |
| Partida nueva | Hoy anuncia la partida y cuántos momentos hay | **OK** | Llegó tu partidaGanaste contra RivalUno con blancas3 momentos para mirar.Mirar, 6 min17 partidas leídas · reciénBuscar ahora |
| Partida nueva | leerla otra vez no la duplica | **OK** |  |
| Partida nueva | pegarla a mano tampoco la duplica | **OK** |  |
| Revisar | tres momentos en orden y resultado | **OK** |  |
| Revisar | la frase queda guardada y Hoy vuelve a tus momentos | **OK** |  |
| Fallas | sin respuesta: lo dice y ofrece pegar la partida | **OK** | No pude leer Chess.com. Puede ser la conexión o que el teléfono lo bloquee.ReintentarPegar la partida |
| Fallas | Pegar la partida abre el recuadro | **OK** |  |
| Fallas | límite (403): espera una hora sin insistir | **OK** | Chess.com pidió esperar una hora. Después sigo solo.Pegar la partida |
| Fallas | motor caído: avisa y no guarda una partida sin revisar | **OK** | Llegó una partida, pero el motor no pudo revisarla. Lo intento otra vez la próxima.ReintentarPegar la partida |
| Fallas | en ninguna falla se pierde nada | **OK** |  |
| Fallas | la próxima vez la toma: ganada con negras | **OK** | {'r': 'g', 'c': 'b', 'gr': 1} |
| General | sin errores en consola | **OK** | [] |
| Sin duplicar | tu tarjeta de la misma posición queda como estaba (37 nuevas + la tuya) | **OK** | (38, 3) |
| Sin duplicar | una partida pegada antes se reconoce y se completa, no se repite | **OK** | [['Alguien', 2]] |
| Paso 2.6.3 → actual | Actualizar carga la 2.7.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.6.3 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.6.3 → actual | sin errores en consola | **OK** | [] |
| Paso 2.6.4 → actual | Actualizar carga la 2.7.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.6.4 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.6.4 → actual | sin errores en consola | **OK** | [] |
