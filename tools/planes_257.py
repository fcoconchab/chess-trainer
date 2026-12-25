#!/usr/bin/env python3
"""
Planes de medio juego v2.5.7 (los llama tools/contenido_257.py).

- Londres: "El ataque e4-e5", desde el final de lon_main (tras 11.O-O) y de lon_qb6 / lon_2c5 (tras 12.O-O).
  El viejo "El ataque Ne5" (otra estructura: sin e4) pasa entero a la fase "planb".
- Escandinava: plan nuevo "Torre a d8 y la ruptura c5", desde el final de sc_nf3 / sc_bd2c6 (tras 12...O-O).

Cada ítem nuevo lleva "desde": {"rama": id, "jugadas": [...]}: su posición es el final de esa rama más esas
jugadas del rival. Los del plan B llevan "estructura": "otra". tools/verify_257.py lo comprueba, y comprueba
cada jugada con Stockfish (mismos criterios que tools/verify_252.py).
"""
import chess

PHASES_L = [
    ["historia", "Mira la historia", "Del final de tu apertura al ataque, paso a paso y con flechas."],
    ["ejecuta", "Ejecuta el plan", "Tus respuestas a lo que juegue el rival: ...Nxg3, ...c4, ...cxd4, ...f5."],
    ["castiga", "Castiga sus errores", "Cuando come en e5 o deja una pieza suelta."],
    ["planb", "Plan B: el salto Ne5", "Otra estructura: cuando el rival no te deja jugar e4."],
]
PHASES_S = [
    ["historia", "Mira la historia", "Del final de tu apertura a la ruptura c5."],
    ["momento", "¿Es el momento de c5?", "Primero la torre, después la ruptura."],
    ["ejecuta", "Ejecuta el plan", "Tus respuestas a lo que juegue el rival."],
    ["castiga", "Castiga sus errores", "Cuando rompe antes de tiempo o deja algo suelto."],
]

META_L = {
    "title": "El ataque e4-e5",
    "op": "Sistema Londres",
    "color": "w",
    "for": ["londres"],
    "simple": ("Tu peón de e5 es una cuña clavada en su campo: le quita la casilla f6 a su caballo, que es el que mejor "
               "defiende a su rey. Tu alfil de d3 ya apunta a h7. El plan es simple: rey a salvo, mantener la cuña, "
               "ganar espacio y sumar piezas cerca de su rey."),
    "pro": ("Es la estructura de tus dos líneas principales (con ...e6 y ...Bd6, y con ...Qb6 y ...c4). El motor da "
            "casi igualdad en la primera (+0,1) y ventaja clara en la segunda (+0,9 a +1,1). No hay mate forzado: la "
            "ventaja sale de responder bien a sus rupturas (...c4, ...cxd4, ...f5) y de no regalar tu alfil de d3."),
    "rules": [
        ["Tu cuña en e5", "El peón de e5 le quita f6 a su caballo y tu alfil de d3 apunta a h7. Mantenlos."],
        ["Si cambia con ...Nxg3", "Recaptura hxg3 y gana espacio con g4 antes de que juegue ...h5. Después, dama a e2."],
        ["Si juega ...c4", "Alfil a c2 (o b1): tiene que seguir mirando h7. Nunca a e2."],
        ["Si cambia en d4", "Recaptura con el caballo: Nxd4 destapa tu dama contra su caballo de h5."],
        ["Si juega ...f5", "Come al paso: exf6. Tu peón come el de f5 como si hubiera avanzado una sola casilla."],
        ["Contra ...Qb6 y ...c4", "Torre a e1 y caballo de d2 a f1 (y después a g3): más piezas cerca de su rey."],
        ["Si come en e5", "Cuenta: tu peón de d4, tu caballo de f3 y tu alfil defienden e5. Si come con un caballo, recupera y ganas una pieza."],
        ["Plan B", "Si el rival no te deja jugar e4, el plan es el salto Ne5: está en la última fase."],
    ],
    "phases": PHASES_L,
}
META_S = {
    "title": "Torre a d8 y la ruptura c5",
    "op": "Escandinava",
    "color": "b",
    "for": ["escandinava"],
    "simple": ("Tus peones c6 y e6 forman una casa firme. Con el rey ya enrocado, primero llevas una torre a la columna d "
               "y recién entonces rompes con c5. Si él quiere cambiar piezas, cambia: con menos piezas, menos ataque "
               "contra tu rey."),
    "pro": ("Con ...Bf5 fuera de la cadena y ...Bxc3, tu estructura es muy sólida. El blanco tiene un poco más de espacio "
            "(+0,2 a +0,3 según el motor) y la ruptura ...c5 con la torre en d8 iguala. Lo que no puedes hacer es "
            "apurar ...c5 sin esa preparación."),
    "rules": [
        ["Tu casa c6-e6", "Tus peones c6 y e6 frenan sus piezas. No los muevas sin motivo."],
        ["Primero una torre a d8", "Así la columna d queda tuya y la ruptura llega con apoyo."],
        ["Después, c5", "Con la torre en d8, c5 golpea su centro. Antes de eso, dxc5 y él queda mejor."],
        ["Si su caballo va a h4", "Alfil a e4: no le dejes doblarte los peones con Nxf5."],
        ["Si pone el alfil en d3", "Cambia: Bxd3. Menos piezas, menos ataque contra tu rey."],
        ["Si su caballo salta a e5", "Cámbialo: Nxe5."],
        ["Si rompe con d5 antes de tiempo", "Come: exd5 (o cxd5). Quedas mejor."],
        ["Si te regala algo", "Revisa siempre: un peón en g4 o un alfil en e6 sin defensa se comen."],
    ],
    "phases": PHASES_S,
}

LINE_L = "Plan Sistema Londres · "
LINE_S = "Plan Escandinava · "


def m(b, san):
    mv = b.parse_san(san)
    return {"from": chess.square_name(mv.from_square), "to": chess.square_name(mv.to_square), "san": b.san(mv)}


def alt(b, san, why):
    d = m(b, san); d["why"] = why; return d


def branch_end(D, key, bid):
    op = next(o for o in D["REP"] if o["key"] == key)
    br = next(x for x in op["branches"] if x["id"] == bid)
    b = chess.Board()
    for mv in br["moves"]:
        b.push_san(mv["n"])
    return b


class Item:
    """Arma un ítem reproduciendo las jugadas sobre un tablero (las casillas y la SAN salen del tablero)."""

    def __init__(self, D, key, bid, pre, iid, plan, phase, title, orient, line):
        self.b = branch_end(D, key, bid)
        last = None
        for s in pre:
            last = self.b.san(self.b.parse_san(s)); self.b.push_san(s)
        if last is None:
            op = next(o for o in D["REP"] if o["key"] == key)
            last = next(x for x in op["branches"] if x["id"] == bid)["moves"][-1]["n"]
        self.it = {"id": iid, "plan": plan, "phase": phase, "title": title, "fen": self.b.fen(), "orient": orient,
                   "line": line, "desde": {"rama": bid, "jugadas": list(pre)}, "steps": [], "last": last}

    def show(self, frames, ctx=None):
        out = []
        for f in frames:
            fr = {"say": f["say"]}
            if f.get("arrows"): fr["arrows"] = f["arrows"]
            if f.get("marks"): fr["marks"] = f["marks"]
            if f.get("mv"):
                fr["mv"] = m(self.b, f["mv"]); self.b.push_san(f["mv"])
            out.append(fr)
        st = {"kind": "show", "frames": out}
        if ctx: st["ctx"] = ctx
        self.it["steps"].append(st)

    def move(self, ask, hint, why, sols, alts=(), wrongs=(), opp=None, ctx=None, arrows=None):
        st = {"kind": "move", "ask": ask, "hint": hint, "why": why, "sols": [m(self.b, s) for s in sols]}
        if ctx: st["ctx"] = ctx
        if arrows: st["arrows"] = arrows
        if alts: st["alts"] = [alt(self.b, s, w) for s, w in alts]
        if wrongs: st["wrongs"] = [alt(self.b, s, w) for s, w in wrongs]
        self.b.push_san(sols[0])
        if opp:
            st["opp"] = m(self.b, opp); self.b.push_san(opp)
        self.it["steps"].append(st)

    def done(self):
        return self.it


def london_items(D):
    out = []
    A, B = ("londres", "lon_main"), ("londres", "lon_qb6")
    # ── historia (final de lon_main) ──
    x = Item(D, *A, [], "pl_l2_hist", "londres", "historia", "El ataque e4-e5, de principio a fin", "w", LINE_L + "Historia")
    x.show([
        {"say": "Terminó tu apertura: rey enrocado, peón en e5 y alfil en d3. Tu peón de e5 le quita f6 a su caballo, el que mejor defiende a su rey.",
         "arrows": [["e5", "f6", "g"], ["d3", "h7", "y"]], "marks": {"target": ["f6"]}},
        {"say": "Por eso su caballo terminó en h5, en el borde del tablero. Y tu alfil de d3 apunta a h7, al lado de su rey.",
         "arrows": [["d3", "h7", "y"]], "marks": {"target": ["h5", "h7"]}},
        {"say": "Él cambia su caballo por tu alfil de g3. Es lo que más se juega aquí.", "mv": "Nxg3"},
    ])
    x.move("Recaptura.", "Con el peón que va hacia el centro.",
           "hxg3: el peón va hacia el centro y se abre la columna h. Es la mejor del motor.",
           ["hxg3"], opp="g6")
    x.move("Gana espacio en su flanco de rey antes de que juegue ...h5.", "Un peón.",
           "g4: le quitas las casillas f5 y h5 a sus piezas y frenas su ...h5. Si él jugara ...h5 primero, g4 ya no serviría.",
           ["g4"], alts=[("Qe2", "Qe2 también es buena según el motor. Aquí practicas g4, que hay que jugar antes de ...h5.")],
           opp="a6", ctx="Jugó g6.")
    x.move("Suma la dama.", "A e2.",
           "Qe2: la dama defiende tu peón de e5 y queda lista para ir a e3. Tus piezas se acercan a su rey.",
           ["Qe2"], alts=[("Re1", "Re1 también es buena según el motor (defiende e5 con la torre).")], ctx="Jugó a6.")
    out.append(x.done())
    # ── ejecuta ──
    x = Item(D, *A, ["c4"], "pl_l2_c4", "londres", "ejecuta", "...c4 contra tu Bd3", "w", LINE_L + "Ejecuta")
    x.move("Su peón ataca tu alfil de d3. ¿Dónde lo pones?", "Que siga mirando h7.",
           "Bc2: sigue en la diagonal b1-h7, apuntando a su rey. Es la mejor del motor.",
           ["Bc2"], alts=[("Bb1", "Bb1 también sigue en la diagonal de su rey. Bc2 es un poco mejor según el motor.")],
           wrongs=[("Be2", "Be2 deja de mirar h7: el alfil tiene que seguir en la diagonal de su rey."),
                   ("Nxc4", "dxc4 y entregas el caballo por un peón.")],
           arrows=[["c2", "h7", "g"]])
    out.append(x.done())
    x = Item(D, *A, ["cxd4"], "pl_l2_cxd4", "londres", "ejecuta", "...cxd4: recaptura con el caballo", "w", LINE_L + "Ejecuta")
    x.move("Cambió en d4. ¿Con qué recapturas?", "Mira la diagonal de tu dama hacia h5.",
           "Nxd4: recuperas el peón y destapas tu dama contra su caballo de h5. Si Nxd4, Bxh7+ Kxh7 Qxh5+ y quedas con un peón de más.",
           ["Nxd4"], alts=[("Bxh7+", "Bxh7+ también funciona según el motor, pero es más complicado. Nxd4 primero.")],
           wrongs=[("cxd4", "cxd4 recupera el peón, pero desperdicias la idea: con Nxd4 tu dama apunta a su caballo de h5.")],
           arrows=[["d1", "h5", "g"]])
    out.append(x.done())
    x = Item(D, *A, ["f5"], "pl_l2_f5", "londres", "ejecuta", "...f5: come al paso", "w", LINE_L + "Ejecuta")
    x.move("Su peón de f pasó al lado del tuyo de e5. ¿Qué haces?", "Tu peón puede comerlo al paso.",
           "exf6 al paso: tu peón come el de f5 como si hubiera avanzado una sola casilla. Su enroque queda abierto y tus piezas entran por e5.",
           ["exf6"], wrongs=[("Re1", "Re1 deja que cierre el flanco de rey con su peón en f5. Come al paso: exf6."),
                             ("Qe2", "Qe2 deja que cierre el flanco de rey con su peón en f5. Come al paso: exf6.")])
    out.append(x.done())
    x = Item(D, *B, ["Qc7"], "pl_l2_qb6_re1", "londres", "ejecuta", "Contra ...Qb6: torre y caballo", "w", LINE_L + "Ejecuta")
    x.move("Lleva una torre al centro.", "La torre de f1.",
           "Rfe1: la torre deja libre f1 para tu caballo y, cuando se mueva tu alfil de e2, apoyará e5. Es la mejor del motor.",
           ["Rfe1"], alts=[("Bd1", "Bd1 también es buena según el motor. Aquí practicas Rfe1."),
                           ("Rfd1", "Rfd1 también es buena según el motor. Aquí practicas Rfe1.")],
           opp="b5")
    x.move("Ahora lleva el caballo de d2 hacia su rey.", "Por f1.",
           "Nf1: el caballo va a g3 o e3 y se suma al ataque. Es la mejor del motor.",
           ["Nf1"], alts=[("h4", "h4 también es buena según el motor (gana espacio)."),
                          ("Bd1", "Bd1 también es buena según el motor.")], ctx="Jugó b5.")
    out.append(x.done())
    x = Item(D, *B, ["f5"], "pl_l2_qb6_f5", "londres", "ejecuta", "Contra ...Qb6: ...f5", "w", LINE_L + "Ejecuta")
    x.move("Su peón de f pasó al lado del tuyo de e5. ¿Qué haces?", "Al paso, o golpea su peón de c4.",
           "exf6 al paso abre su enroque. b3 también es buena: ataca su peón de c4.",
           ["exf6", "b3"])
    out.append(x.done())
    # ── castiga ──
    x = Item(D, *A, ["Nxe5"], "pl_l2_nxe5", "londres", "castiga", "...Nxe5: cuenta los defensores", "w", LINE_L + "Castiga")
    x.move("Su caballo comió tu peón de e5. ¿Qué haces?", "¿Cuántas piezas tuyas defendían e5?",
           "Recupera: tu peón de d4, tu caballo de f3 y tu alfil de g3 defendían e5. Te comió un peón y tú le comes un caballo.",
           ["Nxe5", "dxe5", "Bxe5"])
    out.append(x.done())
    x = Item(D, *A, ["Nf4"], "pl_l2_nf4", "londres", "castiga", "...Nf4: pieza suelta", "w", LINE_L + "Castiga")
    x.move("Su caballo saltó a f4. ¿Qué haces?", "¿Quién lo defiende?",
           "Bxf4: el caballo estaba sin defensa. Ganas una pieza.", ["Bxf4"])
    out.append(x.done())
    x = Item(D, *B, ["Ncxe5"], "pl_l2_qb6_nxe5", "londres", "castiga", "Contra ...Qb6: ...Nxe5", "w", LINE_L + "Castiga")
    x.move("Su caballo comió tu peón de e5. ¿Qué haces?", "¿Cuántas piezas tuyas defendían e5?",
           "Recupera: tu peón de d4, tu caballo de f3 y tu alfil de f4 defendían e5. Ganas una pieza por un peón.",
           ["Nxe5", "Bxe5", "dxe5"])
    out.append(x.done())
    return out


def scandi_items(D):
    out = []
    C = ("escandinava", "sc_nf3")
    x = Item(D, *C, [], "pl_s_hist", "escandinava", "historia", "Torre a d8 y la ruptura c5", "b", LINE_S + "Historia")
    x.show([
        {"say": "Terminó tu apertura: rey enrocado y tus peones c6 y e6 forman una casa firme que frena sus piezas.",
         "arrows": [["c6", "d5", "g"], ["e6", "d5", "g"]]},
        {"say": "Tu plan: primero una torre a la columna d y después la ruptura c5, que golpea su peón de d4.",
         "arrows": [["f8", "d8", "g"], ["c6", "c5", "y"]], "marks": {"target": ["d4"]}},
        {"say": "Él saca el alfil a b4.", "mv": "Bb4"},
    ])
    x.move("Lleva una torre al centro.", "La columna d.",
           "Rfd8: tu torre toma la columna d y apoya la ruptura c5.",
           ["Rfd8"], alts=[("Rfc8", "Rfc8 también es buena según el motor. Aquí practicas la torre a d8."),
                           ("Rfe8", "Rfe8 también es buena según el motor. Aquí practicas la torre a d8.")],
           opp="a4")
    x.move("Ahora sí: golpea su centro.", "Un peón.",
           "c5: con tu torre en d8, la ruptura llega con apoyo. Si dxc5, Nxc5 y tus piezas quedan activas. Está entre las mejores del motor.",
           ["c5"], alts=[("h6", "h6 también es buena según el motor. Aquí practicas la ruptura c5."),
                         ("Rac8", "Rac8 también es buena según el motor. Aquí practicas la ruptura c5.")],
           ctx="Jugó a4.", arrows=[["c5", "d4", "y"]])
    out.append(x.done())
    x = Item(D, *C, ["h3"], "pl_s_h3", "escandinava", "momento", "¿Ya es el momento de c5?", "b", LINE_S + "¿Es el momento?")
    x.move("Él jugó h3. ¿Tu jugada?", "¿Ya tienes la torre en d8?",
           "Rfd8: primero la torre. La ruptura c5 llega después, con apoyo.",
           ["Rfd8"], alts=[("a5", "a5 también es buena según el motor."), ("Rfc8", "Rfc8 también es buena según el motor."),
                           ("Rac8", "Rac8 también es buena según el motor.")],
           wrongs=[("c5", "c5? dxc5: todavía no tienes la torre en d8. Aunque recuperes el peón, sus alfiles quedan muy activos y él toma ventaja.")])
    out.append(x.done())
    x = Item(D, *C, ["Nh4"], "pl_s_nh4", "escandinava", "ejecuta", "Su caballo persigue tu alfil", "b", LINE_S + "Ejecuta")
    x.move("Su caballo de h4 ataca tu alfil de f5. ¿Dónde lo pones?", "Que no te doble los peones.",
           "Be4: tu alfil sigue activo y no le dejas cambiarlo con Nxf5, que te doblaría los peones. Es la mejor del motor.",
           ["Be4"], alts=[("Rfe8", "Rfe8 también sirve según el motor, pero deja que te doble los peones con Nxf5.")])
    out.append(x.done())
    x = Item(D, *C, ["Bd3"], "pl_s_bd3", "escandinava", "ejecuta", "Quiere cambiar alfiles", "b", LINE_S + "Ejecuta")
    x.move("Puso el alfil en d3, frente al tuyo. ¿Qué haces?", "Menos piezas, menos ataque.",
           "Bxd3: cambias alfiles. Con menos piezas, menos ataque contra tu rey. Es la mejor del motor.",
           ["Bxd3"], alts=[("Rfd8", "Rfd8 también es buena según el motor."), ("Rac8", "Rac8 también es buena según el motor."),
                           ("h6", "h6 también es buena según el motor.")])
    out.append(x.done())
    x = Item(D, *C, ["Ne5"], "pl_s_ne5", "escandinava", "ejecuta", "Su caballo salta a e5", "b", LINE_S + "Ejecuta")
    x.move("Su caballo saltó a e5. ¿Qué haces?", "Cambia su pieza más activa.",
           "Nxe5: cambias su caballo activo. Con menos piezas, menos ataque contra tu rey. Es la mejor del motor.",
           ["Nxe5"], alts=[("Rfd8", "Rfd8 también es buena según el motor.")])
    out.append(x.done())
    x = Item(D, *C, ["d5"], "pl_s_d5", "escandinava", "castiga", "Rompe con d5 antes de tiempo", "b", LINE_S + "Castiga")
    x.move("Rompió con d5. ¿Qué haces?", "Come.",
           "exd5 (o cxd5, o Nxd5): su ruptura llegó antes de tiempo y quedas mejor. El motor da ventaja para ti.",
           ["exd5", "cxd5", "Nxd5"])
    out.append(x.done())
    x = Item(D, *C, ["g4"], "pl_s_g4", "escandinava", "castiga", "g4: un peón suelto", "b", LINE_S + "Castiga")
    x.move("Su peón de g4 ataca tu alfil. ¿Qué haces?", "¿Quién defiende ese peón?",
           "Bxg4: nadie defiende g4. Ganas un peón y su rey queda más abierto.", ["Bxg4"])
    out.append(x.done())
    x = Item(D, *C, ["Bxe6"], "pl_s_bxe6", "escandinava", "castiga", "Bxe6: un alfil regalado", "b", LINE_S + "Castiga")
    x.move("Su alfil comió tu peón de e6. ¿Qué haces?", "Recupera.",
           "Come el alfil: le diste un peón y él te dio un alfil. Ganas una pieza.", ["fxe6", "Bxe6"])
    out.append(x.done())
    return out


def apply(D):
    P, M = D["PLAN"], D["PLAN_META"]
    old_l = [it for it in P if it["plan"] == "londres" and not it["id"].startswith("pl_l2_")]
    for it in old_l:
        it["phase"] = "planb"
        it["line"] = LINE_L + "Plan B"
        it["estructura"] = "otra"
    keep = [it for it in P if not it["id"].startswith(("pl_l2_", "pl_s_"))]
    new_l, new_s = london_items(D), scandi_items(D)
    # orden: Londres nuevo, Londres plan B, Eslava, Escandinava
    lon_old = [it for it in keep if it["plan"] == "londres"]
    rest = [it for it in keep if it["plan"] != "londres"]
    D["PLAN"] = new_l + lon_old + rest + new_s
    first_l = branch_end(D, "londres", "lon_main")
    M["londres"] = dict(META_L, diagram={
        "fen": first_l.fen(), "arrows": [["e5", "f6", "g"], ["d3", "h7", "y"]], "marks": {"target": ["f6", "h7"]},
        "caption": "Tu peón de e5 le quita f6 a su caballo y tu alfil de d3 apunta a h7."})
    M["eslava"].setdefault("for", ["eslava", "otras_b"])
    first_s = branch_end(D, "escandinava", "sc_nf3")
    M["escandinava"] = dict(META_S, diagram={
        "fen": first_s.fen(), "arrows": [["f8", "d8", "g"], ["c6", "c5", "y"]], "marks": {"target": ["d4"]},
        "caption": "Torre a d8 y después la ruptura c5 contra su peón de d4. Tu casa c6-e6 aguanta."})
    # orden de claves estable: londres, eslava, escandinava
    D["PLAN_META"] = {k: M[k] for k in ("londres", "eslava", "escandinava")}
