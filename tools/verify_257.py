#!/usr/bin/env python3
"""
Verificador v2.5.7: ramas principales del Londres y la Escandinava, y planes de medio juego.

1. Estructura de todo DATA.REP (legalidad, turnos, transposiciones, sin raya larga): tools/verify_254.structure.
2. Ramas tocadas (lon_main, lon_qb6, lon_2c5, sc_nf3, sc_bd2c6, sc_8ne4, sc_8nd5), con Stockfish:
   - cada jugada tuya: la mejor o a 0,30 o menos;
   - cada alternativa: a 0,30 o menos;
   - cada error: al menos 0,40 peor, y la réplica que cita el texto es legal y está a 0,30 o menos de la mejor réplica;
   - cada jugada del rival: a 1,00 o menos de su mejor jugada (jugadas razonables);
   - la rama termina en jugada tuya.
   También cada texto corregido en otras ramas (las que comparten la posición).
3. Planes "londres" y "escandinava": criterios de tools/verify_252.py en cada ítem, y además:
   - todo ítem tiene "desde" (final de una rama + jugadas del rival que reproducen su FEN) o "estructura": "otra";
   - en historia/ejecuta/momento las jugadas del rival de "desde" son razonables (a 1,00 o menos de su mejor);
   - en castiga son errores de verdad (al menos 1,00 peores que su mejor jugada).

Uso: python tools/verify_257.py [--depth 22] [--budget 540]
  --budget: segundos máximos por corrida; con el caché (tools/verify_257_cache.json) la siguiente sigue donde quedó.
Informe: tools/verify_257_report.md
"""
import argparse, json, os, re, sys, time
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
from verify_254 import Ev, find_stockfish, structure, key4
from verify_250 import check_tactical_claims
import verify_252

REPO = datos.REPO_DIR
REPORT = os.path.join(REPO, "tools", "verify_257_report.md")
CACHE = os.path.join(REPO, "tools", "verify_257_cache.json")
TOUCHED = {"londres": ["lon_main", "lon_qb6", "lon_2c5"], "escandinava": ["sc_nf3", "sc_bd2c6", "sc_8ne4", "sc_8nd5"]}
OK, WRONG, RIVAL, CASTIGA = 30, 40, 100, 100
DEEP = 4  # si una jugada tuya o alternativa queda entre 0,30 y 0,40, se repite a profundidad +4 (ruido de búsqueda)
# Elecciones de repertorio conocidas: se informan como aviso, no como falla.
EXEMPT = {
    ("escandinava", 1, "d5"): "La Escandinava misma (1...d5): elección de repertorio; el motor prefiere 1...e6 o 1...c6 por ~0,3.",
    ("escandinava", 5, "c6"): "Tu elección de nov 2026: 5...c6 contra 5.Bd2 en vez de 5...Bg4 (más simple, misma estructura que contra 5.Nf3).",
}


class Budget(Exception):
    pass


class Eng:
    """Ev de verify_254 con tope de tiempo y la interfaz que usa verify_252.check_item."""

    def __init__(self, ev, budget):
        self.ev, self.t0, self.budget = ev, time.time(), budget

    def _tick(self):
        if self.budget and time.time() - self.t0 > self.budget:
            raise Budget()

    def best_full(self, b):
        k = "%d|best|%s" % (self.ev.d, key4(b))
        if k not in self.ev.c: self._tick()
        r = self.ev.best(b)
        if k not in self.ev.c or len(self.ev.c) % 5 == 0: self.ev.save()
        return r

    def mv_full(self, b, m):
        k = "%d|mv|%s|%s" % (self.ev.d, key4(b), m.uci())
        if k not in self.ev.c: self._tick()
        r = self.ev.move(b, m)
        self.ev.save()
        return r

    # interfaz de verify_252.Eval
    def best(self, b):
        bu, bv, _ = self.best_full(b)
        return b.san(chess.Move.from_uci(bu)), bv

    def move(self, b, m):
        return self.mv_full(b, m)[0]


def fmt(v):
    if abs(v) >= 9000: return ("+" if v > 0 else "-") + "M"
    return ("%+.2f" % (v / 100)).replace(".", ",")


def plain(s):
    return s.replace("+", "").replace("#", "")


def check_rep(D, E, rows, fails):
    for key, ids in TOUCHED.items():
        op = next(o for o in D["REP"] if o["key"] == key)
        for bid in ids:
            br = next(x for x in op["branches"] if x["id"] == bid)
            if not br["moves"][-1]["isUser"]:
                fails.append("[FIN] %s no termina en jugada tuya" % bid)
            b = chess.Board()
            for i, m in enumerate(br["moves"]):
                mv = b.parse_san(m["n"])
                bu, bv, bpv = E.best_full(b)
                v, _ = E.mv_full(b, mv)
                dl = bv - v
                tag = "%s %d%s %s" % (bid, m["mn"], "" if m["isUser"] else "...", m["n"]) if key == "londres" else \
                      "%s %d%s %s" % (bid, m["mn"], "..." if m["isUser"] else "", m["n"])
                best_san = b.san(chess.Move.from_uci(bu))
                if m["isUser"]:
                    uv, ubv, ubest, udl = v, bv, best_san, dl
                    if OK < dl <= WRONG and E.deep:
                        bu2, bv2, _ = E.deep.best(b); v2, _ = E.deep.move(b, mv); E.deep.save()
                        uv, ubv, udl, ubest = v2, bv2, bv2 - v2, b.san(chess.Move.from_uci(bu2)) + " (prof. %d)" % (E.deep.d)
                    ex = EXEMPT.get((key, m["mn"], m["n"]))
                    if ex and udl > OK:
                        rows.append((tag, "tu jugada", fmt(uv), "%s %s" % (ubest, fmt(ubv)), "AVISO", "Δ " + fmt(-udl) + " · " + ex))
                    good = udl <= OK or bool(ex)
                    if not ex or udl <= OK:
                        rows.append((tag, "tu jugada", fmt(uv), "%s %s" % (ubest, fmt(ubv)), "OK" if good else "FALLA", "Δ " + fmt(-udl)))
                    if not good: fails.append("[JUGADA] %s Δ %s" % (tag, fmt(-udl)))
                    for a in m.get("alt", []):
                        am = b.parse_san(a["n"]); av, _ = E.mv_full(b, am); adl = bv - av
                        adepth = ""
                        if OK < adl <= WRONG and E.deep:
                            _, bv2, _ = E.deep.best(b); av2, _ = E.deep.move(b, am); E.deep.save()
                            adl, av, adepth = bv2 - av2, av2, " (prof. %d)" % E.deep.d
                        g = adl <= OK
                        rows.append((tag, "alt " + a["n"], fmt(av), "%s %s" % (best_san, fmt(bv)), "OK" if g else "FALLA", "Δ " + fmt(-adl) + adepth))
                        if not g: fails.append("[ALT] %s %s Δ %s" % (tag, a["n"], fmt(-adl)))
                    for w in m.get("wrongs", []):
                        wm = b.parse_san(w["n"]); wv, wpv = E.mv_full(b, wm); wdl = bv - wv
                        issues = check_tactical_claims(b, w["n"], w["why"], wpv, wdl / 100)
                        mref = re.search(r"\?\s+([KQRBN]?[a-h]?[1-8]?x?[a-h][1-8][+#]?|O-O-O|O-O)", w["why"])
                        if mref:
                            c = b.copy(); c.push(wm)
                            try:
                                rm = c.parse_san(mref.group(1))
                                ru, rv, _ = E.best_full(c)
                                r2, _ = E.mv_full(c, rm)
                                if rv - r2 > OK: issues.append("la réplica citada %s está %s peor que %s" % (mref.group(1), fmt(r2 - rv), c.san(chess.Move.from_uci(ru))))
                            except ValueError:
                                issues.append("réplica citada ilegal")
                        g = wdl >= WRONG and not issues
                        rows.append((tag, "error " + w["n"], fmt(wv), "%s %s" % (best_san, fmt(bv)), "OK" if g else "FALLA", ("Δ " + fmt(-wdl)) + ("; " + "; ".join(issues) if issues else "")))
                        if not g: fails.append("[ERROR] %s %s Δ %s %s" % (tag, w["n"], fmt(-wdl), issues))
                else:
                    good = dl <= RIVAL
                    rows.append((tag, "rival", fmt(-v), "%s %s" % (best_san, fmt(-bv)), "OK" if good else "FALLA", "Δ " + fmt(-dl)))
                    if not good: fails.append("[RIVAL] %s Δ %s" % (tag, fmt(-dl)))
                b.push(mv)


def check_fixed_elsewhere(D, E, rows, fails):
    """Textos corregidos en ramas no tocadas (comparten la posición): misma comprobación de error."""
    import contenido_257 as C
    for key, wn, _, new in C.WHY_FIX:
        op = next(o for o in D["REP"] if o["key"] == key)
        for br in op["branches"]:
            if br["id"] in TOUCHED.get(key, []): continue
            b = chess.Board()
            for m in br["moves"]:
                for w in m.get("wrongs", []):
                    if w["why"] == new and w["n"] == wn:
                        bu, bv, _ = E.best_full(b)
                        wm = b.parse_san(wn); wv, wpv = E.mv_full(b, wm); wdl = bv - wv
                        issues = check_tactical_claims(b, wn, new, wpv, wdl / 100)
                        g = wdl >= WRONG and not issues
                        rows.append(("%s %d %s" % (br["id"], m["mn"], m["n"]), "error " + wn, fmt(wv), fmt(bv), "OK" if g else "FALLA", "Δ " + fmt(-wdl)))
                        if not g: fails.append("[ERROR] %s %s" % (br["id"], wn))
                b.push_san(m["n"])


def check_plans(D, E, rows, fails):
    for it in D["PLAN"]:
        if it["plan"] not in ("londres", "escandinava"): continue
        if it.get("estructura") == "otra":
            if it["phase"] != "planb": fails.append("[PLAN] %s marcado otra estructura fuera del plan B" % it["id"])
            rows.append((it["id"], "posición", "", "", "OK", "otra estructura (plan B)"))
            continue
        de = it.get("desde")
        if not de:
            fails.append("[PLAN] %s sin 'desde' ni 'estructura'" % it["id"]); continue
        op = next(o for o in D["REP"] if any(x["id"] == de["rama"] for x in o["branches"]))
        br = next(x for x in op["branches"] if x["id"] == de["rama"])
        b = chess.Board()
        for m in br["moves"]: b.push_san(m["n"])
        okpos = True
        for s in de["jugadas"]:
            bu, bv, _ = E.best_full(b); mv = b.parse_san(s); v, _ = E.mv_full(b, mv); dl = bv - v
            if it["phase"] == "castiga":
                g = dl >= CASTIGA; what = "error del rival %s" % s
            else:
                g = dl <= RIVAL; what = "jugada del rival %s" % s
            rows.append((it["id"], what, fmt(-v), "%s %s" % (b.san(chess.Move.from_uci(bu)), fmt(-bv)), "OK" if g else "FALLA", "Δ " + fmt(-dl)))
            if not g: fails.append("[PLAN] %s %s Δ %s" % (it["id"], what, fmt(-dl)))
            b.push(mv)
        if b.fen() != it["fen"]:
            okpos = False; fails.append("[PLAN] %s: la FEN no es el final de %s + %s" % (it["id"], de["rama"], de["jugadas"]))
        rows.append((it["id"], "posición", "", "", "OK" if okpos else "FALLA", "final de %s%s" % (de["rama"], (" + " + " ".join(de["jugadas"])) if de["jugadas"] else "")))
        # rival dentro de las historias (frames con jugada) y respuestas del rival entre preguntas
        c = chess.Board(it["fen"])
        for st in it["steps"]:
            if st["kind"] == "show":
                for fr in st["frames"]:
                    if fr.get("mv"):
                        mv = verify_252.find(c, fr["mv"]); bu, bv, _ = E.best_full(c); v, _ = E.mv_full(c, mv); dl = bv - v
                        g = dl <= RIVAL
                        rows.append((it["id"], "historia: rival %s" % fr["mv"]["san"], fmt(-v), "%s %s" % (c.san(chess.Move.from_uci(bu)), fmt(-bv)), "OK" if g else "FALLA", "Δ " + fmt(-dl)))
                        if not g: fails.append("[PLAN] %s rival %s" % (it["id"], fr["mv"]["san"]))
                        c.push(mv)
                continue
            if st["kind"] == "move":
                c.push(verify_252.find(c, st["sols"][0]))
                if st.get("opp"):
                    mv = verify_252.find(c, st["opp"]); bu, bv, _ = E.best_full(c); v, _ = E.mv_full(c, mv); dl = bv - v
                    g = dl <= RIVAL
                    rows.append((it["id"], "rival %s" % st["opp"]["san"], fmt(-v), "%s %s" % (c.san(chess.Move.from_uci(bu)), fmt(-bv)), "OK" if g else "FALLA", "Δ " + fmt(-dl)))
                    if not g: fails.append("[PLAN] %s rival %s" % (it["id"], st["opp"]["san"]))
                    c.push(mv)
        # criterios de verify_252 (sols, alts, errores)
        r2 = []
        good = verify_252.check_item(it, E, r2)
        for r in r2: rows.append((r[0], r[1], r[2], r[3], "OK" if r[4].startswith("OK") else "FALLA", r[4]))
        if not good: fails.append("[PLAN] %s no cumple los criterios de verify_252" % it["id"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depth", type=int, default=22)
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", ""))
    ap.add_argument("--budget", type=float, default=0)
    a = ap.parse_args()
    D = datos.load_data(REPO)
    fails, rows = [], []
    n = structure(D, fails)
    ev = Ev(a.engine or find_stockfish(), a.depth, CACHE)
    E = Eng(ev, a.budget)
    E.deep = Ev(a.engine or find_stockfish(), a.depth + DEEP, CACHE.replace(".json", "_deep.json"))
    try:
        check_rep(D, E, rows, fails)
        check_fixed_elsewhere(D, E, rows, fails)
        check_plans(D, E, rows, fails)
    except Budget:
        ev.close(); E.deep.close()
        print("PARCIAL: se acabó el tiempo; vuelve a correr para seguir (caché: %d evaluaciones)" % len(ev.c))
        sys.exit(2)
    ev.close(); E.deep.close()
    L = ["# Verificación v2.5.7 · ramas principales y planes de medio juego", "",
         "Stockfish %s, profundidad %d. %d posiciones tuyas revisadas en la estructura de DATA.REP. %d comprobaciones · %s" %
         ("17.1 lite (WASM)" if "stockfish" in (a.engine or find_stockfish()) else "", a.depth, n, len(rows), "todo OK" if not fails else "%d fallas" % len(fails)),
         "", "Criterios: tu jugada y alternativas a 0,30 o menos de la mejor; errores al menos 0,40 peores y su réplica citada a 0,30 o menos "
         "de la mejor réplica; jugadas del rival a 1,00 o menos de su mejor (en Castiga, al menos 1,00 peores: errores de verdad); "
         "planes con los criterios de verify_252 y posición = final de una rama + jugadas del rival (o plan B, otra estructura).", ""]
    if fails:
        L += ["## Fallas", ""] + ["- " + f for f in fails] + [""]
    L += ["| Dónde | Qué | Eval | Mejor | Estado | Detalle |", "|---|---|---:|---|---|---|"]
    L += ["| %s | %s | %s | %s | **%s** | %s |" % r for r in rows]
    open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not fails else "FALLAS: %d" % len(fails))
    for f in fails: print("  " + f)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
