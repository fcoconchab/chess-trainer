# Cambios 2.5.8 · Mapa de la apertura (Londres y Escandinava)

Sale de la revisión del 9 dic 2026: dejar muy claro qué queremos hacer en cada apertura y en el medio juego, y la diferencia entre las dos variantes principales, con imagen.

## Qué ve el usuario

En la ficha del Sistema Londres y de la Escandinava, arriba de todo, una tarjeta nueva **"Mapa de tu apertura"**:

| Paso | Londres | Escandinava |
|---|---|---|
| 1 · Siempre igual | 1.d4 d5 2.Bf4 Nf6 3.e3 | 1.e4 d5 2.exd5 Qxd5 3.Nc3 Qa5 4.d4 Nf6 |
| 2 · El momento de decidir | ¿Juega ...c5 y su dama ataca b2 con ...Qb6? | En la jugada 5, ¿5.Nf3 o 5.Bd2? |
| Variante A (tablero + flechas) | No: Nd2, c3, Ngf3; si su alfil va a d6, Bg3; Bd3, e4-e5 y enroque | 5.Nf3: Bf5 primero, después e6, c6, Bb4, Qc7, Nbd7 y enroque |
| Variante B (tablero + flechas) | Sí: Qb3 defiende b2 (si ...c4, Qc2); e4, Ngf3, Be2, e5 y enroque | 5.Bd2: c6 primero (frena Nb5/Nd5 que destapan el alfil contra tu dama); después Bf5 y e6 |
| La diferencia en una frase | Solo cambia tu dama: d1 o b3 | Solo cambia el orden: Bf5 primero o c6 primero |
| 3 · Las dos terminan igual | e5, su caballo echado de f6, rey enrocado → plan "El ataque e4-e5" | misma posición, casa c6-e6, rey enrocado → plan "Torre a d8 y la ruptura c5" |

- Cada variante tiene su botón **"Practicar la variante A/B"**, que abre esa rama.
- El final del mapa lleva al plan de medio juego (reemplaza la tarjeta suelta de plan en estas dos fichas; la Eslava sigue igual).
- Tableros con coordenadas y leyenda de colores (rojo: el rival, verde: tu plan, amarillo: la idea). Probado en claro, oscuro e iPhone SE.

## Verificación

- Cada tablero es una posición real de su rama (lon_main tras ...Bd6, lon_qb6 tras ...Qb6, sc_nf3 tras 5.Nf3, sc_bd2c6 tras 5.Bd2) y el tronco es el comienzo de ambas ramas: lo comprueba `tools/mapa_258.py` al generar y `tools/e2e_258.py` al probar.
- Los textos salen de las ramas ya verificadas en la 2.5.7. La única afirmación nueva (5.Bd2 Bf5? 6.Qf3 ataca alfil y b7) se comprobó con Stockfish 17.1 a profundidad 20: 6.Qf3 +1,34 contra +0,82 tras 5...c6.

## Archivos

- `data/repertorio/londres.json`, `data/repertorio/escandinava.json`: campo nuevo `mapa` (generado con `tools/mapa_258.py` vía `tools/datos.py`).
- `index.html`: `mapaHtml(op)` dentro de `SCREENS.linecard` (sin envoltorio nuevo), estilos `.mapa`/`.mp-*`, `_linecard252` no repite la tarjeta de plan si hay mapa. APP_VERSION 2.5.8.
- `sw.js`: VERSION 2.5.8.
- `tools/e2e_258.py` (19 pruebas, incluye el paso real 2.5.7 → 2.5.8 con "Hay una versión nueva"); `tools/e2e_257.py` aplica `mapa_258.py` encima al reproducir los datos.

## Pruebas

| Suite | Resultado |
|---|---|
| datos.py --check · radar_256 --check · verify_257 · verify_254 | OK |
| e2e_258 | 19/19 |
| e2e_257 · e2e_256 · e2e_255 · e2e_254 | 28/28 · 50/50 · 14/14 · 58/58 |
