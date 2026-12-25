#!/usr/bin/env python3
"""
Ajustes de datos de la v2.11.0: las jugadas buenas se aceptan también donde la lista estaba escrita a mano.

  Defiende        las soluciones son todas las que pierden menos de 6 puntos, la mejor primero, y el porqué las nombra
  Plan de juego   lo que era "error" y pierde menos de 6 pasa a ser alternativa, con lo que tiene de peor
  Aperturas       una opción mala que pierde menos de 6 deja de ser opción mala; "también es buena" queda solo donde es verdad

  python tools/ajustes_2110.py          escribe data/defend.json, data/plan.json y data/repertorio/*.json
  python tools/ajustes_2110.py --check  confirma que ya están aplicados
Las medidas salen de tools/buenas_2110_datos.json (Stockfish 19).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
import datos
REPO = datos.REPO_DIR; ruta = lambda f: os.path.join(REPO, "data", f)
BUENAS = json.load(open(os.path.join(REPO, "tools", "buenas_2110_datos.json"), encoding="utf-8"))
key4 = lambda b: " ".join(b.fen().split(" ")[:4])

# ejercicio: (soluciones, porqué). En los tres últimos hay algo mucho mejor que defenderse: las demás defensas no cuentan como fallo, pero se pide esa
DEFIENDE = {
 "d1umj9e3": ("g6 Qe7 Qf6 Nh6", "g6 es la mejor: tapa la diagonal hacia f7 y ataca su dama. Qe7, Qf6 y Nh6 también cuidan f7. Nunca respondas Nf6 aquí: deja f7 sin defensa."),
 "d3xixmj": ("Nf6 Qf6 f5 Qe7", "Contra Qf3 hay que tapar la columna f o cuidar f7: Nf6 (la mejor: desarrolla y tapa la columna f), Qf6, f5 o Qe7. Nh6 y f6 también paran el mate, pero son peores. Mira por dónde viene la dama antes de elegir la defensa."),
 "def_35cdfdbb": ("Qa5 Qd8 Qd6", "Contra Nxd5 sirven Qa5, Qd8 y Qd6: tu dama se va a una casilla donde nada la ataca."),
 "def_bc5afd4e": ("Qc7 Qd8 Qa4 Qb6", "Contra Bxa5 sirven Qc7, Qd8, Qa4 y Qb6: tu dama se va a una casilla donde nada la ataca."),
 "def_256fbae2": ("Be6 Bf5 Bh5 Bxf3 Bd7 Bc8", "Contra hxg4 sirven Be6, Bf5, Bh5, Bd7 y Bc8, que retiran tu alfil, y Bxf3, que lo cambia por su caballo."),
 "def_f256e101": ("Qxe7 Nxe7", "Contra Bxd8 sirven Qxe7 y Nxe7: te comes el alfil que ataca tu dama."),
 "def_cbf5c62f": ("Nf3 Ne2 Qb3 Qc2 Be2 Qd2 Qa4 f3 Qc1", "Contra Bxd1 sirven dos ideas: tapar la diagonal (Nf3, Ne2, Be2 o f3) o mover tu dama (Qb3, Qc2, Qd2, Qa4 o Qc1)."),
 "def_6fd919ba": ("Qa5 Qd6 Qd8 Qe5+ Qd7 Qe6+", "Contra Nxd5 sirven Qa5, Qd6, Qd8, Qd7 y los jaques Qe5+ y Qe6+: tu dama se va a una casilla donde nada la ataca."),
 "def_0f31b393": ("Be4 O-O Bg6 O-O-O", "Contra Nxf5 sirven Be4 y Bg6, que sacan tu alfil. También O-O y O-O-O: si Nxf5, recuperas con exf5."),
 "def_93abe594": ("Qa4+ Qb5+ Qa3", "Contra Nxb3 sirven Qa4+ y Qb5+, que sacan tu dama con jaque, y Qa3."),
 "def_fa1acee4": ("Nxd8", "Contra dxc6, Nxd8: tu caballo se come su dama antes de que él lo coma."),
 "def_3fb8badd": ("Qxh8", "Contra Qxe5, Qxh8: tu dama se va comiendo una torre."),
 "def_19e6da86": ("Bxg5# hxg5#", "Aquí hay algo mejor que defenderse: Bxg5# y hxg5# son mate en una."),
}
# Plan de juego: (ejercicio, paso): {jugada que pasa de error a alternativa: qué tiene de peor}
PLAN = {
 ("pl_l_hist", 2): {"Bxe5": "Recupera la pieza, pero su caballo de f6 no tiene que irse."},
 ("pl_l_qe7", 1): {"O-O": "Deja que él juegue ...e5."},
 ("pl_l_re8", 0): {"O-O": "Deja que él juegue ...e5.", "e4": "Abre el centro con su torre ya en e8."},
 ("pl_l_bc2", 0): {"Bb1": "Sigue en la diagonal de su rey, pero encierra tu torre de a1."},
}
SIN = {("pl_l2_qb6_re1", 1): ["h4"]}  # pierde 6,5: sirve, pero no es tan buena como decía


# Aperturas: opciones malas que pierden menos de 6. Pasan a alternativa, con lo que tienen de peor
ALTERNATIVA = {
 ("sc_bd2c6", 11, "e6"): "e6 pierde poco, pero encierra tu alfil de c8 detrás de tus peones, y Nd5 te obliga a mover la dama.",
 ("esl_3qb3", 9, "Nd5"): "Nd5 pierde poco, pero e4 echa a tu caballo y toma todo el centro.",
 ("esl_colle", 11, "c5"): "c5 pierde poco, pero dxc5 se come tu peón y cuesta recuperarlo.",
 ("esl_veresov", 5, "Bd7"): "Bd7 pierde poco, pero después de Bxf6 gxf6 Nxd5 te falta un peón.",
 ("lon_b6", 14, "dxc5"): "dxc5 pierde poco, pero Nxc5 deja su caballo en una casilla mejor, atacando tu alfil de d3.",
}
# y la opción mala que ocupa su lugar: pierde 12 puntos o más
NUEVA = {
 ("sc_bd2c6", 11): ("Qxc3", "Qxc3? Bxc3: su alfil de d2 te recupera y entregas tu dama por un caballo."),
 ("sc_2qf3", 3): ("Bd7", "Bd7? exd5 y pierdes un peón."),
 ("esl_3qb3", 9): ("Qd5", "Qd5? Nxd5 y entregas la dama por un caballo."),
 ("esl_colle", 11): ("g5", "g5? Nxg5: regalas el peón."),
 ("esl_veresov", 5): ("e5", "e5? dxe5: su peón se come el tuyo y ataca tu caballo de f6."),
 ("lon_b6", 14): ("Nbd2", "Nbd2? c4: su peón ataca tu alfil de d3 y no le queda una casilla segura."),
}


def defiende(L):
    for it in L:
        if it["id"] not in DEFIENDE: continue
        S, why = DEFIENDE[it["id"]]; b = chess.Board(it["fen"]); st = next(s for s in it["steps"] if s["kind"] == "move"); st["sols"] = []
        for san in S.split():
            m = b.parse_san(san); x = {"from": chess.square_name(m.from_square), "to": chess.square_name(m.to_square), "san": b.san(m)}; st["sols"].append(x)
        st["why"] = why


def plan(L):
    for it in L:
        b = chess.Board(it["fen"])
        for n, st in enumerate(it["steps"]):
            for fr in st.get("frames") or []:
                if fr.get("mv"): b.push_san(fr["mv"]["san"])
            for san, why in PLAN.get((it["id"], n), {}).items():
                m = b.parse_san(san); st["wrongs"] = [w for w in st.get("wrongs") or [] if w["san"] != san]
                if not st["wrongs"]: del st["wrongs"]
                A = st.setdefault("alts", []); x = {"from": chess.square_name(m.from_square), "to": chess.square_name(m.to_square), "san": san, "why": why}
                if not any(a["san"] == san for a in A): A.append(x)
            for san in SIN.get((it["id"], n), []): st["alts"] = [a for a in st["alts"] if a["san"] != san]
            if st.get("sols"):
                b.push_san(st["sols"][0]["san"])
                if st.get("opp"): b.push_san(st["opp"]["san"])


def aperturas(D, ver=print):
    """Las opciones malas que pierden menos de 6 pasan a ser alternativas; las alternativas que pierden 6 o más se quitan. En todas las ramas que comparten la posición."""
    def recorre(f):
        for op in D["REP"]:
            for br in op["branches"]:
                b = chess.Board()
                for i, m in enumerate(br["moves"]): f(br["id"], i, m, b, key4(b)); b.push_san(m["n"])
    alt, nueva, vistos = {}, {}, set()
    def junta(id, i, m, b, k):
        alt.update({(k, q[2]): t for q, t in ALTERNATIVA.items() if q[:2] == (id, i)}); nueva.update({k: t for q, t in NUEVA.items() if q == (id, i)})
    def cambia(id, i, m, b, k):
        L = BUENAS.get(k) if m.get("isUser") else None
        if not L: return
        pierde = lambda san: L.get(b.parse_san(san).uci(), 99)
        for w in [w for w in m.get("wrongs") or [] if pierde(w["n"]) < 6]:
            m["wrongs"].remove(w); m.setdefault("alt", []).append({"n": w["n"], "why": alt.get((k, w["n"])) or w["why"]}); assert not m["alt"][-1]["why"].startswith(w["n"] + "?"), (id, i, w)
            if len(m["wrongs"]) < 2 and k in nueva and pierde(nueva[k][0]) >= 12: m["wrongs"].append({"n": nueva[k][0], "why": nueva[k][1]})
            if (k, w["n"]) not in vistos: vistos.add((k, w["n"])); ver("%s:%d %s pierde %s: ya no es opción mala" % (id, i, w["n"], pierde(w["n"])))
        for a in [a for a in m.get("alt") or [] if pierde(a["n"]) >= 6]:
            m["alt"].remove(a)
            if (k, a["n"]) not in vistos: vistos.add((k, a["n"])); ver("%s:%d %s pierde %s: ya no es alternativa" % (id, i, a["n"], pierde(a["n"])))
    recorre(junta); recorre(cambia)


def main():
    F = {"defend.json": defiende, "plan.json": plan}; mal = 0; D = datos.load_data(REPO); aperturas(D, (lambda t: None) if "--check" in sys.argv else print)
    F.update({"repertorio/%s.json" % op["key"]: op for op in D["REP"]})
    for f, fn in F.items():
        antes = open(ruta(f), encoding="utf-8").read()
        if callable(fn): o = json.loads(antes); fn(o)
        else: o = fn
        s = datos.fmt(o)
        if s == antes: continue
        mal += 1
        if "--check" not in sys.argv: open(ruta(f), "w", encoding="utf-8", newline="\n").write(s)
    if "--check" in sys.argv: print("al día" if not mal else "%d archivos sin aplicar" % mal); sys.exit(1 if mal else 0)
    print(mal, "archivos cambiados")


if __name__ == "__main__": main()
