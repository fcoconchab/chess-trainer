# Verificación v2.5.9 · rama sc_2qf3 (Escandinava contra 2.Qf3)

Stockfish (stockfish), profundidad 22 (+4 en dudas). 410 posiciones tuyas revisadas en la estructura de DATA.REP. 35 comprobaciones · todo OK

Criterios de verify_257: tu jugada y alternativas a 0,30 o menos de la mejor; errores al menos 0,40 peores y su réplica citada a 0,30 o menos de la mejor réplica; jugadas del rival a 1,00 o menos de su mejor, salvo 2.Qf3 (aviso declarado).

## Avisos

- [RIVAL] sc_2qf3 2 Qf3 Δ -1,46

| Dónde | Qué | Eval | Mejor | Estado | Detalle |
|---|---|---:|---|---|---|
| sc_2qf3 1 e4 | rival | -0,44 | e4 -0,44 | **OK** | Δ +0,00 |
| sc_2qf3 1... d5 | tu jugada | -0,69 | e5 (prof. 26) -0,20 | **AVISO** | Δ -0,49 · La Escandinava misma (1...d5): elección de repertorio; el motor prefiere 1...e6 o 1...c6 por ~0,3. |
| sc_2qf3 1... d5 | alt e5 | -0,34 | e5 -0,34 | **OK** | Δ +0,00 |
| sc_2qf3 1... d5 | alt c5 | -0,38 | e5 -0,34 | **OK** | Δ -0,04 |
| sc_2qf3 1... d5 | alt c6 | -0,30 | e5 -0,34 | **OK** | Δ +0,04 |
| sc_2qf3 1... d5 | alt Nc6 | -0,53 | e5 -0,34 | **OK** | Δ -0,19 |
| sc_2qf3 1... d5 | alt e6 | -0,43 | e5 -0,34 | **OK** | Δ -0,09 |
| sc_2qf3 1... d5 | error b5 | -1,62 | e5 -0,34 | **OK** | Δ -1,28 |
| sc_2qf3 2 Qf3 | rival | +0,80 | exd5 -0,66 | **AVISO** | Δ -1,46 · error del blanco a propósito: es la rama |
| sc_2qf3 2... dxe4 | tu jugada | +0,89 | dxe4 +0,89 | **OK** | Δ +0,00 |
| sc_2qf3 2... dxe4 | error e6 | +0,04 | dxe4 +0,89 | **OK** | Δ -0,85 |
| sc_2qf3 2... dxe4 | error Bg4 | -4,11 | dxe4 +0,89 | **OK** | Δ -5,00 |
| sc_2qf3 3 Qxe4 | rival | +0,77 | Qxe4 +0,77 | **OK** | Δ +0,00 |
| sc_2qf3 3... Nf6 | tu jugada | +0,76 | Nf6 +0,76 | **OK** | Δ +0,00 |
| sc_2qf3 3... Nf6 | error Bf5 | -4,95 | Nf6 +0,76 | **OK** | Δ -5,71 |
| sc_2qf3 3... Nf6 | error e5 | -1,07 | Nf6 +0,76 | **OK** | Δ -1,83 |
| sc_2qf3 4 Qe3 | rival | +0,74 | Qe3 +0,74 | **OK** | Δ +0,00 |
| sc_2qf3 4... e5 | tu jugada | +0,76 | Bf5 +0,87 | **OK** | Δ -0,11 |
| sc_2qf3 4... e5 | alt Bf5 | +0,87 | Bf5 +0,87 | **OK** | Δ +0,00 |
| sc_2qf3 4... e5 | error Ne4 | -4,37 | Bf5 +0,87 | **OK** | Δ -5,24 |
| sc_2qf3 4... e5 | error Qd4 | -6,75 | Bf5 +0,87 | **OK** | Δ -7,62 |
| sc_2qf3 5 Nf3 | rival | +0,77 | Nf3 +0,77 | **OK** | Δ +0,00 |
| sc_2qf3 5... Bd6 | tu jugada | +0,89 | Bd6 +0,89 | **OK** | Δ +0,00 |
| sc_2qf3 5... Bd6 | alt Ng4 | +0,71 | Bd6 +0,89 | **OK** | Δ -0,18 |
| sc_2qf3 5... Bd6 | error Bc5 | -4,01 | Bd6 +0,89 | **OK** | Δ -4,90 |
| sc_2qf3 5... Bd6 | error Nc6 | +0,46 | Bd6 +0,89 | **OK** | Δ -0,43 |
| sc_2qf3 6 Bc4 | rival | +0,91 | Bc4 +0,91 | **OK** | Δ +0,00 |
| sc_2qf3 6... O-O | tu jugada | +0,89 | Nc6 +0,83 | **OK** | Δ +0,06 |
| sc_2qf3 6... O-O | alt Nc6 | +0,83 | Nc6 +0,83 | **OK** | Δ +0,00 |
| sc_2qf3 6... O-O | error Bc5 | -4,42 | Nc6 +0,83 | **OK** | Δ -5,25 |
| sc_2qf3 6... O-O | error Be7 | -0,95 | Nc6 +0,83 | **OK** | Δ -1,78 |
| sc_2qf3 7 d3 | rival | +0,96 | d3 +0,96 | **OK** | Δ +0,00 |
| sc_2qf3 7... Nc6 | tu jugada | +0,90 | Nc6 +0,90 | **OK** | Δ +0,00 |
| sc_2qf3 7... Nc6 | error Bc5 | -4,28 | Nc6 +0,90 | **OK** | Δ -5,18 |
| sc_2qf3 7... Nc6 | error Ne4 | -4,78 | Nc6 +0,90 | **OK** | Δ -5,68 |
