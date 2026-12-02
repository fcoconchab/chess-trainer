#!/usr/bin/env python3
"""
Verificador v2.5.3: ramas del Sistema Londres y la Eslava alargadas hasta el comienzo del ataque.

1. Estructura de TODO DATA.REP (como verify_250): legalidad, isUser según el turno, transposiciones
   coherentes por color y textos sin raya larga; las ramas de londres, eslava y otras_b terminan en
   jugada del usuario.
2. Motor (Stockfish, prof. 22) SOLO en las jugadas nuevas (desde EXT_FROM): jugada del usuario
   a 0,30 o menos de la mejor; wrongs que pierden 0,80 o más (y textos tácticos coherentes,
   con check_tactical_claims de verify_250); alts a 0,30 o menos.

Uso:
  python tools/verify_253.py                 # informe en tools/verify_253_report.md
  python tools/verify_253.py --engine RUTA   # Stockfish en otra ruta
  Las evaluaciones se guardan en tools/verify_253_cache.json (ignorado por git).
"""
import argparse, json, os, re, sys, time
import chess, chess.engine
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_250 import check_tactical_claims, check_em_dash, key4, find_stockfish, load_data, INDEX_HTML

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_MD = os.path.join(REPO_DIR, "tools", "verify_253_report.md")
CACHE_JSON = os.path.join(REPO_DIR, "tools", "verify_253_cache.json")
# Número de jugadas que tenía cada rama en v2.5.2: lo que viene después es nuevo en v2.5.3.
EXT_FROM = {"esl_2bg5": 18, "esl_3qb3": 20, "esl_bd3_first": 18, "esl_bdg": 20, "esl_bg5_e4": 18, "esl_catalan": 18, "esl_catalan_nh4": 16, "esl_colle": 16, "esl_e3": 18, "esl_london2": 16, "esl_nc3": 18, "esl_nc3_4qb3": 20, "esl_nf3": 16, "esl_nf3_e3": 18, "esl_nf3_e4": 16, "esl_veresov": 20, "lon_2c5": 19, "lon_b6": 15, "lon_bd6_qb6": 19, "lon_c5": 13, "lon_c6_qb6": 17, "lon_d6_qb6": 15, "lon_g6": 17, "lon_main": 17, "lon_qb6": 19}

def cp(sc, pov):
    s = sc.pov(pov)
    if s.is_mate(): return 10000 if s.mate() > 0 else -10000
    return s.score()

class Ev:
    def __init__(self, path, depth, cache_path):
        self.path, self.d, self.cp_, self._e = path, depth, cache_path, None
        self.c = json.load(open(cache_path, encoding="utf-8")) if cache_path and os.path.exists(cache_path) else {}
    @property
    def e(self):
        if self._e is None:
            self._e = chess.engine.SimpleEngine.popen_uci(self.path)
            self._e.configure({"Threads": max(1, os.cpu_count() or 2), "Hash": 256})
        return self._e
    def save(self):
        if self.cp_: json.dump(self.c, open(self.cp_, "w", encoding="utf-8"))
    def best(self, b):
        k = "%d|best|%s" % (self.d, key4(b))
        if k not in self.c:
            i = self.e.analyse(b, chess.engine.Limit(depth=self.d))
            self.c[k] = [i["pv"][0].uci(), cp(i["score"], b.turn), [m.uci() for m in i["pv"][:8]]]
        return self.c[k]
    def move(self, b, m):
        bu, bv, bpv = self.best(b)
        if m.uci() == bu: return bv, bpv
        k = "%d|mv|%s|%s" % (self.d, key4(b), m.uci())
        if k not in self.c:
            c = b.copy(); c.push(m)
            if c.is_checkmate(): self.c[k] = [10000, [m.uci()]]
            else:
                i = self.e.analyse(c, chess.engine.Limit(depth=self.d))
                self.c[k] = [-cp(i["score"], c.turn), [m.uci()] + [x.uci() for x in i["pv"][:8]]]
        return self.c[k]
    def close(self):
        self.save()
        if self._e is not None: self._e.quit()

def main():
    ap = argparse.ArgumentParser(description="Verifica las jugadas nuevas de v2.5.3 con Stockfish.")
    ap.add_argument("--depth", type=int, default=22)
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", ""))
    ap.add_argument("--report", default=REPORT_MD)
    ap.add_argument("--budget", type=float, default=0, help="segundos máximos (0 = sin límite); con caché se continúa después")
    a = ap.parse_args()
    t0 = time.time(); D = load_data(INDEX_HTML)
    fails, rows, tmap = [], [], {"w": {}, "b": {}}
    for op in D["REP"]:
        for h in check_em_dash(op, op["key"]): fails.append("[RAYA] " + h)
    for op in D["REP"]:
        col = "w" if op["color"] == "white" else "b"; ut = chess.WHITE if col == "w" else chess.BLACK
        for br in op["branches"]:
            b = chess.Board()
            if op["key"] in ("londres", "eslava", "otras_b") and (not br["moves"] or not br["moves"][-1].get("isUser")): fails.append("[FIN] %s no termina en jugada tuya" % br["id"])
            for idx, m in enumerate(br["moves"]):
                if bool(m.get("isUser")) != (b.turn == ut): fails.append("[TURNO] %s ply %d" % (br["id"], idx + 1))
                try: mv = b.parse_san(m["n"])
                except Exception as e: fails.append("[ILEGAL] %s ply %d %s" % (br["id"], idx + 1, m["n"])); break
                if m.get("isUser"):
                    k = key4(b); sc = b.san(mv).rstrip("+#")
                    if k in tmap[col] and tmap[col][k][0] != sc: fails.append("[TRANSPOSICION] %s juega %s y %s juega %s" % (tmap[col][k][1], tmap[col][k][0], br["id"], sc))
                    tmap[col].setdefault(k, (sc, br["id"]))
                    for w in m.get("wrongs", []) + m.get("alt", []):
                        try: b.parse_san(w["n"])
                        except Exception: fails.append("[ILEGAL W/A] %s %s" % (br["id"], w["n"]))
                b.push(mv)
    ev = Ev(a.engine or find_stockfish(), a.depth, CACHE_JSON); stopped = False
    nu = nw = na = 0
    for op in D["REP"]:
        for br in op["branches"]:
            if br["id"] not in EXT_FROM: continue
            b = chess.Board()
            for idx, m in enumerate(br["moves"]):
                mv = b.parse_san(m["n"])
                if idx >= EXT_FROM[br["id"]] and m.get("isUser"):
                    if a.budget and time.time() - t0 > a.budget: stopped = True; break
                    bu, bv, _ = ev.best(b); bsan = b.san(chess.Move.from_uci(bu))
                    uv, _ = ev.move(b, mv); d = (bv - uv) / 100; ok = d <= 0.30; nu += 1
                    det = []
                    for w in m.get("wrongs", []):
                        wm = b.parse_san(w["n"]); wv, wpv = ev.move(b, wm); wd = (bv - wv) / 100; nw += 1
                        iss = check_tactical_claims(b, w["n"], w["why"], wpv, wd)
                        if wd < 0.80 or iss: ok = False; det.append("FALLA wrong %s (-%.2f) %s" % (w["n"], wd, "; ".join(iss)))
                        else: det.append("%s(-%.2f)" % (w["n"], wd))
                    for al in m.get("alt", []):
                        am = b.parse_san(al["n"]); av, _ = ev.move(b, am); ad = (bv - av) / 100; na += 1
                        if ad > 0.30: ok = False; det.append("FALLA alt %s (%.2f)" % (al["n"], ad))
                        else: det.append("alt %s(%.2f)" % (al["n"], ad))
                    if not ok: fails.append("[MOTOR] %s %d.%s" % (br["id"], b.fullmove_number, m["n"]))
                    rows.append("| `%s` | `%s%d%s%s` | %+.2f | `%s` (%+.2f) | %+.2f | **%s** | %s |" % (br["id"], "", b.fullmove_number, "." if b.turn == chess.WHITE else "...", m["n"], uv / 100, bsan, bv / 100, -d, "OK" if ok else "FALLA", " · ".join(det)))
                    ev.save()
                b.push(mv)
            if stopped: break
        if stopped: break
    ev.close()
    if stopped: print("Tiempo agotado: vuelve a correrlo (usa la caché)."); sys.exit(2)
    L = ["# Verificación v2.5.3 · ramas hasta el comienzo del ataque", "",
         "Stockfish prof. %d · %d ramas alargadas · %d jugadas nuevas tuyas · %d wrongs · %d alts · %s" % (a.depth, len(EXT_FROM), nu, nw, na, "todo OK" if not fails else "%d FALLAS" % len(fails)), "",
         "Estructura de todo DATA.REP: legalidad, turnos, final en jugada tuya, transposiciones y textos sin raya larga.", ""]
    if fails: L += ["## Fallas", ""] + ["- " + f for f in fails] + [""]
    L += ["| Rama | Jugada | Eval | Mejor | Delta | Estado | Detalles |", "|---|---|---:|---|---:|---|---|"] + rows
    open(a.report, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not fails else "FALLAS: %d" % len(fails)); sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
