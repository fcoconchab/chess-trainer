# Cambios 2.8.0 · Dos preguntas

30 de tus 40 errores graves cayeron entre las jugadas 11 y 25, casi todos por no mirar lo que él podía hacer. Este ejercicio entrena ese hábito con posiciones de tus propias partidas.

1. **Primero él: ¿qué amenaza?** Mueves la pieza de él a donde más daño te haría, o dices que no amenaza nada grave.
2. **Ahora tú: ¿dejó algo suelto?** Juegas tu jugada. Si caes justo en su amenaza, te lo muestra en el tablero.

- **Dónde está:** en Hoy, dentro de tu foco de la semana ("Practicarlo, 5 min"). También en Táctica y en Cómo vas.
- **6 posiciones por tanda:** 4 con amenaza y 2 sin ella, en orden al azar.
- **Cada partida nueva agrega hasta 2 posiciones**, comprobadas por el motor del teléfono.
- **Cómo vas** ahora muestra también cuándo se te va: jugadas 1 a 10, 11 a 25 y 26 en adelante, comparado con antes.

## En qué se diferencia de Radar
Radar pregunta qué está atacado o gratis en una posición quieta. Aquí hay que anticipar la jugada de él (también clavadas y saltos), y después jugar la propia.

## Verificación
- 31 posiciones de las jugadas 11 a 25: 17 con amenaza y 14 tranquilas. Ninguna repite las de "Vuelve a jugar".
- Stockfish 16 clasificó todas las jugadas legales de los dos lados. Una segunda pasada a mayor profundidad revisó 2.389 jugadas sin discrepancias. Dos posiciones límite quedaron fuera.
- Amenaza = si él jugara otra vez, perderías 15 puntos o más de probabilidad de ganar.
- `tools/e2e_280.py`: todo lo anterior, partida nueva, motor caído, tamaños de iPhone y paso real desde 2.7.2 y 2.6.3 con el progreso idéntico.
- Sin probar en un iPhone real: cuánto alarga la revisión de una partida nueva.
