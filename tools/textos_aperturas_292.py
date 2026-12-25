#!/usr/bin/env python3
"""
Correcciones de texto en las aperturas activas y en Plan de juego (v2.9.2). Cada una se comprobó con Stockfish 19 (la respuesta que nombra es la mejor o casi)
y tools/verify_textos.py las contrasta con el tablero. Se aplican a todas las ramas que comparten la posición.

  python tools/textos_aperturas_292.py          escribe data/repertorio/*.json y data/plan.json
  python tools/textos_aperturas_292.py --check  confirma que ya están aplicadas
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
from tablero import V, cambio, capturada
from fines_292 import FIN
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(REPO, "data", "repertorio")
NOM = {1: "un peón", 2: "un caballo", 3: "un alfil", 4: "una torre", 5: "una dama"}; ART = {1: "el peón", 2: "el caballo", 3: "el alfil", 4: "la torre", 5: "la dama"}

# (rama, número de media jugada, jugada): texto. Reemplaza la explicación de una jugada mala o de una alternativa
JUGADAS = {
 ("lon_kid", 2, "Kd2"): "Kd2? c5: tu rey queda en el centro, sin poder enrocar, y él ya ataca d4.",
 ("lon_englund", 14, "Rxb4"): "Rxb4? Nxb4: entregas la torre por un alfil y pierdes buena parte de tu ventaja.",
 ("lon_nf6c5", 4, "Qd2"): "Qd2? cxd4: si recuperas con Qxd4, Nc6 ataca tu dama y pierdes tiempo.",
 ("lon_nf6c5", 6, "Qc1"): "Qc1? e5: su peón ataca tu alfil de f4 y sostiene el peón que te comió en d4.",
 ("lon_nf6c5", 10, "Qd2"): "Qd2? e5: su peón ataca tu alfil de f4 y gana espacio en el centro.",
 ("lon_c5", 14, "b4"): "b4? cxb4: su peón come y ataca tu caballo de c3, que cuida e4.",
 ("lon_c5", 14, "Na4"): "Na4? Nxe4: tu caballo de c3 cuidaba e4 y, al moverlo, nadie más lo defiende.",
 ("lon_nh5", 12, "Qb1"): "Qb1? Nxf4: cambia su caballo por tu alfil y, al recuperar, te quedan peones doblados en la columna f.",
 ("lon_nh5", 14, "Bf4"): "Bf4? cxd4 y después Nxf4: cambia su caballo por tu alfil y te quedan peones doblados en la columna f.",
 ("lon_nh5", 16, "Qa4"): "Qa4? g5: su peón ataca tu alfil de h4, y todavía no recuperas el peón que te comió en d4.",
 ("lon_nh5", 18, "Qa4"): "Qa4? g5: su peón ataca tu alfil de h4 y, cuando va a g3, su caballo lo cambia.",
 ("lon_c6_qb6", 18, "Qd1"): "Qd1? Qxb2: tu dama de c1 cuidaba b2 y, al moverla, nadie más lo defiende.",
 ("lon_2c5", 12, "f3"): "f3? e5: su peón ataca a la vez tu alfil de f4 y tu peón de d4.",
 ("lon_d6_qb6", 16, "g4"): "g4? Bxg4: regalas el peón y abres tu propio enroque.",
 ("lon_bd6_qb6", 20, "h4"): "h4? Bxg3 fxg3: se rompen los peones de tu enroque y tu peón de e3 queda sin defensa.",
 ("lon_bf5_bd3", 12, "Bb5"): "Bb5? Bd6: su alfil se escapa y no recuperas el que te comió en f4.",
 ("lon_bf5_bd3", 16, "c4"): "c4? Bxd3 Qxd3 dxc4: tu peón de d4 queda aislado, sin otro peón que lo cuide.",
 ("lon_g6", 6, "g4"): "g4? Bxg4 y pierdes un peón.",
 ("lon_g6", 16, "h4"): "h4? Qb6: su dama ataca tu peón de b2, y todavía no enrocas.",
 ("lon_g6", 18, "b4"): "b4? axb4: su peón come y ataca tu caballo de c3, que cuida e4.",
 ("lon_g6", 18, "g3"): "g3? Bxh3: regalas el peón y su alfil ataca tu torre de f1.",
 ("lon_g6", 20, "Nb1"): "Nb1? Nxe4: tu caballo de c3 cuidaba e4 y, al moverlo, nadie más lo defiende.",
 ("lon_b6", 8, "Bg5"): "Bg5? h6: tu alfil tiene que cambiarse por su caballo de f6 o volver, y pierdes parte de tu ventaja.",
 ("lon_b6", 14, "g4"): "g4? c4: su peón ataca tu alfil de d3, y tu enroque queda debilitado.",
 ("lon_qb6", 22, "Qh7+"): "Qh7+? Kxh7 y entregas la dama.",
 ("esl_nc3", 9, "Ne4"): "Ne4? Qb3: su dama ataca b7, que nadie cuida.",
 ("esl_nc3", 11, "Qc7"): "Qc7? Bxf5 exf5: te quedan peones doblados en la columna f y tu peón de d5 pierde el apoyo del de e6.",
 ("esl_nc3", 11, "Qc8"): "Qc8? Bxf5 exf5: te quedan peones doblados en la columna f y tu peón de d5 pierde el apoyo del de e6.",
 ("esl_nf3", 15, "Bxc3"): "Bxc3? bxc3: cambias tu alfil por su caballo sin que te obliguen, y él se queda con sus dos alfiles.",
 ("esl_nf3", 17, "e5"): "e5? dxe5: regalas el peón y el suyo ataca tu caballo de f6.",
 ("esl_bg5", 7, "Qc7"): "Qc7? Bxf6 exf6 cxd5: te quedan peones doblados y pierdes un peón.",
 ("esl_bg5", 7, "Qd6"): "Qd6? e3: tu dama salió temprano y queda a tiro de su alfil, que puede atacarla desde f4.",
 ("esl_bg5", 11, "bxa4"): "bxa4? Qxa4: recupera el peón, y tu peón de c4 queda sin defensa.",
 ("esl_bg5", 15, "bxa4"): "bxa4? Ne5: tu peón de b5 cuidaba c4. Al irse, su caballo y su alfil lo atacan y nadie lo defiende.",
 ("esl_bg5", 17, "bxa4"): "bxa4? Nd2: tu peón de b5 cuidaba c4. Al irse, su caballo y su alfil lo atacan y nadie lo defiende.",
 ("esl_cambio", 5, "Qxd5"): "Qxd5? Nc3: su caballo sale atacando tu dama, que tiene que moverse otra vez.",
 ("esl_cambio", 5, "Qa5+"): "Qa5+? Bd2: tapa el jaque atacando tu dama, que tiene que moverse otra vez.",
 ("esl_cambio", 13, "Qa5"): "Qa5? Qb3: su dama ataca b7, que nadie cuida.",
 ("esl_nc3_qb3", 13, "Qa5"): "Qa5? Bd2: su alfil queda frente a tu dama. Cuando su caballo de c3 salte, la ataca.",
 ("esl_qb3", 9, "dxc4"): "dxc4? Qxb7: su dama come b7 y ataca tu torre de a8.",
 ("esl_qb3", 17, "Nxc5"): "Nxc5? dxc5 Bxc5: entregas el caballo por dos peones.",
 ("esl_qb3", 17, "e4"): "e4 también es buena según el motor. Tu repertorio juega Be7.",
 ("esl_nf3_e3", 19, "e5"): "e5? dxe5: regalas el peón y el suyo ataca tu caballo de f6.",
 ("esl_nf3_e4", 17, "e5"): "e5? dxe5: regalas el peón y el suyo ataca tu caballo de f6.",
 ("esl_london2", 11, "c6"): "c6? c5: su peón tapa la diagonal y ya no puedes dar jaque en b4 para quitarle el enroque.",
 ("esl_london2", 13, "c5"): "c5? a3: echa a tu alfil de b4, que cuidaba c5, y después dxc5 se come el peón.",
 ("esl_london2", 17, "Nfd7"): "Nfd7? Qxb7: su dama come b7 y ataca tu torre de a8.",
 ("esl_london2", 17, "g5"): "g5? Bxg5: regalas el peón.",
 ("esl_colle", 17, "g5"): "g5? Nxg5: regalas el peón.",
 ("esl_colle", 17, "Qd6"): "Qd6? e5: el peón ataca a la vez tu dama y tu caballo de f6.",
 ("esl_colle", 19, "Bb4"): "Bb4? Nxf6+: cambia caballos con jaque y, si recuperas con la dama, Bg5 la ataca.",
 ("esl_2bg5", 7, "Qa5+"): "Qa5+? b4: tapa el jaque atacando tu dama, y tu alfil de f5 sigue colgado.",
 ("esl_bdg", 21, "Nb8"): "Nb8? Bxg7 Kxg7 h5: empuja el peón para abrir la columna h contra tu rey.",
 ("esl_bdg", 21, "e6"): "e6? Bxg7 Kxg7 h5: empuja el peón para abrir la columna h contra tu rey.",
 ("esl_3qb3", 9, "Nd5"): "Nd5? e4: su peón echa a tu caballo de d5 y toma todo el centro.",
 ("esl_3qb3", 11, "e5"): "e5? dxe5: regalas el peón y el suyo ataca tu caballo de f6.",
 ("esl_3qb3", 15, "h5"): "h5? e5: su peón echa a tu caballo de f6.",
 ("esl_3qb3", 15, "Bb7"): "Bb7? e5: su peón echa a tu caballo de f6.",
 ("esl_bd3_first", 5, "Kd7"): "Kd7? c4: tu rey queda en el centro, sin poder enrocar, y él abre el juego.",
 ("esl_bd3_first", 11, "Kd7"): "Kd7? c4: tu rey queda en el centro, sin poder enrocar, y él abre el juego.",
 ("esl_bd3_first", 13, "Ne4"): "Ne4? Nxe4 dxe4 Bxe4 y pierdes un peón.",
 ("esl_bd3_first", 15, "Ne4"): "Ne4? Bxe4 dxe4 Nxe4 y pierdes un peón.",
 ("esl_bd3_first", 17, "Qb6"): "Qb6? c5: el peón ataca a la vez tu dama y tu alfil de d6.",
 ("esl_catalan_nh4", 11, "Nh5"): "Nh5? e4: abre la diagonal de su dama, que ahora ataca tu caballo de h5.",
 ("esl_catalan_nh4", 13, "c5"): "c5? Nc3: su caballo suma otro ataque contra tu peón de d5.",
 ("esl_catalan_nh4", 15, "Nh5"): "Nh5? Qb3: su dama ataca b7, que nadie cuida.",
 ("esl_catalan_nh4", 17, "g5"): "g5? Bxg5: regalas el peón.",
 ("esl_veresov", 7, "e5"): "e5? dxe5: regalas el peón y el suyo ataca tu caballo de f6.",
 ("esl_veresov", 17, "g5"): "g5? Bg3: tu peón ya no puede ir a g6 a cuidar el de f5.",
 ("esl_london_qb3", 13, "Bg4"): "Bg4? Ne5: su caballo ataca a la vez tu alfil de g4 y tu caballo de c6.",
 ("esl_bg5_e4", 17, "Nxe4"): "Nxe4? Nxe4 f5: recuperas la pieza, pero tu rey queda abierto y él ataca.",
 ("ob_c4", 17, "Qb6"): "Qb6? c5: el peón ataca a la vez tu dama y tu alfil de d6.",
 ("ob_g3", 5, "Kd7"): "Kd7? c4: tu rey queda en el centro, sin poder enrocar.",
 ("ob_g3", 13, "Bb4"): "Bb4? Be3: ataca tu dama de b6, que es la única que cuida tu alfil de b4.",
 ("sc_2nc3", 11, "Be6"): "Be6? Bxe6 fxe6: te quedan dos peones doblados en la columna e.",
 ("sc_nf3_3", 19, "Ng8"): "Ng8? dxe5: pierdes un peón, deshaces tu desarrollo y tu alfil de g4 sigue atacado.",
 ("sc_nf3_3", 15, "Bxh3"): "Bxh3? gxh3 y entregas el alfil por un peón.",
 ("sc_5bc4", 19, "e5"): "e5? Nxe5: si comes con Qxe5, Re1 clava tu dama contra tu rey.",
 ("esl_nc3", 19, "Bc5"): "Bc5? dxc5 Nxc5: entregas el alfil y solo recuperas peones.",
 ("esl_bd3_first", 13, "e5"): "e5? dxe5: su peón se come el tuyo y ataca tu caballo de f6.",
 ("lon_qb6", 20, "Bd6"): "Bd6? Bxd6: con e5 recuperas la pieza, pero quedas con un peón menos.",
 ("lon_c5", 16, "Be5"): "Be5? dxe5: su peón se come tu alfil. Con dxe6 solo recuperas peones.",
 ("sc_nf3_3", 19, "Be7"): "Be7? hxg4: se come tu alfil de g4, y con hxg4 solo recuperas un peón.",
 ("lon_englund", 6, "Bg5"): "Bg5 también es igual de fuerte según el motor. Tu repertorio juega Bf4.",
 ("esl_nc3", 17, "Qb6"): "Qb6 también es buena según el motor. Tu repertorio juega O-O.",
 ("esl_cambio", 19, "Qb6"): "Qb6 también es buena según el motor: ataca b2. Tu repertorio juega O-O.",
 ("esl_london", 13, "Qb6"): "Qb6 también es igual de fuerte: ataca b2. Tu repertorio juega Nc6.",
 # Decían «pierdes un peón» cuando el peón se recupera, cuando cae bastante más o cuando la primera captura es un cambio de piezas
 ("lon_englund", 2, "Qd2"): "Qd2? exd4 Qxd4 Nc6: recuperas el peón, pero su caballo sale atacando tu dama y pierdes tiempo.",
 ("lon_englund", 2, "Qd3"): "Qd3? exd4 Qxd4 Nc6: recuperas el peón, pero su caballo sale atacando tu dama y pierdes tiempo.",
 ("lon_englund", 8, "Qd2"): "Qd2? Qxb2: su dama come el peón y ataca tu torre de a1, que no puede moverse.",
 ("lon_c5", 2, "Qd2"): "Qd2? cxd4 Qxd4 Nc6: recuperas el peón, pero su caballo sale atacando tu dama y pierdes tiempo.",
 ("lon_nh5", 12, "Qc1"): "Qc1? Nxf4 exf4: cambia su caballo por tu alfil y te quedan peones doblados en la columna f.",
 ("lon_2c5", 4, "f3"): "f3? cxd4: le quitas f3 a tu caballo y, si recuperas con Qxd4, Nc6 ataca tu dama.",
 ("lon_main", 12, "Bc4"): "Bc4? Bxf4 exf4 dxc4 y entregas un alfil por un peón.",
 ("lon_main", 14, "e4"): "e4? Bxg3 hxg3 dxe4: pierdes un peón, y el suyo ataca tu caballo de f3.",
 ("lon_bd6_qb6", 16, "e4"): "e4? Bxg3 hxg3 cxd4: abres el centro antes de enrocar y pierdes un peón.",
 ("lon_bd6_qb6", 16, "Qa4"): "Qa4? Bxg3 hxg3 Qxb2: tu dama ya no cuida b2, y la suya ataca a la vez tu torre de a1 y tu peón de c3.",
 ("lon_bd6_qb6", 18, "Qa4"): "Qa4? Bxg3 hxg3 Qxb2: tu dama ya no cuida b2, y la suya ataca a la vez tu torre de a1 y tu peón de c3.",
 ("lon_bd6_qb6", 18, "Bb5"): "Bb5? Bxg3: si recuperas con hxg3, Qxb5 se come tu alfil de b5.",
 ("lon_b6", 10, "Bf4"): "Bf4? dxe4: su peón ataca a la vez tu alfil de d3 y tu caballo de f3. Pierdes una pieza.",
 ("lon_b6", 10, "Be3"): "Be3? dxe4: su peón ataca a la vez tu alfil de d3 y tu caballo de f3. Pierdes una pieza.",
 ("lon_c6_qb6", 12, "Nh4"): "Nh4? Bxb1 Rxb1 Qa5+ y después Qxa2: pierdes un peón.",
 ("sc_bdg", 19, "e5"): "e5? Bxg7 Kxg7 dxe5: pierdes un peón, y el suyo ataca tu caballo de f6.",
 ("sc_4b4", 17, "e5"): "e5? dxe5: pierdes un peón, y el suyo ataca tu caballo de f6.",
 ("sc_4b4", 21, "O-O"): "O-O? Bxb7 Bxb7 Rxb7: no recuperaste el caballo que te comió en a6, y además pierdes un peón.",
 ("sc_4b4", 21, "c6"): "c6? Bxb7 Bxb7 Rxb7: no recuperaste el caballo que te comió en a6, y además pierdes un peón.",
 ("sc_6g4", 15, "e5"): "e5? dxe5: pierdes un peón, y el suyo ataca tu caballo de f6.",
 ("sc_6g4", 17, "e5"): "e5? dxe5: pierdes un peón, y el suyo ataca tu caballo de f6.",
 ("sc_6ne5", 13, "Bxc2"): "Bxc2? Bxf7+ Kd8 Qxc2: comes un peón, pero pierdes tu alfil.",
 ("sc_6ne5", 15, "Nd5"): "Nd5? gxf5: tu alfil de f5 ya estaba atacado y no lo salvaste.",
 ("sc_8ne4", 15, "Bb4"): "Bb4? tapa a tu dama, pero Nd6+ da jaque: si comes con Bxd6, Bxa5 se lleva tu dama, y si mueves el rey pierdes el enroque.",
 ("esl_nc3", 3, "Bg4"): "Bg4? cxd5: si recuperas con Qxd5, Nc3 ataca tu dama y pierdes tiempo.",
 ("esl_nc3", 3, "Qd7"): "Qd7? cxd5: si recuperas con Qxd5, Nc3 ataca tu dama y pierdes tiempo.",
 ("esl_nc3", 9, "Qd7"): "Qd7? Ne5: su caballo ataca tu dama, que tiene que moverse otra vez.",
 ("esl_nc3_qb3", 9, "Qb6"): "Qb6? dxc6 Nxc6: no recuperaste en d5 y te quedas con un peón menos.",
 ("esl_nc3_qb3", 11, "Qa5"): "Qa5? Qxb7: su dama come el peón y ataca tu torre de a8, que no puede moverse.",
 ("esl_qb3", 13, "Qa5"): "Qa5? Qxb7: tu dama ya no cuida b7, y la suya ataca tu torre de a8, que no puede moverse.",
 ("esl_catalan", 9, "Ng4"): "Ng4? cxd5 cxd5 Nc3: tu caballo ya no cuida d5, y el suyo lo ataca.",
 ("esl_nf3_e4", 17, "Nd5"): "Nd5? exd5: un peón se come tu caballo. Aunque respondas Bxg5, dxc6 te deja peor.",
 ("esl_veresov", 5, "Bd7"): "Bd7? Bxf6 gxf6 Nxd5 y pierdes un peón.",
 ("esl_veresov", 17, "f4"): "f4? exf4: regalas el peón.",
 ("esl_2bg5", 3, "e6"): "e6? Bxd8: tu peón de e7 tapaba la diagonal hacia tu dama. La entregas por un alfil.",
 ("esl_2bg5", 5, "e6"): "e6? Bxd8: tu peón de e7 tapaba la diagonal hacia tu dama. La entregas por un alfil.",
 ("esl_bd3_first", 9, "Nbd7"): "Nbd7? hxg4: tu alfil de g4 ya estaba atacado. Con Nxg4 solo recuperas un peón.",
 ("esl_london_qb3", 11, "Nb4"): "Nb4? Rc1: su torre cuida c2, tu caballo no logra nada y a3 lo echa después.",
 ("ob_c4", 5, "b5"): "b5? cxd5: si recuperas con cxd5, Bxb5+ gana un peón con jaque.",
 ("ob_c4", 7, "Kd7"): "Kd7? cxd5: tu rey queda en el centro, sin poder enrocar, y él abre el juego.",
 ("ob_g3", 9, "Kd7"): "Kd7? Qxb7+: su dama come con jaque y ataca tu torre de a8, que no puede moverse.",
 ("ob_nf3", 13, "Qd6"): "Qd6? cxd5: si recuperas con cxd5, e4 ataca tu alfil y amenaza e5, contra tu dama y tu caballo a la vez.",
 ("ob_nf3", 15, "Qc8"): "Qc8? cxd5 cxd5 e4: su peón ataca tu alfil de f5 y abre el centro con tu rey todavía sin enrocar.",
}
# (rama, media jugada): explicación de la jugada del repertorio o del rival
EXPLICA = {
 ("lon_englund", 7): "Jaque y ataque doble: su dama ataca a la vez tu rey, tu alfil de f4 y tu peón de b2.",
 ("lon_englund", 11): "Suma otra pieza contra tu caballo de c3, que su dama ya atacaba.",
 ("lon_2c5", 13): "El negro abre el alfil de f8. Llegas a la misma posición que en tu línea contra 3...c5 y 5...Qb6.",
 ("lon_d6_qb6", 12): "Sacas el alfil a una casilla sólida y preparas el enroque. Si come en b2, Nc4 ataca su dama.",
 ("esl_nf3", 15): "Enrocas corto: tu rey queda a salvo. Te falta sacar el caballo de b8.",
 ("esl_bg5", 6): "Ataca tu caballo de f6 antes de que saques el alfil: aplica la Regla A.",
 ("esl_bg5_e4", 6): "Ataca tu caballo de f6: aplica la Regla A.",
 ("esl_bg5_e4", 11): "Preguntas al alfil de g5: tiene que cambiarse o retroceder.",
 ("esl_bg5_e4", 12): "El alfil retrocede a h4 y sigue mirando tu caballo de f6.",
 ("esl_bg5_e4", 13): "Echas al alfil otra vez y le cierras esa diagonal.",
 ("esl_bg5_e4", 15): "Sacas el alfil a g7: cuida a tu rey y, cuando tu caballo de f6 se mueva, mirará d4.",
 ("esl_veresov", 4): "Ataque Veresov: su alfil ataca tu caballo de f6.",
 ("esl_nc3_5qb3", 12): "El blanco se come tu peón de d5.",
 ("esl_london2", 11): "Jaque: si lo tapa con Nd2 pierde material, así que su rey tiene que moverse y se queda sin enroque.",
 ("esl_london2", 12): "Su rey sale al centro: es su mejor jugada, pero ya no puede enrocar.",
 ("esl_london_qb3", 7): "Sostienes d5 y abres el camino a tu alfil de f8 (si 5.Nf3, llegas a tu otra línea contra el Londres y sigues con 5...Bxb1).",
 ("ob_g3", 4): "El blanco desarrolla el caballo y llega al mismo esquema que en la Réti (1.Nf3).",
 ("esl_colle", 19): "Golpeas d4 con c5: tu ruptura llega con tu rey ya enrocado.",
 ("esl_catalan_nh4", 15): "Enrocas: tu rey queda a salvo. Te falta sacar el caballo de b8.",
 ("sc_6g4", 14): "Torre a la columna g, donde ya no tiene peón: mira g7.",
 ("lon_bf5_bd3", 12): "Recapturas con el peón de e: abres la columna e para tu torre y ganas control de e5.",
 ("sc_4bc4", 10): "Juega d3 en vez de d4: ocupa menos centro. Su caballo de c3 queda clavado igual, por tu dama de a5.",
 ("sc_6g4", 15): "Controlas g5: así su torre no puede ir ahí a atacar tu alfil, ni su alfil a atacar tu caballo de f6.",
 ("esl_bg5", 13): "Frenas a5, que echaría a tu dama de b6, y ganas espacio en el flanco de dama. Tu dama y tu peón de c6 cuidan b5.",
 ("esl_nf3_e4", 13): "Ganas espacio en el flanco de dama: si él juega a4, respondes b4.",
 ("esl_london_qb3", 11): "Clavas el caballo de c3 y tapas la columna b: su dama ya no llega a b7. Y quedas listo para enrocar.",
}


# Plan de juego: texto anterior -> texto corregido (los demás están en su generador, tools/planes_257.py)
PLAN = {
 "Ningún peón negro puede echar a un caballo de e5, salvo ...f6, que deja a su rey sin protección. Por eso e5 es tu puesto de vigilancia.":
  "Ningún peón negro puede echar a un caballo de e5, salvo ...f6, que debilita a su rey. Por eso e5 es tu puesto de vigilancia.",
 "Bxe5 recupera la pieza pero no ataca nada. Recaptura con el peón.":
  "Bxe5 recupera la pieza, pero su caballo de f6 no tiene que irse. Recaptura con el peón.",
 "¿Qué casilla de su enroque quedó defendida solo por el rey?":
  "Al irse el caballo, ¿qué casilla que mira tu alfil quedó cuidada solo por el rey?",
 "dxe5: el peón ataca el alfil de d6 y el caballo de f6. Su dama en e7 no puede defender los dos y pierde una pieza (motor +6).":
  "dxe5: el peón ataca el alfil de d6 y el caballo de f6. Su dama cuida a los dos, pero da igual: cambias un peón por una pieza (motor +6).",
 "Qxh7#: dama y alfil contra h7. Es el mate que amenazaba Qh5.":
  "Qxh7# es mate: dama y alfil contra h7, lo que amenazaba Qh5. Bxh7+ también gana, pero tarda más.",
 "exf6: tu peón de e5 se come el caballo gratis. Por eso, después de dxe5, su caballo ya no puede volver a f6 (motor +9).":
  "exf6: tu peón se come el caballo. Si gxf6 o Bxf6, Qxh7 es mate. Por eso su caballo ya no puede volver a f6 (motor +9).",
 "exd4: el peón de d4 sigue sosteniendo tu caballo y se abre la columna e para tu torre. Es la mejor del motor (+0,5); con cxd4 la columna e sigue cerrada.":
  "exd4: el peón de d4 sigue sosteniendo tu caballo y se abre la columna e para tu torre. Con cxd4 la columna e sigue cerrada.",
 "...Rfe8, ...h6 o ...Rfd8: piezas mejores sin abrir nada. Son las primeras del motor (igualdad).":
  "...Rfe8, ...h6, ...Rfd8 o ...Qa5: mejoras tu posición sin abrir nada (igualdad según el motor).",
 "...Bxg3 hxg3 y ahora sí ...Qb6: tu dama ya no tiene que cuidar d6. Es la línea del motor.":
  "...Bxg3 hxg3 y ahora sí ...Qb6: tu dama ya no tiene que cuidar d6.",
}


def mucho(b, san, t):
    """«al final pierdes dos peones» o «mucho material» eran puntos, no piezas: se dice qué entregas y qué recuperas en esa casilla."""
    a = b.copy(); mv = a.parse_san(san); mia = capturada(b, mv); a.push(mv); r = a.parse_san(re.match(r"^\S+\? (\S+?)[: ]", t)[1].rstrip("+#")); cae = capturada(a, r); por = [mia] if mia else []; a.push(r)
    for z in sorted((z for z in a.legal_moves if z.to_square == r.to_square and a.is_capture(z)), key=lambda z: V[a.piece_type_at(z.from_square)])[:1]:
        if cambio(a, z) > 0: por.append(capturada(a, z))
    cab = re.match(r"^\S+\? \S+?(?=[: ])", t)[0]
    if por and V[cae] > V[max(por, key=lambda q: V[q])]: return "%s y entregas %s por %s." % (cab, ART[cae], NOM[max(por, key=lambda q: V[q])])
    return "%s: su %s de %s se come tu %s." % (cab, ART[b.piece_type_at(r.from_square) or 1].split()[1], chess.square_name(r.from_square), ART[cae].split()[1])


def cambias(b, san, t):
    """«Nxe4? Nxe4 y pierdes el caballo», pero antes comiste un peón: se dice qué das y qué recibes."""
    g = re.match(r"^(\S+\? (\S+)) y (?:pierdes|regalas) (?:el|la|tu) (caballo|alfil|torre|dama)(?: sin compensación)?\.$", t); mv = b.parse_san(san); c = capturada(b, mv)
    if not g or not c or ART[b.piece_type_at(mv.from_square)].split()[1] != g[3]: return t
    a = b.copy(); a.push(mv); r = a.parse_san(g[2].rstrip("+#"))
    return "%s y entregas %s por %s." % (g[1], ART[b.piece_type_at(mv.from_square)], NOM[c]) if r.to_square == mv.to_square else t


# Lo que no es solo texto: la única jugada enseñada que cambia, una jugada que dejó de ser error, una ficha y un nombre
JUGADA_10 = {"n": "O-O-O", "isUser": True, "exp": "Enrocas largo: tu rey sale del centro y el suyo sigue ahí. Tienes un peón de más.", "mn": 10, "wrongs": [{"n": "Nb6", "why": "Nb6? Nb5 Qxb5 Bxb5+ Nfd7 y entregas la dama por un caballo."}, {"n": "Qxc3", "why": "Qxc3? Bxc3 y entregas la dama por un caballo."}], "alt": [{"n": "e6", "why": "e6 también te deja ganando, pero enrocar es más fuerte según el motor."}]}
JUGADA_5 = {"n": "Bd6", "isUser": True, "mn": 5, "exp": "Defiendes e5 con el alfil y despejas el camino para enrocar.", "wrongs": [{"n": "Bc5", "why": "Bc5? Qxc5: atacas la dama, pero ella se come tu alfil."}, {"n": "Bg4", "why": "Bg4? Nxe5: sacas el alfil, pero nadie defiende e5 y pierdes el peón."}], "alt": [{"n": "Ng4", "why": "Ng4 también es buena: vuelve a atacar la dama. Bd6 es más simple: defiende e5 y prepara el enroque."}, {"n": "Nc6", "why": "Nc6 también es buena: entregas el peón y sigues algo mejor. Bd6 es más simple: lo defiende."}]}
CUENTA = {  # fichas: una ruptura se cuenta antes de jugarla (en varias líneas e4, e5 o c5 a destiempo pierden un peón)
 "Prepara la ruptura central e4 cuando todas tus piezas estén desarrolladas.": "Prepara la ruptura e4. Antes cuenta: tantas piezas tuyas cuidando e4 como suyas atacándola.",
 "Usa la casilla e5 como puesto avanzado para tu caballo de f3.": "Usa e5 como puesto para tu caballo de f3, con la misma cuenta.",
 "Prepara la ruptura e5 o c5 para activar tus piezas en el centro.": "Tus rupturas son e5 y c5, pero no mientras su peón de c4 ataque d5: pierdes un peón.",
}
ORDEN = {("ob_c4", 5): ["b5", "Bh3"]}  # b5 dejó de tener texto de fórmula: errores_261.py la pone primero
FIN_5BC4 = "Desarrollo completo y la columna f abierta para tu torre. Plan: enroque corto, que deja tu torre en esa columna, y presión sobre f2; tu caballo de b4 molesta en c2 y d3."
IDEA_ESLAVA = "Es casi el mismo esquema que ya usas en la Escandinava: peón a c6, caballo a f6, alfil de c8 a f5 antes de jugar e6, y enroque corto. Aquí tienes además un peón en d5. Así aprendes una sola estructura contra 1.e4 y contra 1.d4."
def ramas(o):
    """Devuelve cuántos cambios hizo."""
    n = 0
    def pon(d, k, v):
        nonlocal n
        if d[k] != v: d[k] = v; n += 1
    B = {br["id"]: br for br in o["branches"]}
    if "sc_6g4" in B:
        pon(B["sc_6g4"]["moves"], 19, json.loads(json.dumps(JUGADA_10))); pon(B["sc_2qf3"]["moves"], 9, json.loads(json.dumps(JUGADA_5))); pon(B["sc_bb5"], "name", "5.Bb5+ (jaque)")
        pon(next(x for x in o["concept"]["extra"] if x["t"] == "Si el blanco enroca largo"), "d", "Sigue con Nbd7 o Nd5: las dos son buenas. Con Nd5 atacas lo que haya en c3.")
    if "sc_5bc4" in B: pon(B["sc_5bc4"], "end", FIN_5BC4)
    for id in set(FIN) & set(B): pon(B[id], "end", FIN[id])
    for i, x in enumerate(o["concept"]["plan"]): pon(o["concept"]["plan"], i, CUENTA.get(x, x))
    if "esl_nc3" in B: pon(o["concept"], "idea", IDEA_ESLAVA)
    return n


def aplica(ops):
    """Corrige en memoria las aperturas activas (lista de aperturas) y devuelve cuántos cambios hizo."""
    vistos, T, E = set(), {}, {}; n = sum(ramas(o) for o in ops); igual = json.load(open(os.path.join(REPO, "tools", "igual_292_datos.json"), encoding="utf-8"))
    def recorre(f):
        for o in ops:
            for br in o["branches"]:
                b = chess.Board()
                for i, m in enumerate(br["moves"]): f(br, i, m, b, " ".join(b.fen().split()[:4])); b.push_san(m["n"])
    def junta(br, i, m, b, k):
        for q, t in JUGADAS.items():
            if q[:2] == (br["id"], i): assert any(w["n"] == q[2] for w in (m.get("wrongs") or []) + (m.get("alt") or [])), q; T[k, q[2]] = t; vistos.add(q)
        if (br["id"], i) in EXPLICA: E[k, m["n"]] = EXPLICA[br["id"], i]; vistos.add((br["id"], i))
    recorre(junta); falta = (set(JUGADAS) | set(EXPLICA)) - vistos; assert not falta, falta
    def pone(br, i, m, b, k):
        nonlocal n
        for w in (m.get("wrongs") or []) + (m.get("alt") or []):
            t = T.get((k, w["n"])) or (mucho(b, w["n"], w["why"]) if re.search(r"al final pierdes ", w["why"]) else cambias(b, w["n"], w["why"]))
            if t == "Igual de buena según el motor." and igual[k + " " + b.parse_san(w["n"]).uci()] >= 3: t = "También es buena según el motor."
            if t != w["why"]: w["why"] = t; n += 1
        t = E.get((k, m["n"]))
        if t and m.get("exp") != t: m["exp"] = t; n += 1
        o = ORDEN.get((br["id"], i))
        if o and [w["n"] for w in m["wrongs"]] != o: m["wrongs"].sort(key=lambda w: o.index(w["n"])); n += 1
    recorre(pone); return n


def plan(o):
    """Corrige en memoria los textos de Plan de juego y devuelve cuántos cambió."""
    n = 0
    def baja(x):
        nonlocal n
        for k in (x if isinstance(x, dict) else range(len(x))):
            if isinstance(x[k], (dict, list)): baja(x[k])
            elif x[k] in PLAN: x[k] = PLAN[x[k]]; n += 1
    baja(o); return n


if __name__ == "__main__":
    O = {f: json.load(open(os.path.join(D, f), encoding="utf-8")) for f in sorted(os.listdir(D))}; O["../plan.json"] = json.load(open(os.path.join(REPO, "data", "plan.json"), encoding="utf-8"))
    n = aplica([o for f, o in O.items() if f != "../plan.json"]) + plan(O["../plan.json"])
    if "--check" in sys.argv: print("al día" if not n else "%d textos por corregir" % n); sys.exit(1 if n else 0)
    for f, o in O.items():
        p = os.path.join(D, f); s = open(p, encoding="utf-8").read(); open(p, "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, indent=2) + ("\n" if s.endswith("\n") else ""))
    print(n, "textos corregidos")
