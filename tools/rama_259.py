#!/usr/bin/env python3
"""
v2.5.9: rama nueva de la Escandinava contra 2.Qf3 (sc_2qf3).

Sale de la partida del 21 dic 2026 (registro, partida 16): ahí se jugó 2...e6 y después f6 y gxf6, con el rey
abierto desde la jugada 5. La jugada que gana tiempo es 2...dxe4.

Revisado con Stockfish 16 nativo: profundidad 24 en cada jugada tuya (5 mejores + cada jugada equivocada con
root_moves) y 27 en las decisiones (2...dxe4 +0,76 contra 2...e6 +0,25; 4...e5 +0,73 contra 4...Bf5 +0,74;
5...Bd6 +0,75 contra 5...Ng4 +0,71; 6...O-O +0,92 contra 6...Nc6 +0,91; 7...Nc6 +0,84).

Uso: python tools/rama_259.py           (agrega o reemplaza la rama y reescribe data/ con datos.py)
     python tools/rama_259.py --check   (comprueba que data/ ya tiene la rama tal cual y que las jugadas son legales)
"""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
import datos

AFTER = "sc_2nc3"  # se inserta después de las otras segundas jugadas del blanco

def W(n, why):
    return {"n": n, "why": why}

BRANCH = {
    "id": "sc_2qf3",
    "name": "2.Qf3 (saca la dama temprano)",
    "weight": 5,
    "moves": [
        {"n": "e4", "isUser": False, "exp": "Peón al centro.", "mn": 1},
        None,  # 1...d5: se copia de sc_nf3 para que sea igual en todas las ramas
        {"n": "Qf3", "isUser": False, "mn": 2,
         "exp": "Saca la dama en la jugada 2 para defender e4. Rompe la regla de no sacar la dama temprano: tú lo vas a aprovechar."},
        {"n": "dxe4", "isUser": True, "mn": 2,
         "exp": "Comes el peón. Para recuperarlo tiene que comer con la dama, y en e4 tu caballo la ataca con Nf6: ganas tiempo.",
         "wrongs": [
             W("e6", "e6 no pierde nada, pero le das tiempo: d4 y sostiene e4. Así empezó tu partida del 21 dic; después vinieron f6 y gxf6, y tu rey quedó abierto. Come en e4."),
             W("Bg4", "Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil."),
         ]},
        {"n": "Qxe4", "isUser": False, "mn": 3,
         "exp": "Recupera el peón con la dama. Su dama queda en el centro, donde tus piezas la pueden atacar."},
        {"n": "Nf6", "isUser": True, "mn": 3,
         "exp": "Desarrollas atacando la dama: tiene que moverse otra vez. Cada vez que su dama huye, tú sacas una pieza gratis.",
         "wrongs": [
             W("Bf5", "Bf5? Qxf5: atacas la dama, pero nada defiende tu alfil."),
             W("e5", "e5? Qxe5+: su dama come el peón con jaque."),
         ]},
        {"n": "Qe3", "isUser": False, "mn": 4,
         "exp": "La dama huye a e3. Lleva tres jugadas de dama y ninguna pieza fuera."},
        {"n": "e5", "isUser": True, "mn": 4,
         "exp": "Peón al centro: le quitas d4 y f4 y abres tu alfil de f8.",
         "wrongs": [
             W("Ne4", "Ne4? Qxe4: su dama mira e4 y nada defiende tu caballo."),
             W("Qd4", "Qd4? Qxd4: nada defiende d4 y pierdes la dama."),
         ],
         "alt": [W("Bf5", "Bf5 también es buena según el motor. Tu línea es e5: centro primero.")]},
        {"n": "Nf3", "isUser": False, "mn": 5,
         "exp": "Desarrolla y ataca tu peón de e5 dos veces: con el caballo y con la dama."},
        {"n": "Bd6", "isUser": True, "mn": 5,
         "exp": "Defiendes e5 con el alfil y despejas el camino para enrocar.",
         "wrongs": [
             W("Bc5", "Bc5? Qxc5: atacas la dama, pero ella se come tu alfil."),
             W("Bg4", "Bg4? Nxe5: sacas el alfil, pero nadie defiende e5 y pierdes el peón."),
         ],
         "alt": [W("Ng4", "Ng4 también es buena: vuelve a atacar la dama. Bd6 es más simple: defiende e5 y prepara el enroque."),
                 W("Nc6", "Nc6 también es buena: entregas el peón y sigues algo mejor. Bd6 es más simple: lo defiende.")]},  # 2.9.2: pierde 2,3
        {"n": "Bc4", "isUser": False, "mn": 6, "exp": "Saca el alfil apuntando a f7."},
        {"n": "O-O", "isUser": True, "mn": 6,
         "exp": "Enroque en la jugada 6: rey a salvo antes de la 10, como dice tu regla. Y tu torre de f8 ya cuida f7.",
         "wrongs": [
             W("Bc5", "Bc5? Qxc5: tu alfil queda colgado de su dama en e3."),
             W("Be7", "Be7? Nxe5: tu alfil deja de defender e5 y pierdes el peón."),
         ],
         "alt": [W("Nc6", "Nc6 también es buena. Enrocar primero cumple tu regla.")]},
        {"n": "d3", "isUser": False, "mn": 7, "exp": "Abre su alfil de c1 y cuida e4."},
        {"n": "Nc6", "isUser": True, "mn": 7,
         "exp": "Sacas el último caballo y defiendes e5 por segunda vez.",
         "wrongs": [
             W("Bc5", "Bc5? Qxc5: su dama en e3 sigue mirando c5."),
             W("Ne4", "Ne4? dxe4: el peón de d3 cuida e4 y pierdes el caballo."),
         ]},
    ],
    "end": "Señal cumplida: rey enrocado en la jugada 6, caballos y alfil de d6 fuera, y quedas mejor (el motor da cerca de +0,8 a tu favor). Su dama ya se movió tres veces. Plan: h6 para que nada salte a g5, Na5 para cambiar su alfil de c4 (el que mira f7), Re8, y recién entonces tu alfil de c8. Si su dama va a otra casilla en la jugada 4, la idea es la misma: centro, piezas fuera y enroque.",
    "extra": True,
    "ownPlan": True,  # el final muestra su propio plan (estructura con e5, no la casa c6-e6 de la línea principal)
}


def build(D):
    op = next(o for o in D["REP"] if o["key"] == "escandinava")
    br = copy.deepcopy(BRANCH)
    d5 = copy.deepcopy(next(b for b in op["branches"] if b["id"] == "sc_nf3")["moves"][1])
    assert d5["n"] == "d5" and d5["isUser"]
    br["moves"][1] = d5
    # jugadas legales y alternativas/errores legales en su posición
    b = chess.Board()
    for m in br["moves"]:
        if m["isUser"]:
            for x in m.get("wrongs", []) + m.get("alt", []):
                b.parse_san(x["n"])
        b.push_san(m["n"])
    return op, br


def apply(D):
    op, br = build(D)
    op["branches"] = [b for b in op["branches"] if b["id"] != br["id"]]
    i = next(k for k, b in enumerate(op["branches"]) if b["id"] == AFTER) + 1
    op["branches"].insert(i, br)
    return D


if __name__ == "__main__":
    D = datos.load_data(datos.REPO_DIR)
    if "--check" in sys.argv:
        op, br = build(D)
        cur = next((b for b in op["branches"] if b["id"] == br["id"]), None)
        ok = cur == br
        print("rama_259 --check:", "OK" if ok else "FALLA (data/ no coincide con la rama)")
        sys.exit(0 if ok else 1)
    datos.write_data(apply(D))
    print("sc_2qf3 escrita en data/repertorio/escandinava.json")
