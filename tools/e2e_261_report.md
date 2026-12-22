# Pruebas de extremo a extremo v2.6.1 (errores creíbles en Aperturas)

Chrome con perfil de iPhone. 11 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | errores_261.py --check: data/ coincide con los resultados guardados del motor | **OK** | errores_261 --check: OK |
| Datos | respecto de la 2.6.0 solo cambian los errores (ramas, textos y finales iguales; ningún otro archivo) | **OK** | ([], []) |
| Datos | quedan menos de 80 errores de borde (antes 374) y casi todas las jugadas tienen 2 opciones malas | **OK** | borde 54 · con 2: 916 de 949 |
| Guiado | sc_2qf3: 7 preguntas, sin errores de borde de fórmula donde había uno creíble, y 2 o más opciones | **OK** | ([], [['f5', 'd5'], ['Bg4', 'dxe4', 'e6'], ['Bf5', 'e5', 'Nf6'], ['Qd4', 'e5', 'Ne4']]) |
| Guiado | sc_nf3: 12 preguntas, sin errores de borde de fórmula donde había uno creíble, y 2 o más opciones | **OK** | ([], [['d5', 'f5'], ['Nc6', 'Qxd5', 'Bg4'], ['e6', 'Nf6', 'Qa5'], ['Nf6', 'Bg4', 'Qxc3+']]) |
| Guiado | lon_main: 8 preguntas, sin errores de borde de fórmula donde había uno creíble, y 2 o más opciones | **OK** | ([], [['g4', 'f3', 'd4'], ['e4', 'Bf4', 'Bh6'], ['Bxc7', 'Bd6', 'e3'], ['Bxc7', 'Qg4', 'Nd2']]) |
| Guiado | 1...f5 (error nuevo): sale su texto y 'Ver el castigo' | **OK** | f5? exf5: su peón de e4 se come tu peón. Ver el castigo |
| General | sin errores en consola | **OK** | [] |
| Paso 2.6.0 → actual | con la 2.6.0 abierta aparece Hay una versión nueva | **OK** | 2.6.0 |
| Paso 2.6.0 → actual | Actualizar carga la 2.6.3 con el progreso y el plan del día intactos | **OK** | {'v': '2.6.3', 's': {'n': 4, 'ok': 3, 'f': 1, 'last': 1, 'cs': 2}, 'p': {'days': {'2026-12-21': {'app': True, 'game': True}}, 'hist': [{'d': '2026-12-21', 'k':  |
| Paso 2.6.0 → actual | sin errores en consola | **OK** | [] |
