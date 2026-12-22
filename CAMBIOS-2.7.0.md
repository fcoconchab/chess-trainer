# Cambios 2.7.0 · Tus partidas llegan solas

Juegas en Chess.com, abres la app y ya sabe qué pasó.

- Al abrir la app (y al volver a ella) lee tus partidas rápidas del mes en Chess.com. Solo el mes en curso; la primera vez y al cambiar de mes, también el anterior. Una petición a la vez, con 10 minutos de espera entre lecturas.
- El motor revisa cada partida nueva en tu teléfono y guarda **como máximo 3 momentos**: los errores graves que más te costaron, comprobados otra vez más a fondo. Error grave: pierdes 20 puntos o más de probabilidad de ganar.
- Hoy te avisa: "Llegó tu partida", contra quién y cuántos momentos hay. La casilla de la partida del plan se marca sola.
- **Desde el primer día están tus 38 posiciones** de las 16 partidas de septiembre a diciembre, de a 6 por vez.
- Cada momento muestra qué jugaste y en cuánto tiempo, qué pasó, la buena y la señal, con flecha. "Ver qué pasaba con la tuya" juega tu jugada y el castigo en el tablero.
- La pestaña Errores ahora se llama Partidas: tus momentos, tus últimas partidas y las otras formas de traerlas.
- Si Chess.com no responde, lo dice y queda pegar la partida.

## Verificación
- `tools/momentos_270.py`: las 38 posiciones, con TODAS sus jugadas legales a profundidad 20 y la mejor y la tuya a 24 (Stockfish 16). 37 se confirman como error grave y una queda en 18 puntos. A esa profundidad aparecieron otros 3 que no estaban en la lista: cuentan en las cifras (40 en 465 jugadas), pero no se practican. Se acepta toda jugada que pierde menos de 6 puntos.
- Los tipos se revisaron a mano: el "otro" bajó de 13 a 3, y "no aprovechas tu oportunidad" subió de 4 a 11.
- Lectura de Chess.com probada en un Chrome normal desde la página real de la app (200, 8 partidas de diciembre). **Falta confirmarla en Safari del iPhone.**
- `tools/e2e_270.py`: red simulada con partidas sintéticas y el motor real. Sin duplicar, sin red, con límite, motor caído y paso real desde 2.6.3 y 2.6.4.
- En el repositorio no hay nombres de rivales: la app los completa cuando lee la partida.

## Arreglos de paso
- `TimeControl "600"` (sin "+") ya se reconoce como 10+0. Los segundos con decimales de Chess.com también.
- La tendencia de Elo no se calcula mal cuando el sitio no entrega el cambio de puntos.
- Una partida pegada de Chess.com usa su número real y pasa por el mismo camino.
