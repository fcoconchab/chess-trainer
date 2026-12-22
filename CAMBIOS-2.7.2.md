# Cambios 2.7.2 · Cómo vas

- **Un foco por semana.** En Hoy, justo bajo el plan: una sola pregunta para tener en la cabeza al jugar. Sale del error que más repites en tus últimas 8 partidas, queda fijo hasta el domingo y cambia el lunes. Reemplaza la regla fija de antes.
- **Pantalla nueva "Cómo vas"** (se entra por el foco o desde Partidas): cada cuántas jugadas cometes un error grave, dónde se te va, semana a semana, y la medición del plan (dama regalada, enroque antes de la 11 y error grave).
- **No inventa tendencias.** Compara tus últimas 8 partidas con las 8 anteriores. Solo dice "estás mejorando" cuando la diferencia es clara; si no, dice que puede ser casualidad.
- Tus posiciones para volver a jugar parten por el foco: 2 de cada 6. El resto sigue mezclado para que no adivines.

## La misma vara antes y después
El motor del teléfono puntúa más bajo que Stockfish completo cerca del límite. Con el corte de 20 puntos veía de 31 a 34 de los 40 errores graves de las 16 partidas, así que habría mostrado una mejora falsa. Para **contar** usa 17: da de 41 a 43, según la corrida. Para **enseñarte** un momento sigue exigiendo 20, comprobados dos veces.

## Verificación
- `tools/e2e_272.py`: las cifras coinciden con un cálculo aparte; foco fijo en la semana y nuevo el lunes; tendencia con casos claros y dudosos; partida nueva; sin partidas; tres tamaños de iPhone; paso real desde 2.6.3 y 2.7.1 con el progreso idéntico.
- Dama regalada = su respuesta te come la dama y no recuperas. Da 3 en las primeras 12 partidas, igual que el plan.

## Arreglos de paso
- Se sacaron pantallas viejas que ya no se usaban y el enlace al Taller aparte.
