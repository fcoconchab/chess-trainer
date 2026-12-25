# Pruebas de extremo a extremo v2.5.8 (mapa de la apertura)

Chrome con perfil de iPhone. 19 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | mapas del Londres y la Escandinava: tableros de sus ramas, tronco común, textos completos | **OK** | [] |
| Datos | respecto de la 2.5.7 solo cambian los 2 archivos del repertorio (más lo de versiones posteriores) | **OK** | ['repertorio/londres.json', 'repertorio/eslava.json', 'repertorio/escandinava.json', 'repertorio/otras_b.json', 'mas-adelante/espanola.json', 'mas-adelante/caro |
| Datos | tools/mapa_258.py (y lo posterior) sobre la 2.5.7 reproduce exactamente data/ | **OK** |  |
| Ficha | londres: mapa primero, 2 variantes con tablero, flechas y coordenadas, diferencia y una sola entrada al plan | **OK** | {'first': True, 'vars': 2, 'boards': 2, 'arrows': [2, 2], 'q': '2 · El momento de decidir¿Juega ...c5 y su dama ataca tu peón de b2 con ...Qb6?', 'diff': 'La di |
| Ficha | londres: Practicar la variante A abre lon_main | **OK** | lon_main |
| Ficha | londres: Practicar la variante B abre lon_qb6 | **OK** | lon_qb6 |
| Ficha | londres: el final del mapa abre el plan de medio juego | **OK** |  |
| Ficha | escandinava: mapa primero, 2 variantes con tablero, flechas y coordenadas, diferencia y una sola entrada al plan | **OK** | {'first': True, 'vars': 2, 'boards': 2, 'arrows': [2, 4], 'q': '2 · El momento de decidirEn la jugada 5, ¿saca el caballo (5.Nf3) o el alfil (5.Bd2)?', 'diff':  |
| Ficha | escandinava: Practicar la variante A abre sc_nf3 | **OK** | sc_nf3 |
| Ficha | escandinava: Practicar la variante B abre sc_bd2c6 | **OK** | sc_bd2c6 |
| Ficha | escandinava: el final del mapa abre el plan de medio juego | **OK** |  |
| Ficha | Eslava (sin mapa) queda como antes: con su tarjeta de plan | **OK** | {'mapa': False, 'planCards': 1} |
| Pantalla chica | iPhone SE: el mapa no desborda a lo ancho y los tableros se ven enteros | **OK** | {'sw': 375, 'cw': 375, 'mini': 251} |
| General | recorre pantallas, fichas, planes y una sesión sin errores | **OK** | [] |
| General | sin errores en consola | **OK** | [] |
| Paso 2.5.7 → actual | con la 2.5.7 abierta aparece Hay una versión nueva | **OK** | 2.5.7 |
| Paso 2.5.7 → actual | Actualizar carga la 2.10.0 con su caché, los mapas y el progreso intacto | **OK** | {'v': '2.10.0', 'caches': ['ajedrez-v2.10.0'], 'mapa': True, 'item': {'n': 1, 'ok': 1, 'f': 0, 'last': 1, 'cs': 1}, 'br': {'runs': 3, 'history': [80, 90, 100]}} |
| Paso 2.5.7 → actual | sin conexión abre la 2.10.0 y el mapa del Londres | **OK** |  |
| Paso 2.5.7 → actual | sin errores en consola | **OK** | [] |
