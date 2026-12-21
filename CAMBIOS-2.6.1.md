# Cambios 2.6.1 · Errores creíbles en Aperturas

Propuesta B de la auditoría del 21 dic 2026 (estaba para después del 14 ene; se adelantó a pedido de Francisco: mejora cómo enseña lo que ya existe, no agrega aperturas ni mazos).

## El problema

En el modo guiado la jugada correcta venía con opciones malas que nadie elige (b5, g5, Bh3...) y un texto de fórmula ("b5? Bxb5 y pierdes un peón"). Se acertaba sin pensar: 374 de 1.840 errores eran así.

## Qué cambia

| | Antes | Ahora |
|---|---|---|
| Opción mala típica | b5? Bxb5 y pierdes un peón. | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| Errores de borde con fórmula | 374 | 54 (donde el motor no encontró uno creíble) |
| Jugadas con 2 opciones malas o más | 893 de 949 | 916 de 949 |

- Solo se cambiaron errores de borde con texto de fórmula. Los escritos a mano (por ejemplo "g6? d5: tu peón de g7 ya no defiende tu caballo...") y tu error real de la partida del 21 dic (2...e6) se quedan.
- Las opciones nuevas son jugadas que tientan a tu nivel: comer, dar jaque, atacar la dama o una pieza, sacar la dama temprano, desarrollar o mover un peón central. Cada una pierde de verdad según Stockfish y su texto sale de la línea del motor: quién te come, qué pierdes y por qué.
- Con la 2.6.0, al elegir una de estas opciones el tablero muestra la réplica con flechas y "Ver el castigo".
- No cambió ninguna jugada de las ramas, ni las alternativas, ni los textos de cada jugada, ni el progreso.

## Cómo se generó y verificó

- `tools/errores_261.py`: Stockfish 16 a profundidad 16 en las 653 posiciones distintas donde te toca (Escandinava, Eslava, Londres, otras con negras y las aperturas "más adelante"). Primera pasada: al menos 0,80 peor; segunda pasada en posiciones tranquilas: al menos 0,50 (verify_257 pide 0,40). Los textos se rehicieron con la línea del motor y solo nombran la pieza perdida si se pierde entera.
- `tools/errores_261_datos.json` guarda los resultados del motor: `--check` y las pruebas reproducen data/ sin Stockfish.
- `tools/verify_261.py`: cada error nuevo revisado otra vez a profundidad 18 con los criterios de verify_257, con la memoria del motor limpia en cada evaluación (resultado repetible). Los que quedaban al límite se descartaron.

## Archivos

- `data/repertorio/*.json`, `data/mas-adelante/*.json`: solo el campo `wrongs`.
- `index.html`, `sw.js`: versión 2.6.1.
- `tools/errores_261.py`, `tools/errores_261_datos.json`, `tools/verify_261.py`, `tools/e2e_261.py`. `tools/e2e_257.py` a `e2e_260.py` aceptan los cambios de errores de versiones posteriores.

## Pruebas

verify_261, datos --check, rama_259 --check, errores_261 --check y e2e_254 a e2e_261: OK. En e2e_255 a e2e_260 las comparaciones con versiones viejas ignoran el campo `wrongs`, que es lo único que cambia aquí (lo comprueba e2e_261).
