#!/usr/bin/env python3
"""
Verificador del mazo "Plan de juego" (v2.5.2): DATA.PLAN en index.html.

Para cada ítem reproduce los pasos y comprueba con Stockfish:
  - Jugadas pedidas (sols): la mejor o a 0,30 o menos de la mejor (o mate, o ganadora
    por +3,00 o más cuando la mejor también lo es: dos formas de ganar una pieza).
  - Alternativas aceptadas como buenas (alts): a 0,30 o menos de la mejor
    (o a 0,50 o menos si también ganan por +1,50 o más).
  - Jugadas marcadas como error (wrongs): al menos 0,40 peores que la mejor.
  - Preguntas Sí/No con "bad": la jugada desaconsejada pierde al menos 1,00.
  - Jugadas con '#': el mate es real.
  - Legalidad de todas las jugadas, flechas y casillas; textos sin raya larga.

Uso:
  python tools/verify_252.py                     # profundidad 22, informe en tools/verify_252_report.md
  python tools/verify_252.py --depth 18          # iteración rápida
  python tools/verify_252.py --only pl_l_hist    # solo algunos ítems (separados por coma)
  python tools/verify_252.py --engine RUTA       # Stockfish en otra ruta
  Las evaluaciones se guardan en tools/verify_252_cache.json: una segunda pasada es inmediata.
"""
import argparse, glob, json, os, re, sys, time
import chess, chess.engine

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_HTML = os.path.join(REPO_DIR, "index.html")
REPORT_MD = os.path.join(REPO_DIR, "tools", "verify_252_report.md")
CACHE_JSON = os.path.join(REPO_DIR, "tools", "verify_252_cache.json")
TOL_OK, TOL_WRONG, TOL_BAD = 30, 40, 100

def find_stockfish():
    for pat in ("**/*.exe", "**/stockfish*"):
        for p in glob.glob(os.path.join(REPO_DIR, "tools", "bin", pat), recursive=True):
            if os.path.isfile(p) and os.access(p, os.X_OK):
                return p
    raise FileNotFoundError("No se encontró Stockfish en tools/bin/ (usa --engine)")

def load_plan(path):
    if path.endswith(".json"):
        d = json.load(open(path, encoding="utf-8")); return d["PLAN"], d["PLAN_META"]
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip().startswith("const DATA = "):
                d = json.loads(re.match(r"\s*const DATA = (\{.*\});?\s*$", line).group(1))
                return d["PLAN"], d["PLAN_META"]
    raise ValueError("No se encontró DATA en index.html")

def cp(score, pov):
    s = score.pov(pov)
    if s.is_mate(): return 10000 - abs(s.mate()) if s.mate() > 0 else -10000 + abs(s.mate())
    return s.score()

class Eval:
    def __init__(self, path, depth, cache_path=None):
        self.path, self.d, self.cache_path, self._e = path, depth, cache_path, None
        self.cache = {}
        if cache_path and os.path.exists(cache_path):
            try: self.cache = json.load(open(cache_path, encoding="utf-8"))
            except Exception: self.cache = {}
    @property
    def e(self):
        if self._e is None:
            self._e = chess.engine.SimpleEngine.popen_uci(self.path)
            self._e.configure({"Threads": max(1, (os.cpu_count() or 2)), "Hash": 256})
        return self._e
    def save(self):
        if self.cache_path: json.dump(self.cache, open(self.cache_path, "w", encoding="utf-8"))
    def best(self, b):
        k = "%d|best|%s" % (self.d, b.fen())
        if k not in self.cache:
            i = self.e.analyse(b, chess.engine.Limit(depth=self.d))
            self.cache[k] = [b.san(i["pv"][0]), cp(i["score"], b.turn)]
        return tuple(self.cache[k])
    def move(self, b, m):
        k = "%d|mv|%s|%s" % (self.d, b.fen(), m.uci())
        if k not in self.cache:
            c = b.copy(); c.push(m)
            if c.is_checkmate(): v = 10000
            elif c.is_game_over(): v = 0
            else:
                i = self.e.analyse(c, chess.engine.Limit(depth=self.d)); v = -cp(i["score"], c.turn)
            self.cache[k] = v
        return self.cache[k]
    def close(self):
        self.save()
        if self._e is not None: self._e.quit()

def fmt(v):
    if abs(v) >= 9000: return ("+" if v > 0 else "-") + "M"
    return ("%+.2f" % (v / 100)).replace(".", ",")

def find(b, d):
    m = chess.Move(chess.parse_square(d["from"]), chess.parse_square(d["to"]))
    if m not in b.legal_moves:
        m = chess.Move(m.from_square, m.to_square, promotion=chess.QUEEN)
    assert m in b.legal_moves, "ilegal: %s en %s" % (d, b.fen())
    assert b.san(m) == d["san"], "SAN distinta: %s vs %s" % (b.san(m), d["san"])
    return m

def check_item(it, ev, rows):
    b = chess.Board(it["fen"]); ok = True
    txt = json.dumps(it, ensure_ascii=False)
    if "—" in txt: rows.append((it["id"], "texto", "", "", "FALLA: raya larga")); ok = False
    sq = lambda s: chess.parse_square(s)
    for si, st in enumerate(it["steps"]):
        k = st["kind"]
        if k == "show":
            for fr in st["frames"]:
                for a in fr.get("arrows", []): sq(a[0]); sq(a[1])
                if fr.get("mv"): b.push(find(b, fr["mv"]))
            continue
        if k in ("choice", "square"):
            if st.get("bad"):
                m = b.parse_san(st["bad"]); bs, bv = ev.best(b); v = bv if b.san(m) == bs else ev.move(b, m); dl = bv - v
                good = dl >= TOL_BAD; ok &= good
                rows.append((it["id"], "paso %d · ¿%s?" % (si + 1, st["bad"]), fmt(v), "%s %s" % (bs, fmt(bv)), ("OK" if good else "FALLA") + " (pierde %s)" % fmt(-dl)))
            if k == "square": sq(st["answer"])
            continue
        bs, bv = ev.best(b)
        for kind, lst, test in (("sol", st["sols"], lambda dl, v: dl <= TOL_OK or v >= 9000 or (v >= 300 and v + dl >= 300)),
                                ("alt", st.get("alts", []), lambda dl, v: dl <= TOL_OK or (v >= 150 and dl <= 50)),
                                ("error", st.get("wrongs", []), lambda dl, v: dl >= TOL_WRONG)):
            for d in lst:
                m = find(b, d); v = bv if b.san(m) == bs else ev.move(b, m); dl = bv - v
                if "#" in d["san"]:
                    c = b.copy(); c.push(m); assert c.is_checkmate(), "no es mate: " + d["san"]
                good = test(dl, v); ok &= good
                rows.append((it["id"], "paso %d · %s %s" % (si + 1, kind, d["san"]), fmt(v), "%s %s" % (bs, fmt(bv)), ("OK" if good else "FALLA") + " (Δ %s)" % fmt(-dl)))
        b.push(find(b, st["sols"][0]))
        if st.get("opp"): b.push(find(b, st["opp"]))
    return ok

def main():
    ap = argparse.ArgumentParser(description="Verifica DATA.PLAN con Stockfish.")
    ap.add_argument("--depth", type=int, default=22)
    ap.add_argument("--only", default="")
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", ""))
    ap.add_argument("--data", default=INDEX_HTML)
    ap.add_argument("--report", default=REPORT_MD)
    ap.add_argument("--no-cache", action="store_true", help="no usar tools/verify_252_cache.json")
    a = ap.parse_args()
    plan, meta = load_plan(a.data)
    if a.only: plan = [x for x in plan if x["id"] in a.only.split(",")]
    ev = Eval(a.engine or find_stockfish(), a.depth, None if a.no_cache else CACHE_JSON)
    rows = []; bad = []; t0 = time.time()
    for it in plan:
        try:
            if not check_item(it, ev, rows): bad.append(it["id"])
        except AssertionError as e:
            rows.append((it["id"], "estructura", "", "", "FALLA: %s" % e)); bad.append(it["id"])
        ev.save(); print(it["id"], "OK" if it["id"] not in bad else "FALLA", flush=True)
    ev.close()
    lines = ["# Verificación v2.5.2 · mazo Plan de juego", "",
             "Stockfish prof. %d · %d ítems · %d comprobaciones · %s" % (a.depth, len(plan), len(rows), "todo OK" if not bad else "FALLAN: " + ", ".join(bad)), "",
             "Criterios: jugada pedida ≤ 0,30 de la mejor (o mate, o ganadora ≥ +3,00 cuando la mejor también lo es); alternativa aceptada ≤ 0,30 (o ≤ 0,50 si también gana por +1,50 o más); jugada marcada como error ≥ 0,40 peor; jugada desaconsejada en preguntas Sí/No pierde ≥ 1,00.", "",
             "| Ítem | Comprobación | Eval | Mejor | Estado |", "|---|---|---:|---|---|"]
    lines += ["| `%s` | %s | %s | %s | **%s** |" % r for r in rows]
    open(a.report, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
