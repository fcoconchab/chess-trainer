# Pruebas de extremo a extremo v2.5.9 (rama 2.Qf3 de la Escandinava)

Chrome con perfil de iPhone. 15 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | rama_259.py --check: data/ tiene la rama tal cual | **OK** | rama_259 --check: OK |
| Datos | respecto de la 2.5.8 solo cambia data/repertorio/escandinava.json (más lo de versiones posteriores) | **OK** | ['data/amenazas.json', 'data/castiga.json', 'data/conceptos.json', 'data/convertir.json', 'data/defend.json', 'data/escaneo.json', 'data/indice.json', 'data/lin |
| Datos | las demás ramas, el concepto y el mapa de la Escandinava quedan iguales (salvo errores de la 2.6.1 y textos de la 2.9.2) | **OK** |  |
| Datos | la rama es 1.e4 d5 2.Qf3 dxe4 ... y termina en tu 7...Nc6, como extra | **OK** | e4 d5 Qf3 dxe4 Qxe4 Nf6 Qe3 e5 Nf3 Bd6 Bc4 O-O d3 Nc6 |
| App | la ficha muestra 2.Qf3 sin marcarla como principal | **OK** | –2.Qf3 (saca la dama temprano)7 jugadas tuyas› |
| App | tocar la rama la abre para practicar | **OK** | sc_2qf3 |
| App | se juega entera en modo tablero y termina con su propio plan (enroque en la 6), sin el plan c6-e6 de la línea principal | **OK** | Otra vezListo2.Qf3 (saca la dama temprano)Dónde terminó esta variante y qué hacer despuésSeñal cumplida: rey enrocado en la jugada 6, caballos y alfil de d6 fue |
| App | la línea principal (sc_nf3) sigue ofreciendo al final el plan Torre a d8 | **OK** | 1 |
| App | al jugar 2...e6 sale la explicación de tu partida del 21 dic, sin contar como fallo ni decir cuál era (2.11.0) | **OK** | a aprovechar.○ piezas afuera · ○ enroque · ○ torres unidasTe toca · jugada 2 de 7e6 no pierde nada, pero le das tiempo: d4 y sostiene e4. Así empezó tu partida  |
| General | recorre pantallas, fichas, planes y una tarea sin errores | **OK** | [] |
| General | sin errores en consola | **OK** | [] |
| Paso 2.5.8 → actual | con la 2.5.8 abierta aparece Hay una versión nueva | **OK** | 2.5.8 |
| Paso 2.5.8 → actual | Actualizar carga la 2.11.0 con la rama nueva y el progreso de ¿Es segura?, Radar y ramas intacto | **OK** | {'v': '2.11.0', 'caches': ['ajedrez-v2.11.0'], 'rama': True, 's': {'n': 4, 'ok': 3, 'f': 1, 'last': 1, 'cs': 2}, 'r': {'n': 5, 'ok': 5, 'f': 0, 'last': 1, 'cs': |
| Paso 2.5.8 → actual | sin conexión abre la 2.11.0 y la ficha con la rama 2.Qf3 | **OK** |  |
| Paso 2.5.8 → actual | sin errores en consola | **OK** | [] |
