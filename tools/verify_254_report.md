# Verificación v2.5.4 · Regla B, rama 5.Qb3 Qb6 y textos

Stockfish 17.1 Lite WASM prof. 22 · 397 posiciones con jugada tuya en todo DATA.REP · 5 jugadas nuevas · 10 wrongs · 2 alts · todo OK

Estructura de todo DATA.REP: legalidad, turnos, final en jugada tuya, transposiciones y textos sin raya larga.

## Rama nueva

| Rama | Jugada | Eval | Mejor | Delta | Estado | Detalles |
|---|---|---:|---|---:|---|---|
| `esl_nc3_5qb3` | `5...Qb6` | -0.13 | `Qb6` (-0.13) | +0.00 | **OK** | e6(-1.46) · Qc7(-0.93) |
| `esl_nc3_5qb3` | `6...axb6` | -0.09 | `axb6` (-0.09) | +0.00 | **OK** | Nbd7(-5.63) · e6(-8.50) |
| `esl_nc3_5qb3` | `7...Nxd5` | -0.07 | `Nxd5` (-0.07) | +0.00 | **OK** | e6(-1.10) · Nbd7(-1.06) |
| `esl_nc3_5qb3` | `8...cxd5` | -0.13 | `cxd5` (-0.13) | +0.00 | **OK** | e6(-5.05) · Ra7(-3.97) |
| `esl_nc3_5qb3` | `9...Nc6` | +0.07 | `Nc6` (+0.07) | +0.00 | **OK** | Rxa2(-5.06) · Bd3(-4.76) · alt f6(0.00) · alt h5(0.14) |

## Afirmaciones de texto

| Afirmación | Estado | Detalle |
|---|---|---|
| Regla B con c6 sosteniendo d5 (5.Qb3): Qb6 a 0,30 o menos de la mejor y Bc8 al menos 0,50 peor | **OK** | mejor `Qb6` (-0.13) · Qb6 +0.00 · Bc8 -0.56 (respecto de la mejor) |
| Regla B tras cxd5 cxd5 con Nc3 (6.Qb3): Bc8 a 0,30 o menos de la mejor; tras Qb6 el blanco responde Nxd5 y gana un peón | **OK** | mejor `Nc6` (-0.32) · Bc8 -0.05 · Qb6 -0.76 (respecto de la mejor) · línea Qb6 Nxd5 Qxb3 Nxf6+ gxf6 · material blancas +1 |
| Final de sc_2nc3: Be7 y Bd6 no son legales; Nec6, f6 y Qd6 a 0,30 o menos de la mejor | **OK** | mejor `Nec6` (+0.58) · Nec6 +0.00 · f6 -0.24 · Qd6 -0.10 (respecto de la mejor) |
| lon_main 9.e4: e5 atacaría a la vez su alfil de d6 y su caballo de f6 | **OK** | d6=b · f6=n |
