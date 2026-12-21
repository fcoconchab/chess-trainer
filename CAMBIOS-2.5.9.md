# Cambios 2.5.9 · Escandinava contra 2.Qf3

Sale de la partida del 21 dic 2026 contra yareetpetal: después de 1.e4 d5 2.Qf3 se jugó 2...e6, luego f6 y gxf6, y el rey quedó abierto desde la jugada 5. Cumple la regla del plan: solo se agregan ramas donde te saliste de tu línea en una partida.

## Qué ve el usuario

En la ficha de la Escandinava, una rama extra nueva: **2.Qf3 (saca la dama temprano)**, 7 jugadas tuyas.

| Jugada | Tú | Por qué | Errores que la app te muestra |
|---|---|---|---|
| 2.Qf3 | dxe4 | Para recuperar el peón tiene que comer con la dama, y Nf6 la ataca | e6 (tu partida), Bg4? Qxg4 |
| 3.Qxe4 | Nf6 | Desarrollas atacando la dama | Bf5? Qxf5, e5? Qxe5+ |
| 4.Qe3 | e5 | Centro y abres el alfil de f8 (también vale Bf5) | Ne4? Qxe4, Qd4? Qxd4 |
| 5.Nf3 | Bd6 | Defiendes e5 y preparas el enroque (también vale Ng4) | Bc5? Qxc5, Nc6? Nxe5 |
| 6.Bc4 | O-O | Rey a salvo en la jugada 6 (también vale Nc6) | Bc5? Qxc5, Be7? Nxe5 |
| 7.d3 | Nc6 | Último caballo fuera, e5 defendido dos veces | Bc5? Qxc5, Ne4? dxe4 |

Al terminar, la rama muestra su propio plan (h6, Na5 contra el alfil de c4, Re8 y después el alfil de c8). Ya no aparece la tarjeta del plan "Torre a d8 y la ruptura c5", que es de la estructura c6-e6 y no corresponde aquí. Lo mismo vale para la otra rama con plan propio (3.Nf3).

## Verificación

- Stockfish 16 a profundidad 22 (+4 en dudas) con los criterios de la 2.5.7: `tools/verify_259.py`, todo OK. Profundidad 27 en las decisiones: 2...dxe4 +0,76 contra 2...e6 +0,25; 4...e5 +0,73 contra 4...Bf5 +0,74; 5...Bd6 +0,75 contra 5...Ng4 +0,71; 6...O-O +0,92 contra 6...Nc6 +0,91; 7...Nc6 +0,84.
- Aviso declarado: 2.Qf3 es un error del blanco (−1,46 contra 2.exd5); es la razón de la rama.
- Errores elegidos entre jugadas que un jugador de tu nivel sí haría (atacar la dama con una pieza que cuelga), no jugadas como b5 o g5.

## Archivos

- `data/repertorio/escandinava.json`: rama `sc_2qf3` (extra, `ownPlan`), generada con `tools/rama_259.py` vía `tools/datos.py`.
- `index.html`: el final de una rama con `ownPlan` ya no agrega la tarjeta del plan de la apertura. APP_VERSION 2.5.9.
- `sw.js`: VERSION 2.5.9.
- `tools/verify_259.py`, `tools/e2e_259.py` (15 pruebas, incluye el paso real 2.5.8 → 2.5.9 con el progreso de ¿Es segura?, Radar y ramas intacto). `tools/e2e_257.py` y `tools/e2e_258.py` aplican `rama_259.py` encima al reproducir los datos.

## Pruebas

| Suite | Resultado |
|---|---|
| datos.py --check · rama_259 --check · verify_259 | OK |
| e2e_259 | 15/15 |
| e2e_258 · e2e_257 · e2e_256 · e2e_255 · e2e_254 | OK |

Vacío declarado: `radar_256.py --check` da "no coincide" con Stockfish 16 nativo (data/radar.json no cambió en esta versión; el cálculo original fue con 17.1 lite).
