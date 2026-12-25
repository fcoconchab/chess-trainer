#!/usr/bin/env python3
"""
Las jugadas buenas de cada posición donde la app pide jugar (v2.11.0). Buena: pierde menos de 6 puntos de probabilidad de ganar.

  tools/buenas_2110_datos.json   lo que midió Stockfish 19: posición -> {jugada: puntos que pierde}. Las que no están pierden más de 16
  data/buenas.json               lo que lee la app: posición -> "buenas/regulares", la mejor primero. Regular: pierde de 6 a 10. Tampoco cuenta
                                 como fallo, porque la medida del motor cambia hasta 3 puntos de una profundidad a otra: así una jugada
                                 buena nunca se castiga por un error de medida, y la app no dice que es buena, dice que sirve

  python tools/buenas_2110.py RUTA_DE_STOCKFISH    mide lo que falte (varias horas la primera vez) y escribe los dos archivos
  python tools/buenas_2110.py --check              están todas, son legales y los ejercicios, las aperturas y las tablas las respetan

Se mide en pasos: todas las legales a profundidad 10; las que podrían valer, a 16; las que quedan a menos de 4 puntos del corte, a 20; y las más
justas, a 23. En las aperturas hay muchas parecidas y basta menos: a 14 las que podrían valer y a 17 las que quedan cerca de los cortes.
Las opciones malas y las alternativas de las aperturas que quedan entre 4,5 y 11 se miden otra vez a 24: vale la medida más baja.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
import datos
REPO = datos.REPO_DIR; OUT = os.path.join(REPO, "tools", "buenas_2110_datos.json"); APP = os.path.join(REPO, "data", "buenas.json"); CORTE, REGULAR = 6.0, 10.0
W = lambda cp, mate: (100.0 if mate > 0 else 0.0) if mate is not None else 50 + 50 * (2 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, cp)))) - 1)
key4 = lambda b: " ".join((b if isinstance(b, str) else b.fen()).split(" ")[:4])
lee = lambda f: json.load(open(os.path.join(REPO, "data", f), encoding="utf-8"))


def preguntas():
    """Cada vez que la app pide mover: (de dónde sale, posición, el paso o la jugada)"""
    for f in ("defend", "motivos", "mate1", "mate2", "conceptos", "radar"):
        for it in lee(f + ".json"):
            for s, st in enumerate(it["steps"]):
                if st["kind"] in ("move", "take"): yield f, "%s:%d" % (it["id"], s), chess.Board(it["fen"]), st
    for it in lee("plan.json"):
        b = chess.Board(it["fen"])
        for s, st in enumerate(it["steps"]):
            for fr in st.get("frames") or []:
                if fr.get("mv"): b.push_san(fr["mv"]["san"])
            if st["kind"] == "move":
                yield "plan", "%s:%d" % (it["id"], s), b.copy(), st; b.push_san(st["sols"][0]["san"])
                if st.get("opp"): b.push_san(st["opp"]["san"])
    for f in ("momentos", "amenazas"):
        for m in lee(f + ".json"): yield f, m["id"], chess.Board(m["fen"]), m
    for f in sorted(os.listdir(os.path.join(REPO, "data", "repertorio"))):
        for br in lee("repertorio/" + f)["branches"]:
            b = chess.Board()
            for i, m in enumerate(br["moves"]):
                if m.get("isUser"): yield "aperturas", "%s:%d" % (br["id"], i), b.copy(), m
                b.push_san(m["n"])


def mide(e, b, ap=False):
    """Puntos que pierde cada jugada frente a la mejor"""
    from chess.engine import Limit
    R = {}
    def pasada(d, ms):
        x = e.analyse(b, Limit(depth=d), multipv=len(ms) if ms else b.legal_moves.count(), root_moves=ms, game=key4(b)); v = {}
        for z in x: s = z["score"].pov(b.turn); v[z["pv"][0]] = W(s.score(), s.mate())
        t = max(v.values())
        for m, w in v.items(): R[m] = [round(t - w, 1), d]
    pasada(10, None); c = [m for m, v in R.items() if v[0] <= 16]
    if len(c) > 1: pasada(14 if ap else 16, c)
    best = min((m for m in c), key=lambda m: R[m][0])
    for d, lo, hi in ((17, 3.5, 11.0),) if ap else ((20, 2.5, 10.0), (23, 4.5, 7.5)):
        c = [m for m, v in R.items() if m != best and v[1] > 10 and lo <= v[0] <= hi]
        if not c: break
        pasada(d, [best] + c)
    return {m.uci(): v[0] for m, v in R.items() if v[0] <= 16}


def borde(e, D, nuevas):
    """Segunda medida, a fondo, de las opciones escritas de las aperturas que quedaron cerca del corte"""
    from chess.engine import Limit
    hecho = set()
    for f, _, b, st in preguntas():
        k = key4(b)
        if f != "aperturas" or k not in nuevas: continue
        for w in (st.get("wrongs") or []) + (st.get("alt") or []):
            m = b.parse_san(w["n"]); x = D[k].get(m.uci(), 99)
            if (k, m) in hecho or not 4.5 <= x <= 11: continue
            hecho.add((k, m)); L = list(dict.fromkeys([chess.Move.from_uci(min(D[k], key=D[k].get)), b.parse_san(st["n"]), m])); v = {}
            for z in e.analyse(b, Limit(depth=24), multipv=len(L), root_moves=L, game=k): s = z["score"].pov(b.turn); v[z["pv"][0]] = W(s.score(), s.mate())
            D[k][m.uci()] = min(x, round(max(v.values()) - v[m], 1))


def arma(D):
    """data/buenas.json: "buenas/regulares", la mejor primero"""
    o = lambda L, a, z: " ".join(u for u, v in sorted(L.items(), key=lambda x: (x[1], x[0])) if a <= v < z)
    return {k: (o(L, 0, CORTE) + "/" + o(L, CORTE, REGULAR)).rstrip("/") for k, L in sorted(D.items())}


def revisa(D, B):
    mal = []; Q = list(preguntas()); want = {key4(b) for _, _, b, _ in Q}; pierde = lambda b, u: D[key4(b)].get(u, 99)
    if set(D) != want: mal.append(("faltan %d, sobran %d" % (len(want - set(D)), len(set(D) - want)), sorted(want ^ set(D))[:2]))
    if B != arma(D): mal.append("data/buenas.json no está al día")
    for k, L in D.items():
        b = chess.Board(k + " 0 1"); leg = {m.uci() for m in b.legal_moves}
        if not L or min(L.values()) != 0 or set(L) - leg: mal.append(("medida rara o ilegal", k))
    for f, id, b, st in Q:
        if key4(b) not in D: continue
        uci = lambda san: b.parse_san(san).uci()
        if f == "aperturas":
            if pierde(b, uci(st["n"])) >= CORTE: mal.append((id, "enseña una que pierde", st["n"], pierde(b, uci(st["n"]))))
            for a in st.get("alt") or []:
                if pierde(b, uci(a["n"])) >= CORTE: mal.append((id, "«también es buena» y pierde", a["n"], pierde(b, uci(a["n"]))))
            for w in st.get("wrongs") or []:
                if pierde(b, uci(w["n"])) < CORTE: mal.append((id, "opción mala que es buena", w["n"], pierde(b, uci(w["n"]))))
        elif f in ("momentos", "amenazas"):
            for u, v in st["m"].items():
                x = pierde(b, u)
                if v[0] == 2 and x < CORTE: mal.append((id, "fallo que es buena", u, x))
                if v[0] == 0 and x >= 8: mal.append((id, "buena que pierde", u, x))
            for u in st.get("ok") or []:
                if pierde(b, u) >= CORTE: mal.append((id, "ok que pierde", u, pierde(b, u)))
        elif st["kind"] == "take":
            for x in [st["take"]] if st.get("take") else []:
                if pierde(b, uci(x)) >= CORTE: mal.append((id, "enseña una que pierde", x, pierde(b, uci(x))))
            for x in st.get("takeLose") or []:
                if pierde(b, x["from"] + x["to"]) < CORTE: mal.append((id, "«pierde» y es buena", x["from"] + x["to"], pierde(b, x["from"] + x["to"])))
        else:
            for x in st["sols"]:
                if pierde(b, uci(x["san"])) >= CORTE: mal.append((id, "acepta una que pierde", x["san"], pierde(b, uci(x["san"]))))
            for x in st.get("alts") or []:
                if pierde(b, uci(x["san"])) >= CORTE: mal.append((id, "«es buena» y pierde", x["san"], pierde(b, uci(x["san"]))))
            for x in st.get("wrongs") or []:
                if pierde(b, uci(x["san"])) < CORTE: mal.append((id, "marcada como error y es buena", x["san"], pierde(b, uci(x["san"]))))
    return mal


def main():
    D = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    if "--check" in sys.argv:
        m = revisa(D, lee("buenas.json")); print("al día: %d posiciones" % len(D) if not m else "\n".join(map(str, m[:40])) + "\n%d problemas" % len(m)); sys.exit(1 if m else 0)
    import chess.engine
    want, otras = {}, set()
    for f, _, b, _ in preguntas():
        want[key4(b)] = b
        if f != "aperturas": otras.add(key4(b))
    falta = [k for k in want if k not in D]
    if falta:
        e = chess.engine.SimpleEngine.popen_uci(sys.argv[1]); e.configure({"Hash": 256})
        for n, k in enumerate(falta): D[k] = mide(e, want[k], k not in otras); print(n + 1, "de", len(falta), end="\r", flush=True)
        borde(e, D, set(falta)); e.quit()
    D = {k: dict(sorted(D[k].items(), key=lambda x: (x[1], x[0]))) for k in sorted(want)}
    open(OUT, "w", encoding="utf-8").write("{\n" + ",\n".join(json.dumps(k) + ": " + json.dumps(L, separators=(",", ":")) for k, L in D.items()) + "\n}\n")
    open(APP, "w", encoding="utf-8").write(datos.fmt(arma(D))); print("%d posiciones, %d jugadas buenas" % (len(D), sum(len(v.split("/")[0].split()) for v in arma(D).values())))


if __name__ == "__main__": main()
