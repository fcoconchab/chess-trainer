# Pruebas de extremo a extremo v2.6.2 (láminas)

Chrome con perfil de iPhone. 17 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | laminas_262.py --check: data/ tiene las láminas tal cual | **OK** | laminas_262 --check: OK |
| Datos | las 14 aperturas tienen láminas y nada más cambió en data/ | **OK** | ([], []) |
| Láminas | 14 aperturas, cuatro pestañas, cada cuadro con tablero, texto y jugada en palabras | **OK** | (1135, []) |
| Láminas | la notación se dice en palabras | **OK** | ['Dama come en b2, jaque', 'Enroque corto', 'Caballo a f3', 'Peón come en d5', 'Dama a c1, mate', 'Enroque largo', 'Torre a e1'] |
| Láminas | Londres abre con el tablero primero; Siguiente juega 'Peón a d4' y Anterior vuelve | **OK** | Peón a d4 |
| Láminas | Cuidado 1: 'Rival · Dama a b6', flecha roja a b2 y casillas marcadas | **OK** | {'m': 'Dama a b6', 'w': 'Rival', 'r': 1, 'l': 2} |
| Láminas | el texto de antes sigue, plegado | **OK** | {'open': False, 't': True} |
| Láminas | el último botón dice Practicar y abre la práctica | **OK** | Practicar › |
| Láminas | al terminar una rama: dónde terminó y las láminas abiertas en Tu plan | **OK** | {'lam': True, 'tab': 'plan', 'end': True} |
| Pantalla | iPhone: tablero y Siguiente a la vista sin bajar, sin desborde | **OK** | {'b': 612.484375, 't': 699.234375, 'sw': 393, 'cw': 393} |
| Pantalla | iPhone SE: tablero y Siguiente a la vista sin bajar, sin desborde | **OK** | {'b': 577.484375, 't': 606.234375, 'sw': 375, 'cw': 375} |
| Pantalla | en el navegador no se toca el alto | **OK** |  |
| General | sin errores en consola | **OK** | [] |
| Pantalla | app instalada con el alto recortado: ocupa el alto real (874) | **OK** | 874 |
| Paso 2.6.1 → actual | Actualizar carga la 2.10.0 con el progreso intacto | **OK** | {'s': 4, 'b': 2} |
| Paso 2.6.1 → actual | sin conexión se ven las láminas de la Eslava | **OK** |  |
| Paso 2.6.1 → actual | sin errores en consola | **OK** | [] |
