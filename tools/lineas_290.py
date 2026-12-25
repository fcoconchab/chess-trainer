#!/usr/bin/env python3
"""
Cómo sigue cada ejercicio, para "Ver paso a paso" (v2.9.0). Escribe data/lineas.json: "<id>:<paso>" -> [turno, jugada, jugada...]
  turno 0: parte de la posición del ejercicio · 1: la misma posición si le tocara al rival (Radar: qué pasa si no haces nada)
La primera jugada es la del ejercicio; el resto es la respuesta de Stockfish 16 a profundidad 20 (máximo 6 medias jugadas).

  python tools/lineas_290.py            calcula y escribe (varios minutos)
  python tools/lineas_290.py --check    confirma ids, jugadas legales y que no falte ninguna
"""
import json, os, sys
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
from amenazas_280 import other
REPO = datos.REPO_DIR; OUT = os.path.join(REPO, "data", "lineas.json"); MAX = 6


def jobs():
    D = {k: json.load(open(os.path.join(REPO, "data", f + ".json"), encoding="utf-8")) for k, f in (("radar", "radar"), ("contar", "contar"), ("motivos", "motivos"), ("defiende", "defend"), ("segura", "segura"))}
    for k, L in D.items():
        for it in L:
            fen = it["fen"]; b = chess.Board(fen)
            if k == "segura":
                if not it["safe"] and it.get("punish"):
                    mv = it["mv"]["from"] + it["mv"]["to"]; c = b.copy(); m = b.parse_san(it["mv"]["san"]); c.push(m); yield it["id"] + ":0", 0, fen, [m.uci(), c.parse_san(it["punish"]["san"]).uci()]
                continue
            if k == "contar": yield it["id"] + ":0", 0, fen, [b.parse_san(it["take"]).uci()]; continue
            for i, s in enumerate(it["steps"]):
                sols = s.get("sols") or []
                if s["kind"] in ("move", "take") and sols: yield it["id"] + ":" + str(i), 0, fen, [b.parse_san(sols[0]["san"]).uci()]
                elif k == "radar" and s["kind"] == "square" and s.get("answer"):  # si no haces nada, se la come
                    n = chess.Board(other(fen)); t = chess.parse_square(s["answer"][0] if isinstance(s["answer"], list) else s["answer"])
                    caps = sorted((m for m in n.legal_moves if m.to_square == t), key=lambda m: n.piece_type_at(m.from_square))
                    if caps and n.is_valid(): yield it["id"] + ":" + str(i), 1, fen, [caps[0].uci()]


def job(j):
    import chess.engine
    key, turn, fen, seq = j; b = chess.Board(other(fen) if turn else fen); [b.push_uci(u) for u in seq]
    if not b.is_game_over():
        e = chess.engine.SimpleEngine.popen_uci(os.environ.get("STOCKFISH", "/usr/games/stockfish")); pv = e.analyse(b, chess.engine.Limit(depth=20)).get("pv", []); e.quit(); seq = seq + [m.uci() for m in pv]
    return key, [turn] + seq[:MAX]


def check(L):
    bad = []; want = {j[0]: j for j in jobs()}
    if set(want) != set(L): bad.append(("faltan o sobran", len(set(want) ^ set(L))))
    for k, v in L.items():
        if k not in want: continue
        _, turn, fen, seq = want[k]; b = chess.Board(other(fen) if turn else fen)
        if v[0] != turn or v[1:1 + len(seq)] != seq: bad.append((k, "no parte con la jugada del ejercicio")); continue
        for u in v[1:]:
            if chess.Move.from_uci(u) not in b.legal_moves: bad.append((k, "ilegal", u)); break
            b.push_uci(u)
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        b = check(json.load(open(OUT, encoding="utf-8"))); print("al día" if not b else b[:5]); sys.exit(1 if b else 0)
    from multiprocessing import Pool
    J = list(jobs()); V = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}; mal = {x[0] for x in check(V)}  # las que ya sirven no se tocan
    H = [j for j in J if j[0] not in V or j[0] in mal]; print(len(J), "ejercicios,", len(H), "por rehacer", flush=True)
    with Pool(2) as p: V.update(p.map(job, H, chunksize=1))
    L = {j[0]: V[j[0]] for j in J}; assert not check(L), check(L)[:4]
    open(OUT, "w", encoding="utf-8").write(datos.fmt(L)); print("listo", os.path.getsize(OUT))
