# Pruebas v2.7.2 (cómo vas)

Chromium con perfil de iPhone. 29 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Cifras | 3 damas regaladas en las primeras 12, como en el plan | **OK** |  |
| Hoy | el foco va justo bajo el plan y no queda otra regla | **OK** | ['card plan4', 'regla', 'ccbox', 'item', 'card'] |
| Cifras | un error grave cada N jugadas: últimas 8 y las 8 anteriores | **OK** | (10, 14, 'Un error grave cada10 jugadasÚltimas 8 partidas. Antes: 1 cada 14. Meta: 16Te equivocas algo más que antes. Aún puede ser casualidad: son pocas partid |
| Cifras | por tipo, ahora y antes | **OK** | [['No ves lo que él puede hacer', 7, 1], ['Dejas que te coman otra pieza', 5, 2], ['Tu pieza cae donde la comen', 3, 5], ['Le permites mate', 2, 0], ['No aprove |
| Cifras | semana a semana | **OK** | [[15, 13, 6, 12, 9], ['21/09', '28/09', '07/12', '14/12', '21/12']] |
| Cifras | medición del plan: dama, enroque antes de la 11 y error grave | **OK** | ['0 de 4', '3 de 4', '1 cada 7'] |
| Foco | es el tipo que más se repite en las últimas 8 | **OK** | {'w': '2026-12-21', 'd': '2026-12-25', 'tipo': 'amenaza'} |
| Foco | fijo durante la semana, nuevo el lunes, y puede ser 'no aprovechas' si eso domina | **OK** | ['cae', 'amenaza', True, 2, 'regalo'] |
| Foco | la tanda trae al menos 2 del foco, 2 normales y otras: no se adivina | **OK** | [[2, 2, 6], [2, 2, 6], [2, 2, 6]] |
| Tendencia | 8 contra 8, de 4 errores a 1 | **OK** | bien |
| Tendencia | de 1 a 4 | **OK** | mal |
| Tendencia | de 3 a 3 | **OK** | igual |
| Tendencia | de 3 a 2: parece, pero no lo afirma | **OK** | igual |
| Tendencia | menos de 6 partidas: dice que son pocas | **OK** |  |
| Partida nueva | suma sola a las cifras y cada error trae el dato de la dama | **OK** | {'n': [17, 5], 'q': [0, 0, 0, 0, 0], 'wk': True} |
| Partida nueva | dama regalada sí, cambio de damas no | **OK** | [1, 0] |
| Partida nueva | cuenta desde 17 (misma vara que las 16 verificadas), enseña desde 20 | **OK** | {'g': [35, 38, 31, 37, 31], 'c': [35, 38, 37], 'in': True} |
| Pantallas | se entra desde Partidas y se vuelve ahí | **OK** |  |
| Pantallas | sin desborde ni texto raro | **OK** | [] |
| Pantallas | sin partidas: lo dice, y Hoy muestra la pregunta de siempre | **OK** | Todavía no hay partidasJuega una en Chess.com y vuelve: aquí verás dónde se te v |
| Pantallas | al terminar el plan, lleva a la medición | **OK** |  |
| General | sin errores en consola | **OK** | [] |
| Avance anterior | a las partidas ya guardadas se les agrega el dato de la dama | **OK** |  |
| Paso 2.6.3 → actual | Actualizar carga la 2.10.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.6.3 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.6.3 → actual | sin errores en consola | **OK** | [] |
| Paso 2.7.1 → actual | Actualizar carga la 2.10.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.7.1 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.7.1 → actual | sin errores en consola | **OK** | [] |
