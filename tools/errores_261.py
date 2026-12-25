#!/usr/bin/env python3
"""
v2.6.1: errores creíbles en Aperturas.

Problema (auditoría del 21 dic 2026): en el modo guiado las opciones malas eran jugadas que nadie elige (b5, g5, Bh3...)
con un texto de fórmula, así que se acertaba sin pensar. Este script cambia SOLO esas: un error de "borde" (peón de
torre o de caballo, alfil o caballo a la orilla) con texto de fórmula corta. Los errores escritos a mano se quedan.

Para cada posición donde te toca, busca jugadas tentadoras para un jugador de tu nivel (jaque, comer, atacar la dama o
una pieza, sacar la dama temprano, desarrollar, peón central) que pierdan de verdad: al menos 0,80 peor que la mejor
según Stockfish, y que la mejor réplica gane material en las 4 jugadas siguientes (o dé mate). El texto se arma con la
réplica del motor ("Bg4? Qxg4: atacas la dama, pero nada defiende tu alfil").

Criterios de verify_257 para cada error nuevo: al menos 0,40 peor que la mejor (aquí se pide 0,80) y la réplica citada
es la mejor del motor. Cada posición deja como mucho 2 errores visibles en el modo guiado (los primeros de la lista).

Uso: python tools/errores_261.py --engine RUTA [--depth 16] [--workers 2]   (reescribe data/ con datos.py)
     python tools/errores_261.py --check      (data/ coincide con el caché y las jugadas son legales)
Resultados del motor: tools/errores_261_datos.json (se sube; sin posiciones nuevas no hace falta Stockfish)
"""
import argparse, glob, json, os, re, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
import datos
from tablero import capturada, cierre, recorre

REPO = datos.REPO_DIR
CACHE = os.path.join(REPO, "tools", "errores_261_datos.json")  # se sube: con él, --check y las pruebas reproducen data/ sin motor
EDGE = re.compile(r"^(?:[abgh][3-6]|[abgh]x[a-h][3-6]|B[ah][36]|B[ah]x?[36]|N[ah][36])$")
FORMULA = re.compile(r"^\S+\? .{1,40} y (pierdes|entregas|regalas|te comen) ")
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
NAME = {chess.PAWN: "peón", chess.KNIGHT: "caballo", chess.BISHOP: "alfil", chess.ROOK: "torre", chess.QUEEN: "dama", chess.KING: "rey"}
ART = {chess.PAWN: "un peón", chess.KNIGHT: "un caballo", chess.BISHOP: "un alfil", chess.ROOK: "una torre", chess.QUEEN: "la dama"}
LOSS_MIN, MAX_CAND, KEEP = 80, 7, 2
RELAX = (50, 12)  # segunda pasada en posiciones tranquilas: al menos 0,50 peor (verify_257 pide 0,40) y más candidatas


def key4(b):
    return " ".join(b.fen().split()[:4])


def replaceable(w):
    n = w["n"].rstrip("+#")
    return bool(EDGE.match(n)) and bool(FORMULA.match(w["why"])) and len(w["why"]) < 80


def material(b, color):
    return sum(VAL[p.piece_type] for p in b.piece_map().values() if p.color == color)


def temptation(b, m):
    """Qué tan tentadora es una jugada para un jugador de 300-500 (mayor = más tentadora)."""
    p = b.piece_at(m.from_square); s = 0.0
    if p.piece_type == chess.KING and not b.is_castling(m): return -9
    if b.is_castling(m): return -9  # enrocar casi nunca es un error que enseñe algo
    f, r = chess.square_file(m.to_square), chess.square_rank(m.to_square)
    if b.gives_check(m): s += 3
    if b.is_capture(m): s += 2.5
    a = b.copy(stack=False); a.push(m)
    tgt = [a.piece_at(t) for t in a.attacks(m.to_square)]
    if any(t and t.color != p.color and t.piece_type == chess.QUEEN for t in tgt): s += 3
    elif any(t and t.color != p.color and t.piece_type in (chess.KNIGHT, chess.BISHOP, chess.ROOK) for t in tgt): s += 1
    if p.piece_type == chess.QUEEN: s += 1.5
    home = 0 if p.color == chess.WHITE else 7
    if p.piece_type in (chess.KNIGHT, chess.BISHOP) and chess.square_rank(m.from_square) == home: s += 2
    if p.piece_type == chess.PAWN:
        s += 1.5 if f in (2, 3, 4, 5) else -3
    if p.piece_type in (chess.KNIGHT, chess.BISHOP) and f in (0, 7): s -= 2
    return s


def lista(tipos):
    """«una torre y dos peones», de mayor a menor."""
    c = sorted(set(tipos), key=lambda t: -VAL[t] * 10 - t); n = {t: tipos.count(t) for t in c}
    L = [ART[t] if n[t] == 1 else "%s %ss" % ({2: "dos", 3: "tres"}.get(n[t], n[t]), {1: "peone", 5: "dama"}.get(t, NAME[t] + ("e" if t == chess.BISHOP else ""))) for t in c]
    return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " y " + L[-1]


def cuidaba(san, ysan, a, y, pt, whatlost):
    """La pieza que movió defendía la casilla que ahora comen. Solo dice "sin defensa" si de verdad nadie recaptura."""
    c = a.copy(stack=False); c.push(y)
    la = "la" if pt in (chess.QUEEN, chess.ROOK) else "lo"
    sola = not any(x.to_square == y.to_square for x in c.legal_moves)
    return "%s? %s: tu %s cuidaba %s y, al mover%s, %s." % (san, ysan, NAME[pt], chess.square_name(y.to_square), la,
        "nadie más lo defiende" if sola else "ya no alcanza la defensa: al final pierdes " + whatlost)


def explain(b, m, pv, mate):
    """Texto corto del error a partir de la línea del motor. None si no se explica en simple."""
    san = b.san(m); me = b.turn
    a = b.copy(stack=False); a.push(m)
    if not pv: return None
    y = pv[0]
    if y not in a.legal_moves: return None
    ysan = a.san(y)
    if mate:
        return "%s? %s y te dan mate en pocas jugadas." % (san, ysan)
    # qué piezas caen de cada lado hasta que la cuenta se asienta (tablero.cierre); si no se asienta, sin texto
    line = [m] + list(pv); k = cierre(b, line, 2)
    if k is None: return None
    P = recorre(b, line); mia, suya = [], []
    for i in range(k):
        t = capturada(P[i], P[i + 1].move_stack[-1])
        if t: (suya if P[i].turn == me else mia).append(t)
    for t in list(suya):  # lo que se cambia por algo igual no se cuenta (caballo y alfil valen lo mismo)
        q = next((x for x in mia if VAL[x] == VAL[t]), None)
        if q: mia.remove(q); suya.remove(t)
    lost = sum(VAL[t] for t in mia) - sum(VAL[t] for t in suya)
    if lost < 1 or not mia: return None
    cap = a.piece_at(y.to_square)
    moved = b.piece_at(m.from_square)
    what = ART.get(cap.piece_type) if cap and cap.color == me else None
    whatlost = lista(mia) + (" por " + lista(suya) if suya else "")  # piezas, nunca puntos: «un alfil por un peón», no «dos peones»
    if cap and cap.color == me and y.to_square == m.to_square:
        attacked_q = any((t := a.piece_at(s)) and t.color != me and t.piece_type == chess.QUEEN for s in a.attacks(m.to_square))
        taker = a.piece_at(y.from_square)
        who = "su %s de %s" % (NAME[taker.piece_type], chess.square_name(y.from_square))
        mine = NAME[moved.piece_type]
        if lost < VAL[moved.piece_type] and not b.is_capture(m):  # te recuperan algo: no decir que pierdes la pieza entera
            return "%s? %s y al final pierdes %s." % (san, ysan, whatlost)
        if b.is_capture(m):
            got = b.piece_at(m.to_square) or chess.Piece(chess.PAWN, not me)  # al paso: peón
            if VAL[moved.piece_type] > VAL[got.piece_type] and lost >= VAL[moved.piece_type] - VAL[got.piece_type]:
                return "%s? %s: %s te recupera y entregas tu %s por %s." % (san, ysan, who, mine, ART[got.piece_type])
            return "%s? %s: comes, pero %s te recupera y al final pierdes %s." % (san, ysan, who, whatlost)
        if attacked_q and moved.piece_type == chess.QUEEN and taker.piece_type == chess.QUEEN:
            return "%s? %s: pones tu dama frente a la suya y nada la defiende." % (san, ysan)
        if attacked_q and taker.piece_type == chess.QUEEN:
            return "%s? %s: atacas la dama, pero nada defiende tu %s." % (san, ysan, mine)
        if attacked_q:
            return "%s? %s: atacas la dama, pero %s se come tu %s." % (san, ysan, who, mine)
        return "%s? %s: %s se come tu %s." % (san, ysan, who, mine)
    if cap and cap.color == me and b.is_attacked_by(not me, y.to_square) and VAL[cap.piece_type] >= 3 and lost >= VAL[cap.piece_type]:
        fem = cap.piece_type in (chess.ROOK, chess.QUEEN)
        return "%s? %s: tu %s de %s ya estaba atacad%s y no %s salvaste." % (san, ysan, NAME[cap.piece_type], chess.square_name(y.to_square), "a" if fem else "o", "la" if fem else "lo")
    if cap and cap.color == me:
        # ¿la pieza que movió defendía esa casilla?
        if b.is_attacked_by(me, y.to_square) and m.from_square in b.attackers(me, y.to_square) and m.to_square not in a.attackers(me, y.to_square):
            return cuidaba(san, ysan, a, y, moved.piece_type, whatlost)
        if lost != VAL[cap.piece_type]: return "%s? %s y al final pierdes %s." % (san, ysan, whatlost)  # cae más, o recuperas algo
        return "%s? %s y pierdes %s." % (san, ysan, what)
    if a.gives_check(y):
        return "%s? %s, con jaque, y al final pierdes %s." % (san, ysan, whatlost)
    return "%s? %s y al final pierdes %s." % (san, ysan, whatlost)


_eng = None
def worker_init(path, depth):
    global _eng, _depth
    _eng = chess.engine.SimpleEngine.popen_uci(path); _eng.configure({"Threads": 1, "Hash": 256}); _depth = depth


def analyse(job):
    """job: (fen, sans a evitar[, relajado]). Devuelve candidatos con texto, ordenados por tentación."""
    fen, avoid = job[0], job[1]
    loss_min, max_cand = RELAX if len(job) > 2 and job[2] else (LOSS_MIN, MAX_CAND)
    b = chess.Board(fen)
    lim = chess.engine.Limit(depth=_depth)
    best = _eng.analyse(b, lim)
    bv = best["score"].pov(b.turn).score(mate_score=100000)
    cands = sorted((m for m in b.legal_moves if b.san(m) not in avoid), key=lambda m: -temptation(b, m))
    cands = [m for m in cands if temptation(b, m) > 0][:max_cand]
    out = []
    for m in cands:
        r = _eng.analyse(b, lim, root_moves=[m])
        sc = r["score"].pov(b.turn)
        v = sc.score(mate_score=100000)
        if bv - v < loss_min: continue
        pv = r.get("pv", [])[1:]
        mate = sc.is_mate() and sc.mate() < 0
        txt = explain(b, m, pv, mate)
        if txt: out.append({"n": b.san(m), "why": txt, "loss": bv - v, "t": temptation(b, m)})
    return fen, {"best": bv, "c": out}


def collect(D):
    """Posiciones donde te toca (FEN completo) con sus jugadas, alternativas y errores."""
    pos = {}
    for grp in ("REP", "LATER"):
        for op in D.get(grp) or []:
            for br in op["branches"]:
                b = chess.Board()
                for m in br["moves"]:
                    if m["isUser"]:
                        k = key4(b); e = pos.setdefault(k, {"fen": b.fen(), "avoid": set()})
                        e["avoid"].add(m["n"]); e["avoid"].update(x["n"] for x in m.get("alt", [])); e["avoid"].update(x["n"] for x in m.get("wrongs", []) if not replaceable(x))
                    b.push_san(m["n"])
    return pos


def apply(D, cache):
    n_rep = n_add = 0
    for grp in ("REP", "LATER"):
        for op in D.get(grp) or []:
            for br in op["branches"]:
                b = chess.Board()
                for m in br["moves"]:
                    if m["isUser"]:
                        res = cache.get(key4(b))
                        if res is not None:
                            keep = [w for w in m.get("wrongs", []) if not replaceable(w)]
                            used = {m["n"]} | {x["n"] for x in m.get("alt", [])} | {w["n"] for w in keep}
                            new = [c for c in res["c"] if c["n"] not in used and not c.get("drop")]
                            pieces = []
                            for c in new:  # distintas piezas cuando se puede
                                if len(keep) + len(pieces) >= KEEP: break
                                if c["n"][0] in [p["n"][0] for p in pieces] and len(new) > KEEP: continue
                                pieces.append(c)
                            for c in new:
                                if len(keep) + len(pieces) >= KEEP: break
                                if c not in pieces: pieces.append(c)
                            old = m.get("wrongs", [])
                            fill = [w for w in old if replaceable(w)]
                            neww = keep + [{"n": c["n"], "why": c["why"]} for c in pieces]
                            while len(neww) < min(KEEP, len(old)) and fill:  # si no hay nada mejor, queda la de antes
                                neww.append(fill.pop(0))
                            n_rep += sum(1 for w in old if replaceable(w) and w not in neww)
                            n_add += sum(1 for w in neww if w not in old)
                            if neww: m["wrongs"] = neww
                            elif "wrongs" in m: m["wrongs"] = old
                    b.push_san(m["n"])
    return n_rep, n_add


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", "/usr/games/stockfish"))
    ap.add_argument("--depth", type=int, default=16)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--retext", action="store_true")
    a = ap.parse_args()
    D = datos.load_data(REPO)
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    pos = collect(D)
    if a.retext:  # rehace los textos con la línea del motor (sin cambiar qué jugadas se eligieron)
        eng = chess.engine.SimpleEngine.popen_uci(a.engine); eng.configure({"Threads": 2, "Hash": 256}); n = 0
        for k, v in cache.items():
            b = chess.Board(k + " 0 1")
            for c in v["c"]:
                m = b.parse_san(c["n"]); r = eng.analyse(b, chess.engine.Limit(depth=a.depth), root_moves=[m])
                sc = r["score"].pov(b.turn); t = explain(b, m, r.get("pv", [])[1:], sc.is_mate() and sc.mate() < 0)
                if not t: c["drop"] = True; n += 1  # ya no se explica en simple: no se usa
                elif t != c["why"]: c["why"] = t; c.pop("drop", None); n += 1
        eng.quit(); json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
        print("textos rehechos: %d" % n)
    if a.check:
        import textos_aperturas_292  # 2.9.2: corrige encima los textos que decían algo falso o vago
        D2 = json.loads(json.dumps(D)); apply(D2, cache); textos_aperturas_292.aplica(D2["REP"])
        same = D2 == D
        print("errores_261 --check:", "OK" if same else "FALLA (data/ no coincide con el caché)")
        sys.exit(0 if same else 1)
    todo = [(e["fen"], sorted(e["avoid"])) for k, e in pos.items() if k not in cache]
    # segunda pasada: posiciones con menos de 2 candidatas (se marca "r" para no repetirla)
    todo += [(e["fen"], sorted(e["avoid"]), True) for k, e in pos.items() if k in cache and len(cache[k]["c"]) < KEEP and not cache[k].get("r")]
    print("posiciones: %d · por analizar: %d" % (len(pos), len(todo)), flush=True)
    if todo:
        with Pool(a.workers, initializer=worker_init, initargs=(a.engine, a.depth)) as pool:
            for i, (fen, res) in enumerate(pool.imap_unordered(analyse, todo, chunksize=4)):
                k = " ".join(fen.split()[:4])
                if k in cache:  # pasada relajada: se agregan las nuevas al final (las de la primera pasada mandan)
                    have = {c["n"] for c in cache[k]["c"]}
                    res = {"best": cache[k]["best"], "c": cache[k]["c"] + [c for c in res["c"] if c["n"] not in have], "r": True}
                cache[k] = res
                if i % 25 == 0:
                    json.dump(cache, open(CACHE, "w")); print(i, flush=True)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    n_rep, n_add = apply(D, cache)
    datos.write_data(D, REPO)
    print("errores de borde cambiados: %d · errores nuevos: %d" % (n_rep, n_add))


if __name__ == "__main__":
    main()
