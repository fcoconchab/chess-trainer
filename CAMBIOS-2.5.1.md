# Cambios 2.5.1 · Trampas del piloto automático (Sistema Londres + Defensa Eslava)

Cierra las trampas donde jugar el esquema en piloto automático (sin reaccionar a jugadas clave del rival) perdía material o ventaja en el Sistema Londres y la Defensa Eslava, manteniendo intactos los núcleos diarios (`branches[0]` y pesos principales) y verificando todo el repertorio a profundidad 22 con Stockfish.

## 1. Patrones cubiertos y reglas nuevas en `concept`

### Sistema Londres (`londres`, blancas) · 3 alarmas
- **Alarma 1 (L1 · Su dama mira `b2` con `...Qb6`)**: si su dama mira `b2`, defiéndelo antes de seguir el esquema (`Qb3`, `Qc2` o `Qc1`; o `Nbd2` cuando `5...Qxb2` permite `6.Rb1`).
- **Alarma 2 (L2 · `Bd3` con su alfil en `f5`)**: con su alfil en `f5`, juega `Bd3` solo si tu dama puede recapturar en `d3`; nunca la tapes con `Nbd2??` (`Bxd3` gana el alfil).
- **Alarma 3 (L3 · Caza de `Bf4` con `...Nh5` y fianchettos)**: si un caballo o alfil puede cazar tu `Bf4`, dale refugio con `h3` para retirarlo a `h2` (o `Bg5` si ya saltó `Nh5`).
- **Regla simple contra `1...c5`, `1...g6` y `1...b6`**: si no te disputan el centro con `...d5`, ocúpalo primero (`2.d5` contra `1...c5`, `2.e4` contra `1...g6` y `1...b6`).

### Defensa Eslava (`eslava`, negras) · Regla B ampliada + Regla E
- **Regla B ampliada (E1 · Dama blanca en `b3` contra `b7`)**: si su dama está en `b3` o puede llegar ahí, protege `b7` (`Qb6`, `Qc8`, `dxc4` o `Nc6` táctico) antes de seguir. Con caballo blanco en `c3` y tu alfil ya en `f5`, no juegues `...Qb6??` (`Nxd5` gana): retira `Bc8`.
- **Regla E nueva (E2 · Alfil blanco ya en `d3`)**: si su alfil ya está en `d3`, no juegues `Bf5??` (nada lo defiende en `f5` y `Bxf5` gana el alfil): juega `e6` o `Bg4`.
- **Patrón E3 (Veresov / `Qf3` contra `f5`)**: tras `Bxf5 exf5 Qf3`, juega `7...h6` y `8...g6` para sostener `f5` (nunca `7...Nbd7? Qxf5`).

## 2. Ramas nuevas (15 en total, al final de cada apertura)

### Sistema Londres (`londres`, +7 ramas, total 16)
1. `lon_c6_qb6` (peso 3): `1.d4 d5 2.Bf4 Nf6 3.e3 c6 4.Nf3 Qb6 5.Qc1 Bf5 6.c4 e6 7.Nc3 Be7 8.Be2 O-O 9.O-O` (wrong `5.c3? Qxb2`).
2. `lon_2c5` (peso 3, transpone a `lon_qb6`): `1.d4 d5 2.Bf4 c5 3.e3 Nf6 4.c3 Qb6 5.Qb3 c4 6.Qc2 Nc6 7.Nd2 e6 8.e4 Be7 9.Ngf3 O-O 10.Be2` (respeta `4.c3` de `lon_qb6`; wrongs `5.Bd3?`/`5.Nf3? Qxb2`).
3. `lon_d6_qb6` (peso 2): `1.d4 d6 2.Bf4 Nf6 3.e3 c5 4.Nf3 Qb6 5.Nbd2 g6 6.c3 Bg7 7.Be2 O-O 8.O-O` (`5.Nbd2` defiende `b2` tácticamente vía `6.Rb1`).
4. `lon_bd6_qb6` (peso 3): `1.d4 e6 2.Bf4 d5 3.e3 Nf6 4.Nd2 c5 5.c3 Bd6 6.Bg3 O-O 7.Bd3 Qb6 8.Qc2 h6 9.Ngf3 Nbd7 10.O-O` (respeta `4.Nd2` y `5.c3` de `lon_main`; defiende `b2` con `8.Qc2`).
5. `lon_bf5_bd3` (peso 3): `1.d4 Nc6 2.Nf3 d5 3.Bf4 Bf5 4.e3 e6 5.c3 Bd6 6.Bd3 Bxf4 7.exf4 Nce7 8.Ne5 Nf6 9.O-O` (`2.Nf3` pasa a prof. 22; wrong `8.Nbd2?? Bxd3` y `8.Qb3?? Bxd3`).
6. `lon_g6` (peso 3): `1.d4 g6 2.e4 Bg7 3.Nf3 d6 4.Bf4 Nf6 5.Nc3 O-O 6.h3 Nh5 7.Bh2 Nf6 8.Be2 c6 9.O-O` (`2.e4` por la regla "si no te disputan el centro con `...d5`, ocúpalo con `e4`"; refugio `6.h3` y `7.Bh2` ante `...Nh5`; enroque corto `9.O-O`).
7. `lon_b6` (peso 2): `1.d4 b6 2.e4 Bb7 3.Bd3 e6 4.Nf3 Nf6 5.Qe2 d5 6.e5 Nfd7 7.O-O c5 8.c3` (`2.e4` por la misma regla central; estructura simple con `O-O` y `c3`).

### Defensa Eslava (`eslava`, +7 ramas, total 22)
8. `esl_3qb3` (peso 3): `1.d4 d5 2.c4 c6 3.Qb3 Nf6 4.Nc3 dxc4 5.Qxc4 b5 6.Qd3 e6 7.Nf3 Nbd7 8.e4 b4 9.Na4 Be7 10.Be2 O-O` (wrong `4...Bf5? Qxb7`).
9. `esl_nc3_4qb3` (peso 3, transpone a `esl_3qb3`): `1.d4 d5 2.c4 c6 3.Nc3 Nf6 4.Qb3 dxc4 5.Qxc4 b5 6.Qd3 e6 7.Nf3 Nbd7 8.e4 b4 9.Na4 Be7 10.Be2 O-O` (wrong `4...Bf5? Qxb7`).
10. `esl_bd3_first` (peso 3): `1.d4 d5 2.e3 c6 3.Nf3 Nf6 4.Bd3 Bg4 5.h3 Bh5 6.O-O e6 7.Nbd2 Nbd7 8.c4 Bd6 9.Qc2 O-O` (orden `2.e3` para evitar conflicto con `esl_colle` tras `2.Nf3 Nf6`; wrong `4...Bf5?? 5.Bxf5`).
11. `esl_catalan` (peso 3): `1.d4 d5 2.Nf3 Nf6 3.g3 c6 4.Bg2 Bf5 5.c4 e6 6.Qb3 Qb6 7.c5 Qxb3 8.axb3 Be7 9.O-O O-O` (respeta `2...Nf6` de `esl_colle`; wrongs `6...Nbd7?` y `6...Be7? Qxb7`).
12. `esl_catalan_nh4` (peso 2): `1.d4 d5 2.Nf3 Nf6 3.g3 c6 4.Bg2 Bf5 5.Nh4 Be6 6.c4 g6 7.O-O Bg7 8.Nc3 O-O` (cubre el salto `5.Nh4` en la Catalana evitando `5...e6` que cedía >0,30).
13. `esl_veresov` (peso 3): `1.d4 d5 2.Nc3 Nf6 3.Bg5 c6 4.e3 Bf5 5.Bd3 e6 6.Bxf5 exf5 7.Qf3 h6 8.Bh4 g6 9.Nge2 Nbd7 10.O-O Be7` (`2...Nf6` primero para evitar `2...c6 3.e4! dxe4 4.Nxe4` hacia una Caro-Kann; contra `3.Bf4` sigues con `Bf5`, contra `3.Bg5` armas `3...c6` y conservas la refutación `7.Qf3 h6!`, wrongs `7...Nbd7? Qxf5` y `7...Be7? Bxf6`).
14. `esl_london_qb3` (peso 2): `1.d4 d5 2.Bf4 Nf6 3.e3 Bf5 4.c4 e6 5.Qb3 Nc6 6.Nc3 Bb4 7.Nf3 O-O` (cubre `4.c4` contra Londres: si `5.Nf3` transpone a `esl_london2`, y si `5.Qb3` defiende `b7` tácticamente con `5...Nc6`).

### Otras primeras jugadas negras (`otras_b`, +1 rama, total 3)
15. `ob_g3` (peso 15): `1.g3 c6 2.Bg2 d5 3.Nf3 Nf6 4.c4 Bf5 5.Qb3 Qb6 6.O-O e6 7.d3 Be7 8.Nc3 O-O` (`1...c6` + `2...d5` pasa holgado a prof. 22 evitando la pérdida de `0,34` de `1.g3 d5 2.Bg2 c6/Nf6`, mantiene consistencia total con `ob_nf3` y termina con enroque corto `8...O-O`; wrong `5...e6? Qxb7`).

## 3. Jugadas del usuario existentes que cambiaron (lista explícita)

Al re-verificar todo `DATA.REP` a profundidad 22 aparecieron 2 jugadas de ramas de v2.5.0 por encima del umbral `0,30` (más 11 `alts` entre `0,31` y `0,40` que se limpiaron sin tocar jugadas del usuario):

1. **`londres/lon_dutch` (jugadas 8 y 9)**:
   - `8.c3` (`delta=0,31` a prof. 22) -> **`8.c4`** (`delta=0,00`)
   - `9.Nbd2` -> **`9.Nc3`** (`delta=0,00`, `Nbd2` queda en `alt` con `0,11`)
2. **`eslava/esl_london2` (jugadas 5 a 8)**:
   - `5...Bb4+` (`delta=0,39` a prof. 22) -> **`5...Bxb1`** (`delta=0,00`, mejor del motor y contemplada en el diseño original de v2.5.0)
   - Continuación actualizada: `6.Rxb1 Bb4+ 7.Ke2 Bd6 8.g3 O-O` (en lugar de `6.Nbd2 O-O 7.Rc1 c5 8.dxc5 Ne4`), terminando con enroque corto.

### Migración de progreso (`repReset251`)
Se agregó la IIFE `repReset251()` (mismo patrón que `repReset250`, controlada por `S.rep251`) que borra de `S.rep` únicamente las 6 claves de las posiciones modificadas en `lon_dutch` (jugadas 8 y 9) y `esl_london2` (jugadas 5 a 8), preservando todo el resto del progreso del usuario.

## 4. Versión, PWA y verificación

- **`APP_VERSION = "2.5.1"`** en `index.html` y **`CACHE = 'ajedrez-v2.5.1'`** en `sw.js` (`ENGINE_CACHE` intacto).
- **`tools/verify_250.py --depth 22`** (reporte completo en `tools/verify_250_report.md`):
  - **367 jugadas del usuario** (269 posiciones únicas en `londres`, `eslava`, `otras_b`), **733 `wrongs`**, **647 `alts`** + verificación estructural y de transposiciones en todo `DATA.REP` (incluida `escandinava`, 151 jugadas).
  - **TOTAL FALLAS: 0** (0 estructurales, 0 jugadas usuario > 0,30, 0 wrongs < 0,80, 0 alts > 0,30, 0 textos tácticos, 0 guiones largos `—`).
- **`tools/autopilot_251.py`** (prof. 18, reporte en `tools/autopilot_251_report.md`):
  - **18 setups simulados** cubriendo todos los patrones L1-L3 y E1-E3 de las tablas (160 jugadas del usuario, 156 cubiertas por `DATA.REP`).
  - **0 jugadas con delta > 0,30 NO cubiertas por el repertorio** (y 0 avisos cubiertos > 0,30).
- **Validación JS/Runtime con Node**: sintaxis completa de los 3 `<script>` de `index.html` y `sw.js` OK; replay de las 56 ramas (1022 medias jugadas, 1017 `wrongs`, 951 `alts`) usando el `ChessLib` embebido en `index.html` sin errores; núcleos diarios intactos (`lon_main, lon_qb6, lon_sym` y `esl_nc3, esl_nf3, esl_bg5`).
