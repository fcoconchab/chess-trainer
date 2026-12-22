# Pruebas de extremo a extremo v2.6.0 (el castigo en el tablero, Hoy con el plan, aspecto del Taller)

Chrome con perfil de iPhone. 26 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | respecto de la 2.5.9 no cambia nada en data/ (salvo lo de versiones posteriores) | **OK** | ['data/mas-adelante/carokann.json', 'data/mas-adelante/carokann_w.json', 'data/mas-adelante/escandinava_w.json', 'data/mas-adelante/espanola.json', 'data/mas-ad |
| Enseñanza | 72 de ¿Es segura? y 152 pasos de Radar con panel completo y flechas válidas | **OK** | [] |
| Enseñanza | cada posición que regala algo tiene 'Ver cómo sigue' legal | **OK** | (33, 33) |
| ¿Es segura? | regala la dama: panel Rival · Por qué · Señal · La próxima, flecha roja de Bxg4 y amarilla de tu Qg4 | **OK** | {'dts': ['Rival', 'Por qué', 'Señal', 'La próxima'], 'sen': 'Su alfil de c8 ya llegaba a g4 por la diagonal, que estaba libre.', 'r': 1, 'y': 1, 'see': True, 'n |
| ¿Es segura? | Ver cómo sigue juega Qg4 y Bxg4 en el tablero | **OK** |  |
| ¿Es segura? | Siguiente sigue funcionando (resultado del mazo) | **OK** |  |
| ¿Es segura? | segura: dice quién ataca y quién defiende, con flechas verdes y rojas (sin 'Ver cómo sigue') | **OK** | {'why': 'Lo ataca su alfil de f4, pero lo defienden tu torre de e8 y tu caballo de c6: si come, recuperas. Es tu jugada de repertorio.', 'g': 2, 'r': 1, 'see':  |
| Radar | pieza en peligro: flecha roja de quien ataca y la cuenta atacantes/defensores | **OK** | {'sen': 'Cuenta en e4: 1 atacante y 0 defensores.', 'r': 1} |
| Radar | al pasar a la pregunta siguiente se borran las flechas | **OK** |  |
| Aperturas | error Bg4: flechas de tu jugada y de Qxg4, con 'Ver el castigo' y sin 'Bg4 no es.' repetido | **OK** | {'a': 2, 'btn': True, 'fb': 'Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. Ver el castigo'} |
| Aperturas | Ver el castigo juega Bg4 y Qxg4 y vuelve a la posición | **OK** |  |
| Aperturas | después, la jugada correcta (dxe4) se acepta | **OK** |  |
| Hoy | la tarjeta del plan va primero: semana y día, ¿Es segura? y 2 casillas para después | **OK** | {'first': True, 'k': 'Tu plan · semana 1 de 4 · día 1 de 5', 't': '¿Es segura?', 'chk': 2} |
| Hoy | Empezar abre ¿Es segura? con 10 posiciones | **OK** | {'k': 'segura', 'n': 10, 'p4': True} |
| Hoy | al terminar: hecho hoy, una barra de 80% y 12 s por posición | **OK** | {'done': 'Hecho hoy ✓', 'bars': 1, 'cap': 'Acierto por sesión (las últimas 1). Última: 12 s por posición; la meta es 15 s.', 'app': True} |
| Hoy | la casilla de la partida queda marcada al recargar | **OK** |  |
| Pantalla chica | iPhone SE: se ve la Señal y Siguiente sin scroll; 'Ver por qué' abre el resto | **OK** | {'bottom': 620, 'h': 667, 'dts': ['Señal'], 'more': True} |
| Pantalla chica | Ver por qué muestra Rival, Por qué, Señal y La próxima | **OK** |  |
| General | recorre pantallas, fichas, planes y una sesión sin errores | **OK** | [] |
| General | sin errores en consola | **OK** | [] |
| Oscuro | tarjeta del plan legible (texto 4,5:1, botón 4,5:1) | **OK** | 12.5 · 10.0 |
| Oscuro | sin errores en consola | **OK** | [] |
| Paso 2.5.9 → actual | con la 2.5.9 abierta aparece Hay una versión nueva | **OK** | 2.5.9 |
| Paso 2.5.9 → actual | Actualizar carga la 2.6.3 con la tarjeta del plan y el progreso intacto | **OK** | {'v': '2.6.3', 'caches': ['ajedrez-v2.6.3'], 'plan': True, 's': {'n': 4, 'ok': 3, 'f': 1, 'last': 1, 'cs': 2}, 'r': {'n': 5, 'ok': 5, 'f': 0, 'last': 1, 'cs': 3 |
| Paso 2.5.9 → actual | sin conexión: ¿Es segura? muestra el panel y las flechas | **OK** |  |
| Paso 2.5.9 → actual | sin errores en consola | **OK** | [] |
