# Verificación v2.5.7 · ramas principales y planes de medio juego

Stockfish 17.1 lite (WASM), profundidad 22. 404 posiciones tuyas revisadas en la estructura de DATA.REP. 520 comprobaciones · todo OK

Criterios: tu jugada y alternativas a 0,30 o menos de la mejor; errores al menos 0,40 peores y su réplica citada a 0,30 o menos de la mejor réplica; jugadas del rival a 1,00 o menos de su mejor (en Castiga, al menos 1,00 peores: errores de verdad); planes con los criterios de verify_252 y posición = final de una rama + jugadas del rival (o plan B, otra estructura).

| Dónde | Qué | Eval | Mejor | Estado | Detalle |
|---|---|---:|---|---|---|
| lon_main 1 d4 | tu jugada | +0,24 | e4 +0,37 | **OK** | Δ -0,13 |
| lon_main 1 d4 | alt e4 | +0,37 | e4 +0,37 | **OK** | Δ +0,00 |
| lon_main 1 d4 | alt Nf3 | +0,29 | e4 +0,37 | **OK** | Δ -0,08 |
| lon_main 1 d4 | alt e3 | +0,16 | e4 +0,37 | **OK** | Δ -0,21 |
| lon_main 1 d4 | error g4 | -1,08 | e4 +0,37 | **OK** | Δ -1,45 |
| lon_main 1 d4 | error f3 | -0,58 | e4 +0,37 | **OK** | Δ -0,95 |
| lon_main 1... d5 | rival | +0,43 | d5 +0,43 | **OK** | Δ +0,00 |
| lon_main 2 Bf4 | tu jugada | +0,20 | c4 +0,39 | **OK** | Δ -0,19 |
| lon_main 2 Bf4 | alt c4 | +0,39 | c4 +0,39 | **OK** | Δ +0,00 |
| lon_main 2 Bf4 | alt Nf3 | +0,35 | c4 +0,39 | **OK** | Δ -0,04 |
| lon_main 2 Bf4 | alt e3 | +0,20 | c4 +0,39 | **OK** | Δ -0,19 |
| lon_main 2 Bf4 | error Bh6 | -4,31 | c4 +0,39 | **OK** | Δ -4,70 |
| lon_main 2 Bf4 | error g4 | -1,48 | c4 +0,39 | **OK** | Δ -1,87 |
| lon_main 2... Nf6 | rival | +0,19 | c5 +0,26 | **OK** | Δ +0,07 |
| lon_main 3 e3 | tu jugada | +0,15 | e3 +0,15 | **OK** | Δ +0,00 |
| lon_main 3 e3 | alt Nd2 | +0,15 | e3 +0,15 | **OK** | Δ +0,00 |
| lon_main 3 e3 | alt Nf3 | +0,18 | e3 +0,15 | **OK** | Δ +0,03 |
| lon_main 3 e3 | alt c3 | +0,08 | e3 +0,15 | **OK** | Δ -0,07 |
| lon_main 3 e3 | error Bxc7 | -3,91 | e3 +0,15 | **OK** | Δ -4,06 |
| lon_main 3 e3 | error Bd6 | -4,95 | e3 +0,15 | **OK** | Δ -5,10 |
| lon_main 3... e6 | rival | +0,13 | e6 +0,13 | **OK** | Δ +0,00 |
| lon_main 4 Nd2 | tu jugada | +0,09 | Nf3 +0,30 | **OK** | Δ -0,21 |
| lon_main 4 Nd2 | alt Nf3 | +0,30 | Nf3 +0,30 | **OK** | Δ +0,00 |
| lon_main 4 Nd2 | alt c3 | +0,10 | Nf3 +0,30 | **OK** | Δ -0,20 |
| lon_main 4 Nd2 | alt Be2 | +0,17 | Nf3 +0,30 | **OK** | Δ -0,13 |
| lon_main 4 Nd2 | error Bxc7 | -3,60 | Nf3 +0,30 | **OK** | Δ -3,90 |
| lon_main 4 Nd2 | error Qg4 | -6,45 | Nf3 +0,30 | **OK** | Δ -6,75 |
| lon_main 4... c5 | rival | +0,11 | c5 +0,11 | **OK** | Δ +0,00 |
| lon_main 5 c3 | tu jugada | +0,13 | c3 +0,13 | **OK** | Δ +0,00 |
| lon_main 5 c3 | alt Ngf3 | +0,05 | c3 +0,13 | **OK** | Δ -0,08 |
| lon_main 5 c3 | alt a4 | -0,05 | c3 +0,13 | **OK** | Δ -0,18 |
| lon_main 5 c3 | error Qg4 | -5,89 | c3 +0,13 | **OK** | Δ -6,02 |
| lon_main 5 c3 | error Qh5 | -5,63 | c3 +0,13 | **OK** | Δ -5,76 |
| lon_main 5... Nc6 | rival | +0,26 | Bd6 +0,09 | **OK** | Δ -0,17 |
| lon_main 6 Ngf3 | tu jugada | +0,25 | Ngf3 +0,25 | **OK** | Δ +0,00 |
| lon_main 6 Ngf3 | alt Bd3 | +0,06 | Ngf3 +0,25 | **OK** | Δ -0,19 |
| lon_main 6 Ngf3 | alt Bg3 | +0,03 | Ngf3 +0,25 | **OK** | Δ -0,22 |
| lon_main 6 Ngf3 | error Qg4 | -6,07 | Ngf3 +0,25 | **OK** | Δ -6,32 |
| lon_main 6 Ngf3 | error Qh5 | -6,11 | Ngf3 +0,25 | **OK** | Δ -6,36 |
| lon_main 6... Bd6 | rival | +0,32 | Bd6 +0,32 | **OK** | Δ +0,00 |
| lon_main 7 Bg3 | tu jugada | +0,33 | Bg3 +0,33 | **OK** | Δ +0,00 |
| lon_main 7 Bg3 | error Qb1 | -1,01 | Bg3 +0,33 | **OK** | Δ -1,34 |
| lon_main 7 Bg3 | error Ba6 | -3,57 | Bg3 +0,33 | **OK** | Δ -3,90 |
| lon_main 7... O-O | rival | +0,26 | O-O +0,26 | **OK** | Δ +0,00 |
| lon_main 8 Bd3 | tu jugada | +0,23 | Bd3 +0,23 | **OK** | Δ +0,00 |
| lon_main 8 Bd3 | error Ba6 | -3,78 | Bd3 +0,23 | **OK** | Δ -4,01 |
| lon_main 8 Bd3 | error Bc4 | -3,28 | Bd3 +0,23 | **OK** | Δ -3,51 |
| lon_main 8... b6 | rival | +0,26 | b6 +0,26 | **OK** | Δ +0,00 |
| lon_main 9 e4 | tu jugada | +0,18 | e4 +0,18 | **OK** | Δ +0,00 |
| lon_main 9 e4 | error Bxh7+ | -3,32 | e4 +0,18 | **OK** | Δ -3,50 |
| lon_main 9 e4 | error Qb3 | -1,00 | e4 +0,18 | **OK** | Δ -1,18 |
| lon_main 9... Nh5 | rival | +0,34 | Be7 +0,25 | **OK** | Δ -0,09 |
| lon_main 10 e5 | tu jugada | +0,27 | e5 +0,27 | **OK** | Δ +0,00 |
| lon_main 10 e5 | alt Bb5 | +0,32 | e5 +0,27 | **OK** | Δ +0,05 |
| lon_main 10 e5 | error Nc4 | -3,51 | e5 +0,27 | **OK** | Δ -3,78 |
| lon_main 10 e5 | error Bc4 | -3,52 | e5 +0,27 | **OK** | Δ -3,79 |
| lon_main 10... Be7 | rival | +0,26 | Be7 +0,26 | **OK** | Δ +0,00 |
| lon_main 11 O-O | tu jugada | +0,13 | Ng5 +0,35 | **OK** | Δ -0,22 |
| lon_main 11 O-O | alt Ng5 | +0,35 | Ng5 +0,35 | **OK** | Δ +0,00 |
| lon_main 11 O-O | alt Qe2 | +0,10 | Ng5 +0,35 | **OK** | Δ -0,25 |
| lon_main 11 O-O | error Bxh7+ | -3,33 | Ng5 +0,35 | **OK** | Δ -3,68 |
| lon_main 11 O-O | error Qb3 | -2,05 | Ng5 +0,35 | **OK** | Δ -2,40 |
| lon_qb6 1 d4 | tu jugada | +0,24 | e4 +0,37 | **OK** | Δ -0,13 |
| lon_qb6 1 d4 | alt e4 | +0,37 | e4 +0,37 | **OK** | Δ +0,00 |
| lon_qb6 1 d4 | alt Nf3 | +0,29 | e4 +0,37 | **OK** | Δ -0,08 |
| lon_qb6 1 d4 | alt e3 | +0,16 | e4 +0,37 | **OK** | Δ -0,21 |
| lon_qb6 1 d4 | error g4 | -1,08 | e4 +0,37 | **OK** | Δ -1,45 |
| lon_qb6 1 d4 | error f3 | -0,58 | e4 +0,37 | **OK** | Δ -0,95 |
| lon_qb6 1... d5 | rival | +0,43 | d5 +0,43 | **OK** | Δ +0,00 |
| lon_qb6 2 Bf4 | tu jugada | +0,20 | c4 +0,39 | **OK** | Δ -0,19 |
| lon_qb6 2 Bf4 | alt c4 | +0,39 | c4 +0,39 | **OK** | Δ +0,00 |
| lon_qb6 2 Bf4 | alt Nf3 | +0,35 | c4 +0,39 | **OK** | Δ -0,04 |
| lon_qb6 2 Bf4 | alt e3 | +0,20 | c4 +0,39 | **OK** | Δ -0,19 |
| lon_qb6 2 Bf4 | error Bh6 | -4,31 | c4 +0,39 | **OK** | Δ -4,70 |
| lon_qb6 2 Bf4 | error g4 | -1,48 | c4 +0,39 | **OK** | Δ -1,87 |
| lon_qb6 2... Nf6 | rival | +0,19 | c5 +0,26 | **OK** | Δ +0,07 |
| lon_qb6 3 e3 | tu jugada | +0,15 | e3 +0,15 | **OK** | Δ +0,00 |
| lon_qb6 3 e3 | alt Nd2 | +0,15 | e3 +0,15 | **OK** | Δ +0,00 |
| lon_qb6 3 e3 | alt Nf3 | +0,18 | e3 +0,15 | **OK** | Δ +0,03 |
| lon_qb6 3 e3 | alt c3 | +0,08 | e3 +0,15 | **OK** | Δ -0,07 |
| lon_qb6 3 e3 | error Bxc7 | -3,91 | e3 +0,15 | **OK** | Δ -4,06 |
| lon_qb6 3 e3 | error Bd6 | -4,95 | e3 +0,15 | **OK** | Δ -5,10 |
| lon_qb6 3... c5 | rival | +0,07 | e6 +0,13 | **OK** | Δ +0,06 |
| lon_qb6 4 c3 | tu jugada | -0,15 | Nf3 +0,10 | **OK** | Δ -0,25 |
| lon_qb6 4 c3 | alt Nf3 | +0,10 | Nf3 +0,10 | **OK** | Δ +0,00 |
| lon_qb6 4 c3 | alt Nd2 | +0,12 | Nf3 +0,10 | **OK** | Δ +0,02 |
| lon_qb6 4 c3 | alt dxc5 | +0,12 | Nf3 +0,10 | **OK** | Δ +0,02 |
| lon_qb6 4 c3 | error Qf3 | -1,25 | Nf3 +0,10 | **OK** | Δ -1,35 |
| lon_qb6 4 c3 | error Qg4 | -6,15 | Nf3 +0,10 | **OK** | Δ -6,25 |
| lon_qb6 4... Nc6 | rival | -0,17 | Qb6 -0,08 | **OK** | Δ +0,09 |
| lon_qb6 5 Nd2 | tu jugada | -0,07 | Nf3 -0,16 | **OK** | Δ +0,09 |
| lon_qb6 5 Nd2 | alt Nf3 | -0,16 | Nf3 -0,16 | **OK** | Δ +0,00 |
| lon_qb6 5 Nd2 | error Qf3 | -1,37 | Nf3 -0,16 | **OK** | Δ -1,21 |
| lon_qb6 5 Nd2 | error Qg4 | -6,20 | Nf3 -0,16 | **OK** | Δ -6,04 |
| lon_qb6 5... Qb6 | rival | +0,27 | Bf5 -0,10 | **OK** | Δ -0,37 |
| lon_qb6 6 Qb3 | tu jugada | +0,27 | Qb3 +0,27 | **OK** | Δ +0,00 |
| lon_qb6 6 Qb3 | error Qa4 | -0,66 | Qb3 +0,27 | **OK** | Δ -0,93 |
| lon_qb6 6 Qb3 | error Qe2 | -1,95 | Qb3 +0,27 | **OK** | Δ -2,22 |
| lon_qb6 6... c4 | rival | +0,48 | g6 +0,25 | **OK** | Δ -0,23 |
| lon_qb6 7 Qc2 | tu jugada | +0,46 | Qc2 +0,46 | **OK** | Δ +0,00 |
| lon_qb6 7 Qc2 | error Qxc4 | -5,22 | Qc2 +0,46 | **OK** | Δ -5,68 |
| lon_qb6 7 Qc2 | error Bxc4 | -2,42 | Qc2 +0,46 | **OK** | Δ -2,88 |
| lon_qb6 7... e6 | rival | +0,52 | g6 +0,44 | **OK** | Δ -0,08 |
| lon_qb6 8 e4 | tu jugada | +0,38 | Be2 +0,53 | **OK** | Δ -0,15 |
| lon_qb6 8 e4 | alt h4 | +0,42 | Be2 +0,53 | **OK** | Δ -0,11 |
| lon_qb6 8 e4 | error Qxh7 | -6,26 | Be2 +0,53 | **OK** | Δ -6,79 |
| lon_qb6 8 e4 | error Bxc4 | -2,35 | Be2 +0,53 | **OK** | Δ -2,88 |
| lon_qb6 8... Be7 | rival | +0,53 | Be7 +0,53 | **OK** | Δ +0,00 |
| lon_qb6 9 Ngf3 | tu jugada | +0,49 | Ngf3 +0,49 | **OK** | Δ +0,00 |
| lon_qb6 9 Ngf3 | alt e5 | +0,43 | Ngf3 +0,49 | **OK** | Δ -0,06 |
| lon_qb6 9 Ngf3 | error Bxc4 | -2,40 | Ngf3 +0,49 | **OK** | Δ -2,89 |
| lon_qb6 9 Ngf3 | error Bc7 | -4,26 | Ngf3 +0,49 | **OK** | Δ -4,75 |
| lon_qb6 9... O-O | rival | +0,65 | Qd8 +0,42 | **OK** | Δ -0,23 |
| lon_qb6 10 Be2 | tu jugada | +0,59 | e5 +0,59 | **OK** | Δ +0,00 |
| lon_qb6 10 Be2 | alt e5 | +0,59 | e5 +0,59 | **OK** | Δ +0,00 |
| lon_qb6 10 Be2 | error Bxc4 | -2,22 | e5 +0,59 | **OK** | Δ -2,81 |
| lon_qb6 10 Be2 | error Bc7 | -4,09 | e5 +0,59 | **OK** | Δ -4,68 |
| lon_qb6 10... h6 | rival | +0,72 | Nxe4 +0,47 | **OK** | Δ -0,25 |
| lon_qb6 11 e5 | tu jugada | +0,89 | e5 +0,89 | **OK** | Δ +0,00 |
| lon_qb6 11 e5 | alt O-O | +0,78 | e5 +0,89 | **OK** | Δ -0,11 |
| lon_qb6 11 e5 | error Bxc4 | -2,31 | e5 +0,89 | **OK** | Δ -3,20 |
| lon_qb6 11 e5 | error Bd6 | -2,12 | e5 +0,89 | **OK** | Δ -3,01 |
| lon_qb6 11... Nd7 | rival | +0,90 | Nh7 +0,84 | **OK** | Δ -0,06 |
| lon_qb6 12 O-O | tu jugada | +0,75 | h4 +0,77 | **OK** | Δ -0,02 |
| lon_qb6 12 O-O | alt h4 | +0,77 | h4 +0,77 | **OK** | Δ +0,00 |
| lon_qb6 12 O-O | error Qh7+ | -5,88 | h4 +0,77 | **OK** | Δ -6,65 |
| lon_qb6 12 O-O | error Bxc4 | -1,68 | h4 +0,77 | **OK** | Δ -2,45 |
| lon_2c5 1 d4 | tu jugada | +0,24 | e4 +0,37 | **OK** | Δ -0,13 |
| lon_2c5 1 d4 | alt e4 | +0,37 | e4 +0,37 | **OK** | Δ +0,00 |
| lon_2c5 1 d4 | alt Nf3 | +0,29 | e4 +0,37 | **OK** | Δ -0,08 |
| lon_2c5 1 d4 | alt e3 | +0,16 | e4 +0,37 | **OK** | Δ -0,21 |
| lon_2c5 1 d4 | error g4 | -1,08 | e4 +0,37 | **OK** | Δ -1,45 |
| lon_2c5 1 d4 | error f3 | -0,58 | e4 +0,37 | **OK** | Δ -0,95 |
| lon_2c5 1... d5 | rival | +0,43 | d5 +0,43 | **OK** | Δ +0,00 |
| lon_2c5 2 Bf4 | tu jugada | +0,20 | c4 +0,39 | **OK** | Δ -0,19 |
| lon_2c5 2 Bf4 | alt c4 | +0,39 | c4 +0,39 | **OK** | Δ +0,00 |
| lon_2c5 2 Bf4 | alt Nf3 | +0,35 | c4 +0,39 | **OK** | Δ -0,04 |
| lon_2c5 2 Bf4 | alt e3 | +0,20 | c4 +0,39 | **OK** | Δ -0,19 |
| lon_2c5 2 Bf4 | error Bh6 | -4,31 | c4 +0,39 | **OK** | Δ -4,70 |
| lon_2c5 2 Bf4 | error g4 | -1,48 | c4 +0,39 | **OK** | Δ -1,87 |
| lon_2c5 2... c5 | rival | +0,26 | c5 +0,26 | **OK** | Δ +0,00 |
| lon_2c5 3 e3 | tu jugada | +0,13 | e3 +0,13 | **OK** | Δ +0,00 |
| lon_2c5 3 e3 | alt c3 | -0,03 | e3 +0,13 | **OK** | Δ -0,16 |
| lon_2c5 3 e3 | alt Nf3 | +0,03 | e3 +0,13 | **OK** | Δ -0,10 |
| lon_2c5 3 e3 | error g4 | -1,61 | e3 +0,13 | **OK** | Δ -1,74 |
| lon_2c5 3 e3 | error f3 | -1,01 | e3 +0,13 | **OK** | Δ -1,14 |
| lon_2c5 3... Nf6 | rival | +0,11 | Nc6 +0,01 | **OK** | Δ -0,10 |
| lon_2c5 4 c3 | tu jugada | -0,15 | Nf3 +0,10 | **OK** | Δ -0,25 |
| lon_2c5 4 c3 | alt Nf3 | +0,10 | Nf3 +0,10 | **OK** | Δ +0,00 |
| lon_2c5 4 c3 | alt Nd2 | +0,12 | Nf3 +0,10 | **OK** | Δ +0,02 |
| lon_2c5 4 c3 | alt dxc5 | +0,12 | Nf3 +0,10 | **OK** | Δ +0,02 |
| lon_2c5 4 c3 | error Qf3 | -1,25 | Nf3 +0,10 | **OK** | Δ -1,35 |
| lon_2c5 4 c3 | error Qg4 | -6,15 | Nf3 +0,10 | **OK** | Δ -6,25 |
| lon_2c5 4... Qb6 | rival | -0,08 | Qb6 -0,08 | **OK** | Δ +0,00 |
| lon_2c5 5 Qb3 | tu jugada | -0,13 | Qc2 -0,11 | **OK** | Δ -0,02 |
| lon_2c5 5 Qb3 | alt Qc2 | -0,11 | Qc2 -0,11 | **OK** | Δ +0,00 |
| lon_2c5 5 Qb3 | error Bd3 | -1,69 | Qc2 -0,11 | **OK** | Δ -1,58 |
| lon_2c5 5 Qb3 | error Nf3 | -1,03 | Qc2 -0,11 | **OK** | Δ -0,92 |
| lon_2c5 5... c4 | rival | -0,12 | c4 -0,12 | **OK** | Δ +0,00 |
| lon_2c5 6 Qc2 | tu jugada | -0,24 | Qxb6 -0,19 | **OK** | Δ -0,05 |
| lon_2c5 6 Qc2 | error Qxc4 | -5,37 | Qxb6 -0,19 | **OK** | Δ -5,18 |
| lon_2c5 6 Qc2 | error Bxc4 | -2,47 | Qxb6 -0,19 | **OK** | Δ -2,28 |
| lon_2c5 6... Nc6 | rival | +0,29 | g6 -0,15 | **OK** | Δ -0,44 |
| lon_2c5 7 Nd2 | tu jugada | +0,43 | b3 (prof. 26) +0,35 | **OK** | Δ +0,08 |
| lon_2c5 7 Nd2 | error g4 | -1,67 | b3 +0,31 | **OK** | Δ -1,98 |
| lon_2c5 7 Nd2 | error f3 | -2,01 | b3 +0,31 | **OK** | Δ -2,32 |
| lon_2c5 7... e6 | rival | +0,52 | g6 +0,44 | **OK** | Δ -0,08 |
| lon_2c5 8 e4 | tu jugada | +0,38 | Be2 +0,53 | **OK** | Δ -0,15 |
| lon_2c5 8 e4 | alt h4 | +0,42 | Be2 +0,53 | **OK** | Δ -0,11 |
| lon_2c5 8 e4 | error Qxh7 | -6,26 | Be2 +0,53 | **OK** | Δ -6,79 |
| lon_2c5 8 e4 | error Bxc4 | -2,35 | Be2 +0,53 | **OK** | Δ -2,88 |
| lon_2c5 8... Be7 | rival | +0,53 | Be7 +0,53 | **OK** | Δ +0,00 |
| lon_2c5 9 Ngf3 | tu jugada | +0,49 | Ngf3 +0,49 | **OK** | Δ +0,00 |
| lon_2c5 9 Ngf3 | alt e5 | +0,43 | Ngf3 +0,49 | **OK** | Δ -0,06 |
| lon_2c5 9 Ngf3 | error Bxc4 | -2,40 | Ngf3 +0,49 | **OK** | Δ -2,89 |
| lon_2c5 9 Ngf3 | error Bc7 | -4,26 | Ngf3 +0,49 | **OK** | Δ -4,75 |
| lon_2c5 9... O-O | rival | +0,65 | Qd8 +0,42 | **OK** | Δ -0,23 |
| lon_2c5 10 Be2 | tu jugada | +0,59 | e5 +0,59 | **OK** | Δ +0,00 |
| lon_2c5 10 Be2 | alt e5 | +0,59 | e5 +0,59 | **OK** | Δ +0,00 |
| lon_2c5 10 Be2 | error Bxc4 | -2,22 | e5 +0,59 | **OK** | Δ -2,81 |
| lon_2c5 10 Be2 | error Bc7 | -4,09 | e5 +0,59 | **OK** | Δ -4,68 |
| lon_2c5 10... h6 | rival | +0,72 | Nxe4 +0,47 | **OK** | Δ -0,25 |
| lon_2c5 11 e5 | tu jugada | +0,89 | e5 +0,89 | **OK** | Δ +0,00 |
| lon_2c5 11 e5 | alt O-O | +0,78 | e5 +0,89 | **OK** | Δ -0,11 |
| lon_2c5 11 e5 | error Bxc4 | -2,31 | e5 +0,89 | **OK** | Δ -3,20 |
| lon_2c5 11 e5 | error Bd6 | -2,12 | e5 +0,89 | **OK** | Δ -3,01 |
| lon_2c5 11... Nd7 | rival | +0,90 | Nh7 +0,84 | **OK** | Δ -0,06 |
| lon_2c5 12 O-O | tu jugada | +0,75 | h4 +0,77 | **OK** | Δ -0,02 |
| lon_2c5 12 O-O | alt h4 | +0,77 | h4 +0,77 | **OK** | Δ +0,00 |
| lon_2c5 12 O-O | error Qh7+ | -5,88 | h4 +0,77 | **OK** | Δ -6,65 |
| lon_2c5 12 O-O | error Bxc4 | -1,68 | h4 +0,77 | **OK** | Δ -2,45 |
| sc_nf3 1 e4 | rival | -0,37 | e4 -0,37 | **OK** | Δ +0,00 |
| sc_nf3 1... d5 | tu jugada | -0,60 | e5 (prof. 26) -0,38 | **OK** | Δ -0,22 |
| sc_nf3 1... d5 | alt e5 | -0,41 | e6 -0,29 | **OK** | Δ -0,12 |
| sc_nf3 1... d5 | alt c5 | -0,37 | e6 -0,29 | **OK** | Δ -0,08 |
| sc_nf3 1... d5 | alt c6 | -0,43 | e6 -0,29 | **OK** | Δ -0,14 |
| sc_nf3 1... d5 | alt Nc6 | -0,42 | e6 -0,29 | **OK** | Δ -0,13 |
| sc_nf3 1... d5 | alt e6 | -0,29 | e6 -0,29 | **OK** | Δ +0,00 |
| sc_nf3 1... d5 | error b5 | -1,43 | e6 -0,29 | **OK** | Δ -1,14 |
| sc_nf3 2 exd5 | rival | -0,50 | exd5 -0,50 | **OK** | Δ +0,00 |
| sc_nf3 2... Qxd5 | tu jugada | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_nf3 2... Qxd5 | alt Nf6 | -0,58 | Qxd5 -0,61 | **OK** | Δ +0,03 |
| sc_nf3 2... Qxd5 | alt c6 | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_nf3 2... Qxd5 | error b5 | -2,51 | Qxd5 -0,61 | **OK** | Δ -1,90 |
| sc_nf3 2... Qxd5 | error Nc6 | -4,22 | Qxd5 -0,61 | **OK** | Δ -3,61 |
| sc_nf3 3 Nc3 | rival | -0,65 | Nc3 -0,65 | **OK** | Δ +0,00 |
| sc_nf3 3... Qa5 | tu jugada | -0,72 | Qd8 -0,59 | **OK** | Δ -0,13 |
| sc_nf3 3... Qa5 | alt Qd6 | -0,49 | Qd8 -0,59 | **OK** | Δ +0,10 |
| sc_nf3 3... Qa5 | alt Qd8 | -0,59 | Qd8 -0,59 | **OK** | Δ +0,00 |
| sc_nf3 3... Qa5 | error Nf6 | -5,12 | Qd8 -0,59 | **OK** | Δ -4,53 |
| sc_nf3 3... Qa5 | error e6 | -5,20 | Qd8 -0,59 | **OK** | Δ -4,61 |
| sc_nf3 4 d4 | rival | -0,52 | Nf3 -0,61 | **OK** | Δ -0,09 |
| sc_nf3 4... Nf6 | tu jugada | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_nf3 4... Nf6 | alt c6 | -0,59 | Nf6 -0,58 | **OK** | Δ -0,01 |
| sc_nf3 4... Nf6 | alt Bf5 | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_nf3 4... Nf6 | error b5 | -2,00 | Nf6 -0,58 | **OK** | Δ -1,42 |
| sc_nf3 4... Nf6 | error Bh3 | -4,45 | Nf6 -0,58 | **OK** | Δ -3,87 |
| sc_nf3 5 Nf3 | rival | -0,56 | Nf3 -0,56 | **OK** | Δ +0,00 |
| sc_nf3 5... Bf5 | tu jugada | -0,60 | Bf5 -0,60 | **OK** | Δ +0,00 |
| sc_nf3 5... Bf5 | alt c6 | -0,62 | Bf5 -0,60 | **OK** | Δ -0,02 |
| sc_nf3 5... Bf5 | error e5 | -1,93 | Bf5 -0,60 | **OK** | Δ -1,33 |
| sc_nf3 5... Bf5 | error b5 | -2,01 | Bf5 -0,60 | **OK** | Δ -1,41 |
| sc_nf3 6 Bc4 | rival | -0,37 | Bd2 -0,51 | **OK** | Δ -0,14 |
| sc_nf3 6... e6 | tu jugada | -0,39 | e6 -0,39 | **OK** | Δ +0,00 |
| sc_nf3 6... e6 | alt Nbd7 | -0,50 | e6 -0,39 | **OK** | Δ -0,11 |
| sc_nf3 6... e6 | alt c6 | -0,56 | e6 -0,39 | **OK** | Δ -0,17 |
| sc_nf3 6... e6 | error b5 | -1,55 | e6 -0,39 | **OK** | Δ -1,16 |
| sc_nf3 6... e6 | error g5 | -2,01 | e6 -0,39 | **OK** | Δ -1,62 |
| sc_nf3 7 Bd2 | rival | -0,43 | Bd2 -0,43 | **OK** | Δ +0,00 |
| sc_nf3 7... c6 | tu jugada | -0,68 | Bb4 -0,45 | **OK** | Δ -0,23 |
| sc_nf3 7... c6 | alt Bb4 | -0,45 | Bb4 -0,45 | **OK** | Δ +0,00 |
| sc_nf3 7... c6 | alt Qb6 | -0,54 | Bb4 -0,45 | **OK** | Δ -0,09 |
| sc_nf3 7... c6 | error Nbd7 | -3,35 | Bb4 -0,45 | **OK** | Δ -2,90 |
| sc_nf3 8 Qe2 | rival | -0,46 | Nd5 -0,62 | **OK** | Δ -0,16 |
| sc_nf3 8... Bb4 | tu jugada | -0,45 | Bb4 -0,45 | **OK** | Δ +0,00 |
| sc_nf3 8... Bb4 | alt Qc7 | -0,42 | Bb4 -0,45 | **OK** | Δ +0,03 |
| sc_nf3 8... Bb4 | error e5 | -5,27 | Bb4 -0,45 | **OK** | Δ -4,82 |
| sc_nf3 8... Bb4 | error Bc5 | -4,22 | Bb4 -0,45 | **OK** | Δ -3,77 |
| sc_nf3 9 a3 | rival | -0,44 | a3 -0,44 | **OK** | Δ +0,00 |
| sc_nf3 9... Bxc3 | tu jugada | -0,65 | Nbd7 -0,54 | **OK** | Δ -0,11 |
| sc_nf3 9... Bxc3 | alt Nbd7 | -0,54 | Nbd7 -0,54 | **OK** | Δ +0,00 |
| sc_nf3 9... Bxc3 | alt Nd5 | -0,55 | Nbd7 -0,54 | **OK** | Δ -0,01 |
| sc_nf3 9... Bxc3 | error Bh3 | -4,60 | Nbd7 -0,54 | **OK** | Δ -4,06 |
| sc_nf3 9... Bxc3 | error Bxa3 | -3,95 | Nbd7 -0,54 | **OK** | Δ -3,41 |
| sc_nf3 10 Bxc3 | rival | -0,49 | Bxc3 -0,49 | **OK** | Δ +0,00 |
| sc_nf3 10... Qc7 | tu jugada | -0,48 | Qc7 -0,48 | **OK** | Δ +0,00 |
| sc_nf3 10... Qc7 | error Bxc2 | -5,81 | Qc7 -0,48 | **OK** | Δ -5,33 |
| sc_nf3 10... Qc7 | error O-O | -5,81 | Qc7 -0,48 | **OK** | Δ -5,33 |
| sc_nf3 11 O-O | rival | -0,43 | Ne5 -0,56 | **OK** | Δ -0,13 |
| sc_nf3 11... Nbd7 | tu jugada | -0,45 | O-O -0,42 | **OK** | Δ -0,03 |
| sc_nf3 11... Nbd7 | alt O-O | -0,42 | O-O -0,42 | **OK** | Δ +0,00 |
| sc_nf3 11... Nbd7 | alt b5 | -0,55 | O-O -0,42 | **OK** | Δ -0,13 |
| sc_nf3 11... Nbd7 | alt Bg6 | -0,45 | O-O -0,42 | **OK** | Δ -0,03 |
| sc_nf3 11... Nbd7 | error e5 | -3,58 | O-O -0,42 | **OK** | Δ -3,16 |
| sc_nf3 11... Nbd7 | error g6 | -3,93 | O-O -0,42 | **OK** | Δ -3,51 |
| sc_nf3 12 Rfe1 | rival | -0,09 | Nh4 -0,45 | **OK** | Δ -0,36 |
| sc_nf3 12... O-O | tu jugada | -0,31 | Ne4 -0,14 | **OK** | Δ -0,17 |
| sc_nf3 12... O-O | alt Ne4 | -0,14 | Ne4 -0,14 | **OK** | Δ +0,00 |
| sc_nf3 12... O-O | alt a5 | -0,33 | Ne4 -0,14 | **OK** | Δ -0,19 |
| sc_nf3 12... O-O | alt b5 | -0,33 | Ne4 -0,14 | **OK** | Δ -0,19 |
| sc_nf3 12... O-O | error e5 | -3,48 | Ne4 -0,14 | **OK** | Δ -3,34 |
| sc_bd2c6 1 e4 | rival | -0,37 | e4 -0,37 | **OK** | Δ +0,00 |
| sc_bd2c6 1... d5 | tu jugada | -0,60 | e5 (prof. 26) -0,38 | **OK** | Δ -0,22 |
| sc_bd2c6 1... d5 | alt e5 | -0,41 | e6 -0,29 | **OK** | Δ -0,12 |
| sc_bd2c6 1... d5 | alt c5 | -0,37 | e6 -0,29 | **OK** | Δ -0,08 |
| sc_bd2c6 1... d5 | alt c6 | -0,43 | e6 -0,29 | **OK** | Δ -0,14 |
| sc_bd2c6 1... d5 | alt Nc6 | -0,42 | e6 -0,29 | **OK** | Δ -0,13 |
| sc_bd2c6 1... d5 | alt e6 | -0,29 | e6 -0,29 | **OK** | Δ +0,00 |
| sc_bd2c6 1... d5 | error b5 | -1,43 | e6 -0,29 | **OK** | Δ -1,14 |
| sc_bd2c6 2 exd5 | rival | -0,50 | exd5 -0,50 | **OK** | Δ +0,00 |
| sc_bd2c6 2... Qxd5 | tu jugada | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_bd2c6 2... Qxd5 | alt Nf6 | -0,58 | Qxd5 -0,61 | **OK** | Δ +0,03 |
| sc_bd2c6 2... Qxd5 | alt c6 | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_bd2c6 2... Qxd5 | error b5 | -2,51 | Qxd5 -0,61 | **OK** | Δ -1,90 |
| sc_bd2c6 2... Qxd5 | error Nc6 | -4,22 | Qxd5 -0,61 | **OK** | Δ -3,61 |
| sc_bd2c6 3 Nc3 | rival | -0,65 | Nc3 -0,65 | **OK** | Δ +0,00 |
| sc_bd2c6 3... Qa5 | tu jugada | -0,72 | Qd8 -0,59 | **OK** | Δ -0,13 |
| sc_bd2c6 3... Qa5 | alt Qd6 | -0,49 | Qd8 -0,59 | **OK** | Δ +0,10 |
| sc_bd2c6 3... Qa5 | alt Qd8 | -0,59 | Qd8 -0,59 | **OK** | Δ +0,00 |
| sc_bd2c6 3... Qa5 | error Nf6 | -5,12 | Qd8 -0,59 | **OK** | Δ -4,53 |
| sc_bd2c6 3... Qa5 | error e6 | -5,20 | Qd8 -0,59 | **OK** | Δ -4,61 |
| sc_bd2c6 4 d4 | rival | -0,52 | Nf3 -0,61 | **OK** | Δ -0,09 |
| sc_bd2c6 4... Nf6 | tu jugada | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_bd2c6 4... Nf6 | alt c6 | -0,59 | Nf6 -0,58 | **OK** | Δ -0,01 |
| sc_bd2c6 4... Nf6 | alt Bf5 | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_bd2c6 4... Nf6 | error b5 | -2,00 | Nf6 -0,58 | **OK** | Δ -1,42 |
| sc_bd2c6 4... Nf6 | error Bh3 | -4,45 | Nf6 -0,58 | **OK** | Δ -3,87 |
| sc_bd2c6 5 Bd2 | rival | -0,32 | Nf3 -0,56 | **OK** | Δ -0,24 |
| sc_bd2c6 5... c6 | tu jugada | -0,67 | Bg4 (prof. 26) -0,47 | **OK** | Δ -0,20 |
| sc_bd2c6 5... c6 | alt Bg4 | -0,35 | Bg4 -0,35 | **OK** | Δ +0,00 |
| sc_bd2c6 5... c6 | alt Qb6 | -0,56 | Bg4 -0,35 | **OK** | Δ -0,21 |
| sc_bd2c6 5... c6 | error Bf5 | -1,11 | Bg4 -0,35 | **OK** | Δ -0,76 |
| sc_bd2c6 5... c6 | error b5 | -1,82 | Bg4 -0,35 | **OK** | Δ -1,47 |
| sc_bd2c6 6 Bc4 | rival | -0,81 | Bc4 -0,81 | **OK** | Δ +0,00 |
| sc_bd2c6 6... Bf5 | tu jugada | -0,57 | Qd8 -0,66 | **OK** | Δ +0,09 |
| sc_bd2c6 6... Bf5 | alt Qb6 | -0,80 | Qd8 -0,66 | **OK** | Δ -0,14 |
| sc_bd2c6 6... Bf5 | error e6 | -1,10 | Qd8 -0,66 | **OK** | Δ -0,44 |
| sc_bd2c6 6... Bf5 | error b5 | -1,20 | Qd8 -0,66 | **OK** | Δ -0,54 |
| sc_bd2c6 7 Nf3 | rival | -0,44 | Nf3 -0,44 | **OK** | Δ +0,00 |
| sc_bd2c6 7... e6 | tu jugada | -0,58 | Nbd7 -0,54 | **OK** | Δ -0,04 |
| sc_bd2c6 7... e6 | alt Nbd7 | -0,54 | Nbd7 -0,54 | **OK** | Δ +0,00 |
| sc_bd2c6 7... e6 | error Bxc2 | -4,47 | Nbd7 -0,54 | **OK** | Δ -3,93 |
| sc_bd2c6 7... e6 | error Ne4 | -5,35 | Nbd7 -0,54 | **OK** | Δ -4,81 |
| sc_8ne4 1 e4 | rival | -0,37 | e4 -0,37 | **OK** | Δ +0,00 |
| sc_8ne4 1... d5 | tu jugada | -0,60 | e5 (prof. 26) -0,38 | **OK** | Δ -0,22 |
| sc_8ne4 1... d5 | alt e5 | -0,41 | e6 -0,29 | **OK** | Δ -0,12 |
| sc_8ne4 1... d5 | alt c5 | -0,37 | e6 -0,29 | **OK** | Δ -0,08 |
| sc_8ne4 1... d5 | alt c6 | -0,43 | e6 -0,29 | **OK** | Δ -0,14 |
| sc_8ne4 1... d5 | alt Nc6 | -0,42 | e6 -0,29 | **OK** | Δ -0,13 |
| sc_8ne4 1... d5 | alt e6 | -0,29 | e6 -0,29 | **OK** | Δ +0,00 |
| sc_8ne4 1... d5 | error b5 | -1,43 | e6 -0,29 | **OK** | Δ -1,14 |
| sc_8ne4 2 exd5 | rival | -0,50 | exd5 -0,50 | **OK** | Δ +0,00 |
| sc_8ne4 2... Qxd5 | tu jugada | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_8ne4 2... Qxd5 | alt Nf6 | -0,58 | Qxd5 -0,61 | **OK** | Δ +0,03 |
| sc_8ne4 2... Qxd5 | alt c6 | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_8ne4 2... Qxd5 | error b5 | -2,51 | Qxd5 -0,61 | **OK** | Δ -1,90 |
| sc_8ne4 2... Qxd5 | error Nc6 | -4,22 | Qxd5 -0,61 | **OK** | Δ -3,61 |
| sc_8ne4 3 Nc3 | rival | -0,65 | Nc3 -0,65 | **OK** | Δ +0,00 |
| sc_8ne4 3... Qa5 | tu jugada | -0,72 | Qd8 -0,59 | **OK** | Δ -0,13 |
| sc_8ne4 3... Qa5 | alt Qd6 | -0,49 | Qd8 -0,59 | **OK** | Δ +0,10 |
| sc_8ne4 3... Qa5 | alt Qd8 | -0,59 | Qd8 -0,59 | **OK** | Δ +0,00 |
| sc_8ne4 3... Qa5 | error Nf6 | -5,12 | Qd8 -0,59 | **OK** | Δ -4,53 |
| sc_8ne4 3... Qa5 | error e6 | -5,20 | Qd8 -0,59 | **OK** | Δ -4,61 |
| sc_8ne4 4 d4 | rival | -0,52 | Nf3 -0,61 | **OK** | Δ -0,09 |
| sc_8ne4 4... Nf6 | tu jugada | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_8ne4 4... Nf6 | alt c6 | -0,59 | Nf6 -0,58 | **OK** | Δ -0,01 |
| sc_8ne4 4... Nf6 | alt Bf5 | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_8ne4 4... Nf6 | error b5 | -2,00 | Nf6 -0,58 | **OK** | Δ -1,42 |
| sc_8ne4 4... Nf6 | error Bh3 | -4,45 | Nf6 -0,58 | **OK** | Δ -3,87 |
| sc_8ne4 5 Nf3 | rival | -0,56 | Nf3 -0,56 | **OK** | Δ +0,00 |
| sc_8ne4 5... Bf5 | tu jugada | -0,60 | Bf5 -0,60 | **OK** | Δ +0,00 |
| sc_8ne4 5... Bf5 | alt c6 | -0,62 | Bf5 -0,60 | **OK** | Δ -0,02 |
| sc_8ne4 5... Bf5 | error e5 | -1,93 | Bf5 -0,60 | **OK** | Δ -1,33 |
| sc_8ne4 5... Bf5 | error b5 | -2,01 | Bf5 -0,60 | **OK** | Δ -1,41 |
| sc_8ne4 6 Bc4 | rival | -0,37 | Bd2 -0,51 | **OK** | Δ -0,14 |
| sc_8ne4 6... e6 | tu jugada | -0,39 | e6 -0,39 | **OK** | Δ +0,00 |
| sc_8ne4 6... e6 | alt Nbd7 | -0,50 | e6 -0,39 | **OK** | Δ -0,11 |
| sc_8ne4 6... e6 | alt c6 | -0,56 | e6 -0,39 | **OK** | Δ -0,17 |
| sc_8ne4 6... e6 | error b5 | -1,55 | e6 -0,39 | **OK** | Δ -1,16 |
| sc_8ne4 6... e6 | error g5 | -2,01 | e6 -0,39 | **OK** | Δ -1,62 |
| sc_8ne4 7 Bd2 | rival | -0,43 | Bd2 -0,43 | **OK** | Δ +0,00 |
| sc_8ne4 7... c6 | tu jugada | -0,68 | Bb4 -0,45 | **OK** | Δ -0,23 |
| sc_8ne4 7... c6 | alt Bb4 | -0,45 | Bb4 -0,45 | **OK** | Δ +0,00 |
| sc_8ne4 7... c6 | alt Qb6 | -0,54 | Bb4 -0,45 | **OK** | Δ -0,09 |
| sc_8ne4 7... c6 | error Nbd7 | -3,35 | Bb4 -0,45 | **OK** | Δ -2,90 |
| sc_8ne4 8 Ne4 | rival | -0,58 | Nd5 -0,62 | **OK** | Δ -0,04 |
| sc_8ne4 8... Qd8 | tu jugada | -0,64 | Qd8 -0,64 | **OK** | Δ +0,00 |
| sc_8ne4 8... Qd8 | alt Qb6 | -0,85 | Qd8 -0,64 | **OK** | Δ -0,21 |
| sc_8ne4 8... Qd8 | error Nxe4 | -4,93 | Qd8 -0,64 | **OK** | Δ -4,29 |
| sc_8ne4 8... Qd8 | error Bb4 | -1,45 | Qd8 -0,64 | **OK** | Δ -0,81 |
| sc_8ne4 9 Ng3 | rival | -0,40 | Nxf6+ -0,68 | **OK** | Δ -0,28 |
| sc_8ne4 9... Bg6 | tu jugada | -0,48 | Bg6 -0,48 | **OK** | Δ +0,00 |
| sc_8ne4 9... Bg6 | alt Be4 | -0,72 | Bg6 -0,48 | **OK** | Δ -0,24 |
| sc_8ne4 9... Bg6 | alt Bg4 | -0,72 | Bg6 -0,48 | **OK** | Δ -0,24 |
| sc_8ne4 9... Bg6 | error Bxc2 | -4,20 | Bg6 -0,48 | **OK** | Δ -3,72 |
| sc_8ne4 9... Bg6 | error Bh3 | -4,17 | Bg6 -0,48 | **OK** | Δ -3,69 |
| sc_8ne4 10 h4 | rival | -0,42 | h4 -0,42 | **OK** | Δ +0,00 |
| sc_8ne4 10... Nh5 | tu jugada | -0,46 | Nh5 -0,46 | **OK** | Δ +0,00 |
| sc_8ne4 10... Nh5 | alt Nbd7 | -0,75 | Nh5 -0,46 | **OK** | Δ -0,29 |
| sc_8ne4 10... Nh5 | error h5 | -1,64 | Nh5 -0,46 | **OK** | Δ -1,18 |
| sc_8nd5 1 e4 | rival | -0,37 | e4 -0,37 | **OK** | Δ +0,00 |
| sc_8nd5 1... d5 | tu jugada | -0,60 | e5 (prof. 26) -0,38 | **OK** | Δ -0,22 |
| sc_8nd5 1... d5 | alt e5 | -0,41 | e6 -0,29 | **OK** | Δ -0,12 |
| sc_8nd5 1... d5 | alt c5 | -0,37 | e6 -0,29 | **OK** | Δ -0,08 |
| sc_8nd5 1... d5 | alt c6 | -0,43 | e6 -0,29 | **OK** | Δ -0,14 |
| sc_8nd5 1... d5 | alt Nc6 | -0,42 | e6 -0,29 | **OK** | Δ -0,13 |
| sc_8nd5 1... d5 | alt e6 | -0,29 | e6 -0,29 | **OK** | Δ +0,00 |
| sc_8nd5 1... d5 | error b5 | -1,43 | e6 -0,29 | **OK** | Δ -1,14 |
| sc_8nd5 2 exd5 | rival | -0,50 | exd5 -0,50 | **OK** | Δ +0,00 |
| sc_8nd5 2... Qxd5 | tu jugada | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_8nd5 2... Qxd5 | alt Nf6 | -0,58 | Qxd5 -0,61 | **OK** | Δ +0,03 |
| sc_8nd5 2... Qxd5 | alt c6 | -0,61 | Qxd5 -0,61 | **OK** | Δ +0,00 |
| sc_8nd5 2... Qxd5 | error b5 | -2,51 | Qxd5 -0,61 | **OK** | Δ -1,90 |
| sc_8nd5 2... Qxd5 | error Nc6 | -4,22 | Qxd5 -0,61 | **OK** | Δ -3,61 |
| sc_8nd5 3 Nc3 | rival | -0,65 | Nc3 -0,65 | **OK** | Δ +0,00 |
| sc_8nd5 3... Qa5 | tu jugada | -0,72 | Qd8 -0,59 | **OK** | Δ -0,13 |
| sc_8nd5 3... Qa5 | alt Qd6 | -0,49 | Qd8 -0,59 | **OK** | Δ +0,10 |
| sc_8nd5 3... Qa5 | alt Qd8 | -0,59 | Qd8 -0,59 | **OK** | Δ +0,00 |
| sc_8nd5 3... Qa5 | error Nf6 | -5,12 | Qd8 -0,59 | **OK** | Δ -4,53 |
| sc_8nd5 3... Qa5 | error e6 | -5,20 | Qd8 -0,59 | **OK** | Δ -4,61 |
| sc_8nd5 4 d4 | rival | -0,52 | Nf3 -0,61 | **OK** | Δ -0,09 |
| sc_8nd5 4... Nf6 | tu jugada | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_8nd5 4... Nf6 | alt c6 | -0,59 | Nf6 -0,58 | **OK** | Δ -0,01 |
| sc_8nd5 4... Nf6 | alt Bf5 | -0,58 | Nf6 -0,58 | **OK** | Δ +0,00 |
| sc_8nd5 4... Nf6 | error b5 | -2,00 | Nf6 -0,58 | **OK** | Δ -1,42 |
| sc_8nd5 4... Nf6 | error Bh3 | -4,45 | Nf6 -0,58 | **OK** | Δ -3,87 |
| sc_8nd5 5 Nf3 | rival | -0,56 | Nf3 -0,56 | **OK** | Δ +0,00 |
| sc_8nd5 5... Bf5 | tu jugada | -0,60 | Bf5 -0,60 | **OK** | Δ +0,00 |
| sc_8nd5 5... Bf5 | alt c6 | -0,62 | Bf5 -0,60 | **OK** | Δ -0,02 |
| sc_8nd5 5... Bf5 | error e5 | -1,93 | Bf5 -0,60 | **OK** | Δ -1,33 |
| sc_8nd5 5... Bf5 | error b5 | -2,01 | Bf5 -0,60 | **OK** | Δ -1,41 |
| sc_8nd5 6 Bc4 | rival | -0,37 | Bd2 -0,51 | **OK** | Δ -0,14 |
| sc_8nd5 6... e6 | tu jugada | -0,39 | e6 -0,39 | **OK** | Δ +0,00 |
| sc_8nd5 6... e6 | alt Nbd7 | -0,50 | e6 -0,39 | **OK** | Δ -0,11 |
| sc_8nd5 6... e6 | alt c6 | -0,56 | e6 -0,39 | **OK** | Δ -0,17 |
| sc_8nd5 6... e6 | error b5 | -1,55 | e6 -0,39 | **OK** | Δ -1,16 |
| sc_8nd5 6... e6 | error g5 | -2,01 | e6 -0,39 | **OK** | Δ -1,62 |
| sc_8nd5 7 Bd2 | rival | -0,43 | Bd2 -0,43 | **OK** | Δ +0,00 |
| sc_8nd5 7... c6 | tu jugada | -0,68 | Bb4 -0,45 | **OK** | Δ -0,23 |
| sc_8nd5 7... c6 | alt Bb4 | -0,45 | Bb4 -0,45 | **OK** | Δ +0,00 |
| sc_8nd5 7... c6 | alt Qb6 | -0,54 | Bb4 -0,45 | **OK** | Δ -0,09 |
| sc_8nd5 7... c6 | error Nbd7 | -3,35 | Bb4 -0,45 | **OK** | Δ -2,90 |
| sc_8nd5 8 Nd5 | rival | -0,62 | Nd5 -0,62 | **OK** | Δ +0,00 |
| sc_8nd5 8... Qd8 | tu jugada | -0,64 | Qd8 -0,64 | **OK** | Δ +0,00 |
| sc_8nd5 8... Qd8 | error cxd5 | -3,33 | Qd8 -0,64 | **OK** | Δ -2,69 |
| sc_8nd5 8... Qd8 | error Nxd5 | -4,92 | Qd8 -0,64 | **OK** | Δ -4,28 |
| sc_8nd5 9 Nxf6+ | rival | -0,72 | Nxf6+ -0,72 | **OK** | Δ +0,00 |
| sc_8nd5 9... Qxf6 | tu jugada | -0,60 | Qxf6 -0,60 | **OK** | Δ +0,00 |
| sc_8nd5 9... Qxf6 | alt gxf6 | -0,84 | Qxf6 -0,60 | **OK** | Δ -0,24 |
| lon_nh5 4 Nd2 | error Qg4 | -6,45 | +0,30 | **OK** | Δ -6,75 |
| lon_dutch 4 Nf3 | error Qg4 | -6,18 | +0,48 | **OK** | Δ -6,66 |
| lon_bd6_qb6 4 Nd2 | error Qg4 | -6,45 | +0,30 | **OK** | Δ -6,75 |
| pl_l2_hist | posición |  |  | **OK** | final de lon_main |
| pl_l2_hist | historia: rival Nxg3 | -0,23 | Nxg3 -0,23 | **OK** | Δ +0,00 |
| pl_l2_hist | rival g6 | -0,11 | g6 -0,11 | **OK** | Δ +0,00 |
| pl_l2_hist | rival a6 | +0,11 | a6 +0,11 | **OK** | Δ +0,00 |
| pl_l2_hist | paso 2 · sol hxg3 | +0,14 | hxg3 +0,14 | **OK** | OK (Δ +0,00) |
| pl_l2_hist | paso 3 · sol g4 | +0,13 | g4 +0,13 | **OK** | OK (Δ +0,00) |
| pl_l2_hist | paso 3 · alt Qe2 | +0,24 | g4 +0,13 | **OK** | OK (Δ +0,11) |
| pl_l2_hist | paso 4 · sol Qe2 | +0,22 | Qe2 +0,22 | **OK** | OK (Δ +0,00) |
| pl_l2_hist | paso 4 · alt Re1 | -0,05 | Qe2 +0,22 | **OK** | OK (Δ -0,27) |
| pl_l2_c4 | jugada del rival c4 | +0,44 | Nxg3 -0,23 | **OK** | Δ -0,67 |
| pl_l2_c4 | posición |  |  | **OK** | final de lon_main + c4 |
| pl_l2_c4 | paso 1 · sol Bc2 | +0,40 | Bc2 +0,40 | **OK** | OK (Δ +0,00) |
| pl_l2_c4 | paso 1 · alt Bb1 | +0,15 | Bc2 +0,40 | **OK** | OK (Δ -0,25) |
| pl_l2_c4 | paso 1 · error Be2 | -0,32 | Bc2 +0,40 | **OK** | OK (Δ -0,72) |
| pl_l2_c4 | paso 1 · error Nxc4 | -1,77 | Bc2 +0,40 | **OK** | OK (Δ -2,17) |
| pl_l2_cxd4 | jugada del rival cxd4 | +0,73 | Nxg3 -0,23 | **OK** | Δ -0,96 |
| pl_l2_cxd4 | posición |  |  | **OK** | final de lon_main + cxd4 |
| pl_l2_cxd4 | paso 1 · sol Nxd4 | +0,69 | Nxd4 +0,69 | **OK** | OK (Δ +0,00) |
| pl_l2_cxd4 | paso 1 · alt Bxh7+ | +0,40 | Nxd4 +0,69 | **OK** | OK (Δ -0,29) |
| pl_l2_cxd4 | paso 1 · error cxd4 | +0,00 | Nxd4 +0,69 | **OK** | OK (Δ -0,69) |
| pl_l2_f5 | jugada del rival f5 | +0,60 | Nxg3 -0,23 | **OK** | Δ -0,83 |
| pl_l2_f5 | posición |  |  | **OK** | final de lon_main + f5 |
| pl_l2_f5 | paso 1 · sol exf6 | +0,66 | exf6 +0,66 | **OK** | OK (Δ +0,00) |
| pl_l2_f5 | paso 1 · error Re1 | -0,90 | exf6 +0,66 | **OK** | OK (Δ -1,56) |
| pl_l2_f5 | paso 1 · error Qe2 | -0,92 | exf6 +0,66 | **OK** | OK (Δ -1,58) |
| pl_l2_qb6_re1 | jugada del rival Qc7 | +0,85 | Qd8 +0,87 | **OK** | Δ +0,02 |
| pl_l2_qb6_re1 | posición |  |  | **OK** | final de lon_qb6 + Qc7 |
| pl_l2_qb6_re1 | rival b5 | +0,80 | b5 +0,80 | **OK** | Δ +0,00 |
| pl_l2_qb6_re1 | paso 1 · sol Rfe1 | +0,86 | Rfe1 +0,86 | **OK** | OK (Δ +0,00) |
| pl_l2_qb6_re1 | paso 1 · alt Bd1 | +0,73 | Rfe1 +0,86 | **OK** | OK (Δ -0,13) |
| pl_l2_qb6_re1 | paso 1 · alt Rfd1 | +0,62 | Rfe1 +0,86 | **OK** | OK (Δ -0,24) |
| pl_l2_qb6_re1 | paso 2 · sol Nf1 | +0,96 | Nf1 +0,96 | **OK** | OK (Δ +0,00) |
| pl_l2_qb6_re1 | paso 2 · alt h4 | +0,71 | Nf1 +0,96 | **OK** | OK (Δ -0,25) |
| pl_l2_qb6_re1 | paso 2 · alt Bd1 | +0,89 | Nf1 +0,96 | **OK** | OK (Δ -0,07) |
| pl_l2_qb6_f5 | jugada del rival f5 | +1,14 | Qd8 +0,87 | **OK** | Δ -0,27 |
| pl_l2_qb6_f5 | posición |  |  | **OK** | final de lon_qb6 + f5 |
| pl_l2_qb6_f5 | paso 1 · sol exf6 | +1,04 | b3 +1,03 | **OK** | OK (Δ +0,01) |
| pl_l2_qb6_f5 | paso 1 · sol b3 | +1,03 | b3 +1,03 | **OK** | OK (Δ +0,00) |
| pl_l2_nxe5 | error del rival Nxe5 | +3,10 | Nxg3 -0,23 | **OK** | Δ -3,33 |
| pl_l2_nxe5 | posición |  |  | **OK** | final de lon_main + Nxe5 |
| pl_l2_nxe5 | paso 1 · sol Nxe5 | +3,10 | Nxe5 +3,10 | **OK** | OK (Δ +0,00) |
| pl_l2_nxe5 | paso 1 · sol dxe5 | +2,94 | Nxe5 +3,10 | **OK** | OK (Δ -0,16) |
| pl_l2_nxe5 | paso 1 · sol Bxe5 | +3,03 | Nxe5 +3,10 | **OK** | OK (Δ -0,07) |
| pl_l2_nf4 | error del rival Nf4 | +4,29 | Nxg3 -0,23 | **OK** | Δ -4,52 |
| pl_l2_nf4 | posición |  |  | **OK** | final de lon_main + Nf4 |
| pl_l2_nf4 | paso 1 · sol Bxf4 | +4,31 | Bxf4 +4,31 | **OK** | OK (Δ +0,00) |
| pl_l2_qb6_nxe5 | error del rival Ncxe5 | +3,64 | Qd8 +0,87 | **OK** | Δ -2,77 |
| pl_l2_qb6_nxe5 | posición |  |  | **OK** | final de lon_qb6 + Ncxe5 |
| pl_l2_qb6_nxe5 | paso 1 · sol Nxe5 | +3,62 | Nxe5 +3,62 | **OK** | OK (Δ +0,00) |
| pl_l2_qb6_nxe5 | paso 1 · sol Bxe5 | +3,24 | Nxe5 +3,62 | **OK** | OK (Δ -0,38) |
| pl_l2_qb6_nxe5 | paso 1 · sol dxe5 | +3,17 | Nxe5 +3,62 | **OK** | OK (Δ -0,45) |
| pl_l_hist | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_qe7 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_re8 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_qc7 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_fork1 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_fork2 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_nxc6 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_mate | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_mate2 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_exf6 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_bxh6 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_qh5 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_f4 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_bc2 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_l_exd4 | posición |  |  | **OK** | otra estructura (plan B) |
| pl_s_hist | posición |  |  | **OK** | final de sc_nf3 |
| pl_s_hist | historia: rival Bb4 | -0,22 | Bd2 -0,24 | **OK** | Δ -0,02 |
| pl_s_hist | rival a4 | -0,25 | a4 -0,25 | **OK** | Δ +0,00 |
| pl_s_hist | paso 2 · sol Rfd8 | -0,25 | Rfd8 -0,25 | **OK** | OK (Δ +0,00) |
| pl_s_hist | paso 2 · alt Rfc8 | -0,27 | Rfd8 -0,25 | **OK** | OK (Δ -0,02) |
| pl_s_hist | paso 2 · alt Rfe8 | -0,27 | Rfd8 -0,25 | **OK** | OK (Δ -0,02) |
| pl_s_hist | paso 3 · sol c5 | -0,36 | h6 -0,25 | **OK** | OK (Δ -0,11) |
| pl_s_hist | paso 3 · alt h6 | -0,25 | h6 -0,25 | **OK** | OK (Δ +0,00) |
| pl_s_hist | paso 3 · alt Rac8 | -0,23 | h6 -0,25 | **OK** | OK (Δ +0,02) |
| pl_s_h3 | jugada del rival h3 | -0,16 | Bd2 -0,24 | **OK** | Δ -0,08 |
| pl_s_h3 | posición |  |  | **OK** | final de sc_nf3 + h3 |
| pl_s_h3 | paso 1 · sol Rfd8 | -0,24 | a5 -0,15 | **OK** | OK (Δ -0,09) |
| pl_s_h3 | paso 1 · alt a5 | -0,15 | a5 -0,15 | **OK** | OK (Δ +0,00) |
| pl_s_h3 | paso 1 · alt Rfc8 | -0,16 | a5 -0,15 | **OK** | OK (Δ -0,01) |
| pl_s_h3 | paso 1 · alt Rac8 | -0,30 | a5 -0,15 | **OK** | OK (Δ -0,15) |
| pl_s_h3 | paso 1 · error c5 | -1,15 | a5 -0,15 | **OK** | OK (Δ -1,00) |
| pl_s_nh4 | jugada del rival Nh4 | -0,19 | Bd2 -0,24 | **OK** | Δ -0,05 |
| pl_s_nh4 | posición |  |  | **OK** | final de sc_nf3 + Nh4 |
| pl_s_nh4 | paso 1 · sol Be4 | -0,21 | Be4 -0,21 | **OK** | OK (Δ +0,00) |
| pl_s_nh4 | paso 1 · alt Rfe8 | -0,49 | Be4 -0,21 | **OK** | OK (Δ -0,28) |
| pl_s_bd3 | jugada del rival Bd3 | -0,22 | Bd2 -0,24 | **OK** | Δ -0,02 |
| pl_s_bd3 | posición |  |  | **OK** | final de sc_nf3 + Bd3 |
| pl_s_bd3 | paso 1 · sol Bxd3 | -0,17 | Rfd8 -0,24 | **OK** | OK (Δ +0,07) |
| pl_s_bd3 | paso 1 · alt Rfd8 | -0,24 | Rfd8 -0,24 | **OK** | OK (Δ +0,00) |
| pl_s_bd3 | paso 1 · alt Rac8 | -0,27 | Rfd8 -0,24 | **OK** | OK (Δ -0,03) |
| pl_s_bd3 | paso 1 · alt h6 | -0,22 | Rfd8 -0,24 | **OK** | OK (Δ +0,02) |
| pl_s_ne5 | jugada del rival Ne5 | +0,19 | Bd2 -0,24 | **OK** | Δ -0,43 |
| pl_s_ne5 | posición |  |  | **OK** | final de sc_nf3 + Ne5 |
| pl_s_ne5 | paso 1 · sol Nxe5 | +0,25 | Nxe5 +0,25 | **OK** | OK (Δ +0,00) |
| pl_s_ne5 | paso 1 · alt Rfd8 | +0,05 | Nxe5 +0,25 | **OK** | OK (Δ -0,20) |
| pl_s_d5 | error del rival d5 | +1,25 | Bd2 -0,24 | **OK** | Δ -1,49 |
| pl_s_d5 | posición |  |  | **OK** | final de sc_nf3 + d5 |
| pl_s_d5 | paso 1 · sol exd5 | +1,25 | exd5 +1,25 | **OK** | OK (Δ +0,00) |
| pl_s_d5 | paso 1 · sol cxd5 | +1,15 | exd5 +1,25 | **OK** | OK (Δ -0,10) |
| pl_s_d5 | paso 1 · sol Nxd5 | +0,98 | exd5 +1,25 | **OK** | OK (Δ -0,27) |
| pl_s_g4 | error del rival g4 | +2,04 | Bd2 -0,24 | **OK** | Δ -2,28 |
| pl_s_g4 | posición |  |  | **OK** | final de sc_nf3 + g4 |
| pl_s_g4 | paso 1 · sol Bxg4 | +2,02 | Bxg4 +2,02 | **OK** | OK (Δ +0,00) |
| pl_s_bxe6 | error del rival Bxe6 | +3,58 | Bd2 -0,24 | **OK** | Δ -3,82 |
| pl_s_bxe6 | posición |  |  | **OK** | final de sc_nf3 + Bxe6 |
| pl_s_bxe6 | paso 1 · sol fxe6 | +3,14 | Bxe6 +3,45 | **OK** | OK (Δ -0,31) |
| pl_s_bxe6 | paso 1 · sol Bxe6 | +3,45 | Bxe6 +3,45 | **OK** | OK (Δ +0,00) |
