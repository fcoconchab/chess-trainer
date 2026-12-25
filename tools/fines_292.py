#!/usr/bin/env python3
"""
Los planes con que termina cada variante (v2.9.2). El texto dice qué jugar después: cada jugada que nombra se mide con Stockfish 19
contra las respuestas tranquilas y razonables del rival, y cada «si juega X, responde Y» se mide en esa posición.

  python tools/fines_292.py --medir [--engine RUTA]   mide lo que falte y guarda tools/fines_292_datos.json
  python tools/fines_292.py --check                    los textos están en data/, todo lo que nombran está medido y nada es inferior

Cómo se lee PLAN (rama: lista):
  "Re1"            buena (pierde menos de 6 puntos) en dos de cada tres respuestas tranquilas, o más
  "Re1 > Nf1"      lo mismo, después de haber jugado Re1
  "Nxg3: hxg3"     si él juega Nxg3, hxg3 pierde menos de 6. Puede llevar varias jugadas: "Bxe7 Qxe7 Nd3: O-O"
  "= sc_nf3"       el texto dice que llegas a esa variante: la posición final aparece en ella
  "!e4"            el texto dice que no la juegues: pierde 6 o más en dos de cada tres respuestas. También con condición: "h4: !Nc5"
"""
import argparse, json, math, os, re, sys
import chess, chess.engine
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(REPO, "data", "repertorio"); DATOS = os.environ.get("FINES_DATOS") or os.path.join(REPO, "tools", "fines_292_datos.json")

# rama: texto nuevo. Las que no están conservan el suyo
FIN = {
 "lon_sym": "Señal cumplida: rey enrocado y estructura intacta, sin haber regalado tu alfil. Plan: lleva una torre a e1, la otra a c1 y salta con un caballo a e5. No rompas con e4 todavía: pierdes un peón.",
 "lon_kid": "Señal cumplida: rey enrocado, refugio h2 listo y pirámide c3-d4-e3 firme. Plan: juega Bh2 si te atacan con ...Nh5, coloca una torre en e1 y gana espacio con a4. No juegues e4 todavía: su caballo de f6 y su alfil de b7 miran esa casilla y pierdes el peón.",
 "lon_nf6c5": "Señal cumplida: rey enrocado y estructura firme tras el cambio temprano en d4. Plan: lleva una torre a e1 y el caballo de d2 a b3. No saltes a e5 todavía: su caballo y su dama cuidan esa casilla y pierdes un peón.",
 "lon_c5": "Señal de ataque: rompiste con e5 con todas tus piezas listas y las suyas atrás. Plan: si come en d5, recupera con la dama; si come en e5, con el caballo. Después, dama y torres al centro, sin darle tiempo a reorganizarse.",
 "lon_dutch": "Señal cumplida: rey enrocado, h3 dando refugio a Bf4, c4 y Nc3 dominando el centro. Plan: rompe con d5. Si su caballo salta a e4, cámbialo con Nxe4.",
 "lon_c6_qb6": "Señal de ataque: tu caballo llegó a e5 y vas a recuperar el peón de c4. Plan: recupéralo con el caballo (Nxc4) y suma piezas contra su enroque.",
 "lon_d6_qb6": "Señal de ataque: tomaste el centro con e4. Plan: avanza d5 y echas a su alfil de e6, aunque su dama se coma b2. Si él juega d5 primero, sigue con e5. Después, torres al centro.",
 "lon_bd6_qb6": "Señal de ataque: rompiste con e4 con tu rey enrocado y b2 a salvo. Plan: ahora vienen los cambios. Recupera en g3 con el peón de h y en e4 con un caballo; si avanza c4, lleva tu alfil a e2. Después, torres a d1 y e1.",
 "lon_bf5_bd3": "Señal cumplida: evitaste la trampa Nbd2?? Bxd3 ocupando e5 con el caballo y enrocaste seguro. Plan: lleva el otro caballo a d2. Ahora sí puedes: tu caballo de e5 también cuida d3.",
 "sc_bd2c6": "Llegaste a la misma posición que contra 5.Nf3: sigue igual con Bb4 (si no jugó a3), Qc7, Nbd7 y enroque corto. Si salta Nd5 o Ne4, no comas (tu dama está a tiro de su alfil de d2): retírala con Qd8.",
 "sc_bdg": "Peón de más y reyes en lados opuestos. Plan: b4, que echa a su caballo de c3, y a5 para sostener ese peón. Si ya jugó a3, no: primero Bb7. Si empuja h4, cambia con Bxh6 el alfil que ataca a tu rey; si recupera con la dama, échala con Ng4. Si él cambia en g7, tu rey sigue bien defendido por los peones f7, g6 y h7.",
 "sc_2qf3": "Señal cumplida: rey enrocado en la jugada 6, caballos y alfil de d6 fuera, y quedas mejor (el motor da cerca de +0,8 a tu favor). Su dama ya se movió tres veces. Plan: Na5 para cambiar su alfil de c4 (el que mira f7), h6 para que nada salte a g5, Re8, y recién entonces tu alfil de c8. Si enroca, salta con Nd4: ataca c2. Si su dama va a otra casilla en la jugada 4, la idea es la misma: centro, piezas fuera y enroque.",
 "sc_8nd5": "Cambiaste caballos y tu dama quedó activa en f6. Plan: Bd6, Nd7 y enroque corto. Cuida esa dama: su alfil puede atacarla con Bg5, o desde c3 si después avanza d5. Si lo prepara con Bc3, h4 o Qc1, devuélvela a d8. Si 8.Ne4 Qd8 9.Nxf6+ Qxf6, llegas a esta misma posición.",
 "sc_8ne4": "Tu alfil quedó a salvo y tu caballo frena su peón de h. Plan: Nd7, Be7 y dama a c7. No enroques corto todavía: su peón de h4 y sus caballos ya apuntan ahí. Si cambia en h5 o en g6, recupera. Si su caballo de f3 se mueve, su dama también mira h5: cambia tú primero en g3 (Nxg3).",
 "sc_2nc3": "Ganaste espacio en el centro con d4 y e5. Plan: libera tu alfil de f8 moviendo el caballo de e7 (Nec6), refuerza e5 con Qd6 y saca ese alfil por e7.",
 "sc_4bc4": "Final sin damas y sus peones del flanco de rey rotos. Plan: e6 y c6, que echa a su caballo de b5; después lleva el tuyo de a6 a c7, juega Be7 y enroca corto. Si el suyo se va antes de c6, trae el tuyo a c5. Mientras siga en b5, no muevas el tuyo: cuida c7.",
 "sc_4b4": "Peón de más. Plan: alfil a e6, c5 contra su peón de d4 y cambiar piezas: en un final el peón extra decide. No lleves el alfil a b7: su torre de b1 se lo come.",
 "sc_6g4": "Peón de más, tu rey ya enrocado y el suyo en el centro. Plan: e5 para abrir el centro mientras su rey siga ahí. Si su caballo de c3 salta a b5 o a e4, su alfil de d2 ataca tu dama: llévala a b6.",
 "sc_ooo": "Tu caballo de d5 ataca su alfil de c3 y el de d7 ataca su caballo de e5. Plan: cambia caballos con Nxe5 y después, si puedes, come en c3 y enroca. Si él come en d5, recupera con cxd5.",
 "sc_6ne5": "Tu alfil de e4 ataca su torre de h1: si la descuida, cómetela. Pero si enroca, su caballo de c3 queda libre y puede comer tu alfil. Plan: alfil a d5 y enroque largo, para sacar a tu rey del centro.",
 "esl_nf3": "Señal de contraataque: tu caballo en e4 frena su ruptura. Plan: primero mira si atacó una pieza tuya (el alfil de f5, el de b4 o ese caballo) y sálvala. Si no, Nbd7 y después e5 o c5 para golpear el centro.",
 "esl_london2": "Señal de contraataque: c5 abre el centro con su rey todavía en e2. Plan: cambia alfiles con Bxf4, que le dobla los peones de la columna f. Después Nc6 y, si su dama sigue en b3, Na5 la ataca junto con su peón de c4. Cuanto más se abra, peor para su rey.",
 "esl_bdg": "Señal de ataque: reyes en lados opuestos y tu b4 ya llega a su enroque. Plan: cambia con Bxh6 el alfil que ataca a tu rey; si recupera con la dama, échala con Ng4. Después suma alfil, dama y torre contra su rey en c1. Gana el que ataque primero.",
 "esl_3qb3": "Señal de contraataque: c5 rompe su centro con tu rey a salvo. Plan: Bb7 y cambia en d4 para presionar e4. Si avanza d5, dama a c7; si avanza e5, caballo a d5.",
 "esl_nc3_4qb3": "Señal de contraataque: c5 rompe su centro con tu rey a salvo. Plan: Bb7 y cambia en d4 para presionar e4. Si avanza d5, dama a c7; si avanza e5, caballo a d5.",
 "esl_catalan_nh4": "Señal de contraataque: tu caballo en e4 frena su centro. Plan: cámbialo en c3 (Nxc3). Si recupera con el peón, come en c4 (dxc4) y quedas con un peón más.",
 "esl_london_qb3": "Señal cumplida: resolviste 4.c4 y 5.Qb3 con 5...Nc6, clavaste con ...Bb4 y enrocaste seguro. Plan: juega ...dxc4 o gana espacio con ...a5. No muevas tu caballo de c6: cuida tu alfil de b4.",
 "ob_c4": "Señal cumplida: rey enrocado, Regla D aplicada con h6 y estructura c6-d5-e6 intacta. Plan: dama a e7, torres a e8 y c8 y, cuando puedas, un caballo a e4. Si viene Nh4, retira el alfil a h7. No rompas con e5 ni con c5 mientras su peón de c4 ataque d5: pierdes un peón.",
 "ob_nf3": "Señal cumplida: rey enrocado, Regla D aplicada con h6 y todas tus piezas coordinadas. Plan: coloca las torres en e8 y c8, retira Bh7 si viene Nh4 y gana espacio con a5.",
 "ob_g3": "Señal cumplida: defendiste b7 con 5...Qb6 y enrocaste corto. Te falta sacar el caballo de b8. Plan: cambia damas con Qxb3, lleva ese caballo a d7 y las torres al centro.",
 "sc_bb5": "Final sin damas, igualado. Tu caballo de b4 mira c2. Plan: si no cuida esa casilla, salta ahí; si la cuida, N8c6, que ataca d4, y enroque largo. Si él avanza d5, lleva ese caballo a a5.",
 "esl_nf3_e4": "Señal de contraataque: b4 ataca su caballo de c3 y tu mayoría del flanco de dama avanza. Plan: si lo deja ahí, cómelo con bxc3; si lo lleva a b1, come en e4 con el caballo; si lo lleva a a2, alfil a a6.",
 "esl_bg5_e4": "Señal de contraataque: b4 ataca su caballo de c3 mientras él empuja en el flanco de rey. Plan: si come en g5, recupera con hxg5; si avanza e5, come su caballo con bxc3. Después, mantén el peón de más.",
 "esl_veresov": "Señal de contraataque: tu caballo en e4, apoyado por el peón de f5, es tu mejor pieza. Plan: si cambia en e7, recupera con la dama; si cambia en e4, con el peón de f. Después enroca largo.",
 "esl_cambio": "Señal cumplida: rey enrocado y simetría tranquila sin debilidades. Plan: lleva una torre a c8 y el caballo por a5 a c4. Si su dama llega a b5, primero a6.",
 "esl_nc3_qb3": "Señal cumplida: Regla B aplicada, rey enrocado y b7 a salvo. Plan: Nc6 y Na5, que ataca su dama de b3; después alfil a d7 y una torre a c8.",
 "esl_catalan": "Señal de contraataque: tu caballo en e4 manda en el centro. Plan: Nbd7, a6 para frenar su peón de b y una torre a e8.",
 "sc_2e5": "Estructura tipo Francesa con tu alfil fuera de la cadena. Plan: Nf5 contra d4 y Rc8 por la columna c abierta. Si juega a3, cambia con Bxc3; si después de Nf5 juega Bg5, tapa con Be7.",
 "sc_d4": "Final sin damas e igualado. Plan: Re8, Nc6 y el alfil de c8 a e6. Sin damas, tu rey puede ir al centro si hace falta.",
 "esl_bg5": "Señal cumplida: peón extra defendido y desarrollo sólido. Plan: saca el alfil a b4, enroca corto y haz valer tu mayoría en el flanco de dama.",
 "esl_nc3_5qb3": "Final sin damas e igualado. Tus peones de b7 y b6 quedaron doblados, pero la columna a es de tu torre. Plan: e6, Bd6 y tu rey a e7: sin damas, el rey es una pieza más.",
 "esl_nf3_e3": "Señal de contraataque: c5 rompió su centro con tus piezas desarrolladas. Plan: enroca corto, dama a b6 y una torre a c8. Si salta Ne5 o juega Ba6, cambia: Nxe5 o Bxa6.",
 "esl_nc3": "Señal de contraataque: el blanco abrió el centro con e4 y respondiste con e5. Plan: cambia en d4 cuando te convenga, torre a e8 y dama a c7.",
 "esl_colle": "Señal de contraataque: el blanco abrió con e4 y respondiste con c5. Plan: cambia en d4 y saca el caballo a c6. Después, torres al centro.",
}

PLAN = {
 "lon_main": ["Nxg3: hxg3", "Nxg3 hxg3 a5: g4", "Nxg3 hxg3 Bb7: g4", "Nxg3 hxg3 Re8: g4", "c4: Bc2", "cxd4: Nxd4", "f5: exf6"],
 "lon_qb6": ["Rfe1", "Rfe1 > Nf1", "Rfe1 > Nf1 > Ng3", "f5: exf6", "Qd8 Rfe1 f5: exf6"], "lon_2c5": ["Rfe1", "Rfe1 > Nf1", "Rfe1 > Nf1 > Ng3", "f5: exf6", "Qd8 Rfe1 f5: exf6"],
 "lon_sym": ["Rc1", "Re1", "Ne5", "Rfe1 > Rac1 > Ne5", "!e4"], "lon_kid": ["Nh5: Bh2", "Re1", "a4", "Rfe1 > a4", "!e4"], "lon_englund": ["Be2", "Be2 > O-O"],
 "lon_nf6c5": ["Re1", "Nb3", "Rfe1 > Nb3", "!Ne5"], "lon_c5": ["exd5: Qxd5", "dxe5: Nxe5"], "lon_nh5": ["O-O", "O-O > Rc1"], "lon_dutch": ["d5", "Ne4: Nxe4"], "lon_c6_qb6": ["Nxc4"],
 "lon_d6_qb6": ["Qxb2: d5", "Re8: d5", "d5: e5"], "lon_bd6_qb6": ["Bxg3: hxg3", "dxe4: Nxe4", "Nxe4: Nxe4", "c4: Be2", "Bxg3 hxg3 c4: Be2", "Bxg3 hxg3 e5: Rad1", "Bxg3 hxg3 dxe4 Nxe4 Nxe4 Bxe4 > Rfe1 > Rad1", "Bxg3 hxg3 dxe4 Nxe4 Nxe4 Bxe4 > Rad1"], "lon_bf5_bd3": ["Nd2"], "lon_g6": ["dxe5: dxe5", "dxe5 dxe5 > Qd2 > Rad1"], "lon_b6": ["h5"],
 "sc_nf3": ["Rad8", "Rfe8", "Rac8", "Rfe8 > Rad8 > c5"], "sc_bd2c6": ["Qe2: Bb4", "Bb3: Bb4", "O-O: Bb4", "Nd5: Qd8", "Ne4: Qd8"], "sc_8nd5": ["Qe2: Bd6", "O-O: Bd6", "c3: Bd6", "Be2: Bd6", "O-O Bd6 h3: Nd7", "Be2 Bd6 O-O: Nd7", "Be2 Bd6 c4: Nd7", "O-O Bd6 h3 Nd7 > O-O", "Be2 Bd6 O-O Nd7 > O-O", "Bc3: Qd8", "h4: Qd8", "Qc1: Qd8", "Bg5: Qg6"],
 "sc_8ne4": ["Nd7", "Nd7 > Be7", "Nd7 > Be7 > Qc7", "!Nd7 > Be7 > O-O", "Nxh5: Bxh5", "Ne5: Nxg3", "Ng5: Nxg3", "Qe2 Nd7 O-O-O Be7 Ne5: Nxg3", "Qe2 Nd7 O-O-O Be7 Ng5: Nxg3"], "sc_nf3_3": ["f6", "Qe7"], "sc_d4": ["Re8", "Re8 > Nc6", "Re8 > Nc6 > Be6"], "sc_bdg": ["b4", "Kb1 b4 Na4: a5", "Rhg1 b4 Na4: a5", "Rhg1 b4 Nb1: a5", "a3: !b4", "a3: Bb7", "h4: Bxh6", "h4 Bxh6 Qxh6: Ng4", "h4 b4 Na4: Bxh6", "Bxg7: Kxg7"],
 "sc_2e5": ["Nf5", "Rc8", "Re1 Nf5 Rc1: Rc8", "h3 Nf5 Rc1: Rc8", "Rc1 Nf5 h3: Rc8", "a3: Bxc3", "Re1 Nf5 a3: Bxc3", "Rc1 Nf5 a3: Bxc3", "Re1 Rc8 a3: Bxc3", "Re1 Nf5 Bg5: Be7", "h3 Nf5 Bg5: Be7", "Rc1 Nf5 Bg5: Be7"], "sc_2nc3": ["Nec6", "Nec6 > Qd6", "Nec6 > Qd6 > Be7"], "sc_2qf3": ["Nc3: Na5", "Nc3: h6", "Nc3: Re8", "c3: Na5", "O-O: Nd4"], "sc_4nf3": ["= sc_nf3"], "sc_4bc4": ["e6", "h4 e6 O-O-O: c6", "h4 e6 h5: c6", "a4 e6 h4: c6", "O-O-O e6 h4: c6", "Rg1 e6 O-O-O: c6", "h4 e6 O-O-O c6 Nd4: Nc7", "h4 e6 O-O-O c6 Nc3: Nc7", "h4 e6 O-O-O c6 Na3: Nc7", "h4 e6 O-O-O c6 Nd4 Nc7 h5 Be7 > O-O", "h4 e6 O-O-O c6 Nc3 Nc7 > Be7 > O-O", "Nd4: Nc5", "Na3: Nc5", "Nc3: Nc5", "Nd4 e6 O-O-O: Nc5", "Nc3 e6 h4: Nc5", "h4: !Nc5", "O-O-O: !Nc5", "a4: !Nc5"], "sc_4b4": ["Be6", "c5", "Be6 > c5", "!Bb7"],
 "sc_5bc4": ["O-O"], "sc_bb5": ["Kd2: N8c6", "Kd1: N8c6", "Rb1: Nc2+", "Kf1: Nc2", "Nd5: Nxd5", "Kd2 N8c6 Nf3: O-O-O", "Kd2 N8c6 Nce2: O-O-O", "Kd2 N8c6 d5: Na5", "Kd1 N8c6 d5: Na5"], "sc_6g4": ["e5", "Nb5: Qb6", "Ne4: Qb6"], "sc_ooo": ["Nxe5", "h3 Nxe5 dxe5: Nxc3", "f3 Nxe5 dxe5: Nxc3", "h3 Nxe5 dxe5: O-O-O", "f3 Nxe5 dxe5: O-O-O", "Bxd5: cxd5"], "sc_6ne5": ["Bd5", "O-O: Bd5", "f3: Bd5", "Rg1: Bd5", "Bd2: Bxh1", "Bd5 > O-O-O"],
 "esl_nc3": ["exd4", "Ng3 exd4 Nxd4: Re8", "Ng3 exd4 Qxd4: Re8", "Nc3 exd4 Nxd4: Re8", "Nc3 exd4 Qxd4: Re8", "Ng3 exd4 Nxd4 Re8 > Qc7", "Ng3 exd4 Qxd4 Re8 > Qc7"], "esl_e3": ["= esl_nc3", "exd4"], "esl_nf3": ["Ne5: Nbd7", "h3: Nbd7", "Ne1: Nbd7", "h4: Nbd7", "Ne1 Nd7 Nd1: e5", "Ne1 Nd7 Nb1: e5", "h3 Nd7 Kh1: c5", "h3 Nd7 Nb1: c5"], "esl_bg5": ["Bb4", "Bb4 > O-O"], "esl_cambio": ["Rac8", "Rac8 > Na5", "Rac8 > Na5 > Nc4", "Qb5 Na5 Rfc1: a6", "Qb5 Na5 Rac1: a6", "Qb5 Na5 h3: a6", "h3 Na5 Qb5: a6"], "esl_london": ["Rac8", "Rfe8", "Qb6", "Rac8 > Rfe8 > Qb6"],
 "esl_nc3_qb3": ["Nc6", "Nc6 > Na5", "Nc6 > Na5 > Bd7", "Nc6 > Na5 > Bd7 > Rc8"], "esl_nc3_5qb3": ["e6", "e6 > Bd6", "e6 > Bd6 > Ke7"], "esl_qb3": ["O-O", "O-O > Rfe8"], "esl_nf3_e3": ["O-O", "O-O > Qb6", "O-O > Qb6 > Rac8", "Ne5: Nxe5", "Ba6: Bxa6"], "esl_nf3_e4": ["e5: bxc3", "Nb1: Nxe4", "Na2: Ba6", "Bxf6: Bxf6"], "esl_bg5_e4": ["hxg5: hxg5", "e5: bxc3"],
 "esl_london2": ["Bxf4", "Bxf4 > Nc6", "Bxf4 > Nc6 > Na5"], "esl_colle": ["cxd4", "Rd1 cxd4 Nxd4: Nc6", "Bf4 cxd4 Nxd4: Nc6", "Bg5 cxd4 Nxd4: Nc6", "b3 cxd4 Nxd4: Nc6", "Bf4 cxd4 Rad1: Nc6"], "esl_2bg5": ["Rc8", "Qb6", "Rc8 > Qb6", "cxd4"], "esl_bdg": ["Bxh6", "Na4 Bxh6 Qxh6: Ng4", "Nb1 Bxh6 Qxh6: Ng4"], "esl_3qb3": ["Bb7", "cxd4", "d5: Qc7", "e5: Nd5"], "esl_nc3_4qb3": ["Bb7", "cxd4", "d5: Qc7", "e5: Nd5"],
 "esl_bd3_first": ["cxd4", "Rc8", "cxd4 > Rc8"], "esl_catalan": ["Nbd7", "Nbd7 > a6", "Nbd7 > a6 > Rfe8"], "esl_catalan_nh4": ["Nxc3", "Nf3 Nxc3 bxc3: dxc4", "Bf4 Nxc3 bxc3: dxc4", "Kh2 Nxc3 bxc3: dxc4", "Qc2 Nxc3 bxc3: dxc4"], "esl_veresov": ["Bxe7: Qxe7", "Nxe4: fxe4", "Bxe7 Qxe7 > O-O-O"], "esl_london_qb3": ["dxc4", "a5", "!Na5"],
 "ob_c4": ["Qe7", "Re8", "Rc8", "Qe7 > Rfe8 > Rac8", "Ne4", "Nh4: Bh7", "!e5", "!c5"], "ob_nf3": ["Re8", "Rc8", "Rfe8 > Rac8 > a5", "Nh4: Bh7", "a5"], "ob_g3": ["Qxb3", "Qxb3 > Nbd7"],
}


def ramas():
    """(rama, su dict, eres blancas, posición final)"""
    for f in sorted(os.listdir(D)):
        o = json.load(open(os.path.join(D, f), encoding="utf-8"))
        for br in o["branches"]:
            b = chess.Board()
            for m in br["moves"]: b.push_san(m["n"])
            yield br["id"], br, o["color"][0] == "w", b


def posiciones(id):
    b = chess.Board(); P = {" ".join(b.fen().split()[:4])}
    for m in next(br for i, br, _, _ in ramas() if i == id)["moves"]: b.push_san(m["n"]); P.add(" ".join(b.fen().split()[:4]))
    return P


def W(s): cp = max(-1000, min(1000, s.score())) if not s.is_mate() else None; return (100.0 if s.mate() > 0 else 0.0) if cp is None else 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def mide(e, b, me, regla, prof=(14, 17)):
    """[[respuestas y jugadas hasta ahí, puntos que pierde la jugada que se mide], ...]"""
    from chess.engine import Limit
    def respuestas(p):  # tranquilas y razonables: pierden menos de 7, no comen ni dan jaque. Si no hay ninguna así, todas las razonables
        r = e.analyse(p, Limit(depth=prof[0]), multipv=10); w = W(r[0]["score"].pov(p.turn)); R = [z["pv"][0] for z in r if w - W(z["score"].pov(p.turn)) < 7]
        return [m for m in R if not p.is_capture(m) and not p.gives_check(m)][:7] or R
    def pierde(p, s):
        try: m = p.parse_san(s)
        except ValueError: return None
        if ("x" in s) != p.is_capture(m): return None  # «Bxf4» no dice nada si en f4 ya no hay qué comer
        r = e.analyse(p, Limit(depth=prof[1]), multipv=2, root_moves=None); k = next((z for z in r if z["pv"][0] == m), None) or e.analyse(p, Limit(depth=prof[1]), root_moves=[m])
        return round(max(W(r[0]["score"].pov(p.turn)), W(k["score"].pov(p.turn))) - W(k["score"].pov(p.turn)), 1)
    if regla[0] == "=": return [[regla[2:], 0 if " ".join(b.fen().split()[:4]) in e else 99]]
    if ":" in regla:
        pre, s = regla.replace("!", "").split(": "); p = b.copy()
        for x in pre.split(): p.push_san(x)
        return [[pre, pierde(p, s)]]
    pasos = regla.lstrip("!").split(" > "); P = [(b.copy(), "")]
    if len(pasos[0].split()) > 1:  # empieza con jugadas obligadas: "Bxe7 Qxe7 > O-O"
        for x in pasos[0].split(): P[0][0].push_san(x)
        pasos = pasos[1:]
    out = []
    for i, s in enumerate(pasos):
        N = []
        for p, t in P:
            for r in ([None] if p.turn == me else respuestas(p)[: 7 if i == 0 else 4]):
                q = p.copy(); n = t
                if r: n = (t + " " + p.san(r)).strip(); q.push(r)
                v = pierde(q, s)
                if v is None: continue
                if i == len(pasos) - 1: out.append([n, v])
                elif v < 6: n += " " + s; q.push_san(s); N.append((q, n))
        P = N[:6]
    return out


def bien(regla, L):
    if not L or any(v is None for _, v in L): return False
    if regla[0] == "=": return L[0][1] == 0
    if ":" in regla: return (L[0][1] < 6) != ("!" in regla)
    n = sum(v < 6 for _, v in L); return (len(L) - n if regla[0] == "!" else n) * 3 >= 2 * len(L)


SAN = re.compile(r"(?<![A-Za-z0-9.])(?:\.\.\.)?(O-O-O|O-O|[KQRBN][a-h]?[1-8]?x?[a-h][1-8]\+?|[a-h]x[a-h][1-8])(?![A-Za-z0-9])")
PEON = re.compile(r"(?<![A-Za-z0-9.-])(?:\.\.\.)?([a-h][1-8])(?![0-9A-Za-z-])")
CASILLA = {"a", "de", "en", "por", "contra", "sobre", "mira", "ataca", "cuida", "ataque", "controlar", "presionar", "refuerza", "coma", "peones", "avanza", "juega", "juegue"}  # antes de una casilla, o de una jugada de él
def nombradas(t):
    """Las jugadas escritas como jugada después de «Plan:», también las de peón («e6 y c6»)"""
    if "Plan:" not in t: return set()
    p = t.split("Plan:", 1)[1]; o = set(x.rstrip("+") for x in SAN.findall(p)); ant = ""
    for m in PEON.finditer(p):
        w = (re.findall(r"(\S+)\s+$", p[: m.start()]) or [""])[-1].strip("(,;:."); ant = ant if w in ("y", "o") or re.fullmatch("[a-h][1-8]", w) else w
        if ant.lower() not in CASILLA: o.add(m[1])
    return o


PIEZA = {"dama": "Q", "alfil": "B", "caballo": "N", "torre": "R", "torres": "R", "rey": "K"}
def en_palabras(t):
    """Lo mismo cuando la jugada está dicha en palabras: «dama a c7», «torres a e8 y c8», «el alfil de c8 a e6», «enroca corto»"""
    if "Plan:" not in t: return set()
    p = t.split("Plan:", 1)[1]; o = set()
    for c in re.split(r"[.;:()]|, (?=si |que |en |sin |cambia|no )", p):
        W = re.findall(r"[\wáéíóúñ-]+", c); q = None; cad = -9  # cad: dónde quedó la última casilla de destino, para «e8 y c8»
        for i, w in enumerate(W):
            l = w.lower()
            if l in PIEZA: q = PIEZA[l] if not (i and W[i - 1].lower() in ("su", "sus")) and "lleva a" not in " ".join(W[max(0, i - 3): i]) else None
            elif l in ("si", "lo", "él") and "tu" not in [x.lower() for x in W[i:]]: q = None
            elif l == "tuyo" and "caballo" in p: q = "N"
            elif re.fullmatch("[a-h][1-8]", w) and q and i and (W[i - 1].lower() == "a" or W[i - 1].lower() == "en" and "coloca" in [x.lower() for x in W[:i]] or W[i - 1].lower() in ("y", "o") and cad == i - 2): o.add((q, w)); cad = i
        for m in re.finditer(r"\benro(?:que|ca) (corto|largo)", c):
            if not re.search(r"\b(no|su) $", c[: m.start()], re.I): o.add(("O-O" if m[1] == "corto" else "O-O-O", ""))
    return o


def main():
    A = argparse.ArgumentParser(); A.add_argument("--medir", action="store_true"); A.add_argument("--check", action="store_true"); A.add_argument("--engine", default=os.environ.get("STOCKFISH", "stockfish")); A.add_argument("--solo", nargs="*"); a = A.parse_args()
    M = json.load(open(DATOS, encoding="utf-8")) if os.path.exists(DATOS) else {}; R = {id: (br, me, b) for id, br, me, b in ramas()}; mal = []
    assert set(PLAN) == set(R), set(PLAN) ^ set(R)
    if a.medir:
        e = chess.engine.SimpleEngine.popen_uci(a.engine); e.configure({"Threads": 1, "Hash": 256})
        for id, L in PLAN.items():
            br, me, b = R[id]; k = b.fen(); d = M.get(id) or {}
            if d.get("fen") != k: d = {"fen": k}
            for g in L:
                if g not in d and (not a.solo or id in a.solo): d[g] = mide(e if g[0] != "=" else posiciones(g[2:]), b, me, g); print(id, "|", g, "|", "bien" if bien(g, d[g]) else "MAL", d[g], flush=True)
            M[id] = {"fen": k, **{g: d[g] for g in L if g in d}}; json.dump({i: M[i] for i in PLAN if i in M}, open(DATOS, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        e.quit()
    for id, (br, me, b) in R.items():
        t = br["end"]
        if id in FIN and t != FIN[id]: mal.append((id, "texto sin aplicar"))
        d = M.get(id) or {}
        if PLAN[id] and d.get("fen") != b.fen(): mal.append((id, "cambió la posición: hay que medir otra vez")); continue
        mal += [(id, g, d.get(g)) for g in PLAN[id] if not bien(g, d.get(g))]
        medidas = set(x for g in PLAN[id] for x in re.split(r"[ :>!]+", g) if x); falta = {x for x in nombradas(FIN.get(id, t)) if x not in medidas and not re.search(re.escape(x) + r"(?:, llegas| y cambia| antes|, que ataca tu dama)", t)}
        if falta: mal.append((id, "nombra jugadas sin medir", sorted(falta)))
        falta = {q + c for q, c in en_palabras(FIN.get(id, t)) if not any(x == q if q[0] == "O" else x[0] == q and x.rstrip("+")[-2:] == c for x in medidas)}
        if falta: mal.append((id, "dice en palabras jugadas sin medir", sorted(falta)))
    for x in mal: print(*x)
    print("al día: %d variantes, %d reglas medidas" % (len(R), sum(len(L) for L in PLAN.values())) if not mal else "%d por revisar" % len(mal)); sys.exit(1 if mal else 0)


if __name__ == "__main__": main()
