# Cambios 2.9.0 · Paso a paso

Reporte de Francisco (22 dic): "Me cuesta seguirlo. ¿Es una amenaza grande si nos terminamos comiendo todos las damas?". La respuesta estaba en texto y notación; nunca se veía la secuencia ni la cuenta.

## En todos los ejercicios con secuencia
- **"Ver paso a paso":** avanzas y retrocedes a tu ritmo. Cada paso dice qué come qué, y al final cuántos puntos quedas arriba o abajo.
- Está en ¿Es segura?, Radar, Contar, Golpes tácticos, Defiende, Castiga su apertura, Remontar, Dos preguntas y tus propias partidas.
- En tus partidas compara dos pestañas: "Tu jugada" y "La buena".
- La última jugada del rival queda marcada en el tablero.
- Las respuestas se dicen con palabras: "Era caballo come en h5 (Nxh5)".

## Dos preguntas
- De a 4 posiciones, no 6. Primero las amenazas directas (come algo); las difíciles llegan cuando esas ya te salen.
- "Dame una pista" enciende la pieza que amenaza. Gasta el primer intento.
- Explica los cambios: "Si lo comes, pierdes caballo y dama; él, dama". Y cuándo ofrecer damas: "sigues 6 puntos arriba, con ventaja te conviene".

## Título borroso
Seguía borroso en su iPhone. La captura muestra una franja difuminada bajo la hora; creo que la pone iOS, pero no lo pude probar aquí. Ahora el título empieza más abajo, fuera de esa franja. Solo se puede confirmar en el iPhone.

## Sin cambios
Aperturas y Finales: sus números ahí igualan o superan a los de sus pares. No se agregan ejercicios, aperturas ni bots.

## Verificación
- `data/lineas.json`: 192 secuencias de Stockfish 16 a profundidad 20 (`tools/lineas_290.py`), con una segunda revisión de 60 al azar.
- La cuenta de puntos de las 192 coincide con un conteo aparte.
- `tools/e2e_290.py`: sus dos posiciones del reporte, todos los mazos, 4 tamaños de iPhone y paso real desde 2.8.0 y 2.6.3 con el progreso idéntico.
