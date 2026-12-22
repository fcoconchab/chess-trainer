# Pruebas v2.9.0 (paso a paso)

Chromium con perfil de iPhone. 24 pruebas · todo OK

| Grupo | Prueba | Estado | Detalle |
|---|---|---|---|
| Datos | 192 ejercicios con su línea, todas legales | **OK** | [] |
| Datos | Stockfish completo confirma las respuestas en 60 líneas al azar | **OK** | [] |
| Cuenta | 192 líneas: puntos y texto iguales a un conteo aparte | **OK** | [] |
| Reporte 22 dic | su última jugada (f4) está marcada en el tablero | **OK** |  |
| Reporte 22 dic | dama por dama: dice que igual quedas con 3 puntos menos | **OK** | Sí: eso amenazaQué te haceSe come tu caballo de e5.Si lo comesPierdes caballo y dama; él, dama. Quedas con 3 puntos menos.su amenaza |
| Reporte 22 dic | tres pasos: él come el caballo, tú la dama, él la tuya | **OK** | [['Él: dama come tu caballo', 'Pierdes: caballo · Él pierde: nada'], ['Tú: dama come su dama', 'Pierdes: caballo · Él pierde: dama'], ['Él: peón come tu dama',  |
| Reporte 22 dic | Atrás retrocede, tocar el panel no lo salta y Volver deja todo como estaba | **OK** | ['bQ', False] |
| Reporte 22 dic | Siguiente con el paso a paso abierto: tu turno parte de la posición correcta | **OK** |  |
| Reporte 22 dic | ofrecer el cambio de damas: explica por qué conviene y se ve en el tablero | **OK** | ('Bien: su amenaza ya no te hace dañoPor quéSacas tu dama del peligro. Si cambian damas, sigues 6 puntos arriba: con ventaja te conviene.tu jugada⏱ 0 s · meta 9 |
| Dos preguntas | de a 4: 3 directas y 1 tranquila | **OK** | [[4, 3, True], [4, 3, True], [4, 3, True]] |
| Dos preguntas | las difíciles llegan cuando las directas ya salen | **OK** | [False, True] |
| Dos preguntas | la pista enciende la pieza y gasta el primer intento | **OK** | [1, 1, False, '1 de 2 · Primero él¿Qué amenaza?Mueve una pieza de él, como si jugara otra vez.Mira su peón de f4. ¿Qué puede hacer?'] |
| Todos los mazos | 84 ejercicios de 7 mazos: botón, recorrido y resultado | **OK** | ([], {'segura': 12, 'radar': 12, 'contar': 12, 'motivos': 12, 'defiende': 12, 'castiga': 12, 'remontar': 12}) |
| Todos los mazos | Radar: pasar a la segunda pregunta con el recorrido abierto no cambia la posición | **OK** | [True, True, 1] |
| Todos los mazos | tus 38 errores: 'Tu jugada' y 'La buena' para comparar | **OK** | [] |
| Todos los mazos | la explicación usa palabras: sin la cola en notación | **OK** | Era alfil come en b5 (Bxb5)Su dama en b5 no la defendía nadie (o la defendía algo que vale más). Pieza gratis.⏱ 0 s · meta 20 s |
| Pantallas | flechas siempre a la vista, y Siguiente en iPhone normal | **OK** | [] |
| General | sin errores en consola | **OK** | [] |
| Paso 2.8.0 → actual | Actualizar carga la 2.9.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.8.0 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.8.0 → actual | sin errores en consola | **OK** | [] |
| Paso 2.6.3 → actual | Actualizar carga la 2.9.0 con todo el progreso idéntico | **OK** |  |
| Paso 2.6.3 → actual | sin conexión abren todas las pantallas | **OK** | 7 |
| Paso 2.6.3 → actual | sin errores en consola | **OK** | [] |
