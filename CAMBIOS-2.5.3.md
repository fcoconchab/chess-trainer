# Cambios 2.5.3 · Ramas hasta el comienzo del ataque

Las ramas del Sistema Londres y la Eslava terminaban en el enroque. Ahora siguen hasta la primera jugada del plan de medio juego (`Ne5`, `e4`, `e5`, `h4` con blancas; `c5`, `e5`, `Ne4`, `b4` con negras), siempre que el motor la apruebe. Así cada rama termina donde empieza el ataque y enlaza con el mazo Plan de juego de la 2.5.2.

## 1. Cómo se eligieron las jugadas

- Desde el final de cada rama, el rival juega una de sus 3 mejores jugadas (a 0,50 o menos de la mejor) y tú juegas una jugada del plan solo si está a 0,20 o menos de la mejor (prof. 20). Se permiten hasta dos ciclos rival-tú; si en ese margen no aparece una jugada del plan, la rama queda igual.
- Cada jugada tuya nueva tiene su explicación, dos errores típicos con su porqué (para el modo Guiado) y las alternativas que el motor da por buenas.
- La rama termina siempre en jugada tuya y el texto final pasa a "Señal de ataque" o "Señal de contraataque" con el plan siguiente.

## 2. Ramas alargadas (25)

- `lon_main` (londres): 9...Nh5 10.e5
- `lon_qb6` (londres): 10...h6 11.e5
- `lon_c5` (londres): 7...e6 8.Bf4 8...Ne8 9.e5
- `lon_c6_qb6` (londres): 9...dxc4 10.Ne5
- `lon_2c5` (londres): 10...h6 11.e5
- `lon_d6_qb6` (londres): 8...Be6 9.e4
- `lon_bd6_qb6` (londres): 10...Qc7 11.e4
- `lon_g6` (londres): 9...a5 10.a3 10...Nbd7 11.e5
- `lon_b6` (londres): 8...Be7 9.h4
- `esl_nc3` (eslava): 10.e4 10...dxe4 11.Nxe4 11...e5
- `esl_nf3` (eslava): 9.Qe2 9...Ne4
- `esl_e3` (eslava): 10.e4 10...dxe4 11.Nxe4 11...e5
- `esl_nf3_e3` (eslava): 10.Qe2 10...Nbd7 11.b3 11...c5
- `esl_nf3_e4` (eslava): 9.a4 9...b4
- `esl_bg5_e4` (eslava): 10.O-O 10...a5 11.h4 11...b4
- `esl_london2` (eslava): 9.Qb3 9...c5
- `esl_colle` (eslava): 9.e4 9...dxe4 10.Nxe4 10...c5
- `esl_2bg5` (eslava): 10.h3 10...c5
- `esl_bdg` (eslava): 11.h4 11...b4
- `esl_3qb3` (eslava): 11.O-O 11...c5
- `esl_nc3_4qb3` (eslava): 11.O-O 11...c5
- `esl_bd3_first` (eslava): 10.a4 10...c5
- `esl_catalan` (eslava): 10.Bd2 10...Ne4
- `esl_catalan_nh4` (eslava): 9.h3 9...Ne4
- `esl_veresov` (eslava): 11.Nc1 11...Ne4

## 3. Ramas sin cambios (13)

En estas el motor no aprueba una jugada de ataque en las dos jugadas siguientes: forzarla te enseñaría algo peor. Terminan como antes y el final de la rama sigue enlazando con el plan.

- `lon_sym`, `lon_kid`, `lon_englund`, `lon_nf6c5`, `lon_nh5`, `lon_dutch`, `lon_bf5_bd3`, `esl_bg5`, `esl_cambio`, `esl_london`, `esl_nc3_qb3`, `esl_qb3`, `esl_london_qb3`

## 4. Verificación

- `python tools/verify_253.py` (Stockfish prof. 22): estructura de todo `DATA.REP` (legalidad, turnos, final en jugada tuya en londres/eslava/otras_b, transposiciones, sin raya larga) y motor en las 32 jugadas nuevas tuyas: jugada ≤ 0,30 de la mejor, 64 errores ≥ 0,80 con textos tácticos coherentes, 67 alternativas ≤ 0,30. Todo OK.
- Probado en Chromium: `lon_main`, `lon_c5` y `esl_nc3` completas en modo Tablero, sin errores.

## 5. Efecto en el repaso
- El repaso de aperturas guarda cada jugada por su posición (FEN): las jugadas nuevas aparecen como vencidas la primera vez y después siguen su propio calendario. No hace falta migración.
- Al terminar una rama que llega al ataque, la tarjeta del plan dice "El ataque empezó. ¿Cómo sigue?".
- `APP_VERSION` 2.5.3 y caché del service worker `ajedrez-v2.5.3`.
