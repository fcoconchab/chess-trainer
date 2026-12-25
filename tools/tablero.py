"""
Cuentas de tablero para comprobar textos (v2.9.2). Independiente de la app: usa python-chess, no el código de index.html.

  cambio(b, mv)      puntos que gana quien come, si después los dos comen solo cuando les conviene
  mejor_captura(b)   (puntos, jugada) de la mejor captura de quien mueve
  tranquila(b)       quien mueve no gana 2 puntos o más comiendo: ahí se puede dar una cuenta
  pide(b)            quien acaba de mover ganaría 2 puntos o más si volviera a jugar: la cuenta todavía se puede mover
  cierre(b, line)    primer punto de la línea, desde el final del cambio, donde la cuenta ya no se mueve (None si no llega)
"""
import chess
V = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}


def saldo(b, me): return sum(V[p.piece_type] * (1 if p.color == me else -1) for p in b.piece_map().values())
def capturada(b, m): return chess.PAWN if b.is_en_passant(m) else (b.piece_type_at(m.to_square) if b.is_capture(m) else None)


def cambio(b, m):
    c = capturada(b, m)
    if c is None: return 0
    g = V[c] + (V[m.promotion] - 1 if m.promotion else 0); b.push(m)
    r = sorted((x for x in b.legal_moves if x.to_square == m.to_square and b.is_capture(x) and x.promotion in (None, chess.QUEEN)), key=lambda x: V[b.piece_type_at(x.from_square)])
    if r: g -= max(0, cambio(b, r[0]))
    b.pop(); return g


def cambio_directo(b, color, sq):
    """Lo que gana `color` si empieza a comer en sq, sin mirar quién está en jaque: un jaque que se responde no es una defensa menos."""
    v = V[b.piece_type_at(sq)] if b.piece_at(sq) else 0; a = sorted(b.attackers(color, sq), key=lambda q: (V[b.piece_type_at(q)], b.piece_type_at(q) == 6))
    if not a: return 0
    c = b.copy(stack=False); p = c.remove_piece_at(a[0]); c.set_piece_at(sq, p); return v - max(0, cambio_directo(c, not color, sq))


def mejor_captura(b):
    L = [(cambio(b, m), m) for m in list(b.legal_moves) if b.is_capture(m) and m.promotion in (None, chess.QUEEN)]
    return max(L, key=lambda x: x[0]) if L else (0, None)


def tranquila(b): return b.is_game_over() or mejor_captura(b)[0] < 2


def pide(b):
    if b.is_game_over(): return False
    c = b.copy(stack=False); c.turn = not c.turn; c.ep_square = None; return mejor_captura(c)[0] >= 2


def recorre(b, line):
    """Posiciones de la línea (la primera es b), hasta la primera jugada ilegal o el mate."""
    out = [b.copy()]
    for u in line:
        m = chess.Move.from_uci(u) if isinstance(u, str) else u; c = out[-1]
        if m not in c.legal_moves: break
        n = c.copy(); n.push(m); out.append(n)
        if n.is_checkmate(): break
    return out


def cierre(b, line, minimo=0, tope=10):  # minimo: jugadas que se muestran siempre (tu jugada y su respuesta); tope: más larga que eso no se cuenta
    P = recorre(b, line); cap = [None] + [capturada(P[i], P[i + 1].move_stack[-1]) for i in range(len(P) - 1)]
    if P[-1].is_checkmate(): return len(P) - 1
    vuelve = lambda i: cap[i] is not None and any(x.to_square == P[i].move_stack[-1].to_square for x in P[i].legal_moves)
    e = len(P) - 1
    while e > 0 and vuelve(e): e -= 1
    c = e
    while c > 0 and cap[c] is None: c -= 1
    def sigue(i):
        while i < len(P) and (vuelve(i) or not tranquila(P[i])): i += 1
        return i
    e = sigue(max(c if c else min(e, 3), min(minimo, len(P) - 1)))
    # quien acaba de mover todavía puede ganar algo: se mira cómo lo resuelve la línea. Si cae, la cuenta sigue hasta ahí
    while e < len(P) and pide(P[e]):
        k = sigue(e + 1)
        if k < len(P) and abs(saldo(P[k], b.turn) - saldo(P[e], b.turn)) < 2: break
        e = k
    return e if e < len(P) and e <= tope else None
