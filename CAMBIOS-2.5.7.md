# Cambios 2.5.7 · Ramas principales del Londres y la Escandinava, y su medio juego

Sale de la revisión del 9 dic 2026 (`claude/revision-ramas-principales-londres-escandinava.md` y `claude/medio-juego-ramas-principales.md` en el proyecto). Todo el contenido se genera con `tools/contenido_257.py` (aperturas) y `tools/planes_257.py` (planes), a través de `tools/datos.py`.

## 1. Textos de apertura corregidos

| Dónde | Antes | Ahora |
|---|---|---|
| Londres 4.Qg4? (4 ramas) | "Bb4+ llega con jaque" | Nxg4 te come la dama |
| Escandinava 11...g6? | hablaba de tu "caballo de d7" (estaba en b8) | d5 abre la diagonal y Bxf6 gana tu caballo |
| Escandinava (5.Bd2) 6...b5? | "pierdes un peón" | recuperas el peón pero quedas muy atrás en desarrollo |
| Escandinava 8...e5? | Nxf7 | Bxf7+ |
| Londres 7.Qb1?, 9.Qb3?, 4.Qf3?, 5.Qf3? | "aprovecha la debilidad" | la idea concreta (por ejemplo, 9.Qb3? c4 ataca dama y alfil) |
| Londres 8.Bd3 y 10.Be2 | "tu dama ya no está tapada", "enrocar en la siguiente" | textos claros y correctos |
| Londres lon_2c5 6.Qc2 | errores citaban réplicas que no son las del motor | los mismos errores que lon_qb6 7.Qc2 |
| Londres 6.Be2 | aceptada como "también buena" (0,37 peor) | ya no se acepta |

## 2. El Londres termina con tu rey enrocado

- Línea principal: ...10.e5 **Be7 11.O-O**.
- Contra ...Qb6 (y su transposición lon_2c5): ...11.e5 **Nd7 12.O-O**.
- Textos finales con el plan verificado.

## 3. Escandinava: 8.Ne4 y 8.Nd5

- Ramas nuevas `sc_8ne4` (8.Ne4 Qd8 9.Ng3 Bg6 10.h4 Nh5) y `sc_8nd5` (8.Nd5 Qd8 9.Nxf6+ Qxf6). 8.Ne4 es la jugada favorita del motor.
- La lección: si su caballo se mueve y destapa el alfil de d2, **no comas**: retira la dama con Qd8.
- Entran como las otras ramas extra (cuando el núcleo llega a 90% o si un rival la juega).

## 4. Planes de medio juego

- **Londres: "El ataque e4-e5"**, que parte exactamente del final de tus dos ramas principales. Historia (Nxg3 → hxg3, g4, Qe2), Ejecuta (...c4 → Bc2, ...cxd4 → Nxd4, ...f5 → exf6 al paso, contra ...Qb6: Rfe1 y Nf1), Castiga (comer en e5, caballo suelto en f4). El viejo "ataque Ne5" pasa a la fase **Plan B** (otra estructura) y no entra en la ronda mixta.
- **Escandinava (nuevo): "Torre a d8 y la ruptura c5"**. Historia (Rfd8 y c5), ¿Es el momento? (c5 apurado es un error), Ejecuta (Nh4 → Be4, Bd3 → Bxd3, Ne5 → Nxe5), Castiga (d5 apurado, g4 suelto, Bxe6).
- Qué plan sigue a cada apertura ahora lo dicen los datos (`PLAN_META[k].for`).

## 5. Verificación

| Prueba | Resultado |
|---|---|
| `tools/datos.py --check` | OK |
| `tools/verify_257.py` (nuevo, Stockfish prof. 22; lo dudoso entre 0,30 y 0,40 se repite a prof. 26) | 520 comprobaciones, OK |
| `tools/verify_254.py` | OK |
| `tools/radar_256.py --check` | OK |
| `tools/e2e_254.py` | 58/58 |
| `tools/e2e_255.py` | 14/14 |
| `tools/e2e_256.py` | 50/50 |
| `tools/e2e_257.py` (nuevo, incluye el paso real 2.5.6 → 2.5.7) | 28/28 |

## 6. Efecto en tu progreso

- Sin migración. Lo que ya practicaste sigue igual.
- El Londres vuelve a mostrar "Nuevo: qué hacer después de la apertura" porque su historia es nueva. Hasta que la veas, la sesión diaria no incluye posiciones del plan del Londres.
- `APP_VERSION` 2.5.7 y caché `ajedrez-v2.5.7`.
