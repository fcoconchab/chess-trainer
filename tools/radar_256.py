#!/usr/bin/env python3
"""
Radar v2.5.6: la pregunta 2 ("¿Puedes comerte algo gratis?") pasa a jugada real.

Para cada posición de DATA.RADAR, con Stockfish (prof. 22 por defecto):
  1. La jugada `take` es legal, es una captura en la casilla `answer` y es la mejor jugada (o a 0,30 o menos).
  2. Otras capturas de la MISMA pieza (misma casilla de destino, otra pieza tuya):
       - `takeAlso`: también ganan (a 0,80 o menos de `take`). Cuentan como correctas.
       - `takeLose`: no ganan. Llevan su explicación (escrita a mano en WHY, revisada contra la línea
         del motor; si falta, una genérica a partir de la respuesta del motor) y cuentan como intento fallido.
  3. Capturas de OTRA pieza que ganen tanto como `take` (solo informe: no entran a los datos).
  4. Posiciones sin nada gratis (answer null): ninguna captura gana (informe).
También cambia el paso 2 a kind "take" con su consigna nueva. Escribe data/radar.json con tools/datos.py.

Uso:
  python tools/radar_256.py            # calcula, escribe data/radar.json e informe tools/radar_256_report.md
  python tools/radar_256.py --check    # solo verifica que data/radar.json coincide con lo calculado
Cache en tools/radar_256_cache.json (ignorado por git).
"""
import argparse, json, os, sys
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
from verify_254 import Ev, find_stockfish

REPO = datos.REPO_DIR
REPORT = os.path.join(REPO, "tools", "radar_256_report.md")
CACHE = os.path.join(REPO, "tools", "radar_256_cache.json")
WIN = 100     # sin nada gratis: una captura "gana" si deja +1,00 o más (solo informe)
NEAR = 80     # otra captura de la misma pieza vale si queda a 0,80 o menos de `take`
BEST = 30     # `take` debe ser la mejor jugada o quedar a 0,30 o menos
# Explicaciones de las capturas que no ganan, escritas a mano a partir de la línea del motor (prof. 22).
WHY = {
    ("r1qqg1sw", "Nxd4"): "Nxd4 no: exd4 te recaptura el caballo y solo cambias caballo por alfil. Gratis es con el peón: cxd4.",
    ("rq3o0hd", "Nxd4"): "Nxd4 no: exd4 te recaptura el caballo y solo cambias caballo por alfil. Gratis es con el peón: cxd4.",
    ("rq3o0hd", "Qxd4"): "Qxd4 no: el peón de e5 defiende d4 y exd4 te come la dama. Gratis es con el peón: cxd4.",
    ("r1b0wf16", "Qxd5"): "Qxd5 no: cxd5 te come la dama. Gratis es con el peón: exd5.",
    ("r1b0wf16", "Nxd5"): "Nxd5 no: cxd5 te recaptura el caballo y solo cambias caballo por caballo. Gratis es con el peón: exd5.",
    ("rq6vrv6", "gxh3"): "gxh3 no: el peón de g2 deja de tapar la diagonal y Qxh1 se come tu torre. Con Nxh3 comes sin abrir nada.",
    ("rih7ltu", "Qxd4"): "Qxd4 no: cxd4 te recaptura y solo cambias damas. Con cxd4 el peón se come la dama gratis.",
    ("r11egxm7", "Bxf7"): "Bxf7+ no: tras Ke7 el peón de h6 ataca tu caballo de g5 y pierdes una pieza. Con Nxf7 el caballo sale del ataque y además ataca dama y torre.",
}
ASK = "¿Puedes comerte algo gratis (pieza o peón)?"
HINT = "Juega la captura en el tablero, o dime que nada."
NAME = {chess.PAWN: "peón", chess.KNIGHT: "caballo", chess.BISHOP: "alfil", chess.ROOK: "torre", chess.QUEEN: "dama", chess.KING: "rey"}
VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}


def clean(san):
    return san.replace("+", "").replace("#", "")


def fmt(cp):
    if abs(cp) >= 10000: return "mate" if cp > 0 else "-mate"
    return "%+.2f" % (cp / 100)


def lose_why(b, m, pv):
    """Explicación corta de por qué esa captura no gana: lo que responde el rival según el motor."""
    san = clean(b.san(m))
    c = b.copy(); c.push(m)
    if len(pv) < 2:
        return san + " no gana: el rival recupera el material."
    r = chess.Move.from_uci(pv[1])
    rsan = clean(c.san(r))
    cap = c.piece_at(r.to_square)
    if cap is not None and r.to_square == m.to_square:
        return san + " no: " + rsan + " te recaptura tu " + NAME[cap.piece_type] + " y pierdes más de lo que ganas."
    if cap is not None:
        return san + " no: " + rsan + " y pierdes tu " + NAME[cap.piece_type] + " de " + chess.square_name(r.to_square) + "."
    return san + " no: después de " + rsan + " pierdes material."


def analyse(D, ev):
    rows, report = [], []
    for it in D["RADAR"]:
        st = it["steps"][1]
        b = chess.Board(it["fen"])
        caps = [m for m in b.legal_moves if b.is_capture(m)]
        row = {"id": it["id"], "fen": it["fen"], "answer": st["answer"], "take": st.get("take")}
        if st["answer"]:
            tm = next((m for m in caps if clean(b.san(m)) == clean(st["take"])), None)
            assert tm is not None, ("take no legal o no es captura", it["id"], st["take"])
            assert chess.square_name(tm.to_square) == st["answer"], ("take no va a answer", it["id"])
            tv, _ = ev.move(b, tm)
            bu, bv, _ = ev.best(b)
            row.update(takeCp=tv, bestCp=bv, best=b.san(chess.Move.from_uci(bu)))
            also, lose, other = [], [], []
            for m in caps:
                if m == tm: continue
                v, pv = ev.move(b, m)
                san = clean(b.san(m))
                if m.to_square == tm.to_square:
                    rec = {"from": chess.square_name(m.from_square), "to": chess.square_name(m.to_square), "san": san}
                    if v >= tv - NEAR:
                        also.append(rec); row.setdefault("alsoCp", []).append((san, v))
                    else:
                        rec["why"] = WHY.get((it["id"], san)) or lose_why(b, m, pv); row.setdefault("genericWhy", []).extend([] if (it["id"], san) in WHY else [san])
                        lose.append(rec); row.setdefault("loseCp", []).append((san, v))
                elif v >= WIN and v >= tv - NEAR:  # otra pieza: solo si gana de verdad (informe)
                    other.append((san, v))
            row.update(also=also, lose=lose, other=other)
        else:
            bu, bv, _ = ev.best(b)
            wins = []
            for m in caps:
                v, _ = ev.move(b, m)
                if v >= WIN and v >= bv - NEAR and VAL[b.piece_at(m.to_square).piece_type if b.piece_at(m.to_square) else chess.PAWN] >= 1:
                    wins.append((clean(b.san(m)), v))
            row.update(bestCp=bv, best=b.san(chess.Move.from_uci(bu)), wins=wins)
        rows.append(row)
        ev.save()
        print(it["id"], row.get("take"), fmt(row.get("takeCp", row.get("bestCp"))), "also", [a["san"] for a in row.get("also", [])], "lose", [a["san"] for a in row.get("lose", [])], "other", row.get("other"), "wins", row.get("wins"), flush=True)
    return rows


def apply(D, rows):
    """Cambia el paso 2 en su lugar (mismo orden de campos, así el PR muestra solo lo que cambia)."""
    by = {r["id"]: r for r in rows}
    for it in D["RADAR"]:
        st = it["steps"][1]
        r = by[it["id"]]
        st["kind"] = "take"
        st["hint"] = HINT
        st.pop("takeAlso", None); st.pop("takeLose", None)
        if st["answer"]:
            if r["also"]: st["takeAlso"] = r["also"]
            if r["lose"]: st["takeLose"] = r["lose"]


def write_report(rows, depth):
    L = ["# Radar v2.5.6 · pregunta 2 como jugada real", "",
         "Motor: Stockfish 17.1 lite (WASM), profundidad %d. Evaluación desde el lado que juega (+1,00 = un peón)." % depth,
         "Criterio: otra captura de la misma pieza vale si deja +1,00 o más y queda a 0,80 o menos de la jugada de los datos.", ""]
    withc = [r for r in rows if r["answer"]]
    noc = [r for r in rows if not r["answer"]]
    bad_take = [r for r in withc if r["takeCp"] < r["bestCp"] - BEST]
    low_take = [r for r in withc if r["takeCp"] < WIN and r not in bad_take]
    L += ["## Resumen", "",
          "| Dato | Valor |", "|---|---|",
          "| Posiciones | %d |" % len(rows),
          "| Con captura gratis (take) | %d |" % len(withc),
          "| take que no es la mejor jugada (a más de 0,30) | %d |" % len(bad_take),
          "| take mejor jugada pero bajo +1,00 (gana un peón, la posición compensa en parte) | %d |" % len(low_take),
          "| Explicaciones genéricas (sin texto en WHY) | %d |" % sum(len(r.get("genericWhy", [])) for r in withc),
          "| Con otra captura de la misma pieza | %d |" % sum(1 for r in withc if r["also"] or r["lose"]),
          "| takeAlso (también ganan) | %d |" % sum(len(r["also"]) for r in withc),
          "| takeLose (no ganan) | %d |" % sum(len(r["lose"]) for r in withc),
          "| Captura de otra pieza que gana igual (informe) | %d |" % sum(1 for r in withc if r["other"]),
          "| Sin nada gratis donde alguna captura gana (informe) | %d |" % sum(1 for r in noc if r["wins"]), ""]
    L += ["## Posiciones con otra captura de la misma pieza", "", "| id | take | eval take | también ganan | no ganan |", "|---|---|---|---|---|"]
    for r in withc:
        if r["also"] or r["lose"]:
            L.append("| %s | %s | %s | %s | %s |" % (r["id"], r["take"], fmt(r["takeCp"]),
                     ", ".join("%s %s" % (s, fmt(v)) for s, v in r.get("alsoCp", [])) or "-",
                     ", ".join("%s %s" % (s, fmt(v)) for s, v in r.get("loseCp", [])) or "-"))
    if low_take:
        L += ["", "## take bajo +1,00 (es la mejor jugada; informe)", ""]
        for r in low_take: L.append("- %s: %s %s (mejor: %s)" % (r["id"], r["take"], fmt(r["takeCp"]), r["best"]))
    L += ["", "## Explicaciones de las capturas que no ganan", ""]
    for r in withc:
        for x in r["lose"]:
            L.append("- %s · %s" % (r["id"], x["why"]))
    if bad_take or any(r["other"] for r in withc) or any(r["wins"] for r in noc) or any(r.get("genericWhy") for r in withc):
        L += ["", "## Para revisar", ""]
        for r in bad_take: L.append("- %s: take %s deja %s y la mejor es %s %s" % (r["id"], r["take"], fmt(r["takeCp"]), r["best"], fmt(r["bestCp"])))
        for r in withc:
            if r["other"]: L.append("- %s: además de %s, gana igual comer otra pieza: %s" % (r["id"], r["take"], ", ".join("%s %s" % (s, fmt(v)) for s, v in r["other"])))
        for r in withc:
            if r.get("genericWhy"): L.append("- %s: explicación genérica para %s" % (r["id"], ", ".join(r["genericWhy"])))
        for r in noc:
            if r["wins"]: L.append("- %s (sin nada gratis): captura que gana %s" % (r["id"], ", ".join("%s %s" % (s, fmt(v)) for s, v in r["wins"])))
    open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depth", type=int, default=22)
    ap.add_argument("--engine", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    D = datos.load_data(REPO)
    # parte del paso 2 original si ya fue convertido (para poder volver a correrlo)
    for it in D["RADAR"]:
        st = it["steps"][1]
        if st["kind"] == "take": st["kind"] = "square"
    ev = Ev(a.engine or find_stockfish(), a.depth, CACHE)
    try:
        rows = analyse(D, ev)
    finally:
        ev.close()
    apply(D, rows)
    dash = [x for it in D["RADAR"] for x in json.dumps(it["steps"][1], ensure_ascii=False).split() if "\u2014" in x]
    assert not dash, ("raya larga en los textos", dash)
    if a.check:
        cur = datos.load_data(REPO)
        ok = cur["RADAR"] == D["RADAR"]
        print("data/radar.json coincide con el cálculo:" , ok)
        sys.exit(0 if ok else 1)
    datos.write_data(D, REPO)
    write_report(rows, a.depth)
    print("listo: data/radar.json e", REPORT)


if __name__ == "__main__":
    main()
