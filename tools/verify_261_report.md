# Verificación v2.6.1 · errores creíbles en Aperturas

Stockfish, profundidad 18. 234 errores nuevos revisados · todo OK

Criterios: el error pierde al menos 0,40 frente a la mejor; la réplica citada está a 0,30 o menos de la mejor réplica; las jugadas de las ramas no cambian.

| Dónde | Error | Pierde | Texto |
|---|---|---:|---|
| ck_main 2 d5 | c5 | -1,23 | c5? dxc5: su peón de d4 se come tu peón. |
| ck_main 3 dxe4 | Bg4 | -4,97 | Bg4? Qxg4 y al final pierdes dos peones. |
| ck_main 4 Bf5 | Qxd4 | -7,00 | Qxd4? Qxd4: su dama de d1 te recupera y entregas tu dama por un peón. |
| ck_main 9 Bxd3 | Bg6 | -6,73 | Bg6? hxg6: su peón de h5 se come tu alfil. |
| esl_2bg5 2 c6 | e6 | -6,51 | e6? Bxd8 y pierdes mucho material. |
| esl_2bg5 3 Bf5 | e6 | -6,29 | e6? Bxd8 y pierdes mucho material. |
| esl_2bg5 8 Be7 | Ne5 | -5,33 | Ne5? Nxe5: atacas la dama, pero su caballo de f3 se come tu caballo. |
| esl_2bg5 9 O-O | Ne5 | -5,09 | Ne5? dxe5: atacas la dama, pero su peón de d4 se come tu caballo. |
| esl_3qb3 10 O-O | Ba6 | -5,21 | Ba6? Qxa6 y al final pierdes dos peones. |
| esl_3qb3 11 c5 | Ba6 | -5,30 | Ba6? Qxa6 y al final pierdes dos peones. |
| esl_3qb3 3 Nf6 | Be6 | -1,77 | Be6? Qxb7: tu alfil cuidaba b7 y, al moverlo, nadie más lo defiende. |
| esl_3qb3 5 b5 | Qxd4 | -6,73 | Qxd4? Qxd4: su dama de c4 te recupera y entregas tu dama por un peón. |
| esl_3qb3 6 e6 | Qxd4 | -6,56 | Qxd4? Qxd4: su dama de d3 te recupera y entregas tu dama por un peón. |
| esl_3qb3 7 Nbd7 | Qxd4 | -6,83 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| esl_3qb3 7 Nbd7 | Qd5 | -5,72 | Qd5? Nxd5 y al final pierdes mucho material. |
| esl_3qb3 9 Be7 | Ne5 | -5,60 | Ne5? Nxe5: atacas la dama, pero su caballo de f3 se come tu caballo. |
| esl_bd3_first 2 c6 | Bg4 | -5,02 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| esl_bd3_first 4 Bg4 | e5 | -1,38 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_bd3_first 5 Bh5 | Nbd7 | -4,29 | Nbd7? hxg4 y pierdes dos peones. |
| esl_bdg 10 b5 | Ne5 | -5,40 | Ne5? Nxe5: su caballo de f3 se come tu caballo. |
| esl_bdg 3 Nf6 | Qxd4 | -7,46 | Qxd4? Qxd4: su dama de d1 te recupera y entregas tu dama por un peón. |
| esl_bdg 3 Nf6 | Bg4 | -4,79 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| esl_bdg 5 g6 | Qxd4 | -7,39 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| esl_bdg 5 g6 | Qd5 | -7,15 | Qd5? Nxd5 y al final pierdes mucho material. |
| esl_bdg 6 Bg7 | Qxd4 | -7,17 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| esl_bdg 7 a6 | Qxd4 | -7,06 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| esl_bdg 7 a6 | Ne4 | -5,12 | Ne4? Nxe4: atacas la dama, pero su caballo de c3 se come tu caballo. |
| esl_bdg 8 O-O | Qxd4 | -6,97 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| esl_bdg 9 Nbd7 | Qxd4 | -6,85 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| esl_bdg 9 Nbd7 | Ne4 | -5,51 | Ne4? Nxe4: atacas la dama, pero su caballo de c3 se come tu caballo. |
| esl_catalan 3 c6 | Bh3 | -5,43 | Bh3? Bxh3: su alfil de f1 se come tu alfil. |
| esl_catalan 4 Bf5 | Bh3 | -5,48 | Bh3? Bxh3: su alfil de g2 se come tu alfil. |
| esl_catalan 5 e6 | Bc2 | -6,21 | Bc2? Qxc2: atacas la dama, pero nada defiende tu alfil. |
| esl_catalan 7 Qxb3 | Qb4+ | -7,50 | Qb4+? Qxb4: pones tu dama frente a la suya y nada la defiende. |
| esl_catalan 7 Qxb3 | Bxc5 | -2,92 | Bxc5? dxc5: su peón de d4 te recupera y entregas tu alfil por un peón. |
| esl_catalan 8 Be7 | Bxc5 | -3,20 | Bxc5? dxc5: su peón de d4 te recupera y entregas tu alfil por un peón. |
| esl_catalan 9 O-O | Bxc5 | -3,61 | Bxc5? dxc5: su peón de d4 te recupera y entregas tu alfil por un peón. |
| esl_catalan_nh4 5 Be6 | Bxc2 | -4,20 | Bxc2? Qxc2: su dama de d1 te recupera y entregas tu alfil por un peón. |
| esl_catalan_nh4 6 g6 | Bf5 | -5,59 | Bf5? Nxf5: su caballo de h4 se come tu alfil. |
| esl_catalan_nh4 7 Bg7 | Bh6 | -5,81 | Bh6? Bxh6 y al final pierdes dos peones. |
| esl_catalan_nh4 8 O-O | c5 | -2,99 | c5? dxc5: su peón de d4 se come tu peón. |
| esl_colle 3 Bf5 | e5 | -1,22 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_colle 4 Bxd3 | Nbd7 | -5,12 | Nbd7? Bxf5: tu alfil de f5 ya estaba atacado y no lo salvaste. |
| esl_colle 6 e6 | c5 | -0,86 | c5? dxc5: su peón de d4 se come tu peón. |
| esl_colle 7 Be7 | e5 | -2,48 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_colle 8 O-O | e5 | -3,15 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_colle 9 dxe4 | Qd6 | -4,24 | Qd6? e5 y al final pierdes dos peones. |
| esl_e3 4 Bf5 | e5 | -1,14 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_london 5 Bxd3 | e5 | -2,16 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_london 6 c5 | e5 | -2,21 | e5? Bxe5: su alfil de f4 se come tu peón. |
| esl_london2 5 Bxb1 | Bc2 | -5,45 | Bc2? Qxc2: atacas la dama, pero nada defiende tu alfil. |
| esl_london2 5 Bxb1 | Qd6 | -5,90 | Qd6? Bxd6 y al final pierdes mucho material. |
| esl_london2 6 Bb4+ | Qd6 | -6,08 | Qd6? Bxd6 y al final pierdes mucho material. |
| esl_london2 7 Bd6 | Qd6 | -6,06 | Qd6? Bxd6 y al final pierdes mucho material. |
| esl_london2 8 O-O | Be5 | -4,95 | Be5? dxe5: su peón de d4 se come tu alfil. |
| esl_london_qb3 4 e6 | Bc2 | -5,40 | Bc2? Qxc2: atacas la dama, pero nada defiende tu alfil. |
| esl_london_qb3 5 Nc6 | Bb4+ | -4,74 | Bb4+? Qxb4: su dama de b3 se come tu alfil. |
| esl_nc3 4 Bf5 | e5 | -0,99 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_nc3 7 Nbd7 | e5 | -2,78 | e5? dxe5: su peón de d4 se come tu peón. |
| esl_nc3 8 Be7 | Nc5 | -4,15 | Nc5? dxc5 y al final pierdes dos peones. |
| esl_nc3 9 O-O | Ne5 | -5,52 | Ne5? Nxe5: atacas la dama, pero su caballo de f3 se come tu caballo. |
| esl_nc3_qb3 8 Be7 | Bc5 | -4,43 | Bc5? dxc5: su peón de d4 se come tu alfil. |
| esl_nc3_qb3 9 O-O | Bd7 | -0,62 | Bd7? Qxb7: tu alfil cuidaba b7 y, al moverlo, nadie más lo defiende. |
| esl_nf3 4 dxc4 | c5 | -0,65 | c5? dxc5: su peón de d4 se come tu peón. |
| esl_nf3_e3 10 Nbd7 | Qxd4 | -7,50 | Qxd4? exd4: su peón de e3 te recupera y entregas tu dama por un peón. |
| esl_veresov 11 Ne4 | f4 | -1,78 | f4? exf4: su peón de e3 se come tu peón. |
| esl_veresov 2 Nf6 | Bd7 | -1,24 | Bd7? Nxd5 y pierdes un peón. |
| esl_veresov 3 c6 | Bd7 | -0,99 | Bd7? Bxf6 y pierdes un peón. |
| esl_veresov 5 e6 | Qa5 | -4,86 | Qa5? Bxf5: tu alfil de f5 ya estaba atacado y no lo salvaste. |
| esp_main 8 c3 | Bxf7+ | -3,86 | Bxf7+? Kxf7: su rey de e8 te recupera y entregas tu alfil por un peón. |
| esp_main 9 h3 | Bxf7+ | -4,46 | Bxf7+? Rxf7: su torre de f8 te recupera y entregas tu alfil por un peón. |
| gd_bd3 10 cxd4 | Ne5 | -5,56 | Ne5? dxe5: su peón de d4 se come tu caballo. |
| gd_bd3 3 Nf6 | Qg5 | -7,37 | Qg5? Bxg5: su alfil de c1 se come tu dama. |
| gd_bd3 7 dxc4 | e5 | -2,38 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_bd3 8 c5 | Ne5 | -5,45 | Ne5? Nxe5: su caballo de f3 se come tu caballo. |
| gd_bd3 9 a6 | e5 | -3,16 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_bf4 10 Nxc3 | Ne3 | -5,57 | Ne3? Bxe3: atacas la dama, pero su alfil de d2 se come tu caballo. |
| gd_bf4 10 Nxc3 | Qg5 | -7,72 | Qg5? Nxg5: su caballo de f3 se come tu dama. |
| gd_bf4 12 b5 | Qxc4 | -6,34 | Qxc4? Qxc4: su dama de e2 te recupera y entregas tu dama por un alfil. |
| gd_bf4 13 Qxc4 | Qxh2 | -10,66 | Qxh2? Rxh2: su torre de h1 te recupera y entregas tu dama por un peón. |
| gd_bf4 14 bxc4 | Nd7 | -7,56 | Nd7? Qxb5 y pierdes un peón. |
| gd_bf4 4 c5 | e5 | -1,57 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_bf4 5 cxd4 | Qc7 | -7,45 | Qc7? Bxc7: su alfil de f4 se come tu dama. |
| gd_bf4 7 O-O | Qc7 | -7,37 | Qc7? Bxc7: su alfil de f4 se come tu dama. |
| gd_bf4 8 dxc4 | Qc7 | -7,06 | Qc7? Bxc7: su alfil de f4 se come tu dama. |
| gd_bf4 9 Nd5 | Qxd4 | -6,59 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| gd_cxd5 4 exd5 | Bb4 | -4,83 | Bb4? Qa4+, con jaque, y al final pierdes dos peones. |
| gd_cxd5 5 Be7 | Bd6 | -0,89 | Bd6? Bxf6 y pierdes un peón. |
| gd_cxd5 6 O-O | Bd7 | -1,42 | Bd7? Bxf6 y pierdes un peón. |
| gd_london 10 Rd8 | Qxh2+ | -6,90 | Qxh2+? Nxh2: su caballo de f3 te recupera y entregas tu dama por un peón. |
| gd_london 4 Bd6 | Qd6 | -5,98 | Qd6? Bxd6 y al final pierdes mucho material. |
| gd_london 5 O-O | e5 | -5,25 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_london 5 O-O | Be5 | -5,67 | Be5? Nxe5: su caballo de f3 se come tu alfil. |
| gd_london 6 c5 | e5 | -5,21 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_london 7 Qc7 | Bd7 | -5,18 | Bd7? Bxd6: tu alfil de d6 ya estaba atacado y no lo salvaste. |
| gd_london2 4 Bd6 | Qd6 | -5,95 | Qd6? Bxd6 y al final pierdes mucho material. |
| gd_nf3_e3 3 Nf6 | Qg5 | -7,42 | Qg5? Bxg5: su alfil de c1 se come tu dama. |
| gd_nf3_e3 8 Nc6 | Qxd4 | -6,71 | Qxd4? exd4: su peón de e3 te recupera y entregas tu dama por un peón. |
| gd_nf3_e3 9 cxd4 | Nxd4 | -4,33 | Nxd4? exd4: su peón de e3 te recupera y entregas tu caballo por un peón. |
| gd_nf3_e3 9 cxd4 | Qxd4 | -6,82 | Qxd4? exd4: comes, pero su peón de e3 te recupera y al final pierdes mucho material. |
| gd_qc2 12 Rc8 | Qc7 | -1,22 | Qc7? Nxb5 y pierdes un peón. |
| gd_qc2 7 c6 | e5 | -2,86 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_qc2 9 h6 | e5 | -1,71 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_rc1 10 Qxe7 | Qb6 | -6,36 | Qb6? Bxf8: tu dama cuidaba f8 y, al moverla, ya no alcanza la defensa: al final pierdes un peón. |
| gd_rc1 6 Nbd7 | Qe8 | -1,32 | Qe8? Bxf6 y pierdes un peón. |
| gd_rc1 7 c6 | e5 | -2,42 | e5? dxe5: su peón de d4 se come tu peón. |
| gd_rc1 8 dxc4 | Ne5 | -5,28 | Ne5? Nxe5: su caballo de f3 se come tu caballo. |
| ita_d6 8 O-O-O | e5 | -2,19 | e5? Nxe5: su caballo de c6 se come tu peón. |
| ita_damiano_qe7 7 Re1 | Ng5 | -2,92 | Ng5? fxg5: atacas la dama, pero su peón de f6 se come tu caballo. |
| ita_damiano_qe7 9 Rxe6+ | Re5 | -11,41 | Re5? Nxe5: atacas la dama, pero su caballo de c6 se come tu torre. |
| ita_nd4_d5 9 Qh5 | Re8+ | -6,83 | Re8+? Qxe8 y al final pierdes una pieza. |
| ita_stafford 5 d3 | Qg4 | -9,04 | Qg4? Nxg4: su caballo de f6 se come tu dama. |
| ita_stafford 6 Be2 | Qh5 | -8,70 | Qh5? Nxh5: su caballo de f6 se come tu dama. |
| lon_2c5 3 e3 | Bc7 | -5,88 | Bc7? Qxc7: atacas la dama, pero nada defiende tu alfil. |
| lon_2c5 7 Nd2 | Qxh7 | -9,08 | Qxh7? Rxh7: su torre de h8 te recupera y entregas tu dama por un peón. |
| lon_b6 4 Nf3 | Bg5 | -5,57 | Bg5? Qxg5: atacas la dama, pero nada defiende tu alfil. |
| lon_b6 6 e5 | Bf4 | -6,05 | Bf4? dxe4 y pierdes un peón. |
| lon_b6 6 e5 | Be3 | -6,02 | Be3? dxe4 y pierdes un peón. |
| lon_b6 7 O-O | Qe4 | -10,29 | Qe4? dxe4: su peón de d5 se come tu dama. |
| lon_b6 9 h4 | Qe4 | -10,09 | Qe4? dxe4: su peón de d5 se come tu dama. |
| lon_bd6_qb6 10 O-O | Qa4 | -2,74 | Qa4? Bxg3 y pierdes un peón. |
| lon_bd6_qb6 3 e3 | Bxc7 | -4,59 | Bxc7? Qxc7: su dama de d8 te recupera y entregas tu alfil por un peón. |
| lon_bd6_qb6 6 Bg3 | Bc4 | -4,15 | Bc4? dxc4 y al final pierdes dos peones. |
| lon_bd6_qb6 6 Bg3 | Qh5 | -6,75 | Qh5? Nxh5 y al final pierdes mucho material. |
| lon_bd6_qb6 7 Bd3 | Bc4 | -4,05 | Bc4? dxc4 y al final pierdes dos peones. |
| lon_bd6_qb6 9 Ngf3 | Qa4 | -3,31 | Qa4? Bxg3 y pierdes un peón. |
| lon_bf5_bd3 4 e3 | Qd3 | -6,82 | Qd3? Bxd3 y al final pierdes mucho material. |
| lon_bf5_bd3 5 c3 | Qd3 | -6,09 | Qd3? Bxd3 y al final pierdes mucho material. |
| lon_bf5_bd3 6 Bd3 | Qd3 | -5,76 | Qd3? Bxd3 y al final pierdes mucho material. |
| lon_bf5_bd3 6 Bd3 | e4 | -2,33 | e4? dxe4: su peón de d5 se come tu peón. |
| lon_bf5_bd3 9 O-O | Nxf7 | -4,06 | Nxf7? Kxf7: su rey de e8 te recupera y entregas tu caballo por un peón. |
| lon_c5 4 e4 | Ne4 | -4,98 | Ne4? Nxe4: su caballo de f6 se come tu caballo. |
| lon_c5 6 Be2 | Bh6 | -5,57 | Bh6? Bxh6: su alfil de g7 se come tu alfil. |
| lon_c5 7 O-O | Bh6 | -5,20 | Bh6? Bxh6: su alfil de g7 se come tu alfil. |
| lon_c6_qb6 4 Nf3 | Bc7 | -6,14 | Bc7? Qxc7: atacas la dama, pero nada defiende tu alfil. |
| lon_c6_qb6 6 c4 | Bc7 | -6,36 | Bc7? Qxc7: atacas la dama, pero nada defiende tu alfil. |
| lon_c6_qb6 6 c4 | e4 | -2,22 | e4? dxe4: su peón de d5 se come tu peón. |
| lon_c6_qb6 7 Nc3 | Bc7 | -6,27 | Bc7? Qxc7: atacas la dama, pero nada defiende tu alfil. |
| lon_c6_qb6 8 Be2 | Nxd5 | -3,96 | Nxd5? exd5: su peón de e6 te recupera y entregas tu caballo por un peón. |
| lon_c6_qb6 9 O-O | Nxd5 | -4,38 | Nxd5? exd5: su peón de e6 te recupera y entregas tu caballo por un peón. |
| lon_d6_qb6 3 e3 | Bxd6 | -5,07 | Bxd6? cxd6: su peón de c7 te recupera y entregas tu alfil por un peón. |
| lon_d6_qb6 3 e3 | e4 | -1,22 | e4? Nxe4: su caballo de f6 se come tu peón. |
| lon_d6_qb6 4 Nf3 | Bxd6 | -4,57 | Bxd6? Qxd6: su dama de d8 te recupera y entregas tu alfil por un peón. |
| lon_d6_qb6 4 Nf3 | Qg4 | -7,36 | Qg4? Bxg4: su alfil de c8 se come tu dama. |
| lon_d6_qb6 5 Nbd2 | Bxd6 | -4,02 | Bxd6? exd6: su peón de e7 te recupera y entregas tu alfil por un peón. |
| lon_d6_qb6 6 c3 | Qe2 | -1,22 | Qe2? Qxb2 y pierdes un peón. |
| lon_d6_qb6 8 O-O | Qa4 | -2,59 | Qa4? Qxb2 y pierdes un peón. |
| lon_dutch 5 h3 | d5 | -2,01 | d5? Nxd5: su caballo de f6 se come tu peón. |
| lon_dutch 6 Be2 | d5 | -2,07 | d5? Nxd5: su caballo de f6 se come tu peón. |
| lon_dutch 7 O-O | d5 | -2,12 | d5? Nxd5: su caballo de f6 se come tu peón. |
| lon_g6 3 Nf3 | Bd3 | -1,22 | Bd3? Bxd4 y pierdes un peón. |
| lon_g6 5 Nc3 | Bxd6 | -4,65 | Bxd6? cxd6: su peón de c7 te recupera y entregas tu alfil por un peón. |
| lon_g6 6 h3 | Bxd6 | -4,94 | Bxd6? cxd6: su peón de c7 te recupera y entregas tu alfil por un peón. |
| lon_g6 6 h3 | Be5 | -5,02 | Be5? dxe5 y al final pierdes dos peones. |
| lon_g6 8 Be2 | Be5 | -5,34 | Be5? dxe5 y al final pierdes dos peones. |
| lon_kid 5 h3 | e4 | -1,61 | e4? Nxe4: su caballo de f6 se come tu peón. |
| lon_kid 6 Be2 | Be5 | -5,23 | Be5? dxe5 y al final pierdes dos peones. |
| lon_kid 7 O-O | e4 | -1,61 | e4? Nxe4: su caballo de f6 se come tu peón. |
| lon_kid 8 c3 | e4 | -1,69 | e4? Nxe4: su caballo de f6 se come tu peón. |
| lon_kid 9 Nbd2 | d5 | -2,28 | d5? Nxd5: su caballo de f6 se come tu peón. |
| lon_main 2 Bf4 | e4 | -0,80 | e4? dxe4: su peón de d5 se come tu peón. |
| lon_main 7 Bg3 | Bc4 | -4,45 | Bc4? Bxf4 y pierdes dos peones. |
| lon_main 8 Bd3 | e4 | -2,84 | e4? Bxg3 y pierdes un peón. |
| lon_nh5 10 Bd3 | Bxf6 | -4,09 | Bxf6? Nxf6: su caballo de h5 te recupera y entregas tu alfil por un peón. |
| lon_sym 6 Bg3 | e4 | -1,96 | e4? Nxe4: su caballo de f6 se come tu peón. |
| lon_sym 7 c3 | Bc4 | -4,34 | Bc4? dxc4 y al final pierdes dos peones. |
| ob_c4 7 Nbd7 | e5 | -1,91 | e5? Nxe5: su caballo de f3 se come tu peón. |
| ob_c4 8 Bd6 | Bc5 | -5,03 | Bc5? dxc5 y al final pierdes un peón. |
| ob_g3 4 Bf5 | e5 | -1,16 | e5? Nxe5: su caballo de f3 se come tu peón. |
| ob_g3 6 e6 | Qxf2+ | -7,62 | Qxf2+? Rxf2: su torre de f1 te recupera y entregas tu dama por un peón. |
| ob_g3 7 Be7 | Qxf2+ | -7,16 | Qxf2+? Rxf2: su torre de f1 te recupera y entregas tu dama por un peón. |
| ob_g3 8 O-O | Qxf2+ | -7,06 | Qxf2+? Rxf2: su torre de f1 te recupera y entregas tu dama por un peón. |
| ob_nf3 2 Nf6 | e5 | -0,92 | e5? Nxe5: su caballo de f3 se come tu peón. |
| ob_nf3 3 c6 | e5 | -1,23 | e5? Nxe5: su caballo de f3 se come tu peón. |
| ob_nf3 3 c6 | Bh3 | -5,31 | Bh3? Bxh3: su alfil de g2 se come tu alfil. |
| ob_nf3 4 Bf5 | e5 | -1,04 | e5? Nxe5: su caballo de f3 se come tu peón. |
| ob_nf3 9 O-O | d4 | -2,22 | d4? Bxd4: su alfil de b2 se come tu peón. |
| sc_2e5 10 Bg6 | Nxe5 | -3,97 | Nxe5? dxe5: su peón de d4 te recupera y entregas tu caballo por un peón. |
| sc_2e5 2 Bf5 | Nf6 | -3,34 | Nf6? exf6 y al final pierdes dos peones. |
| sc_2e5 3 e6 | Bxc2 | -4,18 | Bxc2? Qxc2: su dama de d1 te recupera y entregas tu alfil por un peón. |
| sc_2e5 3 e6 | Bg4 | -5,44 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| sc_2e5 4 c5 | Qg5 | -7,75 | Qg5? Nxg5: su caballo de f3 se come tu dama. |
| sc_2e5 5 Nc6 | Qg5 | -7,95 | Qg5? Bxg5 y al final pierdes mucho material. |
| sc_2e5 6 cxd4 | Nxe5 | -4,00 | Nxe5? Nxe5: su caballo de f3 te recupera y entregas tu caballo por un peón. |
| sc_2e5 7 Bb4+ | Nxd4 | -5,16 | Nxd4? Nxd4: su caballo de f3 te recupera y entregas tu caballo por un peón. |
| sc_2e5 8 Nge7 | Nxe5 | -5,02 | Nxe5? Nxe5: su caballo de f3 te recupera y entregas tu caballo por un peón. |
| sc_2e5 9 O-O | Nxd4 | -4,69 | Nxd4? Nxd4: su caballo de f3 te recupera y entregas tu caballo por un peón. |
| sc_2e5 9 O-O | Bc2 | -5,63 | Bc2? Qxc2: atacas la dama, pero nada defiende tu alfil. |
| sc_2nc3 5 h5 | Bf5 | -5,38 | Bf5? exf5: su peón de e4 se come tu alfil. |
| sc_2nc3 6 h4 | Be6 | -0,78 | Be6? Bxe6 y al final pierdes un peón. |
| sc_2nc3 7 Nc6 | Bg4 | -4,36 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| sc_2nc3 8 a6 | Bg4 | -4,30 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| sc_4b4 10 Bg7 | Bg4 | -2,35 | Bg4? Rxb7: tu alfil cuidaba b7 y, al moverlo, nadie más lo defiende. |
| sc_4b4 5 Qd6 | Bg4 | -5,49 | Bg4? Rxb4 y pierdes una pieza. |
| sc_4b4 7 g6 | Qxd4 | -7,23 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| sc_4bc4 4 Nf6 | Bg4 | -4,94 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| sc_4bc4 5 Bf5 | Qe5+ | -7,46 | Qe5+? Nxe5: su caballo de f3 se come tu dama. |
| sc_4bc4 6 Bg4 | Qxc3+ | -6,09 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_4bc4 6 Bg4 | Qe5+ | -8,06 | Qe5+? Nxe5 y al final pierdes mucho material. |
| sc_4bc4 9 Qxf3 | Qe4+ | -10,49 | Qe4+? dxe4: atacas la dama, pero su peón de d3 se come tu dama. |
| sc_4nf3 5 Bf5 | Qxc3+ | -5,74 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_4nf3 5 Bf5 | Qxa2 | -7,05 | Qxa2? Rxa2: su torre de a1 te recupera y entregas tu dama por un peón. |
| sc_5bc4 5 Nc6 | Qxc3+ | -5,90 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_5bc4 5 Nc6 | Qxa2 | -7,00 | Qxa2? Rxa2: su torre de a1 te recupera y entregas tu dama por un peón. |
| sc_6g4 6 Bxg4 | Qxc3+ | -7,29 | Qxc3+? bxc3: comes, pero su peón de b2 te recupera y al final pierdes una torre. |
| sc_6g4 7 Bh5 | Qxc3+ | -7,58 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_6ne5 7 e6 | Qxc3+ | -5,48 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_6ne5 7 e6 | Bxc2 | -6,34 | Bxc2? Bxf7+ y pierdes un peón. |
| sc_8ne4 10 Nh5 | Qxd4 | -6,66 | Qxd4? Nxd4: comes, pero su caballo de f3 te recupera y al final pierdes mucho material. |
| sc_8ne4 9 Bg6 | Qxd4 | -7,10 | Qxd4? Nxd4: su caballo de f3 te recupera y entregas tu dama por un peón. |
| sc_bd2c6 5 c6 | Qxc3 | -5,69 | Qxc3? Bxc3: comes, pero su alfil de d2 te recupera y al final pierdes una pieza. |
| sc_d4 3 e5 | Bg4 | -4,56 | Bg4? Qxg4 y al final pierdes dos peones. |
| sc_d4 6 Nf6 | Bf5 | -4,83 | Bf5? Nxf5: su caballo de d4 se come tu alfil. |
| sc_d4 7 Bc5 | Bf5 | -4,92 | Bf5? Nxf5: su caballo de d4 se come tu alfil. |
| sc_d4 9 a5 | Bxf2+ | -4,23 | Bxf2+? Kxf2: su rey de e1 te recupera y entregas tu alfil por un peón. |
| sc_nf3 1 d5 | f5 | -1,30 | f5? exf5: su peón de e4 se come tu peón. |
| sc_nf3 12 O-O | Qxh2+ | -6,64 | Qxh2+? Nxh2: su caballo de f3 te recupera y entregas tu dama por un peón. |
| sc_nf3 2 Qxd5 | Bg4 | -4,89 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| sc_nf3 4 Nf6 | Qxc3+ | -5,64 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_nf3 4 Nf6 | Bg4 | -4,64 | Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil. |
| sc_nf3 5 Bf5 | Qxc3+ | -5,88 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_nf3 6 e6 | Bxc2 | -5,20 | Bxc2? Qxc2: su dama de d1 te recupera y entregas tu alfil por un peón. |
| sc_nf3 6 e6 | Qxc3+ | -5,83 | Qxc3+? bxc3: su peón de b2 te recupera y entregas tu dama por un caballo. |
| sc_nf3 7 c6 | Bxc2 | -4,92 | Bxc2? Qxc2: su dama de d1 te recupera y entregas tu alfil por un peón. |
| sc_nf3 9 Bxc3 | Qxa3 | -6,25 | Qxa3? bxa3: su peón de b2 te recupera y entregas tu dama por un peón. |
| sc_nf3_3 3 Bg4 | Qxd2+ | -7,29 | Qxd2+? Bxd2: su alfil de c1 te recupera y entregas tu dama por un peón. |
| sc_nf3_3 4 Nc6 | Qxd2+ | -7,26 | Qxd2+? Qxd2: su dama de d1 te recupera y entregas tu dama por un peón. |
| sc_nf3_3 5 O-O-O | Qxd2 | -7,01 | Qxd2? Nbxd2: su caballo de b1 te recupera y entregas tu dama por un peón. |
| sc_nf3_3 5 O-O-O | Qxf3 | -5,67 | Qxf3? Bxf3: su alfil de e2 te recupera y entregas tu dama por un caballo. |
| sc_nf3_3 8 e5 | Qxd4 | -5,75 | Qxd4? cxd4: comes, pero su peón de c3 te recupera y al final pierdes mucho material. |
| sc_nf3_3 9 Qd7 | Qxd4 | -5,82 | Qxd4? cxd4: comes, pero su peón de c3 te recupera y al final pierdes mucho material. |
| sc_ooo 11 Qc7 | Qxc3 | -4,64 | Qxc3? bxc3: su peón de b2 te recupera y entregas tu dama por un alfil. |
| sc_ooo 7 c6 | Qxc3 | -5,57 | Qxc3? Bxc3: su alfil de d2 te recupera y entregas tu dama por un caballo. |
| sc_ooo 9 Nbd7 | Qxa2 | -6,30 | Qxa2? Bxa2: su alfil de c4 te recupera y entregas tu dama por un peón. |
