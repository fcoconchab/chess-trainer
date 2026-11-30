# Cambios 2.5.0 · Repertorio de sistemas: Sistema Londres + Defensa Eslava

Reemplaza el repertorio activo por un repertorio basado en **sistemas** (armar siempre la misma estructura en las primeras 8 a 10 jugadas, sin teoría larga) y verifica cada jugada nueva con `python-chess` y Stockfish a profundidad 22.

## 1. Qué cambió en el repertorio

- **`DATA.REP` activo (4 aperturas)**:
  - **`londres`** (blancas, nueva): *Sistema Londres* (`1.d4 d5 2.Bf4`), 9 ramas, suma de pesos 100.
  - **`eslava`** (negras, nueva): *Eslava* (`1.d4 d5 2.c4 c6`), 15 ramas, suma de pesos 100.
  - **`escandinava`** (negras, sin cambios): 15 ramas idénticas byte a byte a v2.4.10.
  - **`otras_b`** (negras, reescrita): *Otras primeras jugadas (1.c4, 1.Nf3)* (`1.c4 c6 / 1.Nf3 d5`), 2 ramas (`ob_c4` y `ob_nf3`, peso 50/50).
- **Movidas a `DATA.LATER` ("para más adelante", sin borrar contenido)**:
  - `italiana`, `siciliana`, `francesa`, `escandinava_w`, `carokann_w`, `otras_w`, `gambito`, y el `otras_b` anterior renombrado a `otras_b_gdd` (*Otras primeras jugadas, esquema GDD (para más adelante)*).
  - Sacarlas físicamente de `DATA.REP` evita respuestas contradictorias en `TREE`, *Rival sorpresa* y el analizador de partidas (`1.e4` vs `1.d4`, `2...e6` vs `2...c6`).
- **Configuración diaria y caché PWA**:
  - `ACTIVE = ["escandinava", "eslava", "londres"]`
  - `DAY_BASE = { eslava: 40, londres: 35, escandinava: 25 }`
  - `APP_VERSION = "2.5.0"` en `index.html` (dispara `exits244()` una sola vez para recalcular las salidas de repertorio de tus partidas con el árbol nuevo).
  - `CACHE = 'ajedrez-v2.5.0'` en `sw.js` (`ENGINE_CACHE` intacto para no volver a descargar el motor de 7 MB).
- **Mazos tácticos y finales**: sin cambios respecto de v2.4.10.

## 2. Ramas nuevas

### Sistema Londres (`londres`, 9 ramas)
Esquema: `d4`, `Bf4`, `e3`, `Nf3`, `c3`, `Bd3`/`Be2`, `Nbd2`, `O-O`, con `h3` como refugio del alfil, `Qb3` contra `...Qb6`, y atención a jugar `Bd3` solo si la dama puede recapturar.

1. `lon_main` (peso 25): `1.d4 d5 2.Bf4 Nf6 3.e3 e6 4.Nd2 c5 5.c3 Nc6 6.Ngf3 Bd6 7.Bg3 O-O 8.Bd3 b6 9.e4`
2. `lon_qb6` (peso 18): `1.d4 d5 2.Bf4 Nf6 3.e3 c5 4.c3 Nc6 5.Nd2 Qb6 6.Qb3 c4 7.Qc2 e6 8.e4 Be7 9.Ngf3 O-O 10.Be2`
3. `lon_sym` (peso 17): `1.d4 d5 2.Bf4 Bf5 3.e3 e6 4.Nd2 Nf6 5.Ngf3 Bd6 6.Bg3 O-O 7.c3 c5 8.Be2 Nc6 9.O-O` (enseña la trampa `8.Bd3?? Bxd3` porque `Nd2` tapa a la dama)
4. `lon_kid` (peso 15): `1.d4 Nf6 2.Bf4 g6 3.e3 Bg7 4.Nf3 O-O 5.h3 d6 6.Be2 Nbd7 7.O-O b6 8.c3 Bb7 9.Nbd2`
5. `lon_englund` (peso 8): `1.d4 e5 2.dxe5 Nc6 3.Nf3 Qe7 4.Bf4 Qb4+ 5.Bd2 Qxb2 6.Nc3 Bb4 7.Rb1 Qa3 8.Nd5 Ba5 9.e4` (enseña la trampa `6.Bc3?? Bb4!`)
6. `lon_nf6c5` (peso 5): `1.d4 Nf6 2.Bf4 c5 3.e3 cxd4 4.exd4 d5 5.c3 Nc6 6.Nd2 Bf5 7.Ngf3 e6 8.Be2 Bd6 9.Bxd6 Qxd6 10.O-O`
7. `lon_c5` (peso 5): `1.d4 c5 2.d5 Nf6 3.Nc3 g6 4.e4 d6 5.Nf3 Bg7 6.Be2 O-O 7.O-O`
8. `lon_nh5` (peso 4): `1.d4 d5 2.Bf4 Nf6 3.e3 e6 4.Nd2 c5 5.c3 Nc6 6.Ngf3 Nh5 7.Bg5 f6 8.Bh4 cxd4 9.cxd4 Be7 10.Bd3`
9. `lon_dutch` (peso 3): `1.d4 f5 2.Bf4 Nf6 3.e3 e6 4.Nf3 Be7 5.h3 O-O 6.Be2 b6 7.O-O Bb7 8.c3 d6 9.Nbd2`

### Defensa Eslava (`eslava`, 15 ramas) y Otras primeras jugadas (`otras_b`, 2 ramas)
Mismo esquema que la Escandinava (`d5`, `c6`, `Nf6`, `Bf5` antes de `e6`, `e6`, enroque) con cuatro reglas simples:
- **Regla A**: si el blanco tiene caballo en `c3` y juega `Nf3` o `Bg5` antes de sacar tu alfil, cambias `dxc4`; contra `e3`/`e4` defiendes con `b5`, y contra `a4` vuelves al esquema con `Bf5`.
- **Regla B**: si viene `Qb3` atacando `b7` con caballo blanco en `c3` y tu alfil en `f5`, no defiendas con `Qb6??` (`Nxd5` gana); retira `Bc8`.
- **Regla C**: si la dama blanca puede dar jaque en `b5` (`Qb5+`), juega `c6` antes que `e6`.
- **Regla D**: si un caballo blanco puede saltar a `h4` a cazar tu alfil de `f5`, juega `h6` para darle refugio.

Ramas en `eslava`:
1. `esl_nc3` (peso 19): `1.d4 d5 2.c4 c6 3.Nc3 Nf6 4.e3 Bf5 5.Nf3 e6 6.Bd3 Bxd3 7.Qxd3 Nbd7 8.O-O Be7 9.b3 O-O`
2. `esl_nf3` (peso 15): Regla A con `4.Nf3 dxc4 5.a4 Bf5 6.e3 e6 7.Bxc4 Bb4 8.O-O O-O`
3. `esl_bg5` (peso 12): Regla A con `4.Bg5 dxc4 5.e3 b5 6.a4 Qb6 7.Be2 a5 8.Nf3 Nbd7 9.O-O e6`
4. `esl_cambio` (peso 11): Variante del Cambio (`3.cxd5 cxd5 ... 10.O-O O-O`)
5. `esl_e3` (peso 8): `3.Nf3 Nf6 4.e3 Bf5 5.Nc3 e6 ...` (transpone a `esl_nc3` con respuestas idénticas)
6. `esl_london` (peso 8): Contra Londres `2.Bf4 Nf6 3.e3 Bf5 4.Nf3 e6 5.Bd3 Bxd3 6.Qxd3 c5 ...`
7. `esl_nc3_qb3` (peso 5): Regla B (`5.cxd5 cxd5 6.Qb3 Bc8 ...`)
8. `esl_qb3` (peso 4): Sin `Nc3`, `5.Qb3 Qb6 6.c5 Qc7 7.Nc3 Nbd7 8.Be2 e5 9.O-O Be7`
9. `esl_nf3_e3` (peso 4): Regla A con `4.Nf3 dxc4 5.e3 b5 ...`
10. `esl_nf3_e4` (peso 3): Regla A con `4.Nf3 dxc4 5.e4 b5 ...`
11. `esl_bg5_e4` (peso 3): Regla A con `4.Bg5 dxc4 5.e4 b5 ...`
12. `esl_london2` (peso 3): Contra Londres con `2.Nf3`, `3.Bf4` y `5.c4 Bb4+`
13. `esl_colle` (peso 2): Regla C contra Sistema Colle (`5...c6` antes de `6...e6`)
14. `esl_2bg5` (peso 2): Contra `2.Bg5 c6 3.e3 Bf5 ...`
15. `esl_bdg` (peso 1): Copia exacta de `escandinava/sc_bdg` (`1.d4 d5 2.e4 dxe4 ...`) para garantizar 0 conflictos de transposición.

Ramas en `otras_b`:
- `ob_c4` (peso 50): Contra Inglesa (`1.c4 c6 2.Nf3 d5 ... 6.Be2 h6 ...`, Regla D)
- `ob_nf3` (peso 50): Contra Réti (`1.Nf3 d5 2.g3 Nf6 ... 6.Nbd2 h6 ...`, Regla D)

## 3. Migración de progreso (`repReset250`)

Se agregó una IIFE ejecutada una sola vez (controlada por el flag `S.rep250`):
- Compara el mapa `color|FEN(4 campos) -> jugada del usuario` del repertorio viejo (movido a `DATA.LATER`) contra el `DATA.REP` nuevo.
- Para cada posición compartida cuya jugada esperada cambió, borra `S.rep[clave]` para que vuelva a caja 0 como posición nueva.
- Conserva intacto el progreso de posiciones sin cambios (como toda la Escandinava) y guarda con `save()`, sin volver a ejecutar `repInitFromHistory`.

## 4. Verificación con Stockfish a profundidad 22 (`tools/verify_250.py`)

Se ejecutó `tools/verify_250.py --depth 22 --timeout 45` sobre todas las ramas nuevas/reescritas (26 ramas, 233 jugadas del usuario en 174 posiciones únicas, 466 wrongs, 480 alts finales) más verificación estructural y de transposiciones sobre todo `DATA.REP` (incluida `escandinava`, 151 jugadas).

### Fallas encontradas en la primera corrida (26 en total)
- **Estructurales (legalidad / fin en usuario / transposiciones / guion largo `—`)**: 0
- **Jugadas del usuario (> 0,30)**: **4**
  - `londres/lon_main` `9.O-O` (`delta=0,31`, mejor `9.e4`)
  - `londres/lon_qb6` `8.Ngf3` (`delta=0,33`, mejor `8.e4`)
  - `londres/lon_qb6` `10.e4` (`delta=0,32`, mejor `10.h4`)
  - `londres/lon_nh5` `7.Bg3` (`delta=0,31`, mejor `7.Bg5`)
- **Wrongs (< 0,80)**: **2**
  - `eslava/esl_nc3` `5...e6`: wrong `Qd6` perdía `0,79`
  - `eslava/esl_e3` `5...e6`: wrong `Qd6` perdía `0,79`
- **Alts (> 0,30)**: **18**
  - `lon_main` `5.c3` (`Rb1` `0,36`), `lon_qb6` `10.e4` (`O-O` `0,34`, `h3` `0,48`), `lon_englund` `4.Bf4` (`Nc3` `0,34`), `lon_nf6c5` `6.Nd2` (`Be2` `0,31`), `lon_c5` `7.O-O` (`a4` `0,50`, `Nd2` `0,47`), `lon_nh5` `5.c3` (`Rb1` `0,36`), `lon_dutch` `2.Bf4` (`e4` `0,49`) y `8.c3` (`a3` `0,33`), `esl_nf3` `5...Bf5` (`Nd5` `1,33`), `esl_cambio` `6...Bf5` (`Qb6` `0,33`), `esl_london` `4...e6` (`a5` `0,33`), `esl_nf3_e4` `7...a5` (`Be7` `0,35`), `esl_bg5_e4` `7...g5` (`g6` `0,32`), `esl_london2` `4...e6` (`a5` `0,33`), `esl_2bg5` `4...Bxd3` (`Qc8` `0,32`), `esl_bdg` `9...Nbd7` (`b5` `0,33`).
- **Textos tácticos falsos**: **2**
  - `londres/lon_englund` jugadas `8.Nd5` y `9.e4`: el texto de `Qc1` decía "pierdes la dama", pero tras `Qxc1+` recapturas `Rxc1` (pierde `2,90` / `3,33` por desperdiciar la ventaja ganadora, no la dama).

### Correcciones aplicadas y resultado final
- **Jugadas del usuario cambiadas (3 ramas, 4 fallas resueltas; todas ahora con `delta=0,00` a prof. 22)**:
  1. **`londres/lon_main` jugada 9**: `9.O-O` -> **`9.e4`** (`+0,37`, mejor del motor). Se explicó en `exp` que rompe en el centro aprovechando `8...b6` antes de enrocar, y se actualizó el `end`.
  2. **`londres/lon_qb6` jugadas 8 a 10**: `8.Ngf3 Be7 9.Be2 O-O 10.e4` -> **`8.e4 Be7 9.Ngf3 O-O 10.Be2`** (`+0,68`, `+0,73`, `+0,80`). Adelantar `8.e4` corrige simultáneamente las fallas de la jugada 8 y la jugada 10 manteniendo el esquema completo del Londres.
  3. **`londres/lon_nh5` jugadas 7 a 10**: `7.Bg3 Nxg3 8.hxg3 Be7 9.Bd3 h6 10.O-O` -> **`7.Bg5 f6 8.Bh4 cxd4 9.cxd4 Be7 10.Bd3`** (`+0,18`, `+0,19`, `+0,15`, `+0,29`). Contra `6...Nh5`, `7.Bg5` obliga a debilitar el flanco de rey con `7...f6` y completa el desarrollo con `Bd3`.
- **Wrongs**: en `esl_nc3` y `esl_e3` (`5...e6`), `Qd6` (`-0,79`) se reemplazó por **`Ne4`** (`-1,53`, refutado por `Qb3`).
- **Alts**: eliminadas las 18 alternativas que superaban `0,30`.
- **Textos tácticos**: reescritos los `why` de `Qc1` en `lon_englund` jugadas 8 y 9 (`Qc1? Qxc1+ Rxc1` cambia damas y desperdicia la ventaja ganadora).
- **Re-verificación final a profundidad 22**: **0 fallas** en las 233 jugadas del usuario, 466 wrongs, 480 alts y comprobaciones estructurales/transposiciones (reporte completo en `tools/verify_250_report.md`).

## 5. Desviaciones respecto del documento de diseño

1. **`lon_main` `9.e4` (en vez de `9.O-O`)**: a prof. 22 `9.O-O` quedó a `0,31` de `9.e4`.
2. **`lon_qb6` `8.e4 Be7 9.Ngf3 O-O 10.Be2` (en vez de `8.Ngf3 Be7 9.Be2 O-O 10.O-O`)**: a prof. 22 `8.Ngf3` quedó a `0,33` de `8.e4`.
3. **`lon_nh5` `7.Bg5 f6 8.Bh4 cxd4 9.cxd4 Be7 10.Bd3` (en vez de `7.Bg3 Nxg3 8.hxg3 ...`)**: a prof. 22 `7.Bg3` quedó a `0,31` de `7.Bg5`.
4. **`lon_englund` `9.e4` (en vez de `9.Rb5`)**: a prof. 22 y 24, `9.e4` se confirmó como jugada #1 (`+3,64`).
5. **`esl_bg5_e4` agregada**: sub-rama opcional contemplada en el diseño para cubrir `4.Bg5 dxc4 5.e4 b5` (pesos ajustados a 19 en `esl_nc3` y 2 en `esl_colle` para sumar 100).
6. **Umbral estricto de `wrongs` (`≥ 0,80`)**: errores del borrador con pérdida menor a `0,80` (p. ej. `Qd6` `-0,79` en `esl_nc3`/`esl_e3`) se reemplazaron por errores típicos con pérdida `≥ 0,80`.
7. **Verificación de navegador**: en el entorno local no estaba instalado Playwright, por lo que se validó la sintaxis completa de JavaScript (`index.html` y `sw.js`), el JSON de `DATA`, las referencias a claves movidas a `LATER` y la integridad de `escandinava` y todos los mazos tácticos.

## 6. Mejoras al verificador (`tools/verify_250.py`)

- Pool de hilos (`EnginePool` + `ThreadPoolExecutor`) que evita bloqueos al cierre en Windows.
- Timeout por posición (`--timeout 45`): ante timeout mata y reinicia el proceso de Stockfish de inmediato.
- Guardado parcial en disco cada 50 jugadas (`--cache`, ignorado en `.gitignore`) para reanudar sin perder evaluaciones.
