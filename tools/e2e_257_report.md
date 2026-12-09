# Pruebas de extremo a extremo v2.5.7 (ramas principales y planes de medio juego)

Chrome con perfil de iPhone. 28 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | respecto de la 2.5.6 solo cambian los 4 archivos esperados | **OK** | ['repertorio/londres.json', 'repertorio/escandinava.json', 'plan.json', 'plan_meta.json'] |
| Datos | tools/contenido_257.py (y lo posterior) sobre la 2.5.6 reproduce exactamente data/ | **OK** |  |
| Aperturas | lon_main: termina en tu O-O y al final ofrece el plan (El ataque e4-e5) | **OK** | ({'last': 'O-O', 'user': True}, 'El ataque empezó. ¿Cómo sigue?Tu peón de e5 es una cuña clavada en su campo: le quita la casilla f6 a su caballo, que es el que |
| Aperturas | lon_qb6: termina en tu O-O y al final ofrece el plan (El ataque e4-e5) | **OK** | ({'last': 'O-O', 'user': True}, 'El ataque empezó. ¿Cómo sigue?Tu peón de e5 es una cuña clavada en su campo: le quita la casilla f6 a su caballo, que es el que |
| Aperturas | lon_2c5: termina en tu O-O y al final ofrece el plan (El ataque e4-e5) | **OK** | ({'last': 'O-O', 'user': True}, 'El ataque empezó. ¿Cómo sigue?Tu peón de e5 es una cuña clavada en su campo: le quita la casilla f6 a su caballo, que es el que |
| Aperturas | sc_8ne4: termina en tu Nh5 y al final ofrece el plan (Torre a d8) | **OK** | ({'last': 'Nh5', 'user': True}, 'Terminó la apertura. ¿Y ahora?Tus peones c6 y e6 forman una casa firme.–Escandinava: Torre a d8 y la ruptura c5Historia, reglas |
| Aperturas | sc_8nd5: termina en tu Qxf6 y al final ofrece el plan (Torre a d8) | **OK** | ({'last': 'Qxf6', 'user': True}, 'Terminó la apertura. ¿Y ahora?Tus peones c6 y e6 forman una casa firme.–Escandinava: Torre a d8 y la ruptura c5Historia, regla |
| Aperturas | sc_nf3: termina en tu O-O y al final ofrece el plan (Torre a d8) | **OK** | ({'last': 'O-O', 'user': True}, 'Terminó la apertura. ¿Y ahora?Tus peones c6 y e6 forman una casa firme.–Escandinava: Torre a d8 y la ruptura c5Historia, reglas |
| Aperturas | lon_main: al jugar Qg4 sale el texto corregido | **OK** | e6 El negro refuerza d5 y abre su alfil de f8.Apertura · ○ enroque ○ menores ○ torresTe toca. Jugada 4 · 4/11Qg4 no es. Qg4? Nxg4: su caballo de f6 te come la d |
| Aperturas | sc_nf3: al jugar g6 sale el texto corregido | **OK** | O-O Enroca.Apertura · ○ enroque ○ menores ○ torresTe toca. Jugada 11 · 11/12g6 no es. g6? d5: tu peón de g7 ya no defiende tu caballo de f6 y, al abrirse la dia |
| Aperturas | sc_bd2c6: al jugar b5 sale el texto corregido | **OK** | Bc4 Desarrolla el alfil apuntando a f7.Apertura · ○ enroque ○ menores ○ torresTe toca. Jugada 6 · 6/7b5 no es. b5? Nxb5: su caballo come el peón y destapa su al |
| Aperturas | sc_8nd5: al jugar cxd5 sale el texto corregido | **OK** | Nd5 Su caballo salta a d5 y destapa su alfil de d2 contra tu dama.Apertura · ○ enroque ○ menores ○ torresTe toca. Jugada 8 · 8/9cxd5 no es. cxd5? Bxa5: su alfil |
| Aperturas | sc_8ne4: al jugar Nxe4 sale el texto corregido | **OK** | Ne4 Su caballo ataca tu caballo de f6 y destapa su alfil de d2 contra tu dama.Apertura · ○ enroque ○ menores ○ torresTe toca. Jugada 8 · 8/10Nxe4 no es. Nxe4? B |
| Planes | Londres: El ataque e4-e5, 8 reglas, fases historia, ejecuta, castiga y plan B | **OK** | {'h': 'El ataque e4-e5', 'rules': 8, 'ph': ['historia:1 lección', 'ejecuta:5 posiciones', 'castiga:3 posiciones', 'planb:15 posiciones'], 'mini': 16} |
| Planes | la ronda mixta del Londres no mezcla el plan B ni la historia | **OK** | ['ejecuta', 'ejecuta', 'ejecuta', 'ejecuta', 'ejecuta', 'castiga', 'castiga', 'castiga'] |
| Planes | Escandinava: plan nuevo con negras y 4 fases | **OK** | {'h': 'Torre a d8 y la ruptura c5', 'ph': ['historia', 'momento', 'ejecuta', 'castiga'], 'color': 'Plan de medio juego · con negras'} |
| Planes | Aperturas lista los 3 planes | **OK** | ['londres', 'eslava', 'escandinava'] |
| Planes | la ficha de la Escandinava enlaza su plan | **OK** | ['escandinava'] |
| Planes | pl_l2_hist: la historia se juega entera y limpia (3 preguntas) | **OK** | ({'ok': 1, 'total': 1, 'pct': 100}, 3) |
| Planes | pl_s_hist: la historia se juega entera y limpia (2 preguntas) | **OK** | ({'ok': 1, 'total': 1, 'pct': 100}, 2) |
| Planes | captura al paso (exf6): correcta y el peón de f5 desaparece | **OK** | {'h': 'Correcto · exf6', 'f5': None, 'f6': 'wP'} |
| Planes | Castiga: dxe5 también recupera la pieza | **OK** | Correcto · dxe5 |
| General | recorre pantallas, fichas, planes y una sesión sin errores | **OK** | [] |
| General | sin errores en consola en las pruebas de interfaz | **OK** | [] |
| Paso 2.5.6 → actual | con la 2.5.6 abierta aparece Hay una versión nueva | **OK** | ('2.5.6', 'Hay una versión nueva de la app.Actualizar') |
| Paso 2.5.6 → actual | Actualizar carga la 2.5.8 con su caché, los planes nuevos y el progreso intacto | **OK** | {'v': '2.5.8', 'caches': ['ajedrez-v2.5.8'], 'plans': ['londres', 'eslava', 'escandinava'], 'title': 'El ataque e4-e5', 'item': {'n': 2, 'ok': 2, 'f': 0, 'last' |
| Paso 2.5.6 → actual | sin conexión abre la 2.5.8 y el plan de la Escandinava | **OK** |  |
| Paso 2.5.6 → actual | sin errores en consola | **OK** | [] |
