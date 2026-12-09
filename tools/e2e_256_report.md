# Pruebas de extremo a extremo v2.5.6 (jugabilidad de mazos y plan)

Chrome con perfil de iPhone. 50 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Código y datos | runner sin envoltorios: cada función definida una vez y nunca reasignada | **OK** | ([], ['SCREENS.drill'], {'finishStep': 1, 'drillStep': 1, 'advance': 1, 'judgeSquare': 1, 'judgeMove': 1}) |
| Código y datos | sin temporizadores fijos de 1,4 / 1,8 / 1,2 s en el runner | **OK** |  |
| Código y datos | datos: fuera de radar.json (y de lo que cambia la 2.5.7) todo idéntico a la 2.5.5 | **OK** | [] |
| Código y datos | radar.json: solo cambia la pregunta 2 (kind take, consigna, takeAlso, takeLose) | **OK** |  |
| Código y datos | radar.json: take legal y captura en answer; takeAlso/takeLose legales, misma pieza, con explicación | **OK** | (44, 3, 8, []) |
| Avance | acierto limpio en ejercicio nuevo: la explicación sigue a los 2,6 s | **OK** | {'pos': 0, 'step': 0, 'answered': True, 'attempts': 0, 'panel': 'panel good tap', 'fb': None, 'next': True, 'opts': 0, 'point': False, 'ptag': False} |
| Avance | Siguiente justo bajo la explicación (sin opciones encima) y a la vista | **OK** | {'gap': 20, 'opts': 0, 'bottom': 628, 'h': 844} |
| Avance | tocar la explicación avanza | **OK** |  |
| Avance | última pregunta de la posición: tampoco se va sola | **OK** | {'pos': 0, 'step': 1, 'answered': True, 'attempts': 0, 'panel': 'panel good tap', 'fb': None, 'next': True, 'opts': 0, 'point': False, 'ptag': False} |
| Avance | Enter avanza | **OK** |  |
| Avance | posición limpia: suma 1 a los aciertos limpios seguidos | **OK** | {'n': 1, 'ok': 1, 'f': 0, 'last': 1796857889416, 'cs': 1, 't': 2874, 'tl': 2874} |
| Avance | consolidado y limpio: avanza solo (pregunta 1 y 2) | **OK** | 3.3 s |
| Avance | consolidado pero fallado: no avanza solo | **OK** | {'pos': 0, 'step': 0, 'answered': True, 'attempts': 1, 'panel': 'panel bad tap', 'fb': None, 'next': True, 'opts': 0, 'point': False, 'ptag': False} |
| Avance | y la pregunta 2 bien tampoco avanza sola (la posición ya no es limpia) | **OK** | {'pos': 0, 'step': 1, 'answered': True, 'attempts': 0, 'panel': 'panel good tap', 'fb': None, 'next': True, 'opts': 0, 'point': False, 'ptag': False} |
| Avance | pregunta 1 fallada y 2 bien: la posición cuenta como fallada y reinicia los seguidos | **OK** | ({'ok': 0, 'total': 1, 'pct': 0}, {'n': 4, 'ok': 3, 'f': 1, 'last': 1796857898276, 'cs': 0, 't': 2781, 'tl': 2781}) |
| Avance | Plan: tras acertar, la explicación sigue y el rival no ha respondido (2,6 s) | **OK** | Correcto · Qxh7+Qxh7+: la dama entra protegida por el alfil de d3. |
| Avance | Plan: al seguir, el rival responde (Kf8) y llega la pregunta siguiente | **OK** |  |
| Avance | Sesión: la última explicación de una parte espera (no pasa a la siguiente parte sola) | **OK** |  |
| Avance | y Siguiente pasa a la parte siguiente | **OK** |  |
| Radar 2 | pregunta 2 es jugada: sin aviso de señalar ni borde ámbar | **OK** | {'pos': 0, 'step': 1, 'answered': False, 'attempts': 0, 'panel': 'panel', 'fb': '', 'next': False, 'opts': 1, 'point': False, 'ptag': False} |
| Radar 2 | tocar la pieza rival primero: solo aviso, no gasta intento | **OK** | {'pos': 0, 'step': 1, 'answered': False, 'attempts': 0, 'panel': 'panel', 'fb': 'Para comer, toca tu pieza y después la que te comes (o arrástrala).', 'next': F |
| Radar 2 | jugada que no come: aviso, no gasta intento | **OK** | {'pos': 0, 'step': 1, 'answered': False, 'attempts': 0, 'panel': 'panel', 'fb': 'La pregunta es qué te comes: juega una captura o toca "Nada gratis".', 'next':  |
| Radar 2 | take con dos toques (f3 → g5): correcto y el caballo queda en g5 | **OK** | Correcto · Nxg5 |
| Radar 2 | take arrastrando la pieza (Nxh4) | **OK** | Correcto · Nxh4 |
| Radar 2 | otra captura de la misma pieza que también gana (Nxf7): correcta, con la mejor según el motor | **OK** | Correcto · Nxf7Nxf7 también gana. La mejor según el motor es Bxf7+. Su peón de f7 está mal defendido: con Bxf7+ ganas ma |
| Radar 2 | captura de la misma pieza que pierde (Qxd5): explicación propia y un intento menos | **OK** | Qxd5 no: cxd5 te come la dama. Gratis es con el peón: exd5. Te queda un intento. |
| Radar 2 | tras el intento fallido la pregunta sigue a la vista | **OK** | ¿Puedes comerte algo gratis (pieza o peón)?Juega la captura en el tablero, o dime que nada. |
| Radar 2 | segundo fallo: muestra la correcta jugada (exd5) con las dos explicaciones | **OK** | Era exd5Nxd5 no: cxd5 te recaptura el caballo y solo cambias caballo por caballo. Gratis es con el peón: exd5. Su caballo de d5 está mal def |
| Radar 2 | sin nada gratis: el botón Nada gratis es la correcta | **OK** |  |
| Radar 2 | con algo gratis, Nada gratis gasta un intento y deja seguir | **OK** | {'pos': 0, 'step': 1, 'answered': False, 'attempts': 1, 'panel': 'panel bad', 'fb': 'Sí hay algo gratis. Te queda un intento.', 'next': False, 'opts': 1, 'point |
| Señalar | Radar 1: aviso Señala, no muevas y borde ámbar | **OK** | ('rgb(224, 174, 51)', 'rgb(224, 174, 51)') |
| Señalar | Radar 1: tocar una pieza rival o una casilla vacía no gasta intento | **OK** | ('Señala una pieza tuya: la respuesta no puede estar ahí.', 'Señala una pieza tuya: la respuesta no puede estar ahí.') |
| Señalar | Radar 1: arrastrar no gasta intento ni mueve | **OK** | Aquí no se mueve: toca la casilla para señalarla. |
| Señalar | Radar 1: una pieza tuya equivocada sí gasta intento | **OK** | {'pos': 0, 'step': 0, 'answered': True, 'attempts': 1, 'panel': 'panel bad tap', 'fb': None, 'next': True, 'opts': 0, 'point': False, 'ptag': False} |
| Señalar | ¿Es segura? paso 2: modo señalar visible y casilla vacía no gasta intento | **OK** | ({'pos': 0, 'step': 0, 'answered': False, 'attempts': 0, 'panel': 'panel', 'fb': '', 'next': False, 'opts': 0, 'point': True, 'ptag': True}, 'Esa casilla está v |
| Señalar | Escaneo: en capturas, tocar una pieza tuya no se marca (aviso); una rival sí | **OK** | ([], ['c3'], 'Señala una pieza del rival: la respuesta no puede estar ahí.') |
| Señalar | Mis errores sin jugada: señalar visible; tocar una pieza rival no gasta intento | **OK** | Señala una pieza tuya: la respuesta no puede estar ahí. |
| Señalar | Plan (historia del Londres): pregunta de señalar con aviso; pieza tuya no gasta intento; h7 correcta | **OK** | (True, 'Ahí hay una pieza tuya: la respuesta está en otra casilla.', 'Correcto · h7') |
| Tablero chico | letras a-h y números 1-8 (blancas abajo) | **OK** | {'w': 'abcdefgh', 'wr': '87654321', 'b': 'hgfedcba', 'br': '12345678'} |
| Tablero chico | con negras abajo se invierten (h-a, 1-8) | **OK** | {'w': 'abcdefgh', 'wr': '87654321', 'b': 'hgfedcba', 'br': '12345678'} |
| Tablero chico | pantalla del plan del Londres: 16 coordenadas visibles en el tablero chico | **OK** | {'n': 16, 'vis': '0.75', 'fs': '8px'} |
| Pantalla chica | iPhone SE: tras responder, Siguiente a la vista sin scroll | **OK** | {'bottom': 613, 'h': 667, 'scroll': 0} |
| General | recorre pantallas, fichas, planes y una sesión sin errores | **OK** | [] |
| General | sin errores en consola en todas las pruebas de interfaz | **OK** | [] |
| Paso 2.5.5 → actual | con la 2.5.5 abierta aparece Hay una versión nueva | **OK** | ('2.5.5', 'Hay una versión nueva de la app.Actualizar') |
| Paso 2.5.5 → actual | Actualizar carga la 2.5.7, sin aviso y solo con su caché | **OK** | {'v': '2.5.7', 'on': False, 'caches': ['ajedrez-v2.5.7'], 'kind': 'take', 'item': {'n': 2, 'ok': 2, 'f': 0, 'last': 1}, 'day': {'n': 9, 'ok': 7}} |
| Paso 2.5.5 → actual | con los datos nuevos (Radar 2 como jugada) y el progreso intacto | **OK** | {'v': '2.5.7', 'on': False, 'caches': ['ajedrez-v2.5.7'], 'kind': 'take', 'item': {'n': 2, 'ok': 2, 'f': 0, 'last': 1}, 'day': {'n': 9, 'ok': 7}} |
| Paso 2.5.5 → actual | tras actualizar, Radar se juega y el contador de seguidos parte desde el progreso viejo | **OK** | ('Correcto · Nxg5', {'n': 3, 'ok': 3, 'f': 0, 'last': 1796857931374, 'cs': 1, 't': 261, 'tl': 261}) |
| Paso 2.5.5 → actual | sin conexión abre la 2.5.7 | **OK** |  |
| Paso 2.5.5 → actual | sin errores en consola | **OK** | [] |
