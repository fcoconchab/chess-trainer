#!/usr/bin/env python3
"""
Posiciones de "Dos preguntas" (v2.8.0): partidas propias, jugadas 11 a 25. Escribe data/amenazas.json desde
tools/amenazas_280_datos.json (Stockfish 16: posición a profundidad 22 y todas las jugadas legales, suyas y del rival, a 17).

  th   jugadas del rival si le tocara otra vez: [0, línea...] amenaza (pierdes 15 o más) · [1, línea...] molesta (8 a 15). Ausente: no hace daño
  amz  la peor amenaza, o null si ninguna llega a 8
  m    cada jugada propia legal, igual que en momentos.json: [0] buena · [1, línea...] se puede mejor · [2, línea...] falla

  python tools/amenazas_280.py            escribe
  python tools/amenazas_280.py --check    confirma que el archivo está al día
"""
import json, math, os, sys
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
REPO = datos.REPO_DIR; SRC = os.path.join(REPO, "tools", "amenazas_280_datos.json")
W = lambda c: 100 if c >= 9000 else 0 if c <= -9000 else 50 + 50 * (2 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, c)))) - 1)
# frases a mano donde la automática no alcanza: (partida:jugada) -> campos
TXT = json.load(open(os.path.join(REPO, "tools", "amenazas_280_textos.json"), encoding="utf-8")) if os.path.exists(os.path.join(REPO, "tools", "amenazas_280_textos.json")) else {}


# v2.9.2: líneas alargadas hasta que la cuenta se asienta (tools/lineas_292.py)
_L = os.path.join(REPO, "tools", "lineas_292_datos.json"); LARGAS = json.load(open(_L, encoding="utf-8")) if os.path.exists(_L) else {}

# tranquilas elegidas: donde todavía se puede fallar, pocas por partida
CALMA = {("84064", 35), ("93316", 24), ("93316", 26), ("93316", 42), ("67836", 22), ("67836", 40), ("42844", 27), ("42844", 29), ("42844", 31), ("40878", 23), ("40878", 37), ("96474", 22), ("59292", 40), ("84064", 31)}
# 06022:50 ya perdida, casi toda jugada suya "amenaza"; las otras dos cambian de veredicto a más profundidad
FUERA = {("06022", 50), ("14004", 24), ("05790", 49)}


# v2.11.0: la medida a fondo manda (tools/buenas_2110.py). Una jugada que pierde menos de 6 puntos nunca queda como fallo, y una que pierde 8 o más no queda como buena
_B = os.path.join(REPO, "tools", "buenas_2110_datos.json"); BUENAS = json.load(open(_B, encoding="utf-8")) if os.path.exists(_B) else {}
def afina(k, fen, u, best):
    L = BUENAS.get(" ".join(fen.split()[:4])); x = L.get(u, 99) if L else None
    return k if x is None else 0 if k == 2 and x < 6 else 1 if k == 0 and x >= 8 and u != best else k


def other(fen):
    """La misma posición con el turno del rival."""
    p = fen.split(); p[1] = "b" if p[1] == "w" else "w"; p[3] = "-"; return " ".join(p)


def build():
    out = []
    for r in json.load(open(SRC, encoding="utf-8")):
        b = chess.Board(r["fen"]); top = max(r["s2"], max(x[1] for x in r["m"])); w = W(top); ws = W(r["s2"])
        th = sorted(((ws - W(s), u, pv) for u, s, pv in r["nul"]), reverse=True); hot = th[0][0] >= 20
        key = (r["g"][-5:], r["ply"])
        if key in FUERA or (not hot and (th[0][0] >= 8 or key not in CALMA)): continue
        o = {"id": r["g"] + ":" + str(r["ply"]), "g": r["g"], "ply": r["ply"], "t": r["t"], "fen": r["fen"], "color": r["color"], "last": r["last"], "played": r["played"], "secs": r["secs"],
             "amz": th[0][1] if hot else None, "th": {u: [0 if d >= 15 else 1] + pv[1:6] for d, u, pv in th if d >= 8}}
        for u in o["th"]: o["th"][u] = [o["th"][u][0]] + (LARGAS.get("am:" + o["id"] + ":th:" + u) or o["th"][u][1:])
        o["best"] = b.san(chess.Move.from_uci(r["pv"][0])); o["line"] = r["pv"][:5]; o["ev"] = [r["s2"], r["s2"]]; m = {}
        for u, s, pv in r["m"]:
            L = w - W(s); k = afina(0 if L < 6 else 1 if L < 15 else 2, r["fen"], u, r["pv"][0]); m[u] = [0] if k == 0 else [k] + pv[1:2 if k == 1 else 5]
        for u in m:
            if m[u][0] == 2 and "am:" + o["id"] + ":" + u in LARGAS: m[u] = [2] + LARGAS["am:" + o["id"] + ":" + u]
        o["line"] = LARGAS.get("am:" + o["id"] + ":line") or o["line"]
        m[r["pv"][0]] = [0]; o["m"] = m; o.update(TXT.get(o["id"], {})); out.append(o)
    return sorted(out, key=lambda o: (o["t"], o["ply"]))


if __name__ == "__main__":
    A = build(); p = os.path.join(REPO, "data", "amenazas.json"); txt = datos.fmt(A)
    if "--check" in sys.argv:
        ok = open(p, encoding="utf-8").read() == txt; print("al día" if ok else "DISTINTO"); sys.exit(0 if ok else 1)
    open(p, "w", encoding="utf-8").write(txt); print(len(A), "posiciones,", sum(1 for a in A if a["amz"]), "con amenaza")
