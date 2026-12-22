# Cambios 2.7.1 · Vuelves a jugar el momento

Tus posiciones reales, sin decirte si ahí hubo un error.

- **Una sola jugada, como en la partida.** "Te toca. ¿Qué juegas?" y nada más. De cada 6, unas 4 son errores tuyos y 2 son posiciones normales de tus mismas partidas, en orden al azar.
- **Si caes, el castigo se juega en el tablero.** Después: qué pasó, la buena, la señal, y cuánto pensaste en la partida y ahora. "Ver la buena" la muestra y "Repetir" te deja jugarla sin que cuente.
- **Se acepta toda jugada buena**, no solo la mejor. Si sirve pero había algo mejor, te lo dice y no te castiga.
- **3 aciertos en días distintos y queda resuelta.** Fallar no borra lo ganado: vuelve al día siguiente. Hoy y Partidas muestran cuántas llevas.
- **El Taller de errores quedó dentro.** Entraron sus 4 mates en una que no viste. El plan ya no manda a la página aparte.
- Cada partida nueva deja además 1 o 2 posiciones normales, comprobadas por el motor.

## Verificación
- 42 posiciones propias (38 errores y 4 mates) y 15 normales. Todas las jugadas legales clasificadas con Stockfish 16; una segunda pasada independiente (268 jugadas, profundidad 18) coincide.
- `tools/e2e_271.py`: la pregunta es idéntica en las dos clases y nada en pantalla delata la respuesta; 153 jugadas con su veredicto; tres aciertos en días distintos; motor en vivo y motor caído; paso real desde 2.6.3 y 2.7.0 con el progreso idéntico.
- Falta probar en el iPhone real cuánto demora el motor al juzgar una jugada de una partida nueva. Las 57 que vienen incluidas no usan el motor: responden al instante.
