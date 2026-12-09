#!/usr/bin/env python3
"""
Contenido v2.5.7: aperturas (Londres y Escandinava, ramas principales) y planes de medio juego.

Aplica, en este orden y siempre desde el estado de main (idempotente: se puede correr más de una vez):
  1. Textos de apertura: 4 errores y 5 textos vagos (revisión del 9 dic 2026).
  2. Londres: lon_main, lon_qb6 y lon_2c5 (transpone a lon_qb6) terminan con tu rey enrocado.
  3. Escandinava: ramas nuevas 8.Ne4 y 8.Nd5 (respuesta: Qd8), y los textos que las anuncian.
  4. Planes de medio juego (ver tools/planes_257.py): Londres "El ataque e4-e5" desde el final de las ramas
     (el viejo "ataque Ne5" pasa a plan B) y Escandinava nuevo.

Todas las jugadas y afirmaciones están comprobadas con Stockfish en tools/verify_257.py.
Uso: python tools/contenido_257.py   (después: python tools/datos.py --check y python tools/verify_257.py)
"""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
import planes_257

REPO = datos.REPO_DIR


def op_of(D, key):
    return next(o for o in D["REP"] if o["key"] == key)


def br_of(D, key, bid):
    return next(b for b in op_of(D, key)["branches"] if b["id"] == bid)


def mv_of(br, mn, n, user=True):
    hits = [m for m in br["moves"] if m["mn"] == mn and m["n"] == n and bool(m["isUser"]) == user]
    assert len(hits) == 1, (br["id"], mn, n, len(hits))
    return hits[0]


# ───────────────────────── 1. textos ─────────────────────────
# Cada cambio se aplica en TODAS las ramas donde aparece el mismo texto (mismas posiciones compartidas).
WHY_FIX = [  # (apertura, jugada marcada como error, texto viejo que contiene, texto nuevo)
    ("londres", "Qg4", "Bb4+ llega con jaque", "Qg4? Nxg4: su caballo de f6 te come la dama."),
    ("londres", "Qb1", "Bxf4 aprovecha la debilidad", "Qb1? Bxf4 exf4: te quedan peones doblados y tu peón de d4 se debilita (después cxd4 y Qb6 lo atacan). El rival toma ventaja."),
    ("londres", "Qb3", "Bxg3 aprovecha la debilidad", "Qb3? c4: el peón ataca a la vez tu dama y tu alfil de d3. Pierdes tiempo y después cae tu peón de d4."),
    ("londres", "Qf3", "Qb6 aprovecha la debilidad", "Qf3? Qb6: su dama ataca tu peón de b2 y la tuya ocupa la casilla de tu caballo. Tienes que volver con Qd1 y pierdes tiempo."),
    ("londres", "Qf3", "Bg4 aprovecha la debilidad", "Qf3? Bg4: su alfil ataca tu dama con ganancia de tiempo y la saca de su sitio."),
    ("escandinava", "e5", "ataca tu torre de h8", "e5? Nxe5: pierdes el peón y además Bxf7+ gana otro con jaque. Pierdes material."),
    ("escandinava", "g6", "cambia el tuyo de d7", "g6? d5: tu peón de g7 ya no defiende tu caballo de f6 y, al abrirse la diagonal, Bxf6 lo gana. Pierdes una pieza."),
    ("escandinava", "b5", "Nxb5: su caballo come el peón y destapa su alfil de d2 contra tu dama (si cxb5, Bxa5). Pierdes un peón",
     "b5? Nxb5: su caballo come el peón y destapa su alfil de d2 contra tu dama (si cxb5, Bxa5). Tu dama tiene que huir y él queda muy adelantado en desarrollo."),
]
EXP_FIX = [  # (apertura, jugada tuya, texto viejo que contiene, texto nuevo)
    ("londres", "Bd3", "ya no está tapada", "Colocas el alfil apuntando a h7 y controlando e4. Con tus piezas menores fuera, ya puedes romper con e4."),
    ("londres", "Be2", "enrocar corto en la siguiente", "Sacas el alfil a una casilla sólida: completas el desarrollo y preparas el enroque corto."),
    ("escandinava", "c6", "retírala con Qd8", "Le quitas b5 y d5 a su caballo y le das a tu dama la salida a c7. Si igual salta Nd5 o Ne4, "
                                                 "no lo comas: tu dama está a tiro de su alfil de d2. Retírala con Qd8."),
]
END_FIX = [
    ("escandinava", "sc_bd2c6", "Llegaste a la misma posición que contra 5.Nf3: sigue igual con Bb4, Qc7, Nbd7 y enroque corto. "
                                "Si salta Nd5 o Ne4, no comas (tu dama está a tiro de su alfil de d2): retírala con Qd8."),
]
FIXED = []  # (apertura, rama, jugada n.º, jugada, tipo, texto) para el verificador


def fix_texts(D):
    for key, wn, old, new in WHY_FIX:
        hits = 0
        for b in op_of(D, key)["branches"]:
            for i, m in enumerate(b["moves"]):
                for w in m.get("wrongs", []):
                    if w["n"] == wn and (old in w["why"] or w["why"] == new):
                        w["why"] = new; hits += 1; FIXED.append((key, b["id"], i, m["n"], "wrong", wn))
        assert hits, ("texto no encontrado", key, wn, old)
    for key, n, old, new in EXP_FIX:
        hits = 0
        for b in op_of(D, key)["branches"]:
            for i, m in enumerate(b["moves"]):
                if m["isUser"] and m["n"] == n and (old in m.get("exp", "") or m.get("exp") == new):
                    m["exp"] = new; hits += 1; FIXED.append((key, b["id"], i, n, "exp", ""))
        assert hits, ("exp no encontrado", key, n, old)
    for key, bid, new in END_FIX:
        br_of(D, key, bid)["end"] = new
    # alternativa que el motor deja a más de 0,30 (Be2 en vez de 6.Ngf3 de lon_main): se quita en esa posición
    import chess
    def key_at(br, n_user):
        b = chess.Board()
        for m in br["moves"]:
            if m["isUser"] and m["n"] == n_user: return " ".join(b.fen().split()[:4])
            b.push_san(m["n"])
    k = key_at(br_of(D, "londres", "lon_main"), "Ngf3")
    for b in op_of(D, "londres")["branches"]:
        bb = chess.Board()
        for m in b["moves"]:
            if m["isUser"] and " ".join(bb.fen().split()[:4]) == k:
                m["alt"] = [a for a in m.get("alt", []) if a["n"] != "Be2"]
            bb.push_san(m["n"])
    # lon_2c5 6.Qc2: los dos errores citaban réplicas que no son las del motor; se usan los de lon_qb6 7.Qc2
    q = next(m for m in br_of(D, "londres", "lon_2c5")["moves"] if m["isUser"] and m["n"] == "Qc2")
    q["wrongs"] = [{"n": "Qxc4", "why": "Qxc4? dxc4 y entregas la dama por un peón."},
                   {"n": "Bxc4", "why": "Bxc4? dxc4 y entregas el alfil por un peón."}]


# ───────────────────────── 2. Londres hasta el enroque ─────────────────────────
def extend_london(D):
    lm = br_of(D, "londres", "lon_main")
    if lm["moves"][-1]["n"] == "e5":
        lm["moves"] += [
            {"n": "Be7", "isUser": False, "mn": 10, "exp": "Retira el alfil que atacaba tu peón de e5."},
            {"n": "O-O", "isUser": True, "mn": 11,
             "exp": "Enroque: tu rey queda a salvo y la torre se acerca al centro. Ahora empieza el medio juego con tu peón de e5 y tu alfil de d3 apuntando a h7.",
             "wrongs": [
                 {"n": "Bxh7+", "why": "Bxh7+? Kxh7 y después Ng5+ no funciona: su alfil de e7 controla g5. Entregas el alfil por un peón."},
                 {"n": "Qb3", "why": "Qb3? c4: el peón ataca a la vez tu dama y tu alfil de d3. Pierdes material."}],
             "alt": [
                 {"n": "Ng5", "why": "Ng5 es un poco mejor según el motor, pero deja tu rey en el centro. Tu línea enroca primero."},
                 {"n": "Qe2", "why": "Qe2 también es buena según el motor. Tu línea enroca primero."}]},
        ]
    lm["end"] = ("Señal de ataque: rey enrocado, peón en e5 y tu alfil de d3 apuntando a h7. "
                 "Plan: si cambia con Nxg3, recaptura hxg3 y gana espacio con g4 antes de que juegue h5; si juega c4, alfil a c2; "
                 "si cambia en d4, Nxd4; si juega f5, come al paso con exf6.")
    for bid in ("lon_qb6", "lon_2c5"):
        b = br_of(D, "londres", bid)
        if b["moves"][-1]["n"] == "e5":
            b["moves"] += [
                {"n": "Nd7", "isUser": False, "mn": 11, "exp": "El caballo se aparta del ataque de tu peón."},
                {"n": "O-O", "isUser": True, "mn": 12,
                 "exp": "Enroque: tu rey queda a salvo. Su caballo ya no está en f6 y empieza tu plan contra su flanco de rey.",
                 "wrongs": [
                     {"n": "Qh7+", "why": "Qh7+? Kxh7 y entregas la dama por un peón."},
                     {"n": "Bxc4", "why": "Bxc4? dxc4 y entregas el alfil por un peón."}],
                 "alt": [
                     {"n": "h4", "why": "h4 también es fuerte según el motor (gana espacio contra su rey), pero tu línea enroca primero."}]},
            ]
        b["end"] = ("Señal de ataque: rey enrocado y su caballo fuera de f6. "
                    "Plan: torre a e1 y caballo de d2 a f1 (y después a g3) para sumar piezas cerca de su rey; si juega f5, come al paso con exf6.")


# ───────────────────────── 3. Escandinava: 8.Ne4 y 8.Nd5 ─────────────────────────
def add_scandi(D):
    op = op_of(D, "escandinava")
    base = br_of(D, "escandinava", "sc_nf3")
    prefix = copy.deepcopy(base["moves"][:14])  # 1.e4 ... 7.Bd2 c6
    assert [m["n"] for m in prefix][-2:] == ["Bd2", "c6"]
    ids = {b["id"] for b in op["branches"]}
    qd8_wr_nd5 = [
        {"n": "cxd5", "why": "cxd5? Bxa5: su alfil de d2 te come la dama a cambio de un caballo."},
        {"n": "Nxd5", "why": "Nxd5? Bxa5: su alfil de d2 te come la dama."}]
    new = []
    if "sc_8nd5" not in ids:
        new.append({
            "id": "sc_8nd5", "name": "8.Nd5 (salta al centro)", "weight": 6, "extra": True,
            "moves": prefix + [
                {"n": "Nd5", "isUser": False, "mn": 8, "exp": "Su caballo salta a d5 y destapa su alfil de d2 contra tu dama."},
                {"n": "Qd8", "isUser": True, "mn": 8,
                 "exp": "Retiras la dama: estaba a tiro de su alfil de d2. No comas el caballo: si cxd5, Bxa5 y pierdes la dama.",
                 "wrongs": qd8_wr_nd5},
                {"n": "Nxf6+", "isUser": False, "mn": 9, "exp": "Cambia caballos con jaque."},
                {"n": "Qxf6", "isUser": True, "mn": 9,
                 "exp": "Recuperas con la dama: queda activa en f6 y tus peones del enroque siguen sanos.",
                 "alt": [{"n": "gxf6", "why": "gxf6 también es buena según el motor, pero deja los peones de tu enroque corto rotos. Tu línea es Qxf6."}]},
            ],
            "end": "Cambiaste caballos y tu dama quedó activa en f6. Plan: Nd7 y Be7 para enrocar corto. "
                   "Si 8.Ne4 Qd8 9.Nxf6+ Qxf6, llegas a esta misma posición.",
        })
    if "sc_8ne4" not in ids:
        new.append({
            "id": "sc_8ne4", "name": "8.Ne4 (la favorita del motor)", "weight": 8, "extra": True,
            "moves": prefix + [
                {"n": "Ne4", "isUser": False, "mn": 8, "exp": "Su caballo ataca tu caballo de f6 y destapa su alfil de d2 contra tu dama."},
                {"n": "Qd8", "isUser": True, "mn": 8,
                 "exp": "Retiras la dama: estaba a tiro de su alfil de d2. Es la misma retirada que contra Nd5.",
                 "wrongs": [
                     {"n": "Nxe4", "why": "Nxe4? Bxa5: su alfil de d2 te come la dama a cambio de un caballo."},
                     {"n": "Bb4", "why": "Bb4? tapa a tu dama, pero Nd6+ da jaque y después Nxb7: pierdes un peón y el enroque."}],
                 "alt": [{"n": "Qb6", "why": "Qb6 también sirve según el motor. Tu línea es Qd8, la misma retirada que contra Nd5."}]},
                {"n": "Ng3", "isUser": False, "mn": 9, "exp": "Su caballo ataca tu alfil de f5."},
                {"n": "Bg6", "isUser": True, "mn": 9,
                 "exp": "Retiras el alfil a g6: sigue mirando su lado de dama y no te deja peones doblados.",
                 "wrongs": [
                     {"n": "Bxc2", "why": "Bxc2? Qxc2 y entregas el alfil por un peón."},
                     {"n": "Bh3", "why": "Bh3? gxh3 y pierdes el alfil."}],
                 "alt": [
                     {"n": "Be4", "why": "Be4 también es buena según el motor. Tu línea es Bg6."},
                     {"n": "Bg4", "why": "Bg4 también es buena según el motor. Tu línea es Bg6."}]},
                {"n": "h4", "isUser": False, "mn": 10, "exp": "Avanza el peón de h para perseguir tu alfil con h5."},
                {"n": "Nh5", "isUser": True, "mn": 10,
                 "exp": "Tu caballo va a h5: frena su peón de h y tu alfil queda a salvo en g6.",
                 "wrongs": [
                     {"n": "h5", "why": "h5? Ne5 ataca tu alfil y lo manda a h7; tu peón de h5 queda débil y pierdes tiempo."}],
                 "alt": [
                     {"n": "Nbd7", "why": "Nbd7 también sirve según el motor. Tu línea es Nh5."}]},
            ],
            "end": "Tu alfil quedó a salvo y tu caballo frena su peón de h. Plan: Nd7, Be7 y enroque; si cambia en h5 o en g6, recupera y sigue igual.",
        })
    # se insertan después de sc_bd2c6 (las dos primeras siguen siendo las principales)
    i = next(k for k, b in enumerate(op["branches"]) if b["id"] == "sc_bd2c6") + 1
    op["branches"][i:i] = new


def main():
    D = datos.load_data(REPO)
    fix_texts(D)
    extend_london(D)
    add_scandi(D)
    planes_257.apply(D)
    datos.write_data(D, REPO)
    print("listo: data/ actualizado (correr python tools/datos.py --check y python tools/verify_257.py)")


if __name__ == "__main__":
    main()
