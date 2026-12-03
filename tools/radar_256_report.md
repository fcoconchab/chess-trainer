# Radar v2.5.6 · pregunta 2 como jugada real

Motor: Stockfish 17.1 lite (WASM), profundidad 22. Evaluación desde el lado que juega (+1,00 = un peón).
Criterio: otra captura de la misma pieza vale si deja +1,00 o más y queda a 0,80 o menos de la jugada de los datos.

## Resumen

| Dato | Valor |
|---|---|
| Posiciones | 76 |
| Con captura gratis (take) | 44 |
| take que no es la mejor jugada (a más de 0,30) | 0 |
| take mejor jugada pero bajo +1,00 (gana un peón, la posición compensa en parte) | 3 |
| Explicaciones genéricas (sin texto en WHY) | 0 |
| Con otra captura de la misma pieza | 9 |
| takeAlso (también ganan) | 3 |
| takeLose (no ganan) | 8 |
| Captura de otra pieza que gana igual (informe) | 0 |
| Sin nada gratis donde alguna captura gana (informe) | 0 |

## Posiciones con otra captura de la misma pieza

| id | take | eval take | también ganan | no ganan |
|---|---|---|---|---|
| r881i2m | exd5 | +1.05 | Bxd5 +0.92 | - |
| r1qqg1sw | cxd4 | +3.85 | - | Nxd4 +0.93 |
| rq3o0hd | cxd4 | +3.43 | - | Nxd4 -0.14, Qxd4 -4.79 |
| r1b0wf16 | exd5 | +3.56 | - | Qxd5 -4.62, Nxd5 +0.23 |
| rq6vrv6 | Nxh3 | +4.34 | - | gxh3 -0.79 |
| rih7ltu | cxd4 | +5.67 | - | Qxd4 -0.33 |
| r17liotb | Bxf7+ | +2.51 | Nxf7 +2.05 | - |
| r11egxm7 | Nxf7 | +4.31 | - | Bxf7 -2.26 |
| r1kfv6fp | Bxf7+ | +2.21 | Nxf7 +1.77 | - |

## take bajo +1,00 (es la mejor jugada; informe)

- r1peeunm: Nxe5 +0.74 (mejor: Nxe5)
- rlsm6az: Qxb4 +0.27 (mejor: Qxb4)
- cscxd51: Bxb5 +0.59 (mejor: Bxb5)

## Explicaciones de las capturas que no ganan

- r1qqg1sw · Nxd4 no: exd4 te recaptura el caballo y solo cambias caballo por alfil. Gratis es con el peón: cxd4.
- rq3o0hd · Nxd4 no: exd4 te recaptura el caballo y solo cambias caballo por alfil. Gratis es con el peón: cxd4.
- rq3o0hd · Qxd4 no: el peón de e5 defiende d4 y exd4 te come la dama. Gratis es con el peón: cxd4.
- r1b0wf16 · Qxd5 no: cxd5 te come la dama. Gratis es con el peón: exd5.
- r1b0wf16 · Nxd5 no: cxd5 te recaptura el caballo y solo cambias caballo por caballo. Gratis es con el peón: exd5.
- rq6vrv6 · gxh3 no: el peón de g2 deja de tapar la diagonal y Qxh1 se come tu torre. Con Nxh3 comes sin abrir nada.
- rih7ltu · Qxd4 no: cxd4 te recaptura y solo cambias damas. Con cxd4 el peón se come la dama gratis.
- r11egxm7 · Bxf7+ no: tras Ke7 el peón de h6 ataca tu caballo de g5 y pierdes una pieza. Con Nxf7 el caballo sale del ataque y además ataca dama y torre.
