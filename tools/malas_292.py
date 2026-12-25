#!/usr/bin/env python3
"""
Lo que cuesta de verdad cada jugada mala de Aperturas que dice «pierdes…», «regalas…» o «entregas…» (v2.9.2).

Mide con Stockfish la mejor respuesta y cuenta las piezas que caen de cada lado hasta que nadie gana nada más. verify_textos.py compara
con eso lo que dice el texto: ni un peón que en realidad se recupera, ni «un peón» cuando cae una pieza.

  python tools/malas_292.py --engine RUTA [--depth 16]   mide lo que falte y escribe tools/malas_292_datos.json
  python tools/malas_292.py --check                      todas están medidas y no sobra ninguna
Cada dato: posición y jugada → [piezas netas para ti, puntos que pierdes]. −99: te dan mate; null: la cuenta queda abierta.
"""
import argparse, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
from tablero import V, capturada, cierre, recorre, saldo
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DATOS = os.path.join(REPO, "tools", "malas_292_datos.json"); D = os.path.join(REPO, "data", "repertorio")
DICE = re.compile(r"\b(?:pierdes|regalas|entregas|cae) (?:también )?(?:un|una|dos|el|la|tu) (?:peón|peones|caballo|alfil|torre|dama|pieza)")


def preguntas():
    """{posición + jugada: (fen, uci, lo que ya te debía: si la buena recupera una pieza y la mala no, esa pieza también se pierde)}"""
    J = {}
    for f in sorted(os.listdir(D)):
        for br in json.load(open(os.path.join(D, f), encoding="utf-8"))["branches"]:
            b = chess.Board(); prev = None
            for m in br["moves"]:
                mv = b.parse_san(m["n"])
                for w in m.get("wrongs") or []:
                    if not DICE.search(w["why"]): continue
                    u = b.parse_san(w["n"]); debe = prev[1] if prev and mv.to_square == prev[0] and u.to_square != prev[0] else 0
                    J.setdefault(" ".join(b.fen().split()[:4]) + " " + u.uci(), (b.fen(), u.uci(), debe))
                c = capturada(b, mv); prev = (mv.to_square, V[c] if c else 0); b.push(mv)
    return J


def prob(sc):
    cp = max(-1000, min(1000, sc.score(mate_score=100000))); return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def cuenta(fen, u, debe, pv):
    """Piezas netas al final del cambio, contando lo que no recuperaste. None: la línea no llega a un punto donde nadie gane nada más."""
    b = chess.Board(fen); L = [u] + list(pv); P = recorre(b, L)
    if P[-1].is_checkmate(): return -99
    i = cierre(b, L, 2, 14); return None if i is None else saldo(P[i], b.turn) - saldo(b, b.turn) - debe


def main():
    A = argparse.ArgumentParser(); A.add_argument("--engine"); A.add_argument("--depth", type=int, default=16); A.add_argument("--check", action="store_true"); a = A.parse_args()
    T = json.load(open(DATOS, encoding="utf-8")) if os.path.exists(DATOS) else {}; J = preguntas(); falta = [k for k in J if k not in T]; sobra = [k for k in T if k not in J]
    if a.check: print("%d medidas · faltan %d · sobran %d" % (len(T), len(falta), len(sobra))); sys.exit(1 if falta or sobra else 0)
    for k in sobra: del T[k]
    if falta:
        e = chess.engine.SimpleEngine.popen_uci(a.engine); e.configure({"Threads": 1, "Hash": 128})
        for n, k in enumerate(falta):
            fen, u, debe = J[k]; b = chess.Board(fen); antes = prob(e.analyse(b, chess.engine.Limit(depth=a.depth - 2))["score"].pov(b.turn)); c = b.copy(); c.push_uci(u)
            r = e.analyse(c, chess.engine.Limit(depth=a.depth)); T[k] = [cuenta(fen, u, debe, [z.uci() for z in r["pv"]]), round(antes - prob(r["score"].pov(b.turn)), 1)]
            if n % 50 == 0: print(n, "de", len(falta), flush=True)
        e.quit()
    json.dump(dict(sorted(T.items())), open(DATOS, "w", encoding="utf-8"), indent=0); print(len(T), "medidas")


if __name__ == "__main__": main()
