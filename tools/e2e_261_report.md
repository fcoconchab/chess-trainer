# Pruebas de extremo a extremo v2.6.1 (errores creíbles en Aperturas)

Chrome con perfil de iPhone. 11 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | errores_261.py --check: data/ coincide con los resultados guardados del motor | **OK** | errores_261 --check: OK |
| Datos | respecto de la 2.6.0 solo cambian los errores (ramas, textos y finales iguales; ningún otro archivo) | **OK** | ([], []) |
| Datos | quedan menos de 80 errores de borde (antes 374) y casi todas las jugadas tienen 2 opciones malas | **OK** | borde 54 · con 2: 916 de 949 |
| Guiado | sc_2qf3: 7 preguntas, sin errores de borde de fórmula donde había uno creíble, y 2 o más opciones | **OK** | ([], [['Peón a f5f5', 'Peón a d5d5'], ['Peón come en e4dxe4', 'Alfil a g4Bg4', 'Peón a e6e6'], ['Alfil a f5Bf5', 'Caballo a f6Nf6', 'Peón a e5e5'], ['Peón a e5e |
| Guiado | sc_nf3: 12 preguntas, sin errores de borde de fórmula donde había uno creíble, y 2 o más opciones | **OK** | ([], [['Peón a d5d5', 'Peón a f5f5'], ['Dama come en d5Qxd5', 'Caballo a c6Nc6', 'Alfil a g4Bg4'], ['Caballo a f6Nf6', 'Peón a e6e6', 'Dama a a5Qa5'], ['Caballo |
| Guiado | lon_main: 8 preguntas, sin errores de borde de fórmula donde había uno creíble, y 2 o más opciones | **OK** | ([], [['Peón a g4g4', 'Peón a f3f3', 'Peón a d4d4'], ['Alfil a f4Bf4', 'Peón a e4e4', 'Alfil a h6Bh6'], ['Peón a e3e3', 'Alfil come en c7Bxc7', 'Alfil a d6Bd6'] |
| Guiado | 1...f5 (error nuevo): sale su texto y 'Ver el castigo' | **OK** | f5? exf5: su peón de e4 se come tu peón. Ver el castigo |
| General | sin errores en consola | **OK** | [] |
| Paso 2.6.0 → actual | con la 2.6.0 abierta aparece Hay una versión nueva | **OK** | 2.6.0 |
| Paso 2.6.0 → actual | Actualizar carga la 2.10.0 con el progreso y el plan del día intactos | **OK** | {'v': '2.10.0', 's': {'n': 4, 'ok': 3, 'f': 1, 'last': 1, 'cs': 2}, 'p': {'days': {'2026-12-25': {'app': True, 'game': True}}, 'hist': [{'d': '2026-12-25', 'k': |
| Paso 2.6.0 → actual | sin errores en consola | **OK** | [] |
