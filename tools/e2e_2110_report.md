# Pruebas v2.11.0 (quitar lo que sobra y aceptar las jugadas buenas)

WebKit y Chromium con perfil de iPhone. 136 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Lo que sobra ya no está · webkit | ninguna pantalla lo ofrece | **OK** | [] |
| Lo que sobra ya no está · webkit | Táctica tiene 6 entradas | **OK** | ['segura', 'dos', 'radar', 'motivos', 'remates', 'defiende'] |
| Lo que sobra ya no está · webkit | y los golpes de a uno | **OK** |  |
| Lo que sobra ya no está · webkit | Ajustes ya no pregunta el nivel, que no cambiaba nada | **OK** | Tus cuentas  Sirven para saber con qué color jugaste. Se guardan solo en este te |
| Lo que sobra ya no está · webkit | la app no descarga esos datos, y los archivos ya no están | **OK** | ['repertorio/londres.json', 'repertorio/eslava.json', 'repertorio/escandinava.json', 'repertorio/otras_b.json', 'radar.json', 'contar.json', 'motivos.json', 'ma |
| Lo que sobra ya no está · webkit | tampoco queda su código | **OK** | [] |
| Lo que sobra ya no está · webkit | sin errores | **OK** | [] |
| Lo que sobra ya no está · chromium | ninguna pantalla lo ofrece | **OK** | [] |
| Lo que sobra ya no está · chromium | Táctica tiene 6 entradas | **OK** | ['segura', 'dos', 'radar', 'motivos', 'remates', 'defiende'] |
| Lo que sobra ya no está · chromium | y los golpes de a uno | **OK** |  |
| Lo que sobra ya no está · chromium | Ajustes ya no pregunta el nivel, que no cambiaba nada | **OK** | Tus cuentas  Sirven para saber con qué color jugaste. Se guardan solo en este te |
| Lo que sobra ya no está · chromium | la app no descarga esos datos, y los archivos ya no están | **OK** | ['repertorio/londres.json', 'repertorio/eslava.json', 'repertorio/escandinava.json', 'repertorio/otras_b.json', 'radar.json', 'contar.json', 'motivos.json', 'ma |
| Lo que sobra ya no está · chromium | tampoco queda su código | **OK** | [] |
| Lo que sobra ya no está · chromium | sin errores | **OK** | [] |
| Lo que se juntó · webkit | Radar trae también las de contar | **OK** | {'radar': [73, 41], 'mates': [31, 6]} |
| Lo que se juntó · webkit | Mates trae en una y en dos | **OK** | {'radar': [73, 41], 'mates': [31, 6]} |
| Lo que se juntó · webkit | lo que ya habías hecho en Contar cuenta en Radar | **OK** | 80%Radar¿Qué me atacan? ¿Qué puedo comer?› |
| Lo que se juntó · webkit | Convertir se abre desde Finales | **OK** |  |
| Lo que se juntó · webkit | y al salir vuelves a Finales | **OK** |  |
| Lo que se juntó · webkit | sin errores | **OK** | [] |
| Lo que se juntó · chromium | Radar trae también las de contar | **OK** | {'radar': [75, 41], 'mates': [31, 6]} |
| Lo que se juntó · chromium | Mates trae en una y en dos | **OK** | {'radar': [75, 41], 'mates': [31, 6]} |
| Lo que se juntó · chromium | lo que ya habías hecho en Contar cuenta en Radar | **OK** | 80%Radar¿Qué me atacan? ¿Qué puedo comer?› |
| Lo que se juntó · chromium | Convertir se abre desde Finales | **OK** |  |
| Lo que se juntó · chromium | y al salir vuelves a Finales | **OK** |  |
| Lo que se juntó · chromium | sin errores | **OK** | [] |
| Tu historial · webkit | lo que hiciste en los mazos quitados sigue guardado | **OK** | {'items': [2, 1, 1, 4], 'cyc': 1, 'lin': 3, 'br': 3, 'man': 1} |
| Tu historial · webkit | también al volver a abrir | **OK** | {'items': [2, 1, 1, 4], 'cyc': 1, 'lin': 3, 'br': 3, 'man': 1} |
| Tu historial · webkit | en tus 38 errores, las jugadas que se aceptan son solo las buenas de la tabla nueva, sin tocar aciertos ni fechas | **OK** | (0, []) |
| Tu historial · webkit | y sale en la copia | **OK** |  |
| Tu historial · webkit | la partida que anotaste a mano sigue en la lista | **OK** |  Trae tu última partida En Chess.com, abre la partida y toca Compartir. Elige PGN y cópialo. Es la partida escrita en texto. Vuelve aquí y pégala.   Buscar mis  |
| Tu historial · webkit | sin errores | **OK** | [] |
| Tu historial · chromium | lo que hiciste en los mazos quitados sigue guardado | **OK** | {'items': [2, 1, 1, 4], 'cyc': 1, 'lin': 3, 'br': 3, 'man': 1} |
| Tu historial · chromium | también al volver a abrir | **OK** | {'items': [2, 1, 1, 4], 'cyc': 1, 'lin': 3, 'br': 3, 'man': 1} |
| Tu historial · chromium | en tus 38 errores, las jugadas que se aceptan son solo las buenas de la tabla nueva, sin tocar aciertos ni fechas | **OK** | (0, []) |
| Tu historial · chromium | y sale en la copia | **OK** |  |
| Tu historial · chromium | la partida que anotaste a mano sigue en la lista | **OK** | a Trae tu última partida En Chess.com, abre la partida y toca Compartir. Elige PGN y cópialo. Es la partida escrita en texto. Vuelve aquí y pégala.  Buscar mis  |
| Tu historial · chromium | sin errores | **OK** | [] |
| Las buenas nunca son fallo · webkit | todas las posiciones donde se pide mover están analizadas | **OK** | [] |
| Las buenas nunca son fallo · webkit | ninguna jugada que pierde menos de 6 cuenta como fallo {'defiende': '81 de 722', 'motivos': '66 de 923', 'remates': '522 de 1143', 'conceptos': '50 de 70', 'radar': '408 de 2566', 'plan': '482 de 1936'} | **OK** | (0, []) |
| Las buenas nunca son fallo · webkit | todo eso se juzgó sin pedir el motor del teléfono | **OK** | [] |
| Las buenas nunca son fallo · webkit | las que pierden 15 o más sí cuentan | **OK** | (0, []) |
| Las buenas nunca son fallo · webkit | el aviso dice que es buena y qué buscar | **OK** | [] |
| Las buenas nunca son fallo · webkit | sin errores | **OK** | [] |
| Las buenas nunca son fallo · chromium | todas las posiciones donde se pide mover están analizadas | **OK** | [] |
| Las buenas nunca son fallo · chromium | ninguna jugada que pierde menos de 6 cuenta como fallo {'defiende': '81 de 722', 'motivos': '66 de 923', 'remates': '522 de 1143', 'conceptos': '50 de 70', 'radar': '408 de 2566', 'plan': '482 de 1936'} | **OK** | (0, []) |
| Las buenas nunca son fallo · chromium | todo eso se juzgó sin pedir el motor del teléfono | **OK** | [] |
| Las buenas nunca son fallo · chromium | las que pierden 15 o más sí cuentan | **OK** | (0, []) |
| Las buenas nunca son fallo · chromium | el aviso dice que es buena y qué buscar | **OK** | [] |
| Las buenas nunca son fallo · chromium | sin errores | **OK** | [] |
| Otra jugada buena · webkit | Defiende: Qe5+ (pierde 3,5) ahora es correcta | **OK** | Correcto · Qe5+Contra Nxd5 sirven Qa5, Qd6, Qd8, Qd7 y los jaques Qe5+ y Qe6+: tu dama se va a una casilla donde nada la ataca.⏱ 0 s · meta 20 s |
| Otra jugada buena · webkit | Plan de juego: Qe2 «es buena, pero busca la del plan», sin gastar intento | **OK** | Su caballo dejó f6. Ataca h7.Dama y alfil de d3.Qe2 es buena, pero busca la del plan. |
| Otra jugada buena · webkit | después de dos buenas aparece «Ver la respuesta» | **OK** | (False, True) |
| Otra jugada buena · webkit | y muestra la del plan | **OK** | Era dama a h5 (Qh5)Qh5 amenaza Qxh7 mate. Motor +0,7. |
| Otra jugada buena · webkit | sin errores | **OK** | [] |
| Otra jugada buena · chromium | Defiende: Qe5+ (pierde 3,5) ahora es correcta | **OK** | Correcto · Qe5+Contra Nxd5 sirven Qa5, Qd6, Qd8, Qd7 y los jaques Qe5+ y Qe6+: tu dama se va a una casilla donde nada la ataca.⏱ 0 s · meta 20 s |
| Otra jugada buena · chromium | Plan de juego: Qe2 «es buena, pero busca la del plan», sin gastar intento | **OK** | Su caballo dejó f6. Ataca h7.Dama y alfil de d3.Qe2 es buena, pero busca la del plan. |
| Otra jugada buena · chromium | después de dos buenas aparece «Ver la respuesta» | **OK** | (False, True) |
| Otra jugada buena · chromium | y muestra la del plan | **OK** | Era dama a h5 (Qh5)Qh5 amenaza Qxh7 mate. Motor +0,7. |
| Otra jugada buena · chromium | sin errores | **OK** | [] |
| Aperturas · webkit | todas las posiciones están analizadas | **OK** | [] |
| Aperturas · webkit | ninguna de las 7253 jugadas que pierden menos de 6 cuenta como fallo (15549 probadas) | **OK** | (0, []) |
| Aperturas · webkit | las que pierden 15 o más sí, y las opciones malas también | **OK** | [] |
| Aperturas · webkit | el aviso no dice cuál era la tuya | **OK** | [] |
| Aperturas · webkit | ninguna opción «mala» de las que se muestran pierde menos de 6 | **OK** | (0, []) |
| Aperturas · webkit | sin errores en el recorrido | **OK** | [] |
| Aperturas · webkit | una buena que no es la tuya: «no es mala, pero no es la de tu repertorio», sin fallo | **OK** | ('g2g3', 'g3 no es mala, pero no es la de tu repertorio. No cuenta como fallo. Busca la tuya.', {'m': 0, 'at': 0, 'k': 'w/rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNB |
| Aperturas · webkit | 1.e4 en el Londres: dice que es excelente, no cuenta y no dice cuál es la tuya | **OK** | ('e4: También es una primera jugada excelente. No cuenta como fallo. Busca la tuya.', {'m': 0, 'at': 0, 'k': 'w/rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQ |
| Aperturas · webkit | después juegas la tuya: cuenta como acierto, pero el repaso no la aleja más | **OK** | {'box': 0, 'ok': 1, 'f': 0, 'l': 1} |
| Aperturas · webkit | en Examen tampoco cuenta como fallo: muestra la tuya y sigue | **OK** | ({'m': 0, 'ok': 1}, 'd4Es la de tu repertorio. e4 también sirve: no cuenta como fallo.') |
| Aperturas · webkit | y la partida sigue con la tuya | **OK** |  |
| Aperturas · webkit | sin errores | **OK** | [] |
| Aperturas · chromium | todas las posiciones están analizadas | **OK** | [] |
| Aperturas · chromium | ninguna de las 7253 jugadas que pierden menos de 6 cuenta como fallo (15549 probadas) | **OK** | (0, []) |
| Aperturas · chromium | las que pierden 15 o más sí, y las opciones malas también | **OK** | [] |
| Aperturas · chromium | el aviso no dice cuál era la tuya | **OK** | [] |
| Aperturas · chromium | ninguna opción «mala» de las que se muestran pierde menos de 6 | **OK** | (0, []) |
| Aperturas · chromium | sin errores en el recorrido | **OK** | [] |
| Aperturas · chromium | una buena que no es la tuya: «no es mala, pero no es la de tu repertorio», sin fallo | **OK** | ('g2g3', 'g3 no es mala, pero no es la de tu repertorio. No cuenta como fallo. Busca la tuya.', {'m': 0, 'at': 0, 'k': 'w/rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNB |
| Aperturas · chromium | 1.e4 en el Londres: dice que es excelente, no cuenta y no dice cuál es la tuya | **OK** | ('e4: También es una primera jugada excelente. No cuenta como fallo. Busca la tuya.', {'m': 0, 'at': 0, 'k': 'w/rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQ |
| Aperturas · chromium | después juegas la tuya: cuenta como acierto, pero el repaso no la aleja más | **OK** | {'box': 0, 'ok': 1, 'f': 0, 'l': 1} |
| Aperturas · chromium | en Examen tampoco cuenta como fallo: muestra la tuya y sigue | **OK** | ({'m': 0, 'ok': 1}, 'd4Es la de tu repertorio. e4 también sirve: no cuenta como fallo.') |
| Aperturas · chromium | y la partida sigue con la tuya | **OK** |  |
| Aperturas · chromium | sin errores | **OK** | [] |
| Sin opciones desde 3 aciertos · webkit | con 0 aciertos seguidos salen las 3 opciones | **OK** | (3, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11') |
| Sin opciones desde 3 aciertos · webkit | con 2 aciertos seguidos salen las 3 opciones | **OK** | (3, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11') |
| Sin opciones desde 3 aciertos · webkit | con 3 aciertos seguidos se juega en el tablero, y lo dice | **OK** | (0, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11Esta ya la sabes: ahora sin opciones.') |
| Sin opciones desde 3 aciertos · webkit | con 5 aciertos seguidos se juega en el tablero, y lo dice | **OK** | (0, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11Esta ya la sabes: ahora sin opciones.') |
| Sin opciones desde 3 aciertos · webkit | si la fallas, vuelven las opciones | **OK** | 3 |
| Sin opciones desde 3 aciertos · webkit | la pista sigue ahí | **OK** |  |
| Sin opciones desde 3 aciertos · webkit | hay botón de pista | **OK** |  |
| Sin opciones desde 3 aciertos · webkit | sin errores | **OK** | [] |
| Sin opciones desde 3 aciertos · chromium | con 0 aciertos seguidos salen las 3 opciones | **OK** | (3, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11') |
| Sin opciones desde 3 aciertos · chromium | con 2 aciertos seguidos salen las 3 opciones | **OK** | (3, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11') |
| Sin opciones desde 3 aciertos · chromium | con 3 aciertos seguidos se juega en el tablero, y lo dice | **OK** | (0, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11Esta ya la sabes: ahora sin opciones.') |
| Sin opciones desde 3 aciertos · chromium | con 5 aciertos seguidos se juega en el tablero, y lo dice | **OK** | (0, '○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 1 de 11Esta ya la sabes: ahora sin opciones.') |
| Sin opciones desde 3 aciertos · chromium | si la fallas, vuelven las opciones | **OK** | 3 |
| Sin opciones desde 3 aciertos · chromium | la pista sigue ahí | **OK** |  |
| Sin opciones desde 3 aciertos · chromium | hay botón de pista | **OK** |  |
| Sin opciones desde 3 aciertos · chromium | sin errores | **OK** | [] |
| Repaso corto · webkit | repasar 1 jugada no suma una vuelta ni un 100 % a la variante | **OK** | {'igual': True, 'fin': {'pct': 100, 'ok': 1, 'total': 1}, 'dia': 1, 'runs': [3, 3], 'h': [100, 100]} |
| Repaso corto · webkit | pero sí cuenta como práctica del día | **OK** | {'igual': True, 'fin': {'pct': 100, 'ok': 1, 'total': 1}, 'dia': 1, 'runs': [3, 3], 'h': [100, 100]} |
| Repaso corto · webkit | la variante completa sí suma | **OK** | {'igual': True, 'fin': {'pct': 100, 'ok': 1, 'total': 1}, 'dia': 1, 'runs': [3, 3], 'h': [100, 100]} |
| Repaso corto · webkit | sin errores | **OK** | [] |
| Repaso corto · chromium | repasar 1 jugada no suma una vuelta ni un 100 % a la variante | **OK** | {'igual': True, 'fin': {'pct': 100, 'ok': 1, 'total': 1}, 'dia': 1, 'runs': [3, 3], 'h': [100, 100]} |
| Repaso corto · chromium | pero sí cuenta como práctica del día | **OK** | {'igual': True, 'fin': {'pct': 100, 'ok': 1, 'total': 1}, 'dia': 1, 'runs': [3, 3], 'h': [100, 100]} |
| Repaso corto · chromium | la variante completa sí suma | **OK** | {'igual': True, 'fin': {'pct': 100, 'ok': 1, 'total': 1}, 'dia': 1, 'runs': [3, 3], 'h': [100, 100]} |
| Repaso corto · chromium | sin errores | **OK** | [] |
| Poner una posición · webkit | coronar guarda dama, no caballo | **OK** | e8=QEsta será la respuesta correcta. |
| Poner una posición · webkit | queda guardada y comprobada por el motor | **OK** | {'san': 'e8=Q', 'f': 'e7', 't': 'e8', 'id': 'my2yozq68jqn'} |
| Poner una posición · webkit | otra buena que está en la lista vale sin usar el motor | **OK** | ([2, 0], 'Correcto · Nc3Esta también es buena. La que guardaste es Bb5.⏱ 0 s') |
| Poner una posición · webkit | si no está en la lista y el motor no responde, lo dice y no cuenta | **OK** | ¿Cuál era la jugada correcta?Error de planNo pude comprobar esa jugada ahora. Prueba otra: no cuenta. |
| Poner una posición · webkit | con el motor, otra jugada que gana igual también vale | **OK** | Correcto · Kb2Esta también es buena. La que guardaste es Qe1+.⏱ 0 s |
| Poner una posición · webkit | una que regala la dama no | **OK** | ¿Cuál era la jugada correcta?Error de planNo es esa. Te queda un intento. |
| Poner una posición · webkit | sin errores | **OK** | [] |
| Poner una posición · chromium | coronar guarda dama, no caballo | **OK** | e8=QEsta será la respuesta correcta. |
| Poner una posición · chromium | queda guardada y comprobada por el motor | **OK** | {'san': 'e8=Q', 'f': 'e7', 't': 'e8', 'id': 'my2yp2we1jyq'} |
| Poner una posición · chromium | otra buena que está en la lista vale sin usar el motor | **OK** | ([2, 0], 'Correcto · Nc3Esta también es buena. La que guardaste es Bb5.⏱ 0 s') |
| Poner una posición · chromium | si no está en la lista y el motor no responde, lo dice y no cuenta | **OK** | ¿Cuál era la jugada correcta?Error de planNo pude comprobar esa jugada ahora. Prueba otra: no cuenta. |
| Poner una posición · chromium | con el motor, otra jugada que gana igual también vale | **OK** | Correcto · Kb2Esta también es buena. La que guardaste es Qe1+.⏱ 0 s |
| Poner una posición · chromium | una que regala la dama no | **OK** | ¿Cuál era la jugada correcta?Error de planNo es esa. Te queda un intento. |
| Poner una posición · chromium | sin errores | **OK** | [] |
| Tus posiciones | ninguna jugada que pierde menos de 6 está como fallo, y ninguna que pierde 8 o más como buena (3435 veredictos) | **OK** | (0, []) |
| Tamaños y colores · webkit | a 375 px no se desborda | **OK** |  |
| Tamaños y colores · webkit | a 430 px no se desborda | **OK** |  |
| Tamaños y colores · webkit | todo lo que se toca mide 44 px o más | **OK** | (0, {}) |
| Tamaños y colores · webkit | ninguna letra baja de 11 px | **OK** | (0, {}) |
| Tamaños y colores · webkit | en oscuro, el globo rojo y «Borrar todo el progreso» se leen (4,5 o más) | **OK** | {'.badge': 6.3, '#reset': 6.3} |
| Tamaños y colores · chromium | a 375 px no se desborda | **OK** |  |
| Tamaños y colores · chromium | a 430 px no se desborda | **OK** |  |
| Tamaños y colores · chromium | todo lo que se toca mide 44 px o más | **OK** | (0, {}) |
| Tamaños y colores · chromium | ninguna letra baja de 11 px | **OK** | (0, {}) |
| Tamaños y colores · chromium | en oscuro, el globo rojo y «Borrar todo el progreso» se leen (4,5 o más) | **OK** | {'.badge': 6.3, '#reset': 6.3} |
| Paso 2.10.0 → actual | Actualizar carga la 2.11.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.10.0 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.10.0 → actual | sin errores en consola | **OK** | [] |
