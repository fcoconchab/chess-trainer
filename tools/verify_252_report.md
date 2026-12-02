# Verificación v2.5.2 · mazo Plan de juego

Stockfish prof. 22 · 21 ítems · 54 comprobaciones · todo OK

Criterios: jugada pedida ≤ 0,30 de la mejor (o mate, o ganadora ≥ +3,00 cuando la mejor también lo es); alternativa aceptada ≤ 0,30 (o ≤ 0,50 si también gana por +1,50 o más); jugada marcada como error ≥ 0,40 peor; jugada desaconsejada en preguntas Sí/No pierde ≥ 1,00.

| Ítem | Comprobación | Eval | Mejor | Estado |
|---|---|---:|---|---|
| `pl_l_hist` | paso 2 · sol Ne5 | +0,65 | Ne5 +0,65 | **OK (Δ +0,00)** |
| `pl_l_hist` | paso 3 · sol dxe5 | +0,66 | dxe5 +0,66 | **OK (Δ +0,00)** |
| `pl_l_hist` | paso 3 · error Bxe5 | +0,14 | dxe5 +0,66 | **OK (Δ -0,52)** |
| `pl_l_hist` | paso 5 · sol Qh5 | +0,67 | Qh5 +0,67 | **OK (Δ +0,00)** |
| `pl_l_hist` | paso 5 · alt e4 | +0,47 | Qh5 +0,67 | **OK (Δ -0,20)** |
| `pl_l_qe7` | paso 2 · sol Ne5 | +0,31 | Ne5 +0,31 | **OK (Δ +0,00)** |
| `pl_l_qe7` | paso 2 · error O-O | -0,17 | Ne5 +0,31 | **OK (Δ -0,48)** |
| `pl_l_re8` | paso 1 · sol Ne5 | +0,46 | Ne5 +0,46 | **OK (Δ +0,00)** |
| `pl_l_re8` | paso 1 · error O-O | -0,11 | Ne5 +0,46 | **OK (Δ -0,57)** |
| `pl_l_re8` | paso 1 · error e4 | -0,18 | Ne5 +0,46 | **OK (Δ -0,64)** |
| `pl_l_qc7` | paso 2 · ¿Ne5? | -1,76 | dxc5 +0,88 | **OK (pierde -2,64)** |
| `pl_l_fork1` | paso 1 · sol dxe5 | +6,18 | dxe5 +6,18 | **OK (Δ +0,00)** |
| `pl_l_fork1` | paso 1 · error Bxe5 | +0,00 | dxe5 +6,18 | **OK (Δ -6,18)** |
| `pl_l_fork2` | paso 1 · sol dxe5 | +5,97 | dxe5 +5,97 | **OK (Δ +0,00)** |
| `pl_l_fork2` | paso 1 · error Bxe5 | +0,14 | dxe5 +5,97 | **OK (Δ -5,83)** |
| `pl_l_nxc6` | paso 1 · sol Nxc6 | +7,06 | Nxc6 +7,06 | **OK (Δ +0,00)** |
| `pl_l_nxc6` | paso 1 · sol Bxh7+ | +6,56 | Nxc6 +7,06 | **OK (Δ -0,50)** |
| `pl_l_mate` | paso 1 · sol Qxh7+ | +M | Qxh7+ +M | **OK (Δ +0,00)** |
| `pl_l_mate` | paso 2 · sol Qh8# | +M | Qh8# +M | **OK (Δ +0,00)** |
| `pl_l_mate2` | paso 1 · sol Qxh7# | +M | Qxh7# +M | **OK (Δ +0,00)** |
| `pl_l_mate2` | paso 1 · sol Bxh7+ | +M | Qxh7# +M | **OK (Δ -0,01)** |
| `pl_l_exf6` | paso 1 · sol exf6 | +9,09 | exf6 +9,09 | **OK (Δ +0,00)** |
| `pl_l_bxh6` | paso 1 · sol Bxh6 | +2,36 | Bxh6 +2,36 | **OK (Δ +0,00)** |
| `pl_l_qh5` | paso 1 · sol Qh5 | +0,67 | Qh5 +0,67 | **OK (Δ +0,00)** |
| `pl_l_qh5` | paso 1 · alt e4 | +0,47 | Qh5 +0,67 | **OK (Δ -0,20)** |
| `pl_l_f4` | paso 2 · sol f4 | +0,48 | f4 +0,48 | **OK (Δ +0,00)** |
| `pl_l_f4` | paso 2 · error O-O | -1,13 | f4 +0,48 | **OK (Δ -1,61)** |
| `pl_l_bc2` | paso 1 · sol Bc2 | +0,97 | Bc2 +0,97 | **OK (Δ +0,00)** |
| `pl_l_bc2` | paso 1 · error Be2 | +0,23 | Bc2 +0,97 | **OK (Δ -0,74)** |
| `pl_l_bc2` | paso 1 · error Bb1 | +0,41 | Bc2 +0,97 | **OK (Δ -0,56)** |
| `pl_l_exd4` | paso 1 · sol exd4 | +0,46 | exd4 +0,46 | **OK (Δ +0,00)** |
| `pl_e_hist` | paso 2 · sol dxe4 | -0,06 | dxe4 -0,06 | **OK (Δ +0,00)** |
| `pl_e_hist` | paso 2 · alt Nxe4 | -0,16 | dxe4 -0,06 | **OK (Δ -0,10)** |
| `pl_e_hist` | paso 3 · sol c5 | -0,09 | e5 -0,02 | **OK (Δ -0,07)** |
| `pl_e_hist` | paso 3 · sol e5 | -0,02 | e5 -0,02 | **OK (Δ +0,00)** |
| `pl_e_noe5` | paso 1 · ¿e5? | -2,83 | Rfe8 -0,08 | **OK (pierde -2,75)** |
| `pl_e_noe5` | paso 2 · sol Rfe8 | -0,08 | Rfe8 -0,08 | **OK (Δ +0,00)** |
| `pl_e_noe5` | paso 2 · sol h6 | -0,10 | Rfe8 -0,08 | **OK (Δ -0,02)** |
| `pl_e_noe5` | paso 2 · sol Rfd8 | -0,12 | Rfe8 -0,08 | **OK (Δ -0,04)** |
| `pl_e_noe5` | paso 2 · sol Qa5 | -0,12 | Rfe8 -0,08 | **OK (Δ -0,04)** |
| `pl_e_qb6` | paso 1 · ¿Qb6? | -7,12 | Bxg3 +0,06 | **OK (pierde -7,18)** |
| `pl_e_qb6` | paso 2 · sol Bxg3 | +0,06 | Bxg3 +0,06 | **OK (Δ +0,00)** |
| `pl_e_qb6` | paso 2 · alt b6 | -0,01 | Bxg3 +0,06 | **OK (Δ -0,07)** |
| `pl_e_qb6` | paso 2 · alt Rc8 | +0,03 | Bxg3 +0,06 | **OK (Δ -0,03)** |
| `pl_e_qb6` | paso 2 · alt h6 | +0,00 | Bxg3 +0,06 | **OK (Δ -0,06)** |
| `pl_e_bxe5` | paso 1 · ¿Nxe5? | -5,74 | Bxe5 +0,46 | **OK (pierde -6,20)** |
| `pl_e_bxe5` | paso 2 · sol Bxe5 | +0,46 | Bxe5 +0,46 | **OK (Δ +0,00)** |
| `pl_e_bxe5` | paso 2 · error Nd7 | -6,28 | Bxe5 +0,46 | **OK (Δ -6,74)** |
| `pl_e_nxe5` | paso 1 · sol Nxe5 | +1,87 | Nxe5 +1,87 | **OK (Δ +0,00)** |
| `pl_e_nxe5` | paso 1 · alt Bxe5 | +1,80 | Nxe5 +1,87 | **OK (Δ -0,07)** |
| `pl_e_nxe5` | paso 1 · error Qc7 | -0,10 | Nxe5 +1,87 | **OK (Δ -1,97)** |
| `pl_e_ne4` | paso 1 · sol Ne4 | -0,34 | Bg6 -0,37 | **OK (Δ +0,03)** |
| `pl_e_ne4` | paso 1 · sol Bg6 | -0,37 | Bg6 -0,37 | **OK (Δ +0,00)** |
| `pl_e_ne4` | paso 1 · alt Nbd7 | -0,45 | Bg6 -0,37 | **OK (Δ -0,08)** |
