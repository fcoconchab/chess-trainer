# Cambios 2.6.2 · Láminas: cada apertura en el tablero

Pedido de Francisco (21 dic 2026): la ficha de cada apertura era puro texto y costaba ver las jugadas.

## Qué cambia

La ficha de las 14 aperturas ahora es un tablero que avanza con "Siguiente". Cuatro pestañas:

| Pestaña | Qué muestra |
|---|---|
| Tu casa | Tus piezas llegando a su lugar, una por una, sin rival |
| La línea | Las primeras jugadas de la línea principal y de sus variantes |
| Cuidado | Las trampas: qué hace el rival, el error, el castigo y la jugada correcta |
| Tu plan | Qué hacer cuando ya desarrollaste |

- Cada jugada va en palabras ("Dama a b6") con la notación al lado (Qb6), la pieza se desliza y quedan marcadas la salida y la llegada.
- Flechas: rojo el rival, verde tú, amarillo ojo aquí.
- El texto de antes queda plegado en "Leer el resumen en texto".
- Al terminar una rama se abre en Tu plan. El mapa de Londres y Escandinava queda debajo.
- App instalada en iPhone: se corrige el alto para quitar la franja vacía bajo la barra (probado solo simulando el caso).

No cambian ramas, errores, mazos ni progreso.

## Cómo se generó y verificó

- `tools/laminas_262.py` escribe solo el campo `laminas` en `data/`; `--check` lo reproduce; `--verify` pasa las 149 jugadas distintas por Stockfish a profundidad 20.
- Un caso queda cerca del límite: 1.c4 d5 se muestra como imprecisión (0,33 a 0,49 peor), no como error grave. Aviso esperado: el g4 del rival en la Escandinava es un error suyo y la lámina muestra cómo castigarlo.
- `tools/e2e_262.py`: recorre los 1.135 cuadros, iPhone y iPhone SE, paso real 2.6.1 → 2.6.2 con progreso y sin conexión. e2e_254 a e2e_261 siguen OK (las que comparan data/ ignoran `laminas`).

Incluye la 2.6.1 (errores creíbles, `CAMBIOS-2.6.1.md`).
