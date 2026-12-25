#!/usr/bin/env python3
"""
Los textos contra el tablero (v2.9.2, al día con la 2.11.0). Abre la app, responde cada ejercicio, lee lo que sale en pantalla y comprueba cada
afirmación con python-chess: quién llega a una casilla, qué línea estaba libre, qué se pierde, si la cuenta quedó a mitad de camino,
si el texto habla de otra jugada. No usa el código de la app para comprobar (ver tablero.py).

  FALSO      una regla encontró algo que el tablero desmiente
  RELLENO    frases que no explican nada ("es la mejor, según el motor")
  SIN REGLA  una frase escrita por la app que ninguna regla cubre: al cambiar un generador hay que agregar aquí cómo se comprueba

  python tools/verify_textos.py                      todos los textos; termina en error si hay algo de lo anterior
  python tools/verify_textos.py --app CARPETA        otra copia de la app (por ejemplo, la versión anterior)
  python tools/verify_textos.py --tarjetas X.json    agrega lo que creó un teléfono, { cards, norm, amz } (partidas reales: no se suben al repo)
  python tools/verify_textos.py --muestra 40         imprime una muestra al azar para leerla a mano
  python tools/verify_textos.py --guardar X.json     guarda los textos extraídos · --desde X.json los relee sin abrir la app
"""
import argparse, asyncio, collections, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
from tablero import V, saldo, cambio, cambio_directo, capturada, mejor_captura, tranquila, pide, recorre, cierre
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = {"peón": 1, "caballo": 2, "alfil": 3, "torre": 4, "dama": 5, "rey": 6}; TS = {"peones": 1, "caballos": 2, "alfiles": 3, "torres": 4, "damas": 5}; CUANTOS = {"dos": 2, "tres": 3, "cuatro": 4, "cinco": 5}
P = r"(peón|caballo|alfil|torre|dama|rey)"; C = r"([a-h][1-8])"; SAN = r"((?:O-O-O|O-O|[KQRBN][a-h]?[1-8]?x?[a-h][1-8]|(?:[a-h]x)?[a-h][1-8])(?:=[QRBN])?[+#]?)"
UNO = r"(?:(?:tu |su )?(?:peón|caballo|alfil|torre|dama|rey)|(?:dos|tres|cuatro|cinco|\d+) (?:peones|caballos|alfiles|torres|damas))"; LISTA = "(" + UNO + "(?:, " + UNO + ")*(?: y " + UNO + ")?|nada)"
PC = r"(?:tu|su) (?:peón|caballo|alfil|torre|dama|rey) de [a-h][1-8]"; LUGARES = "(" + PC + "(?:, " + PC + ")*(?: [yo] " + PC + ")?)"; DICE = r"[^().]+\(" + SAN + r"\)"


def otra(fen): p = fen.split(); p[1] = "b" if p[1] == "w" else "w"; p[3] = "-"; return " ".join(p)
def con_turno(b, color): return b.copy(stack=False) if b.turn == color else chess.Board(otra(b.fen()))
cq = chess.parse_square; nm = chess.square_name
def linea(a, b): fa, ra, fb, rb = chess.square_file(a), chess.square_rank(a), chess.square_file(b), chess.square_rank(b); return "columna" if fa == fb else "fila" if ra == rb else "diagonal" if abs(fa - fb) == abs(ra - rb) else None
def entre(a, m, z): return m in chess.SquareSet(chess.between(a, z))
def tapan(b, a, c): return [nm(s) for s in chess.SquareSet(chess.between(a, c)) if b.piece_at(s)]
def lista(t):  # "dama y dos peones" -> cuántas de cada una
    n = collections.Counter()
    for x in re.findall(UNO, t):
        w = x.split(); w = w[1:] if w[0] in ("tu", "su") else w
        if w[-1] in T: n[T[w[-1]]] += 1
        else: n[TS[w[-1]]] += CUANTOS.get(w[0]) or int(w[0])
    return n
def lugares(t): return [(x.split()[0], T[x.split()[1]], cq(x.split()[3])) for x in re.findall(PC, t)]
def puede_ganar(b, color, min=2):
    n = con_turno(b, color); o = {}
    for m in list(n.legal_moves):
        if n.is_capture(m) and m.promotion in (None, chess.QUEEN) and n.piece_type_at(m.to_square) != 6:
            g = cambio(n, m)
            if g >= min: o.setdefault(m.to_square, set()).add(m.from_square)
    return o
def mates(b, color):
    n = con_turno(b, color); o = []
    for m in list(n.legal_moves):
        s = n.san(m)
        if s.endswith("#"): o.append(s[:-1])
    return o


class Caso:
    """Un texto con su contexto: posición, tu jugada, la respuesta, la línea y la buena."""
    def __init__(s, x):
        s.x = x; s.src = x["src"]; s.me = x["me"] == "w"; s.op = not s.me; s.amen = s.src == "dos-amenaza"; s.b0 = chess.Board(otra(x["fen"]) if s.amen else x["fen"]); s.jugada(x.get("u"), x.get("pun") or [])
        s.bm = None; s.bb = s.b0; s.BL = [s.b0]; n = x.get("best")
        if n:
            s.bm = s.b0.parse_san(n); s.BL = recorre(s.b0, x.get("bline") or [])
            if len(s.BL) < 2 or s.BL[1].move_stack[-1] != s.bm: s.BL = recorre(s.b0, [s.bm])
            s.bb = s.BL[1]
        s.todas = s.L + s.BL + recorre(s.b0, [s.b0.parse_san(x["played"]).uci()] + (x.get("ppun") or [])) if x.get("played") else s.L + s.BL
        for t in x.get("tabs") or []: s.todas = s.todas + recorre(chess.Board(t["fen"]), t["u"])
        k = re.match("Amenaza " + SAN, x["rows"][0][1]) if x.get("escrito") else None  # la pista de Defiende habla del tablero después de la amenaza
        if k: a = con_turno(s.b0, not s.b0.turn); s.todas = s.todas + recorre(a, [a.parse_san(k[1])])
        s.amz = None
        if x.get("amz"): s.amz = chess.Move.from_uci(x["amz"])
    def jugada(s, u, pun):
        s.u = chess.Move.from_uci(u) if u else None
        if s.u and s.u not in s.b0.legal_moves:
            q = chess.Move(s.u.from_square, s.u.to_square, chess.QUEEN); s.u = q if q in s.b0.legal_moves else None
        s.L = recorre(s.b0, ([s.u.uci()] if s.u else []) + list(pun)); s.a = s.L[1] if len(s.L) > 1 else s.b0; s.r = s.L[2].move_stack[-1] if len(s.L) > 2 else None; s.ar = s.L[2] if len(s.L) > 2 else s.a
    def quien(s, pron): return s.me if pron.lower() == "tu" else s.op if pron.lower() == "su" else None
    def es(s, b, color, p, sq): q = b.piece_at(cq(sq) if isinstance(sq, str) else sq); return bool(q) and q.color == color and q.piece_type == (T[p] if isinstance(p, str) else p)
    def at(s, b, color, sq): return set(b.attackers(color, cq(sq) if isinstance(sq, str) else sq))
    def caidas(s, L):
        """Lo que cae de cada lado hasta que la cuenta se asienta: (tuyas, de él, diferencia) o None si queda abierta."""
        k = cierre(L[0], [z.move_stack[-1].uci() for z in L[1:]], 2 if L is s.L and not s.amen else 1)
        if k is None: return None
        mia, suya = collections.Counter(), collections.Counter()
        for i in range(k):
            c = capturada(L[i], L[i + 1].move_stack[-1])
            if c: (suya if L[i].turn == s.me else mia)[c] += 1
        return mia, suya, saldo(L[k], s.me) - saldo(L[0], s.me), L[:k + 1]


REGLAS, PLANT = [], []
def regla(nombre, patron):  # se busca en cualquier texto, también en los escritos a mano
    def d(f): REGLAS.append((nombre, re.compile(patron), f)); return f
    return d
def plantilla(patron, donde="", nombre="no calza con el tablero"):  # frase completa que escribe la app; donde: fila en que se usa
    def d(f): PLANT.append((re.compile(patron + r"(?=\s|$)"), donde, f, nombre)); return f
    return d
def fijo(patron, donde=""): PLANT.append((re.compile(patron + r"(?=\s|$)"), donde, lambda m, c: None, ""))

# ═══════ Reglas que se buscan en todos los textos ═══════
@regla("línea que no estaba libre", r"[Ss]u " + P + " de " + C + " ya llegaba a " + C + r" por la (\w+), que estaba libre")
def _(m, c):
    f, t = cq(m[2]), cq(m[3]); b = tapan(c.b0, f, t); g = linea(f, t)
    if b: return "la tapaba " + ", ".join(b)
    if g != m[4]: return "es " + str(g)
@regla("salto, vecino o peón que no llega", r"[Ss]u " + P + " de " + C + r" (?:llega a " + C + r" de un salto|está al lado de " + C + "|cubre " + C + ")")
def _(m, c):
    t = m[3] or m[4] or m[5]
    if cq(m[2]) not in c.at(c.a, c.op, t) or not c.es(c.a, c.op, m[1], m[2]): return "no llega a " + t
@regla("no es jaque", r"Y llega con jaque")
def _(m, c):
    if not c.ar.is_check(): return "la respuesta no da jaque"
@regla("sin defensa, y la tiene", r"cuidaba " + C + r"\. Al moverse, lo dejó (?:solo|sin defensa)")
def _(m, c):
    d = c.at(c.a, c.me, m[1])
    if d: return "lo cuida " + ", ".join(map(nm, d))
    if c.u.from_square not in c.at(c.b0, c.me, m[1]): return "antes no lo cuidaba"
@regla("gratis, y tiene defensa", C + r" queda sin defensa: " + SAN + r" l[oa] come gratis")
def _(m, c):
    d = c.at(c.a, c.me, m[1])
    if d: return "lo defiende " + ", ".join(map(nm, d))
@regla("no se gana lo que dice", r"(?:Al moverl[oa], |: )" + SAN + r" (?:l[oa] gana|gana (?:el|la) " + P + " de " + C + ")")
def _(m, c):
    if c.r is None or cambio(c.a, c.r) < 1: return "el cambio ahí da %s" % (cambio(c.a, c.r) if c.r else "?")
@regla("no la cuidaba", r"Tu " + P + r" defendía (?:el|la) " + P + " de " + C)
def _(m, c):
    if c.u.from_square not in c.at(c.b0, c.me, m[3]) or c.b0.piece_type_at(c.u.from_square) != T[m[1]]: return "no la defendía"
@regla("nadie la cuidaba, y sí", r"que nadie cuidaba")
def _(m, c):
    if c.bm and c.at(c.bb, c.op, c.bm.to_square): return "la cuidaba " + nm(min(c.at(c.bb, c.op, c.bm.to_square)))
@regla("clavada que no existe", r"Ignoraste la clavada|El (?:peón|caballo|alfil) estaba clavado")
def _(m, c):
    if not c.b0.is_pinned(c.me, c.u.from_square): return "no estaba clavada"
    if c.u.to_square in c.b0.pin(c.me, c.u.from_square): return "clavada, pero esa jugada era legal: la clavada no explica la pérdida"
@regla("línea hacia el rey que no abrió", r"Abriste una línea hacia tu rey|por la línea de tu rey")
def _(m, c):
    k = c.ar.king(c.me); f = c.r.to_square if c.r else None
    if f is None or c.ar.piece_type_at(f) not in (3, 4, 5): return "quien da jaque no viene por una línea"
    if c.b0.piece_type_at(c.u.from_square) == 6: return "la línea ya estaba abierta: se movió el rey"
    if not entre(f, c.u.from_square, k): return "tu jugada no la abrió"
@regla("se lleva tu pieza, y el cambio es parejo", r"y después se lleva tu " + P)
def _(m, c):
    k = cierre(c.b0, [z.move_stack[-1].uci() for z in c.L[1:]]); z = c.L[k] if k else c.L[-1]; d = saldo(z, c.me) - saldo(c.b0, c.me)
    if d > -2: return "la cuenta termina en %+d" % d
@regla("pieza que come mal nombrada", r"^Su " + P + r"(?: de " + C + r")? se come tu " + P + r"(?: de " + C + ")?")
def _(m, c):
    b, r = (c.b0, c.u) if c.amen else (c.a, c.r)
    if r is None or b.piece_type_at(r.from_square) != T[m[1]] or capturada(b, r) != T[m[3]] or (m[2] and cq(m[2]) != r.from_square) or (m[4] and cq(m[4]) != r.to_square): return "la respuesta es " + (b.san(r) if r else "ninguna")
@regla("no es mate", r"^(?!.*a la siguiente jugada).*(?:es mate|Es jaque mate)\.")
def _(m, c):
    if not any(b.is_checkmate() for b in c.todas): return "ninguna línea termina en mate"
@regla("mal contados", r"[Aa] " + C + r" llegan (\d+)(?: del rival)? y lo cuida solo tu " + P)
def _(m, c):
    d = c.at(c.a, c.me, m[1])
    if len(c.at(c.a, c.op, m[1])) != int(m[2]): return "llegan %d" % len(c.at(c.a, c.op, m[1]))
    if len(d) != 1 or c.a.piece_type_at(min(d)) != T[m[3]]: return "lo cuidan " + ", ".join(map(nm, d))
@regla("no la atacaba", r"Su " + P + "(?: de " + C + ")? ya atacaba tu " + P + " de " + C)
def _(m, c):
    if not c.es(c.b0, c.me, m[3], m[4]) or not any(c.es(c.b0, c.op, m[1], q) and (not m[2] or q == cq(m[2])) for q in c.at(c.b0, c.op, m[4])): return "no la atacaba"
@regla("no la defendía nadie, y sí", r"no l[oa] defendía nadie")
def _(m, c):
    if c.u and c.at(c.a, c.op, c.u.to_square): return "lo defiende " + nm(min(c.at(c.a, c.op, c.u.to_square)))
@regla("no tapaba", r"Tu " + P + " de " + C + r" tapaba (?:la diagonal|a su " + P + ")")
def _(m, c):
    if c.r is None or cq(m[2]) != c.u.from_square or not entre(c.r.from_square, c.u.from_square, c.r.to_square): return "no tapaba esa línea"
@regla("no tapa", r"Tu rey tapa la columna de tu dama: a " + C)
def _(m, c):
    q = [z for z in c.b0.pieces(5, c.me) if linea(z, cq(m[1])) == "columna" and entre(z, c.u.to_square, cq(m[1]))]
    if not q or c.b0.piece_type_at(c.u.from_square) != 6: return "no la tapa"
# "Igual de buena según el motor" se midió con Stockfish 19 (profundidad 18 o más): lo que pierde contra la principal, en puntos de 100
IGUAL = json.load(open(os.path.join(REPO, "tools", "igual_292_datos.json"), encoding="utf-8"))
@regla("no es igual de buena", r"Igual de buena según el motor|es igual de fuerte")
def _(m, c):
    d = IGUAL.get(" ".join(c.b0.fen().split()[:4]) + " " + c.u.uci())
    if d is None: return "sin medir"
    if d >= 3: return "pierde %.1f" % d
def clavadas(b, color):
    """Piezas de `color` clavadas de verdad: una pieza rival de largo alcance las mira y justo detrás hay algo que vale más (o el rey)."""
    o = set()
    for a in chess.SQUARES:
        p = b.piece_at(a)
        if not p or p.color == color or p.piece_type not in (3, 4, 5): continue
        for q in b.attacks(a):
            z = b.piece_at(q)
            if not z or z.color != color or z.piece_type in (1, 6): continue
            ray = [s for s in chess.SquareSet(chess.ray(a, q)) if entre(a, q, s) and not tapan(b, q, s) and b.piece_at(s)]
            if ray and b.piece_at(ray[0]).color == color and (b.piece_type_at(ray[0]) == 6 or V[b.piece_type_at(ray[0])] > V[z.piece_type]): o.add(q)
    return o
@regla("clavada que no existe", r"(?<!Des)(?<!des)[Cc]lava(?:s|ndo|do|da)? (?:tu|su|el|la) (?:" + P + r"|Nf6)(?: de " + C + ")?|(?:manteniendo|mantiene|Mantienes) la clavada")
def _(m, c):
    if not c.x.get("escrito") or "NUNCA" in m.string[:m.start()]: return None  # una jugada que no se hizo
    for b in c.L[1:6]:
        k = clavadas(b, True) | clavadas(b, False)
        if (m[2] and cq(m[2]) in k) or (not m[2] and any(not m[1] or b.piece_type_at(q) == T[m[1]] for q in k)): return None
    return "nada queda clavado"
@regla("no había clavada", r"Desclava|(?:Rompes|quitarte) la clavada")
def _(m, c):
    if c.x.get("escrito") and not clavadas(c.b0, c.b0.turn): return "nada estaba clavado"
@regla("no todas están fuera", r"con todas tus piezas (?:activas|listas|desarrolladas|coordinadas)|todas tus piezas coordinadas|con tus piezas desarrolladas")
def _(m, c):
    if not c.x.get("escrito"): return None
    fila = 0 if c.me else 7; z = [q for q in c.a.pieces(2, c.me) | c.a.pieces(3, c.me) if chess.square_rank(q) == fila and chess.square_file(q) in (1, 2, 5, 6)]
    if z: return "sigue en casa " + ", ".join(map(nm, z))
@regla("obliga, y no", r"obliga al rey")
def _(m, c):
    if any(c.a.piece_type_at(z.from_square) != 6 for z in c.a.legal_moves): return "puede taparse o comer"
@regla("nombre interno de una rama", r"\b(?:lon|sc|esl|ob|ita|cla)_\w+")
def _(m, c): return m[0]
@regla("jaque doble", r"[Jj]aque doble")
def _(m, c):
    if len(c.a.checkers()) < 2: return "da jaque una sola pieza"
@regla("nadie la protege", r"dejando protegido " + C)
def _(m, c):
    if not c.at(c.a, c.me, m[1]): return "nada cuida " + m[1]
@regla("cuenta sin decir qué cae", r"al final pierdes (?:un|una|dos) \w+")
def _(m, c): return "dice puntos como si fueran piezas" if c.x.get("escrito") else None
@regla("no la come", r"[Ee]ntregas (?:el|la) " + P + r" por (?:un|una) " + P)
def _(m, c):
    if not c.x.get("escrito"): return None
    mias = [capturada(c.L[i], c.L[i + 1].move_stack[-1]) for i in range(len(c.L) - 1) if c.L[i].turn != c.me]; suyas = [capturada(c.L[i], c.L[i + 1].move_stack[-1]) for i in range(len(c.L) - 1) if c.L[i].turn == c.me]
    if T[m[1]] not in mias: return "no cae " + m[1]
    if T[m[2]] not in suyas and not any(z.to_square == c.L[-1].move_stack[-1].to_square and capturada(c.L[-1], z) == T[m[2]] for z in c.L[-1].legal_moves): return "no comes " + m[2]
@regla("no es la primera jugada", r"es una primera jugada")
def _(m, c):
    if c.b0.fullmove_number != 1 or c.b0.turn != c.me: return "es la jugada %d" % c.b0.fullmove_number
@regla("tu repertorio juega otra", r"[Tt]u (?:repertorio|línea)(?: ahora)?(?: contra 1\.\S+)? (?:juega|es|desarrolla primero(?: con)?|rompe antes en el centro con|completa el desarrollo con|mantiene el peón central con) " + SAN + r"(?=[.,: ]|$)")
def _(m, c):
    if c.x.get("escrito") and c.bm and c.b0.san(c.bm).rstrip("+#") != m[1].rstrip("+#"): return "juega " + c.b0.san(c.bm)
@regla("nombra otra jugada", r"^" + SAN + r"(\?|:| también| amenaza| es )(?: (?:\.\.\.)?" + SAN + r"(?=[ :.]))?")
def _(m, c):
    if not c.x.get("escrito") or c.u is None or c.x["src"] == "plan" and m[1].rstrip("+#") == (c.x.get("best") or "").rstrip("+#"): return None
    if c.b0.san(c.u).rstrip("+#") != m[1].rstrip("+#"): return "la jugada es " + c.b0.san(c.u)
    if m[2] == "?" and m[3]:
        try: c.a.parse_san(m[3])
        except ValueError: return "después no se puede jugar " + m[3]
REP = set()
@regla("no es de tu repertorio", r"Es tu jugada de repertorio")
def _(m, c):
    if (" ".join(c.b0.fen().split()[:4]), c.b0.san(c.u)) not in REP: return "esa posición o esa jugada no están en tus aperturas"
@regla("nombra otra jugada", r"la solución es " + SAN)
def _(m, c):
    if c.x.get("otra") and m[1].strip("+#") != c.x["otra"].strip("+#"): return "la solución es " + c.x["otra"]
buena = lambda c: c.bm is not None and c.fila in ("La buena", "La mejor", "Por qué")
@regla("explica otra jugada", r"^(?:Comes|Te comes|Eliminas) (?:el|la|un|su) " + P)
def _(m, c):
    if buena(c) and capturada(c.b0, c.bm) != T[m[1]]: return "la buena es " + c.x["best"]
@regla("explica otra jugada", r"[Tt]u " + P + r" y tu " + P + r" apuntan juntos a " + C)
def _(m, c):
    if buena(c) and not {T[m[1]], T[m[2]]} <= {c.bb.piece_type_at(z) for z in c.at(c.bb, c.me, m[3])}: return "después de %s no apuntan las dos a %s" % (c.x["best"], m[3])
@regla("explica otra jugada", r"^Tu " + P + r" (?!y |queda )")
def _(m, c):
    if buena(c) and c.src in ("momentos", "dos") and c.b0.piece_type_at(c.bm.from_square) != T[m[1]]: return "la buena es " + c.x["best"]
@regla("no ataca esa pieza", r"\b[Aa]taca(?:s|ndo|r)? (?:a )?(?:la|el) " + P + r"(?! de [a-h][1-8])")
def _(m, c):  # "Nf6 (la mejor, desarrolla y ataca la dama)": habla de la jugada nombrada antes del paréntesis; si no hay, de la del texto
    a = re.search(SAN + r" \([^()]*$", m.string[:m.start()]); b = c.b0.copy(stack=False)
    try: z = b.parse_san(a[1]) if a else c.u
    except ValueError: return None
    if z is None: return None
    n = b.san(z); b.push(z)
    if not any(b.color_at(q) == b.turn and b.piece_type_at(q) == T[m[1]] for q in b.attacks(z.to_square)): return n + " no ataca " + m[1]
@regla("no la cuida", r"\b[Ll][ao] " + P + " (?:protege|defiende|cuida) (?:tu|su) " + P + " de " + C)
def _(m, c):  # "la torre protege tu peón de e5", con otra pieza en medio
    if c.x.get("escrito") and c.u and not any(b.piece_type_at(q) == T[m[1]] for b in c.L[1:3] for q in b.attackers(True, cq(m[3])) | b.attackers(False, cq(m[3]))): return "ninguna " + m[1] + " llega a " + m[3]
@regla("se aleja del centro", r"[Rr]ecapturas? hacia el centro")
def _(m, c):
    if c.u and abs(chess.square_file(c.u.to_square) - 3.5) > abs(chess.square_file(c.u.from_square) - 3.5): return "va de %s a %s" % (nm(c.u.from_square), nm(c.u.to_square))
@regla("sí queda clavado", r"[Ss]u " + P + " de " + C + " no queda clavad[oa]")
def _(m, c):
    if c.u and any(c.a.is_pinned(k, cq(m[2])) for k in (True, False)): return "está clavado contra su rey"
@regla("no está al lado del rey", r"[Ll]a dama se pega al rey")
def _(m, c):
    if c.u and chess.square_distance(c.u.to_square, c.a.king(c.a.turn)) != 1: return "queda a %d casillas" % chess.square_distance(c.u.to_square, c.a.king(c.a.turn))
@regla("sí tiene apoyo", r"tu " + P + r" queda sin apoyo")
def _(m, c):
    if c.u and c.L[-1].attackers(c.me, c.u.to_square): return "lo cuida " + nm(min(c.L[-1].attackers(c.me, c.u.to_square)))
@regla("esa jugada no se puede", r"\(si (?:\d+\.)?" + SAN + r" viene")
def _(m, c):
    if c.x.get("escrito") and c.u:
        try: c.a.parse_san(m[1])
        except ValueError: return "no es legal"
@regla("ya no es tu línea", r"\b(?:tu Italiana|(?:de|con) tu propia línea|Salió de tu línea|que tú usas con blancas)")
def _(m, c): return "no está en tus aperturas"
@regla("sí puede moverse", P + r" de " + C + r", que no puede moverse")
def _(m, c):
    b = next((b for b in c.L[2:] if b.turn == c.me), None); z = [z for z in b.legal_moves if z.from_square == cq(m[2])] if b else []
    if z: return "puede ir a " + nm(z[0].to_square)
@regla("sí puede moverse otra", r"[Tt]u rey tiene que moverse")
def _(m, c):
    b = next((b for b in c.L[2:] if b.is_check()), None)
    if b is None: return "no hay jaque"
    if any(b.piece_type_at(z.from_square) != 6 for z in b.legal_moves): return "también puede jugar " + next(b.san(z) for z in b.legal_moves if b.piece_type_at(z.from_square) != 6)
@regla("la sigue cuidando", r"[Tt]u " + P + r" ya no cuida " + C)
def _(m, c):
    if c.u and (c.b0.piece_type_at(c.u.from_square) != T[m[1]] or c.u.from_square not in c.at(c.b0, c.me, m[2]) or c.u.to_square in c.at(c.a, c.me, m[2])): return "no dejó de cuidarla"
@regla("todavía puede enrocar", r"sin poder enrocar")
def _(m, c):
    if c.u and c.a.has_castling_rights(c.me): return "conserva el enroque"
@regla("no es un peón", r"un peón se come tu " + P)
def _(m, c):
    if c.r and (c.a.piece_type_at(c.r.from_square) != 1 or capturada(c.a, c.r) != T[m[1]]): return "la respuesta es " + c.a.san(c.r)
@regla("es un cambio: falta decir qué comes", r"\b(?:pierdes|regalas) (?:el|la|tu) " + P + r"(?! de| que)")
def _(m, c):
    if c.src == "aperturas" and c.x.get("escrito") and c.u and T[m[1]] != 1 and capturada(c.b0, c.u) and c.x.get("best") != c.b0.san(c.u) and " por " not in m.string and "comes" not in m.string and T[m[1]] == c.b0.piece_type_at(c.u.from_square) and c.r and c.r.to_square == c.u.to_square: return "antes comiste algo en " + nm(c.u.to_square)
@regla("lo primero que cae no es un peón", r"^\S+\? \S+ y pierdes (?:un|el|dos) peon?e?ó?n?e?s?")
def _(m, c):
    if c.r and capturada(c.a, c.r) not in (None, 1): return "la respuesta se come otra cosa: falta la línea"
MALAS = os.path.join(REPO, "tools", "malas_292_datos.json"); MALAS = json.load(open(MALAS, encoding="utf-8")) if os.path.exists(MALAS) else None
@regla("el motor no lo confirma", r"\b(?:pierdes|regalas|entregas|cae) (?:también )?(?:un|una|dos|el|la|tu) (peón|peones|caballo|alfil|torre|dama|pieza)")
def _(m, c):  # piezas netas que mide Stockfish tras la jugada mala (tools/malas_292.py): ni más ni bastante menos de lo que dice el texto
    if c.src != "aperturas" or not c.x.get("escrito") or not c.u or c.x.get("best") == c.b0.san(c.u) or MALAS is None: return None
    d = MALAS.get(" ".join(c.b0.fen().split()[:4]) + " " + c.u.uci())
    if "también" in m.string.split(":")[0]: return None  # una alternativa buena, no un error
    if d is None: return "falta medirla"
    if d[0] is None: return None
    v = {"peón": 1, "peones": 2, "torre": 5, "dama": 9}.get(m[1], 3)
    if d[0] <= -99: return None  # termina en mate
    k = max((i for i in range(1, len(c.L) - 1) if c.L[i].turn != c.me and capturada(c.L[i], c.L[i + 1].move_stack[-1])), default=None)  # la última captura suya que nombra el texto
    if v < 3 and d[0] >= 0 and (k is None or cambio(c.L[k], c.L[k + 1].move_stack[-1]) < 1): return "el motor recupera: neto %+d" % d[0]
    if v < 3 and d[0] <= -3 and not re.search(r"torre|alfil|caballo|dama|pieza|material", m.string): return "se queda corto: neto %+d" % d[0]
    if v >= 3 and not re.search(r" por |recuperas", m.string) and d[0] > -2: return "neto %+d" % d[0]
def mata(b, n):  # quien mueve da mate en n jugadas, juegue lo que juegue el otro
    for m in list(b.legal_moves):
        b.push(m); ok = b.is_checkmate() or n > 1 and not b.is_game_over() and all(mata(q, n - 1) for q in (recorre(b, [r])[1] for r in list(b.legal_moves))); b.pop()
        if ok: return True
    return False
@regla("la pista pide un jaque y no lo es", r"^Busca el jaque")
def _(m, c):
    if not any(c.b0.gives_check(c.b0.parse_san(x)) for x in c.x["sols"]): return "la solución es " + ", ".join(c.x["sols"])
@regla("sí es un jaque", r"^No es un jaque: quítale al rey la casilla que le queda")
def _(m, c):
    k = c.b0.king(not c.b0.turn); libres = [q for q in chess.SquareSet(chess.BB_KING_ATTACKS[k]) if not c.b0.attackers(c.b0.turn, q) and not c.es(c.b0, not c.b0.turn, 1, q)]
    for x in c.x["sols"]:
        b = c.b0.copy(); z = b.parse_san(x)
        if b.gives_check(z): return x + " da jaque"
        b.push(z)
        if len(libres) != 1 or not b.attackers(not b.turn, libres[0]): return "le quedan " + ", ".join(map(nm, libres))
@regla("no es mate en esas jugadas", r"[Mm]ate (?:del pasillo )?en (1|2|una|dos)\b|^Mate del pasillo\.")
def _(m, c):
    n = 2 if m[1] in ("2", "dos") else 1
    for x in c.x.get("sols") or []:
        b = c.b0.copy(); b.push_san(x)
        if b.is_checkmate() != (n == 1): return x + (" no es mate" if n == 1 else " ya es mate")
        if n == 2 and (b.is_game_over() or not all(mata(q, 1) for q in (recorre(b, [r])[1] for r in list(b.legal_moves)))): return x + " no fuerza el mate"
@regla("no acaba de jugar eso", r"^(?:Acaba de jugar|Jugó|Él jugó|El negro jugó|El blanco jugó) (?:\.\.\.)?" + SAN)
def _(m, c):
    x = m[1].rstrip("+#"); k = c.b0.king(not c.b0.turn)
    if x[0] == "O": return None if k and chess.square_file(k) == (6 if x == "O-O" else 2) else "no está enrocado"
    q = c.b0.piece_at(cq(re.findall(C, x)[-1]))
    if not q or q.color == c.b0.turn or q.piece_type != ("PNBRQK".index(x[0]) + 1 if x[0] in "NBRQK" else 1): return "esa pieza no está ahí"
@regla("no es esa captura", r"^¿Te comes (?:el|la) " + P + " de " + C + r" con " + SAN + r"\?")
def _(m, c):
    z = c.b0.parse_san(m[3])
    if not c.es(c.b0, not c.b0.turn, m[1], m[2]) or z.to_square != cq(m[2]): return "no la come"
@regla("no es una amenaza", r"^Amenaza " + SAN + r"( mate| y ganar material)?")
def _(m, c):
    b = con_turno(c.b0, not c.b0.turn)
    try: z = b.parse_san(m[1])
    except ValueError: return "no se puede jugar"
    if m[2] == " y ganar material" and cambio(b, z) < 2: return "gana %d" % cambio(b, z)
    b.push(z)
    if m[2] == " mate" and not b.is_checkmate(): return "no es mate"
@regla("no ahoga una sola", r"Una de estas dos jugadas ahoga")
def _(m, c):
    v = {k: recorre(c.b0, [c.b0.parse_san(x)])[1].is_stalemate() for k, x in c.x["opc"].items()}
    if sorted(v.values()) != [False, True] or v[c.x["resp"]]: return str(v)
@regla("no la tapan sus peones", r"^Sus peones le tapan la salida al rey")
def _(m, c):
    k = c.b0.king(not c.b0.turn); r = chess.square_rank(k) + (1 if chess.square_rank(k) == 0 else -1)
    for f in range(max(0, chess.square_file(k) - 1), min(7, chess.square_file(k) + 1) + 1):
        if not c.es(c.b0, not c.b0.turn, 1, chess.square(f, r)): return "no hay un peón en " + nm(chess.square(f, r))
BUENAS = os.path.join(REPO, "tools", "buenas_2110_datos.json"); BUENAS = json.load(open(BUENAS, encoding="utf-8")) if os.path.exists(BUENAS) else {}
LSAN = r"((?:" + SAN[1:-1] + r")(?:(?:, | y | o )(?:" + SAN[1:-1] + r"))*)"
@regla("no todas sirven", r"^Contra " + SAN + r" sirven (?:dos ideas: )?([^:]*?)(?:: | que |$|\.)")
def _(m, c):  # Defiende: la amenaza existe y cada jugada que nombra pierde menos de 6 puntos
    try: con_turno(c.b0, c.op).parse_san(m[1])
    except ValueError: return m[1] + " no es una amenaza"
    L = BUENAS.get(" ".join(c.b0.fen().split()[:4]), {})
    for x in re.findall(SAN, m.string[:m.string.index(". ")] if ". " in m.string else m.string.split(": si ")[0])[1:]:
        try: u = c.b0.parse_san(x).uci()
        except ValueError: return x + " no se puede jugar"
        if L.get(u, 99) >= 6: return "%s pierde %s" % (x, L.get(u, "más de 16"))
@regla("sí la ataca algo", r"sirven " + r"(.*): tu dama se va a una casilla donde nada la ataca")
def _(m, c):
    for x in re.findall(SAN, m[1]):
        b = c.b0.copy(); z = b.parse_san(x); b.push(z)
        if b.piece_type_at(z.to_square) != 5 or b.attackers(c.op, z.to_square): return x + " no"
@regla("pierde más que poco", r"^" + SAN + r" (?:no pierde nada|pierde poco), pero ")
def _(m, c):  # otra jugada buena de una apertura: pierde menos de 6 puntos
    v = BUENAS.get(" ".join(c.b0.fen().split()[:4]), {}).get(c.b0.parse_san(m[1]).uci())
    if v is None or v >= 6: return "%s pierde %s" % (m[1], v or "más de 16")
@regla("sí le queda una casilla", r"^" + SAN + r"\? " + SAN + r": su " + P + " ataca (?:tu|a tu) " + P + " de " + C + " y no le queda una casilla segura")
def _(m, c):
    b = c.b0.copy(); b.push_san(m[1]); b.push_san(m[2]); q = cq(m[5])
    if not c.es(b, c.me, m[4], q) or b.move_stack[-1].to_square not in b.attackers(c.op, q): return "no ataca esa pieza"
    for z in [z for z in list(b.legal_moves) if z.from_square == q]:
        g = V[capturada(b, z)] if b.is_capture(z) else 0; b.push(z); r = max([cambio(b, x) for x in list(b.legal_moves) if x.to_square == z.to_square] or [0]); b.pop()
        if g - r >= 0: return "puede ir a " + nm(z.to_square)
@regla("la cuenta no da un peón", r"después de " + SAN + " " + SAN + " " + SAN + r" te falta un peón")
def _(m, c):
    b = c.b0.copy(); b.push_san(re.match(SAN, m.string)[1]); n = saldo(b, c.me)
    for x in m.groups(): b.push_san(x)
    if saldo(b, c.me) - n != -1 or not tranquila(b): return "queda en %+d" % (saldo(b, c.me) - n)
@regla("no la tapa", r"[Tt]apar la (diagonal|columna) \(" + LSAN + r"\)")
def _(m, c):
    a = re.match(r"Contra " + SAN, m.string); k = con_turno(c.b0, c.op).parse_san(a[1]) if a else None
    if k: return next((x + " no la tapa" for x in re.findall(SAN, m[2]) if not entre(k.from_square, c.b0.parse_san(x).to_square, k.to_square)), None)
@regla("explica otra jugada", r"^Te enrocas")
def _(m, c):
    if buena(c) and not c.b0.is_castling(c.bm): return "la buena es " + c.x["best"]
@regla("llama pieza a un peón", r"[Pp]ieza gratis")
def _(m, c):
    if c.u and capturada(c.b0, c.u) == 1: return "come un peón"
@regla("pieza o casilla que no está", r"\b([Tt]u|[Ss]u|[Ee]l|[Ll]a|[Uu]na?) " + P + r" (?:de|en) " + C)
def _(m, c):
    k = c.quien(m[1])
    if m.string[:m.start()].endswith(("comió ", "¿Ya tienes ")) or m.string[m.end():].startswith(" ya no"): return None  # la pieza que ya no está, o que se pregunta si está
    if c.x.get("escrito") and m[1] in ("un", "una"): return None  # "un caballo de e5": una idea, no una pieza
    if not any((q := b.piece_at(cq(m[3]))) and q.piece_type == T[m[2]] and (k is None or q.color == k) for b in c.todas): return "en %s no hay %s" % (m[3], m[2])

# ═══════ Frases que escribe la app: cada una con su comprobación ═══════
# ── Señal ──
@plantilla(r"Tu " + P + r" (de|en) " + C + r" (?:tapa a tu " + P + ", que )?cuidaba " + C + r"\. (?:Ahora no la cuida nadie|Ahora ahí llegan (\d+) del rival y la cuidan? (?:solo )?" + LUGARES + r")\.")
def _(m, c):
    f, x = cq(m[3]), cq(m[5]); d0, d1 = c.at(c.b0, c.me, x), c.at(c.a, c.me, x)
    if m[2] == "de" and (f != c.u.from_square or not c.es(c.b0, c.me, m[1], f) or f not in d0 or c.u.to_square in d1): return "no dejó de cuidarla"
    if m[2] == "en" and (f != c.u.to_square or not c.es(c.a, c.me, m[1], f) or not any(c.es(c.a, c.me, m[4], q) and q not in d1 and entre(q, f, x) for q in d0)): return "no tapa a esa pieza"
    if m[6] is None: return "la cuida " + nm(min(d1)) if d1 else None
    if len(c.at(c.a, c.op, x)) != int(m[6]): return "llegan %d" % len(c.at(c.a, c.op, x))
    if {z[2] for z in lugares(m[7])} != d1 or not all(c.es(c.a, c.me, t, q) for _, t, q in lugares(m[7])): return "la cuidan " + ", ".join(map(nm, d1))
@plantilla(r"Tu " + P + " de " + C + r" tapaba la (\w+) de su " + P + " de " + C + " a " + C + r"\. Al irse, la abriste\.")
def _(m, c):
    f, g, x = cq(m[2]), cq(m[5]), cq(m[6])
    if f != c.u.from_square or not c.es(c.b0, c.me, m[1], f) or not c.es(c.a, c.op, m[4], g) or linea(g, x) != m[3] or not entre(g, f, x) or g in c.at(c.b0, c.op, x) or g not in c.at(c.a, c.op, x): return "no la tapaba"
@plantilla(r"Su " + P + " de " + C + " ya atacaba tu " + P + " de " + C + r" antes de que movieras\.")
def _(m, c):
    if not c.es(c.b0, c.op, m[1], m[2]) or not c.es(c.b0, c.me, m[3], m[4]) or cq(m[2]) not in c.at(c.b0, c.op, m[4]): return "no la atacaba"
@plantilla(r"Su " + P + " de " + C + " cuidaba su " + P + " de " + C + r"\.")
def _(m, c):
    if not c.es(c.b0, c.op, m[1], m[2]) or not c.es(c.b0, c.op, m[3], m[4]) or cq(m[2]) not in c.at(c.b0, c.op, m[4]): return "no la cuidaba"
@plantilla(r"Nadie cuidaba su " + P + " de " + C + r"\.")
def _(m, c):
    if not c.es(c.b0, c.op, m[1], m[2]) or c.at(c.b0, c.op, m[2]): return "sí la cuidaban"
    if not any(z.move_stack[-1].to_square == cq(m[2]) and z.turn == c.op for z in c.BL[1:]): return "la buena no la come"
@plantilla(r"Era un jaque: míralos siempre primero\.")
def _(m, c): return None if c.bb.is_check() else "no era jaque"
@plantilla(r"Era una captura: mira siempre primero qué puedes comer\.")
def _(m, c): return None if capturada(c.b0, c.bm) else "no era captura"
@plantilla(r"Tu peón avanzó dos casillas y quedó al lado del suyo: lo puede comer al paso\.")
def _(m, c): return None if c.a.is_en_passant(c.r) else "no es al paso"
fijo(r"Su " + P + " de " + C + r" (?:llega a " + C + r" de un salto|está al lado de " + C + "|cubre " + C + "|ya llegaba a " + C + r" por la \w+, que estaba libre)\."); fijo(r"Y llega con jaque\.")  # ya las cubre una regla
fijo(r"Primero para su amenaza\. Después busca la tuya\.")
# ── Qué pasó ──
@plantilla(r"[A-ZÁÉ][^.]* es mate\.")
def _(m, c): return None if c.ar.is_checkmate() else "la respuesta no es mate"
@plantilla(r"Le abres un mate que ya no puedes parar\.")
def _(m, c): return None if c.L[-1].is_checkmate() or c.x.get("sa", 0) <= -9000 else "no hay mate"
fijo(r"Su " + P + " de " + C + " se come tu " + P + r" de " + C + r"\.")
@plantilla(r"Su " + P + " se come tu " + P + " de " + C + r"\.")
def _(m, c): return None if c.r and c.a.piece_type_at(c.r.from_square) == T[m[1]] and capturada(c.a, c.r) == T[m[2]] and c.r.to_square == cq(m[3]) else "la respuesta es otra"
@plantilla(r"(?:Responde|Empieza con) " + DICE + r"\.")
def _(m, c): return None if c.r and c.a.san(c.r) == m[1] else "la respuesta es " + (c.a.san(c.r) if c.r else "ninguna")
@plantilla(r"Al final pierdes " + LISTA + "(?:; él, " + LISTA + r")?\.")
def _(m, c):
    k = c.caidas(c.L)
    if not k: return "la cuenta queda abierta"
    if k[2] > -2 or k[0] != lista(m[1]) or k[1] != lista(m[2] or ""): return "cae %s contra %s (%+d)" % (dict(k[0]), dict(k[1]), k[2])
@plantilla(r"Al final corona un peón\.")
def _(m, c):
    k = c.caidas(c.L); return None if k and k[2] <= -2 and any(z.move_stack[-1].promotion and z.turn == c.me for z in k[3][1:]) else "no corona"
@plantilla(r"Amenaza mate: " + DICE + r"\.", "Q")
def _(m, c):
    b, a = (c.b0, c.a) if c.amen else (c.a, c.ar)
    if a.is_check() or m[1] not in mates(a, c.op) or mates(b, c.op): return "no amenaza ese mate"
def ataca(c, a, antes, color, txt, jaque, directo=True):
    """directo: la pieza que movió es la que ataca. Si no, es otra pieza a la que esa jugada le abrió el paso o le quitó un defensor."""
    if jaque != a.is_check(): return "el jaque no calza"
    g, g0 = puede_ganar(a, color), puede_ganar(antes, color); movida = a.move_stack[-1].to_square
    for pron, t, q in lugares(txt):
        if not c.es(a, not color, t, q): return "en %s no está esa pieza" % nm(q)
        if q not in g: return "comer en %s no le gana 2 puntos" % nm(q)
        if q in g0: return "a %s ya la atacaba" % nm(q)
        if directo and movida not in a.attackers(color, q): return "la pieza que movió, en %s, no ataca %s" % (nm(movida), nm(q))
        if jaque and cambio_directo(a, color, q) < 2: return "%s está defendida: solo parece ganarla porque el rey está en jaque" % nm(q)
@plantilla(r"(Te da jaque y ataca|Ataca a la vez|Ataca) " + LUGARES + r"\.", "Q")
def _(m, c): return ataca(c, c.a if c.amen else c.ar, c.b0 if c.amen else c.a, c.op, m[2], "jaque" in m[1])
def ahora(c, a, antes, color, t, desde, lugar):
    g = puede_ganar(a, color); q = cq(re.search(C + "$", lugar)[1])
    if not c.es(a, color, t, desde) or cq(desde) not in g.get(q, ()): return "desde %s no la gana" % desde
    if a.move_stack[-1].to_square in a.attackers(color, q): return "la ataca la pieza que movió"
    return ataca(c, a, antes, color, lugar, a.is_check(), False)
@plantilla(r"Ahora su " + P + " de " + C + " puede comer (tu " + P + " de " + C + r")\.", "Q")
def _(m, c): return ahora(c, c.a if c.amen else c.ar, c.b0 if c.amen else c.a, c.op, m[1], m[2], m[3])
@plantilla(r"Te da jaque\.", "Q")
def _(m, c): return None if (c.a if c.amen else c.ar).is_check() else "no da jaque"
@plantilla(r"Tenías un mate y lo dejaste pasar\.")
def _(m, c): return None if c.x.get("s0", 0) >= 9000 or c.BL[-1].is_checkmate() else "no había mate"
@plantilla(r"Podías ganar " + LISTA + "(?: por " + LISTA + r")? y lo dejaste pasar\.")
def _(m, c):
    k = c.caidas(c.BL); return None if k and k[2] >= 2 and k[1] == lista(m[1]) and k[0] == lista(m[2] or "") else "la buena no gana eso"
fijo(r"Dejaste pasar una jugada mucho mejor\."); fijo(r"Perdiste mucha ventaja\.")
# ── La buena ──
B = "B"
@plantilla(r"Es jaque mate\.")
def _(m, c): return None if (c.bb if c.fila != "Qué te hace" else c.a).is_checkmate() else "no es mate"
@plantilla(r"Con ella das mate en (\d+)\.", B)
def _(m, c): return None if c.BL[-1].is_checkmate() and c.BL[-1].turn == c.op and len(c.BL) // 2 == int(m[1]) else "la línea no termina en ese mate"
@plantilla(r"Empieza un mate que él no puede parar\.", B)
def _(m, c): return None if c.x.get("s0", 0) >= 9000 else "no hay mate"
@plantilla(r"Paras su mate: amenazaba " + DICE + r"\.", B)
def _(m, c): return None if not c.b0.is_check() and m[1] in mates(c.b0, c.op) and not mates(c.bb, c.op) else "no paraba ese mate"
@plantilla(r"Te comes su " + P + "(?: de " + C + r")?(, que nadie cuidaba)?\.", B)
def _(m, c):
    if capturada(c.b0, c.bm) != T[m[1]] or (m[2] and c.bm.to_square != cq(m[2])): return "no come eso"
    if m[3] and (c.at(c.bb, c.op, c.bm.to_square) or c.at(c.b0, c.op, c.bm.to_square)): return "sí la cuidaban"
@plantilla(r"(?:Ganas|Con ella ganas) " + LISTA + "(?: por " + LISTA + r")?\.", B)
def _(m, c):
    k = c.caidas(c.BL); return None if k and k[2] >= 2 and k[1] == lista(m[1]) and k[0] == lista(m[2] or "") else "cae " + (("%s contra %s (%+d)" % (dict(k[1]), dict(k[0]), k[2])) if k else "sin cerrar")
@plantilla(r"Sacas tu " + P + " de " + C + ", que su " + P + r" atacaba\.", B)
def _(m, c):
    q = cq(m[2]); g = puede_ganar(c.b0, c.op).get(q, set())
    if c.bm.from_square != q or not c.es(c.b0, c.me, m[1], q) or not any(c.es(c.b0, c.op, m[3], z) for z in g): return "no estaba en peligro por esa pieza"
    if c.bm.to_square in puede_ganar(c.bb, c.op): return "donde llega también la comen"
@plantilla(r"Te comes su " + P + " de " + C + ", que atacaba tu " + P + " de " + C + r"\.", B)
def _(m, c):
    if c.bm.to_square != cq(m[2]) or not c.es(c.b0, c.op, m[1], m[2]) or not c.es(c.b0, c.me, m[3], m[4]) or cq(m[2]) not in c.at(c.b0, c.op, m[4]): return "no la atacaba"
@plantilla(r"Cuidas tu " + P + " de " + C + ", que su " + P + r" atacaba\.", B)
def _(m, c):
    q = cq(m[2])
    if not c.es(c.bb, c.me, m[1], q) or c.bm.to_square not in c.at(c.bb, c.me, q) or c.bm.from_square in c.at(c.b0, c.me, q): return "no la empieza a cuidar"
    if not any(c.es(c.b0, c.op, m[3], z) for z in c.at(c.b0, c.op, q)) or q in puede_ganar(c.bb, c.op): return "no la atacaba, o todavía la gana"
@plantilla(r"Tapas la (\w+) de su " + P + " a tu " + P + " de " + C + r"\.", B)
def _(m, c):
    q = cq(m[4])
    if not c.es(c.bb, c.me, m[3], q) or not any(c.es(c.b0, c.op, m[2], z) and linea(z, q) == m[1] and entre(z, c.bm.to_square, q) and z not in c.at(c.bb, c.op, q) for z in c.at(c.b0, c.op, q)): return "no tapa nada"
@plantilla(r"Te comes su " + P + " de " + C + ", que amenazaba ir a " + C + r"\.", B)
def _(m, c): return None if c.amz and c.amz.from_square == cq(m[2]) == c.bm.to_square and c.amz.to_square == cq(m[3]) and c.es(c.b0, c.op, m[1], m[2]) else "esa no era su amenaza"
@plantilla(r"Cuidas " + C + ", adonde quería ir su " + P + r"\.", B)
def _(m, c): return None if c.amz and c.amz.to_square == cq(m[1]) and c.es(c.b0, c.op, m[2], c.amz.from_square) and c.bm.to_square in c.at(c.bb, c.me, m[1]) else "no la cuida"
@plantilla(r"Tapas la (\w+) por donde su " + P + " iba a " + C + r"\.", B)
def _(m, c): return None if c.amz and c.amz.to_square == cq(m[3]) and linea(c.amz.from_square, c.amz.to_square) == m[1] and entre(c.amz.from_square, c.bm.to_square, c.amz.to_square) else "no la tapa"
@plantilla(r"Cambias tu " + P + " por su " + P + " de " + C + r"\.", B)
def _(m, c):
    k = c.caidas(c.BL); return None if k and c.bm.to_square == cq(m[3]) and k[0] == {T[m[1]]: 1} and k[1] == {T[m[2]]: 1} else "no es ese cambio"
@plantilla(r"Amenazas mate: " + DICE + r"\.", B)
def _(m, c): return None if not c.bb.is_check() and m[1] in mates(c.bb, c.me) and not mates(c.b0, c.me) else "no amenaza ese mate"
@plantilla(r"(Das jaque y atacas|Atacas a la vez|Atacas) " + LUGARES + r"\.", B)
def _(m, c): return ataca(c, c.bb, c.b0, c.me, m[2], "jaque" in m[1])
@plantilla(r"Ahora tu " + P + " de " + C + " puede comer (su " + P + " de " + C + r")\.", B)
def _(m, c): return ahora(c, c.bb, c.b0, c.me, m[1], m[2], m[3])
@plantilla(r"Das jaque\.", B)
def _(m, c): return None if c.bb.is_check() else "no da jaque"
@plantilla(r"Sacas a tu rey del jaque\.", B)
def _(m, c): return None if c.b0.is_check() and c.b0.piece_type_at(c.bm.from_square) == 6 else "no estaba en jaque"
@plantilla(r"Tapas el jaque con tu " + P + r"\.", B)
def _(m, c):
    k = list(c.b0.checkers()); return None if len(k) == 1 and entre(k[0], c.bm.to_square, c.b0.king(c.me)) and c.b0.piece_type_at(c.bm.from_square) == T[m[1]] else "no lo tapa"
@plantilla(r"Te enrocas: tu rey sale del centro\.", B)
def _(m, c): return None if c.b0.is_castling(c.bm) else "no se enroca"
@plantilla(r"Sacas tu (caballo|alfil) de " + C + r": una pieza más en juego\.", B)
def _(m, c): return None if c.bm.from_square == cq(m[2]) and c.es(c.b0, c.me, m[1], m[2]) and m[2] in ({True: ("b1", "g1"), False: ("b8", "g8")} if m[1] == "caballo" else {True: ("c1", "f1"), False: ("c8", "f8")})[c.me] else "no estaba en su casilla inicial"
def damas(c):
    b = c.bb; t = [z for z in b.legal_moves if z.to_square == c.bm.to_square and b.piece_type_at(z.from_square) == 5]
    if b.piece_type_at(c.bm.to_square) != 5 or not t: return None
    d = b.copy(); d.push(t[0]); r = [z for z in d.legal_moves if z.to_square == c.bm.to_square]
    if not r: return None
    d.push(r[0]); return saldo(d, c.me)
@plantilla(r"Si cambian damas, sigues (\d+) puntos arriba: con ventaja te conviene\.", B)
def _(m, c): return None if damas(c) == int(m[1]) else "quedas en %s" % damas(c)
@plantilla(r"Si cambian damas, nadie gana piezas\.", B)
def _(m, c): return None if damas(c) == saldo(c.b0, c.me) else "quedas en %s" % damas(c)
# ── Dos preguntas ──
@plantilla(r"Se come tu " + P + " de " + C + r"\.")
def _(m, c): return None if capturada(c.b0, c.x_amz()) == T[m[1]] and c.x_amz().to_square == cq(m[2]) else "no come eso"
Caso.x_amz = lambda c: c.amz if c.fila == "La peor" else c.u
@plantilla(r"Pierdes " + LISTA + "; él, " + LISTA + r"\. Quedas con (\d+) puntos? menos\.")
def _(m, c):
    t = c.x["tabs"][0]; L = recorre(chess.Board(t["fen"]), t["u"]); mia, suya = collections.Counter(), collections.Counter()
    for i in range(len(L) - 1):
        k = capturada(L[i], L[i + 1].move_stack[-1])
        if k: (suya if L[i].turn == c.me else mia)[k] += 1
    if mia != lista(m[1]) or suya != lista(m[2]) or saldo(L[0], c.me) - saldo(L[-1], c.me) != int(m[3]) or not tranquila(L[-1]): return "la cuenta no calza"
fijo(r"Nada suyo te hace daño serio ahora\. Sigue con tu plan\."); fijo(r"Esa jugada no es grave\. Aquí no había ninguna amenaza seria\."); fijo(r"Era una posición normal\. Tu jugada no regala nada\.")
# ── ¿Es segura? ──
@plantilla(DICE + r"\.", "Rival")
def _(m, c): return None if c.r and c.a.san(c.r) == m[1] else "la respuesta es otra"
@plantilla(r"Antes de soltar la pieza: ¿quién puede comer en " + C + r"(?:, y qué (?:gano yo|pasa si lo hace))?\?")
def _(m, c): return None if cq(m[1]) == (c.u.to_square if c.x.get("safe") else c.r.to_square) and (c.x.get("safe") or capturada(c.a, c.r)) else "ahí no come nadie"
@plantilla(r"Antes de soltar la pieza: ¿qué jaques tiene él\?")
def _(m, c): return None if c.ar.is_check() else "no era jaque"
def colgado(c):  # si comiste algo que vale lo mismo o más, que te recuperen ahí no es dejar algo colgado
    g = set(puede_ganar(c.a, c.op)); k = capturada(c.b0, c.u)
    if k and V[k] >= max([cambio(c.a, z) for z in list(c.a.legal_moves) if z.to_square == c.u.to_square and c.a.is_capture(z)] or [0]): g.discard(c.u.to_square)
    return "deja colgado " + ", ".join(map(nm, g)) if g else None
@plantilla(r"Nada del rival llega a " + C + r"\. No deja nada colgado\.")
def _(m, c): return "llega " + nm(min(c.at(c.a, c.op, m[1]))) if c.at(c.a, c.op, m[1]) else colgado(c)
@plantilla(r"L[oa] atacan? " + LUGARES + r", pero l[oa] defienden? " + LUGARES + r": si come, recuperas\.")
def _(m, c):
    t = c.u.to_square; a, d = {z[2] for z in lugares(m[1])}, {z[2] for z in lugares(m[2])}
    if a != c.at(c.a, c.op, t) or d != c.at(c.a, c.me, t): return "atacan %s y defienden %s" % (sorted(map(nm, c.at(c.a, c.op, t))), sorted(map(nm, c.at(c.a, c.me, t))))
    return colgado(c)
@plantilla(r"Comes su " + P + r"\. Si te come con " + LUGARES + r", es un cambio (parejo|a tu favor)\. No deja nada colgado\.")
def _(m, c):
    k = capturada(c.b0, c.u)
    if k != T[m[1]] or {z[2] for z in lugares(m[2])} != c.at(c.a, c.op, c.u.to_square): return "no calza"
    return colgado(c)
@plantilla(r"Nadie defiende " + C + ", pero tu jugada destapa tu " + P + " de " + C + " contra su " + P + r": primero tiene que salvar(?:la|se), y no le da tiempo de comer\.")
def _(m, c):
    f = cq(m[3]); q = [z for z in c.at(c.a, c.op, 0) | set(chess.SQUARES) if c.es(c.a, c.op, m[4], z) and f in c.at(c.a, c.me, z) and f not in c.at(c.b0, c.me, z)]
    if c.at(c.a, c.me, m[1]) or not q: return "no destapa nada"
fijo(r"No hace falta buscar peligros donde no hay\."); fijo(r"Antes de soltar, mira también lo que tu jugada destapa\.")
@plantilla(r"Ninguna pieza rival mira " + C + r": ni diagonales, ni columnas, ni saltos de caballo\.")
def _(m, c): return "llega " + nm(min(c.at(c.a, c.op, m[1]))) if c.at(c.a, c.op, m[1]) else None
@plantilla(r"Cuenta quién llega a " + C + r": (\d+) del rival, (\d+) tuy[oa]s?\.")
def _(m, c):
    a, d = len(c.at(c.a, c.op, m[1])), len(c.at(c.a, c.me, m[1])); return None if (a, d) == (int(m[2]), int(m[3])) else "son %d y %d" % (a, d)
@plantilla(r"Al comer, compara: su " + P + r" vale (más que|lo mismo que) tu " + P + r"\.")
def _(m, c): return None if capturada(c.b0, c.u) == T[m[1]] and c.b0.piece_type_at(c.u.from_square) == T[m[3]] else "no son esas"
# ── Radar ──
@plantilla(r"Cuenta en " + C + r": (\d+) atacantes? y (\d+) defensor(?:es)?\.")
def _(m, c):
    a, d = len(c.at(c.b0, c.op, m[1])), len(c.at(c.b0, c.me, m[1])); return None if (a, d) == (int(m[2]), int(m[3])) else "son %d y %d" % (a, d)
@plantilla(r"Ninguna pieza rival ataca a las tuyas\.")
def _(m, c):
    z = [q for q, p in c.b0.piece_map().items() if p.color == c.me and p.piece_type != 6 and c.at(c.b0, c.op, q)]; return "ataca " + nm(z[0]) if z else None
@plantilla(r"Atacadas: (.*)\. Ninguna está mal defendida\.")
def _(m, c):
    for x in m[1].split("; "):
        k = re.fullmatch("tu " + P + " de " + C + r" \((\d+) atacantes?, (\d+) defensor(?:es)?\)", x)
        if not k or not c.es(c.b0, c.me, k[1], k[2]) or (len(c.at(c.b0, c.op, k[2])), len(c.at(c.b0, c.me, k[2]))) != (int(k[3]), int(k[4])): return "mal contada: " + x
@plantilla(r"Su " + P + " de " + C + r" tiene (\d+) defensor(?:es)? \(" + LUGARES + r"\), y aun así ganas el cambio\.")
def _(m, c):
    d = c.at(c.b0, c.op, m[2]); return None if len(d) == int(m[3]) and {z[2] for z in lugares(m[4])} == d and any(c.b0.is_capture(z) and z.to_square == cq(m[2]) and cambio(c.b0, z) >= 1 for z in list(c.b0.legal_moves)) else "no calza"
@plantilla(r"Nadie defiende su " + P + " de " + C + r"\.")
def _(m, c): return "la defiende " + nm(min(c.at(c.b0, c.op, m[2]))) if c.at(c.b0, c.op, m[2]) else None
@plantilla(r"Lo que atacas está cubierto: (.*)\.$")
def _(m, c):
    for x in m[1].split("; "):
        k = re.fullmatch("su " + P + " de " + C + r" \(defensores: (\d+)\)", x)
        if not k or not c.es(c.b0, c.op, k[1], k[2]) or len(c.at(c.b0, c.op, k[2])) != int(k[3]) or not c.at(c.b0, c.me, k[2]): return "mal contada: " + x
@plantilla(r"No atacas ninguna pieza rival\.")
def _(m, c):
    z = [q for q, p in c.b0.piece_map().items() if p.color == c.op and p.piece_type != 6 and c.at(c.b0, c.me, q) and c.at(c.b0, c.op, q)]; return "atacas " + nm(z[0]) if z else None
fijo(r"Antes de cada jugada: ¿qué me atacan\? ¿qué hay gratis\?")
@plantilla(r"Atacantes: (\d+) · defensores: (\d+)\.")
def _(m, c):
    t = c.x["target"]; a, d = len(c.at(c.b0, c.me, t)), len(c.at(c.b0, c.op, t)); return None if (a, d) == (int(m[1]), int(m[2])) else "son %d y %d" % (a, d)


# ═══════ La cuenta del paso a paso ═══════
def cuenta(t, c):
    """Devuelve lo que está mal en el cierre del paso a paso."""
    if not t["end"]: return None
    L = recorre(chess.Board(t["fen"]), t["u"]); z = L[-1]; d = saldo(z, c.me) - saldo(L[0], c.me); e = t["end"]; caidas = any(L[i].is_capture(L[i + 1].move_stack[-1]) for i in range(len(L) - 1))
    if z.is_checkmate(): return None if "mate" in e else "termina en mate y no lo dice"
    m = re.search(r"Quedas con (\d+) puntos? menos", e)
    if m and -d != int(m[1]): return "son %+d" % d
    m = re.search(r"(?<!En total )Ganas (\d+) punto", e)
    if m and d != int(m[1]): return "son %+d" % d
    if "Cambio parejo" in e and (d or not caidas): return "no es parejo (%+d)" % d
    if re.search(r"^Nadie pierde piezas", e) and caidas and d: return "sí caen piezas"
    m = re.search(r"En total vas (\d+) puntos? (arriba|abajo)", e)
    if m and saldo(z, c.me) != int(m[1]) * (1 if m[2] == "arriba" else -1): return "en total son %+d" % saldo(z, c.me)
    if re.search(r"\d|parejo|Nadie pierde", e) and not tranquila(z):
        g, k = mejor_captura(z); return "cuenta a mitad: todavía %s jugar %s (+%d)" % ("puedes" if z.turn == c.me else "él puede", z.san(k), g)
    # la línea completa de donde salió: si más adelante cae algo, la cuenta tiene que llegar hasta ahí
    if not re.search(r"\d|parejo|Nadie pierde", e): return None
    x = c.x; todas = [x.get("full") or [], ([x["u"]] if x.get("u") else []) + (x.get("pun") or []), x.get("bline") or []]; lin = next((l for l in todas if len(l) >= len(t["u"]) and l[:len(t["u"])] == t["u"]), None)
    if lin is None:  # el cambio en una casilla: ahí termina la cuenta, o la línea del motor llega a lo mismo
        if not pide(z): return None
        P0 = recorre(chess.Board(t["fen"]), todas[1]); k = cierre(P0[0], [q.move_stack[-1].uci() for q in P0[1:]], 1)
        return None if k is not None and len(P0) > 1 and P0[1].move_stack[-1].uci() == t["u"][0] and abs(saldo(P0[k], c.me) - saldo(z, c.me)) < 2 else "queda algo por comer al final del cambio"
    P0 = recorre(chess.Board(t["fen"]), lin); k = cierre(P0[0], [q.move_stack[-1].uci() for q in P0[1:]], min(len(t["u"]), 2))
    if k is None: return "la línea no alcanza para dar una cuenta"
    if abs(saldo(P0[k], c.me) - saldo(z, c.me)) >= 2: return "la cuenta sigue: termina en %+d y no en %+d" % (saldo(P0[k], c.me) - saldo(L[0], c.me), d)


RELLENO = [r"Es la mejor, según el motor", r"Tenías que mirar qué podía hacer su", r"su amenaza ya no te hace daño\.$", r"^Antes de soltar, mira su mejor respuesta", r"^Te deja mucho peor\.$"]
def a_mano(app):
    """Los textos escritos a mano (en data/): se leen, y aquí se les busca lo que las reglas saben comprobar."""
    s = set(); lee = lambda f: json.load(open(os.path.join(app, "data", f), encoding="utf-8")) if os.path.exists(os.path.join(app, "data", f)) else []
    for m in lee("momentos.json") + lee("amenazas.json"): s |= {m.get(k) for k in ("que", "por", "sen", "txt")}
    for f in ("segura", "radar", "contar", "motivos", "mate1", "mate2", "defend", "convertir", "conceptos"):
        for it in lee(f + ".json"): s |= {it.get("why")} | {st.get("why") for st in it.get("steps", [])} | {x.get("why") for st in it.get("steps", []) for x in st.get("takeLose") or []}
    return {re.sub(r"\s+", " ", t).strip() for t in s if t}


def escritos(app):
    """Lo que se lee en Aperturas (también el final de cada variante, las láminas y el mapa) y en Plan de juego, y la pregunta y la pista de cada ejercicio.
    Está escrito a mano: se le aplican las reglas generales, cada texto con su posición. Los planes del final los mide tools/fines_292.py."""
    X = []; san = re.compile(SAN); dr = os.path.join(app, "data", "repertorio")
    def pon(src, id, b, me, mv, txt, sig, best=None, bline=(), **mas):
        if txt: X.append(dict(src=src, id=id, fen=b.fen(), me="w" if me else "b", u=mv.uci() if mv else None, pun=sig, best=best, bline=list(bline), t="", rows=[["", txt]], escrito=True, **mas))
    def sigue(b, mv, txt):  # la respuesta que nombra el texto de una jugada mala: "Nc6? dxc6 y pierdes el caballo"
        a = b.copy(); a.push(mv); o = []
        for s in san.findall(re.sub(r"^\S+\?", "", txt))[:6]:  # sin la jugada misma: «Nd5? exd5» no es Nd5 de los dos
            try: k = a.parse_san(s.rstrip("+#"))
            except ValueError: continue
            o.append(k.uci()); a.push(k)
        return o
    for f in sorted(os.listdir(dr)):
        o = json.load(open(os.path.join(dr, f), encoding="utf-8")); me = o["color"][0] == "w"
        for br in o["branches"]:
            b = chess.Board(); L = []
            for m in br["moves"]: L.append((b.copy(), b.parse_san(m["n"]))); b.push(L[-1][1])
            for i, m in enumerate(br["moves"]):
                a, mv = L[i]; id = "%s:%d" % (br["id"], i); luego = [z[1].uci() for z in L[i + 1:]]
                pon("aperturas", id, a, me, mv, m.get("exp"), luego, a.san(mv) if m.get("isUser") else None, [mv.uci()] + luego)
                for w in (m.get("wrongs") or []) + (m.get("alt") or []): k = a.parse_san(w["n"]); pon("aperturas", id + " " + w["n"], a, me, k, w.get("why"), sigue(a, k, w.get("why") or ""), a.san(mv), [mv.uci()] + luego)
            pon("final", br["id"], b, me, None, br.get("end"), [])
        for g in ("casa", "cuidado", "plan"):  # las láminas: cada frase con el tablero que se ve
            for n, x in enumerate((o.get("laminas") or {}).get(g) or []):
                f0 = x.get("fen0")
                for k, y in enumerate(x["c"] if "c" in x else [x]):
                    if not y.get("fen") or not {"k", "K"} <= set(y["fen"].split()[0]): continue  # la casa muestra solo tus piezas
                    a = chess.Board((f0 or y["fen"]).split()[0] + " w - - 0 1"); mv = chess.Move.from_uci("".join(y["mv"])) if y.get("mv") else None; f0 = y["fen"]
                    if mv: a.turn = a.color_at(mv.from_square)
                    else: a = chess.Board(y["fen"].split()[0] + (" w" if me else " b") + " - - 0 1")
                    pon("láminas", "%s %s %d:%d" % (o["key"], g, n + 1, k + 1), a, me, mv, y.get("di"), [])
        for v in (o.get("mapa") or {}).get("variantes") or []:
            for t in ("tu", "porque", "nota", "pie"): pon("mapa", v["rama"], chess.Board(v["fen"]), me, None, v.get(t), [])
    for it in json.load(open(os.path.join(app, "data", "plan.json"), encoding="utf-8")):
        b = chess.Board(it["fen"]); me = it["orient"] == "w"
        for n, st in enumerate(it["steps"]):
            id = "%s:%d" % (it["id"], n + 1)
            for fr in st.get("frames") or []:
                pon("plan", id, b, me, b.parse_san(fr["mv"]["san"]) if fr.get("mv") else None, fr["say"], [])
                if fr.get("mv"): b.push_san(fr["mv"]["san"])
            s0 = (st.get("sols") or [None])[0]; mv = b.parse_san(s0["san"]) if s0 else None
            for t in ("ask", "hint", "ctx"): pon("plan", id, b, me, None, st.get(t), [], sols=[z["san"] for z in st.get("sols") or []])
            pon("plan", id, b, me, mv, st.get("why"), [b_opp(b, mv, st)] if st.get("opp") else sigue(b, mv, st.get("why") or "") if mv else [], s0 and s0["san"], [mv.uci()] if mv else [])
            for w in (st.get("wrongs") or []) + (st.get("alts") or []): k = b.parse_san(w["san"]); pon("plan", id + " " + w["san"], b, me, k, w["why"], sigue(b, k, w["why"]), s0 and s0["san"], [mv.uci()] if mv else [])
            if mv:
                b.push(mv)
                if st.get("opp"): b.push_san(st["opp"]["san"])
    for f in ("motivos", "mate1", "mate2", "defend", "contar", "convertir", "conceptos", "radar"):  # la pregunta y la pista
        for it in json.load(open(os.path.join(app, "data", f + ".json"), encoding="utf-8")):
            b = chess.Board(it["fen"])
            for n, st in enumerate(it["steps"]):
                for t in ("ask", "hint"):
                    pon(f, "%s:%d" % (it["id"], n + 1), b, it["orient"] == "w", None, st.get(t), [], sols=[z["san"] for z in st.get("sols") or []],
                        opc={z["k"]: z["label"].split()[-1] for z in st.get("options") or []}, resp=st.get("answer"))
    return X
def b_opp(b, mv, st): a = b.copy(); a.push(mv); return a.parse_san(st["opp"]["san"]).uci()


def revisar(X, mano):
    falsos, relleno, sin, vistas = [], [], [], collections.Counter()
    for x in X:
        try: c = Caso(x)
        except Exception as e: falsos.append(("no se pudo leer", x["src"], x["id"], repr(e)[:80], "")); continue
        quien = x["id"] + (" " + x["u"] if x.get("u") else "")
        for fila, txt in x["rows"]:
            c.fila = fila; txt = txt.strip()
            if fila in ("La buena", "La mejor", "La peor"):
                m = re.match(DICE + r"\.\s*", txt)
                if m and x.get("t"):  # en pantalla la fila empieza con la jugada; en el texto guardado, no
                    esp = c.x["best"] if fila != "La peor" else c.b0.san(c.amz); txt = txt[m.end():]
                    if m[1] != esp: falsos.append(("nombra otra jugada", x["src"], quien, fila + ": " + m[0], "es " + esp))
            if not txt: continue
            pas = fila == "Esa vez" or (fila == "Señal" and any(r[0] == "Esa vez" for r in x["rows"]))  # habla de la jugada de la partida, no de la que respondió ahora
            if pas: c.jugada(c.b0.parse_san(x["played"]).uci(), x.get("ppun") or [])
            for nombre, pat, f in REGLAS:
                for m in pat.finditer(txt):
                    vistas[nombre] += 1; d = f(m, c)
                    if d: falsos.append((nombre, x["src"], quien, fila + ": " + txt, d))
            for p in RELLENO:
                if re.search(p, txt): relleno.append((p, x["src"], quien, fila + ": " + txt))
            if x.get("escrito"): continue
            # lo que escribe la app tiene que calzar entero con frases conocidas; lo escrito a mano se separa
            z = txt
            for h in sorted((h for h in mano if h and h in z), key=len, reverse=True): z = z.replace(h, " ", 1)
            z = z.strip()
            if x["src"] in ("motivos", "remates", "mate2", "defiende", "convertir", "conceptos", "nada") or re.match(r"^No (es|había) ", z) and x["src"] in ("radar", "nada"): z = ""
            if x["src"] == "radar" and x.get("kind") == "also": z = re.sub(r"^\S+ también gana\. La mejor según el motor es \S+?\.(?=\s|$)", "", z).strip()
            while z:
                k = [(m, f, n) for pat, donde, f, n in PLANT if (m := pat.match(z)) and (donde != "Q" or fila in ("Qué pasó", "Esa vez", "Qué te hace", "La peor")) and (donde != "B" or fila in ("La buena", "La mejor", "Por qué")) and (donde != "Rival" or fila == "Rival")]
                if not k: sin.append((x["src"], quien, fila + ": " + z)); break
                m, f, n = max(k, key=lambda q: q[0].end()); vistas["frases de la app"] += 1; am = c.a
                if fila == "La peor": c.jugada(c.amz.uci(), x.get("amzpun") or [])
                d = f(m, c)
                if fila == "La peor": c.jugada(x.get("u"), x.get("pun") or [])
                if d: falsos.append((n, x["src"], quien, fila + ": " + m[0], d))
                z = z[m.end():].strip()
            if pas: c.jugada(x.get("u"), x.get("pun") or [])
        for t in x.get("tabs") or []:
            d = cuenta(t, c); vistas["cierres del paso a paso"] += 1
            if d: falsos.append(("paso a paso", x["src"], quien, t["t"] + ": " + " · ".join(t["caps"][-2:]) + " → " + t["end"], d))
    return falsos, relleno, sin, vistas


async def extraer(app, tarjetas=None, solo=None):
    import e2e_254 as E
    from playwright.async_api import async_playwright
    srv = E.Server(app)
    try:
        async with async_playwright() as p:
            b, ctx, page, errs = await E.new_ctx(p, "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""); await E.boot(page, srv.url()); await page.wait_for_timeout(1500)
            await page.evaluate(open(os.path.join(REPO, "tools", "textos_292.js"), encoding="utf-8").read())
            X = await page.evaluate("([s, t]) => window.__textos(s, t)", [solo, tarjetas]); await b.close()
            if errs: raise SystemExit("errores en la página: %s" % errs[:3])
            return X
    finally: srv.close()


def repertorio(app):
    REP.clear(); d = os.path.join(app, "data", "repertorio")
    for f in os.listdir(d):
        for br in json.load(open(os.path.join(d, f), encoding="utf-8"))["branches"]:
            b = chess.Board()
            for m in br["moves"]:
                mv = b.parse_san(m["n"])
                if m.get("isUser"): REP.add((" ".join(b.fen().split()[:4]), b.san(mv)))
                b.push(mv)


def main():
    A = argparse.ArgumentParser(); A.add_argument("--app", default=REPO); A.add_argument("--tarjetas"); A.add_argument("--muestra", type=int, default=0); A.add_argument("--semilla", type=int, default=292); A.add_argument("--guardar"); A.add_argument("--desde"); A.add_argument("--todo", action="store_true"); a = A.parse_args()
    repertorio(a.app); tj = json.load(open(a.tarjetas, encoding="utf-8")) if a.tarjetas else None
    X = json.load(open(a.desde, encoding="utf-8")) if a.desde else asyncio.run(extraer(a.app, tj))
    if a.guardar: json.dump(X, open(a.guardar, "w", encoding="utf-8"), ensure_ascii=False)
    X += escritos(a.app)
    falsos, relleno, sin, vistas = revisar(X, a_mano(a.app)); n = None if a.todo else 4
    print("%d ejercicios respondidos · %d textos · %d comprobaciones" % (len(X), sum(1 for x in X for r in x["rows"] if r[1]), sum(vistas.values())))
    G = collections.defaultdict(list); [G[(f[0], f[1])].append(f) for f in falsos]
    for k in sorted(G): print("\nFALSO ·", k[0], "·", k[1], "·", len(G[k])); [print("   ", f[2], "|", f[3][:260], "|", f[4]) for f in G[k][:n]]
    for k, m in collections.Counter((r[0], r[1]) for r in relleno).items(): print("\nRELLENO ·", k[0], "·", k[1], "·", m)
    H = collections.defaultdict(list); [H[s[0]].append(s) for s in sin]
    for k in H: print("\nSIN REGLA ·", k, "·", len(H[k])); [print("   ", s[1], "|", s[2][:260]) for s in H[k][:None if a.todo else 6]]
    if a.muestra:
        F = [(x, f, t) for x in X for f, t in x["rows"] if t]; print("\nMUESTRA")
        for x, f, t in random.Random(a.semilla).sample(F, a.muestra): print("·", x["src"], "|", x["fen"], "|", "jugada", x.get("u"), "| sigue", " ".join((x.get("pun") or [])[:4]), "| buena", x.get("best") or "", "|", f + ":", t)
    print("\n%d falsos · %d de relleno · %d sin regla" % (len(falsos), len(relleno), len(sin))); sys.exit(1 if falsos or relleno or sin else 0)

if __name__ == "__main__": main()
