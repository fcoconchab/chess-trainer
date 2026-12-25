#!/usr/bin/env python3
"""
v2.6.2: láminas de cada apertura. La ficha deja de ser texto: cada idea se ve y se juega en un tablero.

Escribe op["laminas"] en data/repertorio/*.json (con tools/datos.py):
  casa     tus piezas solas, una por una, hasta el esquema completo (de, a, jugada, para qué)
  cuidado  las alarmas y trampas: qué amenaza el rival, tu respuesta y, si ayuda, qué pasa si te equivocas
  plan     qué hacer después, con flechas
Los textos salen del concepto que ya estaba en cada apertura. Las FEN se calculan aquí jugando las jugadas.

Marcas de un cuadro:  "Qb3" jugada · "Bf5?" jugada mala a propósito · "<" vuelve al inicio de la lámina
Flechas: "b6b2r" (r: rival, g: tú, y: la idea)

Uso: python tools/laminas_262.py            (escribe data/)
     python tools/laminas_262.py --check    (data/ tiene las láminas tal cual)
     python tools/laminas_262.py --verify [--engine RUTA] [--depth 18]   (Stockfish; informe en verify_262_report.md)
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
import datos

REPO = datos.REPO_DIR

# casa: lista de (de, a, jugada, para qué). "x" en "de" = esa pieza se cambia y sale del tablero.
L = {}

L["londres"] = {
    "casa": [
        ("d2", "d4", "d4", "Tomas el centro."),
        ("c1", "f4", "Bf4", "El alfil sale primero. Si juegas e3 antes, queda encerrado."),
        ("e2", "e3", "e3", "Sostiene d4 y le abre paso al otro alfil."),
        ("b1", "d2", "Nd2", "El caballo va a d2 para dejarle c3 a tu peón."),
        ("c2", "c3", "c3", "La pirámide está lista: c3 y e3 sostienen d4."),
        ("g1", "f3", "Ngf3", "El otro caballo sale y mira e5."),
        ("f1", "d3", "Bd3", "Apunta a h7. Si un alfil rival vigila d3, juega Be2."),
        ("e1", "g1", "O-O", "Rey a salvo. Esta es tu casa: la buscas aunque cambie el orden."),
    ],
    "cuidado": [
        ("Su dama mira b2", "d4 d5 Bf4 Nf6 e3 c5 c3 Nc6 Nd2", [
            ("Qb6", "Su dama ataca b2. Tu alfil salió de c1, así que nadie lo cuida.", "b6b2r"),
            ("Qb3", "Tu dama cuida b2 y ofrece cambiarse por la suya.", "b3b2g"),
            ("c4", "Si te echa con el peón, no pasa nada.", "c4b3r"),
            ("Qc2", "Retrocedes a c2, que también cuida b2.", "c2b2g")]),
        ("Su alfil está en f5: ¿juego Bd3?", "d4 Nc6 Nf3 d5 Bf4 Bf5 e3 e6 c3 Bd6", [
            ("", "Su alfil de f5 mira d3. Antes de ir ahí: ¿tu dama llega a d3?", "f5d3r d1d3g"),
            ("Bd3", "Llega, no hay nada entre d1 y d3. Puedes jugarlo.", "d1d3g"),
            ("Bxd3", "Si te lo come...", ""),
            ("Qxd3", "...lo recuperas. Cambio parejo.", "")]),
        ("El error: tapar a tu dama", "d4 d5 Bf4 Bf5 e3 e6 Nd2 Nf6 c3 Be7", [
            ("", "Mismo caso, pero tu caballo está en d2 y le tapa el paso a la dama.", "f5d3r d1d2y"),
            ("Bd3?", "Si vas igual a d3...", "f5d3r"),
            ("Bxd3", "...te lo come y nadie lo recupera. Pierdes un alfil.", ""),
            ("<", "Volvemos. Con su alfil en f5 y tu caballo en d2, hay otra casilla.", ""),
            ("Be2", "A e2. Sales igual, enrocas igual y no regalas nada.", "")]),
        ("Quieren cazar tu alfil de f4", "d4 Nf6 Bf4 g6 e3 Bg7 Nf3 O-O", [
            ("", "Su caballo puede saltar a h5 y pedirte el alfil.", "f6h5r h5f4r"),
            ("h3", "Le abres una puerta a tu alfil: h2.", "f4h2g"),
            ("Nh5", "Si salta igual...", "h5f4r"),
            ("Bh2", "...el alfil se esconde en h2 y sigue en la misma diagonal.", "h2e5g")]),
        ("Si ya saltó a h5", "d4 d5 Bf4 Nf6 e3 e6 Nd2 c5 c3 Nc6 Ngf3", [
            ("Nh5", "Saltó antes de que jugaras h3.", "h5f4r"),
            ("Bg5", "Te sales atacando a su dama: ganas tiempo.", "g5d8g"),
            ("f6", "Te echa con el peón y debilita a su rey.", "f6g5r"),
            ("Bh4", "Te retiras a h4. Tu alfil sigue vivo.", "")]),
        ("Si juega 1...c5", "d4", [
            ("c5", "No arma el centro con d5: ataca el tuyo de lado.", "c5d4r"),
            ("d5", "Aquí no armas el Londres. Avanzas y ganas espacio.", "d5c6g d5e6g")]),
        ("Si juega 1...g6 o 1...b6", "d4", [
            ("g6", "Te deja el centro entero.", ""),
            ("e4", "Lo tomas: dos peones juntos en el centro.", "e4d5g e4f5g d4c5g d4e5g"),
            ("<", "Lo mismo si empieza con b6.", ""),
            ("b6", "También te deja el centro.", ""),
            ("e4", "Misma respuesta: e4.", "")]),
        ("Gambito Englund: 1...e5", "d4 e5 dxe5 Nc6 Nf3 Qe7 Bf4 Qb4+ Bd2 Qxb2", [
            ("", "Su dama comió en b2 y ataca tu torre de a1.", "b2a1r"),
            ("Nc3", "El caballo sale y tu dama ya cuida la torre. Ahora Rb1 persigue a la suya.", "d1a1g a1b1y"),
            ("<", "La trampa es tapar con el alfil.", ""),
            ("Bc3?", "Parece que atacas su dama...", "c3b2y"),
            ("Bb4", "...pero clava tu alfil: detrás está tu rey.", "b4e1r"),
            ("Qd2?", "Si lo defiendes con la dama...", ""),
            ("Bxc3", "...cambia en c3...", ""),
            ("Qxc3?", "...recuperas con la dama...", ""),
            ("Qc1#", "...y es mate. Por eso, siempre Nc3.", "c1e1r")]),
    ],
    "plan": [
        ("Rompe con e4", "d4 d5 Bf4 Nf6 e3 e6 Nd2 c5 c3 Nc6 Ngf3 Bd6 Bg3 O-O Bd3 b6", [
            ("", "Tus piezas ya salieron. Tu caballo y tu alfil empujan e4.", "d2e4g d3e4g"),
            ("e4", "Abres el centro y amenazas seguir con e5.", "e4e5g")]),
        ("Caballo a e5", "d4 Nc6 Nf3 d5 Bf4 Bf5 e3 e6 c3 Bd6 Bd3 Bxf4 exf4 Nce7", [
            ("", "Tus peones de d4 y f4 cuidan e5: es una casilla para tu caballo.", "d4e5g f4e5g"),
            ("Ne5", "Se instala en el centro, cuidado por tus peones de d4 y f4.", "d4e5g f4e5g")]),
        ("Si cambia alfiles en g3", "d4 d5 Bf4 Nf6 e3 e6 Nd2 c5 c3 Nc6 Ngf3 Bd6 Bg3", [
            ("Bxg3", "Cambia su alfil por el tuyo.", ""),
            ("hxg3", "Comes con el peón de h: tu torre queda con la columna abierta hacia h7.", "h1h7g")]),
    ],
}

L["escandinava"] = {
    "quita": ["d7"],
    "casa": [
        ("d8", "a5", "Qa5", "Tu peón d se cambió por el suyo. Tu dama queda lejos de sus piezas."),
        ("g8", "f6", "Nf6", "Sacas el caballo y miras el centro."),
        ("c8", "f5", "Bf5", "El alfil sale antes de e6. Si no, queda encerrado."),
        ("e7", "e6", "e6", "Ahora sí. Le abre paso al otro alfil."),
        ("c7", "c6", "c6", "Cuida d5 y b5, y le da salida a tu dama."),
        ("f8", "b4", "Bb4", "Ataca su caballo de c3."),
        ("x", "b4", "Bxc3", "Lo cambias por ese caballo cuando te ataque con a3."),
        ("a5", "c7", "Qc7", "La dama vuelve a casa, segura."),
        ("b8", "d7", "Nbd7", "El último caballo, apoyando al de f6."),
        ("e8", "g8", "O-O", "Rey a salvo. Esta es tu casa."),
    ],
    "cuidado": [
        ("Primero el alfil, después e6", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3", [
            ("e6?", "Si juegas e6 primero...", "c8e6y"),
            ("<", "...tu alfil de c8 queda encerrado detrás de ese peón. Volvemos.", ""),
            ("Bf5", "El alfil sale...", ""),
            ("Bc4", "Él sigue desarrollando.", ""),
            ("e6", "...y recién ahora e6.", "")]),
        ("Su alfil está en d2: juega c6", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 Bc4 e6 Bd2", [
            ("", "Su alfil está detrás del caballo. Si el caballo salta, ataca a tu dama.", "d2a5r c3d5r c3b5r"),
            ("c6", "Le quitas d5 y b5, y tu dama gana la salida por c7 y d8.", "c6d5g c6b5g")]),
        ("Si salta a d5 igual", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 Bc4 e6 Bd2 c6", [
            ("Nd5", "Se destapó el alfil: tu dama está atacada.", "d2a5r"),
            ("cxd5?", "Si comes el caballo...", ""),
            ("Bxa5", "...pierdes la dama.", ""),
            ("<", "Volvemos.", ""),
            ("Nd5", "Saltó y tu dama está atacada.", "d2a5r"),
            ("Qd8", "Primero salvas la dama.", "")]),
        ("Si el alfil llega a d2 antes (jugada 5)", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Bd2", [
            ("Bf5?", "Aquí, sacar el alfil primero es un error...", ""),
            ("Qf3", "...porque su dama ataca dos cosas: f5 y b7.", "f3f5r f3b7r"),
            ("<", "Volvemos.", ""),
            ("c6", "Primero c6. Después Bf5 y e6, igual que siempre.", "c6b5g c6d5g")]),
        ("Si persigue tu alfil con g4", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5", [
            ("g4", "Su caballo de f3 le tapa el paso a la dama: nadie cuida g4.", "d1g4r"),
            ("Bxg4", "Te comes el peón gratis.", "")]),
        ("Si g4 llega con el caballo en e5", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 Ne5 c6 Bc4 e6", [
            ("g4", "Ahora sí está cuidado: por el caballo y por la dama.", "e5g4r d1g4r"),
            ("Bg6", "Retiras el alfil. Después Nbd7 para cambiar ese caballo.", "b8d7g d7e5g")]),
        ("Si no juega 3.Nc3", "e4 d5 exd5 Qxd5", [
            ("Nf3", "Con 3.Nf3 tu dama todavía no está atacada.", ""),
            ("Bg4", "El alfil sale a g4 y clava su caballo.", "g4d1g"),
            ("<", "¿Y si juega 3.d4?", ""),
            ("d4", "Ocupa el centro.", ""),
            ("e5", "Se lo rompes de inmediato. Suele terminar en cambio de damas.", "e5d4g")]),
        ("Si enroca largo", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 Bc4 e6 Bd2 c6 Qe2 Bb4 O-O-O Nbd7 a3 Bxc3 Bxc3 Qc7 Ne5", [
            ("", "Su rey está en c1, detrás de ese alfil.", "c1c3y"),
            ("Nd5", "Atacas el alfil de c3 y buscas cambiar piezas.", "d5c3g d7e5g")]),
    ],
    "plan": [
        ("Torres al centro", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 Bc4 e6 Bd2 c6 Qe2 Bb4 a3 Bxc3 Bxc3 Qc7 O-O Nbd7 Rfe1 O-O", [
            ("", "Terminó la apertura. Tus torres van a d8 y e8.", "a8d8g f8e8g"),
            ("", "Con las torres listas, rompes con c5 contra su peón de d4.", "c6c5g c5d4y"),
            ("", "Cambia piezas: tus peones de c6 y e6 aguantan bien los finales.", "c6d5y e6d5y")]),
    ],
}

L["eslava"] = {
    "casa": [
        ("d7", "d5", "d5", "Frenas su centro."),
        ("c7", "c6", "c6", "Sostiene d5 sin encerrar a tu alfil."),
        ("g8", "f6", "Nf6", "Sacas el caballo y cuidas d5 otra vez."),
        ("c8", "f5", "Bf5", "El alfil sale antes de e6."),
        ("e7", "e6", "e6", "Cierras la cadena c6, d5 y e6."),
        ("f8", "e7", "Be7", "Dejas listo el enroque."),
        ("b8", "d7", "Nbd7", "Apoya al caballo de f6 y prepara c5 o e5."),
        ("e8", "g8", "O-O", "La misma casa que en tu Escandinava."),
    ],
    "cuidado": [
        ("Regla A: Nc3 y Nf3, come en c4", "d4 d5 c4 c6 Nc3 Nf6", [
            ("Nf3", "Sacó los dos caballos antes de que salga tu alfil.", "c3d5r c4d5r"),
            ("dxc4", "Primero comes en c4.", ""),
            ("e3", "Quiere recuperar el peón con el alfil.", "f1c4r"),
            ("b5", "Lo cuidas con b5.", "b5c4g")]),
        ("Regla A: si juega a4", "d4 d5 c4 c6 Nc3 Nf6 Nf3 dxc4", [
            ("a4", "Frena tu b5.", "a4b5r"),
            ("Bf5", "Vuelves a tu casa de siempre: alfil afuera, después e6.", "e7e6g")]),
        ("Regla A: también con Bg5", "d4 d5 c4 c6 Nc3 Nf6", [
            ("Bg5", "El alfil también cuenta: salió antes que el tuyo.", "g5f6r"),
            ("dxc4", "Misma receta: comes en c4.", ""),
            ("e3", "Va por el peón.", "f1c4r"),
            ("b5", "Y lo cuidas con b5.", "b5c4g")]),
        ("Regla B: su dama ataca b7", "d4 d5 c4 c6 Nc3 Nf6 e3 Bf5", [
            ("Qb3", "Tu alfil salió de c8 y b7 quedó solo.", "b3b7r"),
            ("Qb6", "Tu peón de c6 sostiene d5, así que tu dama puede ir a cuidar b7.", "b6b7g c6d5g")]),
        ("Regla B: si ya cambió en d5", "d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5", [
            ("Qb3", "Ataca b7, y ahora d5 solo lo cuidan tu dama y tu caballo.", "b3b7r c3d5r"),
            ("Qb6?", "Si mueves la dama...", ""),
            ("Nxd5", "...pierdes el peón de d5.", ""),
            ("<", "Volvemos.", ""),
            ("Qb3", "Ataca b7 y d5 a la vez.", "b3b7r b3d5r"),
            ("Bc8", "El alfil vuelve y cuida b7. Feo, pero no pierdes nada.", "c8b7g")]),
        ("Regla B: su dama llega antes que tu alfil", "d4 d5 c4 c6 Nc3 Nf6", [
            ("Qb3", "Tu alfil sigue en c8, así que b7 está cuidado.", ""),
            ("dxc4", "Comes y atacas su dama.", "c4b3g"),
            ("Qxc4", "Ella vuelve a moverse.", ""),
            ("b5", "Y la echas otra vez. Ganas tiempo.", "b5c4g")]),
        ("Regla C: jaque en b5", "d4 d5 Nf3 Nf6 e3 Bf5 Bd3 Bxd3", [
            ("Qxd3", "Su dama puede saltar a b5: jaque y ataque a b7.", "d3b5r b5b7r"),
            ("c6", "Le quitas b5. Después e6.", "c6b5g")]),
        ("Regla D: refugio en h7", "Nf3 d5 g3 Nf6 Bg2 c6 O-O Bf5 d3 e6 Nbd2", [
            ("", "Su caballo puede ir a h4 a cazar tu alfil.", "f3h4r h4f5r"),
            ("h6", "Le abres una puerta en h7.", "f5h7g"),
            ("Nh4", "Si salta igual...", "h4f5r"),
            ("Bh7", "...tu alfil se esconde.", "")]),
        ("Regla E: su alfil ya está en d3", "d4 d5 e3 c6 Nf3 Nf6 Bd3", [
            ("Bf5?", "Si vas a f5...", "d3f5r"),
            ("Bxf5", "...te lo come y nada lo recupera.", ""),
            ("<", "Volvemos.", ""),
            ("Bg4", "Mejor a g4: sale y clava su caballo.", "g4d1g")]),
    ],
    "plan": [
        ("Rompe en el centro", "d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 Nf3 e6 Bd3 Bxd3 Qxd3 Nbd7 O-O Be7 b3 O-O e4 dxe4 Nxe4", [
            ("", "Terminó la apertura. Tus torres van a c8 y e8.", "a8c8g f8e8g"),
            ("e5", "Atacas d4 y liberas tu juego. En otras partidas será c5.", "e5d4g")]),
        ("Si cambian alfiles en d3", "d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 Nf3 e6 Bd3", [
            ("Bxd3", "Cambias el alfil que más problemas da en la Eslava.", ""),
            ("Qxd3", "Te queda la cadena c6, d5 y e6, sin debilidades.", "c6d5g e6d5g")]),
        ("Si cuidaste c4 con b5", "d4 d5 c4 c6 Nc3 Nf6 Bg5 dxc4 e3 b5 a4 Qb6 Be2 a5 Nf3 Nbd7 O-O", [
            ("", "Tienes un peón de más en c4 y b5 lo sostiene.", "b5c4g c6b5g"),
            ("e6", "Afirmas con e6, sacas el alfil y enrocas.", "f8b4g")]),
    ],
}

L["otras_b"] = {
    "casa": [
        ("c7", "c6", "c6", "Primero c6 contra 1.c4: así d5 queda con apoyo."),
        ("d7", "d5", "d5", "Tu peón al centro."),
        ("g8", "f6", "Nf6", "Sacas el caballo."),
        ("c8", "f5", "Bf5", "El alfil sale antes de e6."),
        ("e7", "e6", "e6", "Cierras la cadena c6, d5 y e6."),
        ("h7", "h6", "h6", "Refugio para el alfil en h7."),
        ("b8", "d7", "Nbd7", "Apoya al otro caballo."),
        ("f8", "e7", "Be7", "También sirve Bd6."),
        ("e8", "g8", "O-O", "La misma casa que en la Eslava y la Escandinava."),
    ],
    "cuidado": [
        ("Contra 1.c4: primero c6", "c4", [
            ("d5?", "Si juegas d5 de inmediato...", ""),
            ("cxd5", "...cambia...", ""),
            ("Qxd5", "...recuperas con la dama...", ""),
            ("Nc3", "...y te la ataca ganando tiempo.", "c3d5r"),
            ("<", "Volvemos.", ""),
            ("c6", "Con c6, si cambia en d5 recuperas con el peón.", "c6d5g d7d5g")]),
        ("Regla D: refugio en h7", "Nf3 d5 g3 Nf6 Bg2 c6 O-O Bf5 d3 e6 Nbd2", [
            ("", "Su caballo puede ir a h4 a cazar tu alfil.", "f3h4r h4f5r"),
            ("h6", "Le abres una puerta en h7.", "f5h7g"),
            ("Nh4", "Si salta igual...", "h4f5r"),
            ("Bh7", "...tu alfil se esconde.", "")]),
        ("Su dama ataca b7", "g3 c6 Bg2 d5 Nf3 Nf6 c4 Bf5", [
            ("Qb3", "b7 quedó solo desde que salió tu alfil.", "b3b7r"),
            ("Qb6", "c6 sostiene d5, así que tu dama puede cuidar b7.", "b6b7g c6d5g")]),
    ],
    "plan": [
        ("Torres y ruptura", "c4 c6 Nf3 d5 e3 Nf6 b3 Bf5 Bb2 e6 Be2 h6 O-O Nbd7 d4 Bd6 Nc3 O-O", [
            ("", "Terminó la apertura. Tus torres van a c8 y e8.", "a8c8g f8e8g"),
            ("", "No rompas con e5 ni c5 mientras su peón de c4 ataque d5: pierdes un peón.", "c4d5r e6e5y c6c5y")]),
        ("Si vuelve a la Eslava", "c4 c6 Nf3 d5 e3 Nf6 b3 Bf5 Bb2 e6 Be2 h6 O-O Nbd7", [
            ("d4", "Si juega d4, ya es tu Eslava: sigues exactamente igual.", "")]),
    ],
}

L["carokann"] = {
    "quita": ["d7"],
    "casa": [
        ("c7", "c6", "c6", "Preparas d5 con apoyo. Tu peón d después se cambia por el suyo."),
        ("c8", "f5", "Bf5", "El alfil sale antes de e6."),
        ("h7", "h6", "h6", "Le abres una puerta en h7."),
        ("f5", "h7", "Bh7", "Ahí se esconde cuando lo persiguen."),
        ("b8", "d7", "Nd7", "Prepara al otro caballo."),
        ("e7", "e6", "e6", "Con el alfil afuera, ya puedes cerrar."),
        ("g8", "f6", "Ngf6", "El segundo caballo."),
        ("f8", "e7", "Be7", "También sirve Bd6."),
        ("d8", "c7", "Qc7", "La dama a una casilla tranquila."),
        ("e8", "g8", "O-O", "Rey a salvo."),
    ],
    "cuidado": [
        ("Quieren encerrar tu alfil", "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5 Ng3 Bg6", [
            ("h4", "El peón viene por tu alfil de g6.", "h4h5r h5g6r"),
            ("Nd7?", "Si no haces nada...", ""),
            ("h5", "...llega h5 y tu alfil no tiene salida buena.", "h5g6r g3f5r g3e4r"),
            ("<", "Volvemos.", ""),
            ("h4", "El peón avanza.", "h4h5r"),
            ("h6", "h6 a tiempo: ahora h7 es su refugio.", "g6h7g")]),
    ],
    "plan": [
        ("Termina de salir y rompe", "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5 Ng3 Bg6 h4 h6 Nf3 Nd7 h5 Bh7 Bd3 Bxd3 Qxd3 e6", [
            ("", "Los alfiles se cambiaron. Falta el caballo y el alfil de f8.", "g8f6g f8e7g"),
            ("", "Con todo listo, c5 ataca su peón de d4.", "c6c5g c5d4y")]),
    ],
}

L["carokann_w"] = {
    "quita": ["e2"],
    "casa": [
        ("d2", "d4", "d4", "Tu peón e se cambió por el suyo de c. Queda d4 al centro."),
        ("f1", "d3", "Bd3", "Apunta a h7 y le quita f5 a su alfil."),
        ("c2", "c3", "c3", "Sostiene d4."),
        ("c1", "f4", "Bf4", "Sale antes que el caballo de g1."),
        ("b1", "d2", "Nd2", "Va a cuidar f3."),
        ("g1", "f3", "Ngf3", "Ahora sí. Si te lo cambian, recuperas con el otro caballo."),
        ("e1", "g1", "O-O", "Rey a salvo."),
    ],
    "cuidado": [
        ("El alfil antes que el caballo", "e4 c6 d4 d5 exd5 cxd5 Bd3 Nc6 c3 Nf6", [
            ("Nf3", "Si sacas el caballo primero...", ""),
            ("Bg4", "...te lo clava contra la dama. No pierdes nada, pero incomoda.", "g4d1r"),
            ("<", "Volvemos.", ""),
            ("Bf4", "Primero el alfil.", ""),
            ("Bg4", "Si sale igual...", "g4d1r"),
            ("Qb3", "...atacas b7, que él dejó solo.", "b3b7g")]),
    ],
    "plan": [
        ("Caballo a e5 y torre a c1", "e4 c6 d4 d5 exd5 cxd5 Bd3 Nc6 c3 Nf6 Bf4 Bg4 Qb3 Qd7 Nd2 e6 Ngf3 Be7 O-O O-O Rfe1", [
            ("", "Tu caballo quiere e5, apoyado por d4 y el alfil.", "f3e5g d4e5y"),
            ("", "La otra torre va a c1.", "a1c1g"),
            ("", "Si cambia en f3, recuperas con el caballo de d2.", "g4f3r d2f3g")]),
    ],
}

L["escandinava_w"] = {
    "quita": ["e2"],
    "casa": [
        ("b1", "c3", "Nc3", "Tu peón e se cambió. El caballo sale atacando su dama."),
        ("d2", "d4", "d4", "Tomas el centro."),
        ("g1", "f3", "Nf3", "El segundo caballo."),
        ("c1", "d2", "Bd2", "Libera a tu caballo de la clavada."),
        ("f1", "c4", "Bc4", "Apunta a f7."),
        ("d1", "e2", "Qe2", "Junta las torres."),
        ("e1", "g1", "O-O", "Rey a salvo."),
        ("f1", "e1", "Rfe1", "Torre a la columna abierta."),
    ],
    "cuidado": [
        ("Tu caballo está clavado", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5", [
            ("", "Su dama mira a tu rey a través del caballo: no puede moverse.", "a5e1r"),
            ("Bd2", "El alfil se pone en medio y el caballo queda libre.", "c3d5g c3b5g")]),
    ],
    "plan": [
        ("Caballo a e5 y torres al centro", "e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 Bd2 c6 Bc4 e6 Qe2 Bb4 a3 Bxc3 Bxc3 Qc7 O-O Nbd7 Rfe1", [
            ("", "Tu caballo quiere e5, apoyado en d4.", "f3e5g d4e5y"),
            ("", "La torre va a d1 y prepara el avance d5.", "a1d1g d4d5g"),
            ("", "Tienes la pareja de alfiles: úsalos contra su rey.", "c4e6g c3g7y")]),
    ],
}

L["espanola"] = {
    "casa": [
        ("e2", "e4", "e4", "Tomas el centro."),
        ("g1", "f3", "Nf3", "Sacas el caballo y atacas e5."),
        ("f1", "b5", "Bb5", "Presionas al caballo que cuida e5."),
        ("b5", "a4", "Ba4", "Cuando te atacan con a6, retrocedes y sigues mirando."),
        ("e1", "g1", "O-O", "Rey a salvo temprano."),
        ("f1", "e1", "Re1", "La torre cuida e4."),
        ("a4", "b3", "Bb3", "Cuando llega b5, el alfil pasa a mirar f7."),
        ("c2", "c3", "c3", "Preparas d4."),
        ("h2", "h3", "h3", "Nada salta a g4."),
        ("d2", "d4", "d4", "Y ahora sí, el centro completo."),
    ],
    "cuidado": [
        ("Te comen en e4 y no pasa nada", "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O", [
            ("Nxe4", "Come el peón. Parece que lo perdiste.", ""),
            ("Re1", "La torre ataca el caballo.", "e1e4g"),
            ("Nc5", "Se retira y ataca tu alfil.", "c5a4r"),
            ("Bxc6", "Lo cambias por el caballo que cuidaba e5.", ""),
            ("dxc6", "Recupera.", ""),
            ("Nxe5", "Y recuperas tu peón.", "")]),
    ],
    "plan": [
        ("d4 y el paseo del caballo", "e4 e5 Nf3 Nc6 Bb5 a6 Ba4 Nf6 O-O Be7 Re1 b5 Bb3 d6 c3 O-O h3", [
            ("", "d4 con calma: c3 ya lo apoya.", "d2d4g c3d4y"),
            ("", "Después, el caballo de b1 viaja por d2 y f1 hasta g3.", "b1d2g d2f1g f1g3g")]),
    ],
}

L["francesa"] = {
    "casa": [
        ("e2", "e4", "e4", "Tomas el centro."),
        ("d2", "d4", "d4", "Dos peones juntos."),
        ("e4", "e5", "e5", "Avanzas: le quitas f6 a su caballo y encierras su alfil de c8."),
        ("c2", "c3", "c3", "Desde aquí todo cuida d4."),
        ("g1", "f3", "Nf3", "Segundo defensor de d4."),
        ("f1", "e2", "Be2", "Sale sin taparle d4 a tu dama."),
        ("e1", "g1", "O-O", "Rey a salvo."),
        ("b1", "d2", "Nbd2", "De camino a b3."),
        ("d2", "b3", "Nb3", "Otro defensor de d4."),
    ],
    "cuidado": [
        ("Bd3 demasiado pronto", "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6", [
            ("", "Su peón, su caballo y su dama apuntan a d4.", "b6d4r c6d4r c5d4r"),
            ("Bd3", "Si vas a d3, le tapas d4 a tu dama.", "d1d4y"),
            ("cxd4", "Cambia...", ""),
            ("cxd4", "...recuperas...", ""),
            ("Bd7", "...se cuida de tu jaque en b5...", "d3b5y"),
            ("O-O", "...enrocas...", ""),
            ("Nxd4", "...y te quedas sin el peón de d4.", ""),
            ("<", "Volvemos.", ""),
            ("Be2", "A e2. Tu dama sigue cuidando d4.", "d1d4g f3d4g c3d4g")]),
    ],
    "plan": [
        ("Mira a su rey", "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Bd7 Be2 Nge7 O-O Ng6 Nbd2 cxd4 cxd4 Qb6 Nb3 Be7", [
            ("Bd3", "Con d4 bien cuidado, el alfil mira hacia su rey.", "d3h7g b3d4y f3d4y"),
            ("", "Saca el alfil de c1 y lleva la torre ahí: la columna está abierta.", "c1d2y a1c1g")]),
        ("Recupera con el peón", "e4 e6 d4 d5 e5 c5 c3 Nc6 Nf3 Qb6 Be2", [
            ("cxd4", "Si cambia en d4...", ""),
            ("cxd4", "...come con el peón: tu centro queda firme.", "d4e5g")]),
    ],
}

L["gambito"] = {
    "casa": [
        ("d7", "d5", "d5", "Frenas su centro."),
        ("e7", "e6", "e6", "Sostienes d5. No comes en c4 todavía."),
        ("g8", "f6", "Nf6", "Sacas el caballo."),
        ("f8", "e7", "Be7", "Dejas listo el enroque."),
        ("e8", "g8", "O-O", "Rey a salvo antes de abrir el juego."),
        ("b8", "d7", "Nbd7", "Apoya a f6 y prepara c5 o e5."),
        ("c7", "c6", "c6", "Refuerza d5."),
    ],
    "cuidado": [
        ("Contra Bf4, c5 de inmediato", "d4 d5 c4 e6 Nc3 Nf6", [
            ("Bf4", "Su alfil va a f4 en vez de clavar tu caballo en g5.", ""),
            ("c5", "Atacas d4 enseguida.", "c5d4g")]),
        ("Contra Bg5, primero enroca", "d4 d5 c4 e6 Nc3 Nf6", [
            ("Bg5", "Clava tu caballo contra la dama.", "g5d8r"),
            ("Be7", "El alfil se pone en medio.", ""),
            ("e3", "Él sigue.", ""),
            ("O-O", "Enrocas. Recién después abres el juego.", "")]),
        ("Come en c4 cuando su alfil ya se movió", "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 Nbd7", [
            ("Bd3", "Su alfil gastó una jugada en ir a d3.", ""),
            ("dxc4", "Ahora comes...", "c4d3g"),
            ("Bxc4", "...y tiene que mover el mismo alfil otra vez. Ganaste un tiempo.", "")]),
    ],
    "plan": [
        ("Libérate con e5", "d4 d5 c4 e6 Nc3 Nf6 Bg5 Be7 e3 O-O Nf3 Nbd7 Rc1 c6 Bd3 dxc4 Bxc4 Nd5 Bxe7 Qxe7 O-O Nxc3 Rxc3", [
            ("e5", "Atacas d4 y le abres el camino a tu alfil de c8.", "e5d4g"),
            ("", "Cuando el caballo de d7 se mueva, tu alfil sale.", "c8e6g f8d8g")]),
    ],
}

L["italiana"] = {
    "casa": [
        ("e2", "e4", "e4", "Tomas el centro."),
        ("g1", "f3", "Nf3", "Sacas el caballo y atacas e5."),
        ("f1", "c4", "Bc4", "El alfil mira f7."),
        ("d2", "d3", "d3", "Cuida e4 y a tu alfil."),
        ("c2", "c3", "c3", "Prepara d4 y le da una salida al alfil."),
        ("e1", "g1", "O-O", "Rey a salvo."),
        ("f1", "e1", "Re1", "La torre cuida e4."),
        ("b1", "d2", "Nbd2", "De camino a f1 y g3."),
        ("h2", "h3", "h3", "Nada salta a g4."),
        ("d2", "f1", "Nf1", "El caballo sigue su viaje."),
        ("f1", "g3", "Ng3", "Llega a g3 y mira f5."),
    ],
    "cuidado": [
        ("No regales piezas en e5 ni f7", "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6", [
            ("Nxe5?", "Tentador, pero cuenta quién cuida e5.", "d6e5r c6e5r"),
            ("dxe5", "Pierdes el caballo por un peón.", ""),
            ("<", "Lo mismo con f7.", ""),
            ("Bxf7+?", "Es jaque, pero...", ""),
            ("Kxf7", "...el rey se come tu alfil y no tienes nada más.", ""),
            ("<", "Volvemos.", ""),
            ("O-O", "Enroca y sigue armando tu casa.", "")]),
        ("Si atacan tu alfil con b5", "e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Be7 O-O O-O Re1 d6 c3 a6 Nbd2", [
            ("b5", "El peón ataca tu alfil.", "b5c4r"),
            ("Bb3", "Retrocedes a b3: sigue mirando f7.", "b3f7g")]),
        ("Si su peón está en a4, b3 está prohibida", "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O a5 Re1 O-O Nbd2 Be6 h3 a4", [
            ("", "Ese peón cuida b3.", "a4b3r"),
            ("Bb3?", "Si vas a b3...", ""),
            ("axb3", "...el peón se come tu alfil.", ""),
            ("<", "Volvemos.", ""),
            ("Bxe6", "Mejor cambias alfiles.", "")]),
    ],
    "plan": [
        ("El viaje del caballo", "e4 e5 Nf3 Nc6 Bc4 Nf6 d3 Be7 O-O O-O Re1 d6 a4 Be6 Nbd2", [
            ("", "De d2 a f1, de f1 a g3 y de ahí a f5, cerca de su rey.", "d2f1g f1g3g g3f5g"),
            ("", "h3 antes de sacar tu alfil: así nada salta a g4.", "h2h3g f6g4r")]),
        ("Rompe con d4", "e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Re1 a6", [
            ("", "c3 y tu caballo apoyan el avance. Hazlo cuando tus piezas estén listas.", "d3d4g c3d4y f3d4y")]),
    ],
}

L["otras_b_gdd"] = {
    "casa": [
        ("d7", "d5", "d5", "Tu peón al centro."),
        ("g8", "f6", "Nf6", "Sacas el caballo."),
        ("e7", "e6", "e6", "Sostienes d5."),
        ("f8", "e7", "Be7", "Dejas listo el enroque."),
        ("e8", "g8", "O-O", "Rey a salvo."),
        ("c7", "c5", "c5", "Peleas el centro (o c6, si quieres solidez)."),
        ("b8", "d7", "Nbd7", "El segundo caballo."),
        ("b7", "b6", "b6", "Le abres camino al alfil de c8."),
        ("c8", "b7", "Bb7", "Sale por la diagonal larga."),
    ],
    "cuidado": [
        ("Contra 1.c4: primero e6", "c4", [
            ("d5?", "Si juegas d5 de inmediato...", ""),
            ("cxd5", "...cambia...", ""),
            ("Qxd5", "...recuperas con la dama...", ""),
            ("Nc3", "...y te la ataca ganando tiempo.", "c3d5r"),
            ("<", "Volvemos.", ""),
            ("e6", "Con e6, si cambia en d5 recuperas con el peón.", "e6d5g d7d5g")]),
    ],
    "plan": [
        ("Alfil a b7 y torres al centro", "c4 e6 Nf3 d5 g3 Nf6 Bg2 Be7 O-O O-O d4 c6 Qc2 Nbd7 Nbd2 b6", [
            ("", "Tu alfil sale por b7.", "c8b7g"),
            ("", "La dama a c7 y las torres a c8 y d8.", "d8c7g a8c8g f8d8g"),
            ("", "Si cambia en d5, recuperas con el peón de e6.", "c4d5r e6d5g")]),
    ],
}

L["otras_w"] = {
    "casa": [
        ("e2", "e4", "e4", "Tomas el centro."),
        ("d2", "d4", "d4", "Si te deja, dos peones juntos."),
        ("b1", "c3", "Nc3", "Cuida e4."),
        ("g1", "f3", "Nf3", "Cuida d4."),
        ("f1", "e2", "Be2", "Dejas listo el enroque."),
        ("e1", "g1", "O-O", "Rey a salvo."),
        ("c1", "e3", "Be3", "El último alfil."),
        ("d1", "d2", "Qd2", "Juntas las torres."),
    ],
    "cuidado": [
        ("No avances e5 sin motivo", "e4 d6 d4 Nf6 Nc3 g6 Nf3 Bg7", [
            ("", "Tu centro ya domina. Si vas a e5, su peón de d6 lo ataca enseguida.", "e4e5y d6e5r"),
            ("Be2", "Mejor saca el alfil y enroca. El centro se queda firme.", "e2g1y")]),
    ],
    "plan": [
        ("Dama y torre al centro", "e4 d6 d4 Nf6 Nc3 g6 Nf3 Bg7 Be2 O-O O-O c6", [
            ("a4", "Frenas b5 antes de que llegue.", "a4b5g b7b5r"),
            ("Nbd7", "Él se desarrolla.", ""),
            ("Be3", "Sacas el alfil.", ""),
            ("", "Después la dama a d2 y la torre a d1.", "d1d2g a1d1g")]),
    ],
}

L["siciliana"] = {
    "casa": [
        ("e2", "e4", "e4", "Tomas el centro."),
        ("c2", "c3", "c3", "Preparas d4 con apoyo."),
        ("d2", "d4", "d4", "El centro que buscabas."),
        ("x", "e4", "exd5", "Tu peón e se cambia por el suyo de d5."),
        ("g1", "f3", "Nf3", "Sacas el caballo y cuidas d4."),
        ("f1", "e2", "Be2", "Dejas listo el enroque."),
        ("e1", "g1", "O-O", "Rey a salvo."),
        ("c1", "e3", "Be3", "También sirve Bf4."),
        ("c3", "d4", "cxd4", "Si te cambian en d4, recuperas con el peón c."),
        ("b1", "c3", "Nc3", "Y se libera c3 para tu caballo."),
    ],
    "cuidado": [
        ("Recupera con el peón, no con la dama", "e4 c5 c3 Nc6 d4 cxd4", [
            ("Qxd4?", "Si comes con la dama...", ""),
            ("Nxd4", "...su caballo de c6 se la lleva.", ""),
            ("<", "Volvemos.", ""),
            ("cxd4", "Con el peón: dos peones juntos en el centro.", "d4c5g d4e5g e4d5g")]),
    ],
    "plan": [
        ("Presiona b7 y ocupa e5", "e4 c5 c3 d5 exd5 Qxd5 d4 Nf6 Nf3 Bg4 Be2 e6 O-O Nc6 Be3 cxd4 cxd4 Be7 Nc3 Qd6 h3", [
            ("", "La torre va a c1 y la dama a b3, mirando b7.", "a1c1g d1b3g b3b7y"),
            ("", "Tu caballo quiere e5. Tu peón de d4 está solo, pero te da espacio.", "f3e5g d4e5y")]),
    ],
}

COLOR = {"white": chess.WHITE, "black": chess.BLACK}


def arrows(s):
    out = []
    for a in s.split():
        assert len(a) == 5 and a[4] in "rgy", a
        chess.parse_square(a[:2]); chess.parse_square(a[2:4])
        out.append([a[:2], a[2:4], a[4]])
    return out


def build_casa(op, D):
    me = COLOR[op["color"]]
    b = chess.Board()
    for s, p in list(b.piece_map().items()):
        if p.color != me: b.remove_piece_at(s)
    for s in D.get("quita", []): assert b.remove_piece_at(chess.parse_square(s)), (op["key"], s)
    cuadros = [{"fen": b.board_fen()}]
    for de, a, san, para in D["casa"]:
        if de == "x":
            assert b.remove_piece_at(chess.parse_square(a)), (op["key"], a)
            cuadros.append({"fen": b.board_fen(), "sale": a, "san": san, "di": para}); continue
        p = b.remove_piece_at(chess.parse_square(de)); assert p, (op["key"], de, a)
        old = b.piece_at(chess.parse_square(a)); assert old is None or (old.piece_type == chess.PAWN and p.piece_type == chess.PAWN), (op["key"], de, a)
        L_ = san.rstrip("+#")
        if not L_.startswith("O-O"):
            assert L_.endswith(a), (op["key"], san, a)
            assert (p.symbol().upper() == L_[0]) if L_[0].isupper() else p.piece_type == chess.PAWN, (op["key"], san)
        b.set_piece_at(chess.parse_square(a), p)
        if L_ == "O-O":  # la torre también se mueve
            r = "1" if me else "8"
            t = b.remove_piece_at(chess.parse_square("h" + r)); assert t; b.set_piece_at(chess.parse_square("f" + r), t)
        cuadros.append({"fen": b.board_fen(), "mv": [de, a], "san": san, "di": para})
    return cuadros


def build_seq(op, item, sink=None):
    """item: (título, base, cuadros). sink: junta (fen, san, mala, propia, etiqueta) para el verificador."""
    me = COLOR[op["color"]]
    t, base, frames = item
    b = chess.Board()
    for s in base.split(): b.push_san(s)
    b0 = b.copy(); out = []; first = True
    for san, di, fl in frames:
        f = {}
        if san == "<":
            b = b0.copy(); f["vuelve"] = 1
        elif san:
            bad = san.endswith("?"); s = san.rstrip("?")
            fen = b.fen(); mine = b.turn == me
            m = b.push_san(s); real = chess.Board(fen).san(m)
            assert real == s, (op["key"], t, s, real)
            f["mv"] = [chess.square_name(m.from_square), chess.square_name(m.to_square)]; f["san"] = s
            if mine: f["yo"] = 1
            if bad: f["mala"] = 1
            if sink is not None: sink.append((fen, s, bad, mine, "%s · %s" % (op["key"], t)))
        if first and san:  # la lámina arranca mostrando la posición antes de la primera jugada
            pass
        f["fen"] = b.board_fen(); f["di"] = di
        if fl: f["fl"] = arrows(fl)
        out.append(f); first = False
    return {"t": t, "fen0": b0.board_fen(), "c": out}


def build(op, sink=None):
    D = L[op["key"]]
    return {"casa": build_casa(op, D), "cuidado": [build_seq(op, x, sink) for x in D["cuidado"]], "plan": [build_seq(op, x, sink) for x in D["plan"]]}


def ops(D):
    for g in ("REP", "LATER"):
        for op in D.get(g) or []: yield op


def apply(D):
    ks = set()
    for op in ops(D): op["laminas"] = build(op); ks.add(op["key"])
    assert ks <= set(L), ks - set(L)  # las de "Para más adelante" salieron de la app en la 2.11.0
    return D


def verify(D, engine, depth):
    """Tus jugadas buenas: a 0,50 o menos de la mejor. Malas: al menos 0,30 peores. Rival: tras una mala, su
    castigo a 0,50 o menos de su mejor; en otro caso solo se informa si regala más de 1,50. Jugadas repetidas: una vez, salvo que fallen."""
    import chess.engine
    e = chess.engine.SimpleEngine.popen_uci(engine); e.configure({"Threads": 2, "Hash": 256})
    lim = chess.engine.Limit(depth=depth); sink = []; rows = []; fails = 0; prev_bad = False
    for op in ops(D): build(op, sink)
    seen = set()
    for fen, san, bad, mine, tag in sink:
        b = chess.Board(fen); g = object()
        best = e.analyse(b, lim, game=g); bv = best["score"].pov(b.turn).score(mate_score=10000)
        v = e.analyse(b, lim, root_moves=[b.parse_san(san)], game=object())["score"].pov(b.turn).score(mate_score=10000)
        loss = bv - v
        if mine and bad: ok = loss >= 30
        elif mine: ok = loss <= 50
        elif prev_bad: ok = loss <= 50 or v > 500
        else: ok = True
        prev_bad = mine and bad
        st = "OK" if ok else "FALLA"
        if ok and not mine and loss > 150: st = "AVISO"
        fails += not ok
        k = (fen, san)
        if k in seen and st == "OK": continue
        seen.add(k)
        rows.append("| %s | %s | %s | %+.2f | %.2f | %s | %s |" % (tag, san, "tuya" if mine else "rival", v / 100, loss / 100, b.san(best["pv"][0]), st + (" (mala a propósito)" if bad else "")))
        if st != "OK": print(rows[-1], flush=True)
    e.quit()
    open(os.path.join(REPO, "tools", "verify_262_report.md"), "w", encoding="utf-8").write(
        "# Verificación v2.6.2 · láminas\n\nStockfish, profundidad %d. %d jugadas distintas · %s\n\n%s\n\n| Lámina | Jugada | De quién | Eval | Peor que la mejor | Mejor | Estado |\n|---|---|---|---:|---:|---|---|\n"
        % (depth, len(rows), "todo OK" if not fails else "%d fallas" % fails, verify.__doc__.replace("\n    ", " ")) + "\n".join(rows) + "\n")
    print("jugadas:", len(rows), "fallas:", fails)
    return fails


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true"); ap.add_argument("--verify", action="store_true")
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", "/usr/games/stockfish")); ap.add_argument("--depth", type=int, default=18)
    a = ap.parse_args()
    D = datos.load_data(REPO)
    if a.verify: sys.exit(1 if verify(D, a.engine, a.depth) else 0)
    if a.check:
        ok = all(op.get("laminas") == build(op) for op in ops(D)); print("laminas_262 --check:", "OK" if ok else "FALLA"); sys.exit(0 if ok else 1)
    datos.write_data(apply(D), REPO)
    print("láminas escritas:", sum(len(op["laminas"]["cuidado"]) + len(op["laminas"]["plan"]) + 1 for op in ops(D)))
