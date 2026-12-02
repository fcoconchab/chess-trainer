#!/usr/bin/env python3
"""
Verificador v2.5.4: Regla B corregida, rama nueva 5.Qb3 Qb6 y textos corregidos.

1. Estructura de TODO DATA.REP (igual que verify_253): legalidad, isUser según el turno,
   transposiciones coherentes por color y textos sin raya larga; las ramas de londres, eslava
   y otras_b terminan en jugada del usuario.
2. Motor (Stockfish, prof. 22) en las jugadas nuevas de esl_nc3_5qb3 (desde 5...Qb6):
   jugada del usuario a 0,30 o menos de la mejor; wrongs que pierden 0,80 o más (con textos
   tácticos coherentes, check_tactical_claims de verify_250); alts a 0,30 o menos.
3. Afirmaciones de texto corregidas en v2.5.4, comprobadas en su posición:
   Regla B antes y después de cxd5 cxd5, el final de sc_2nc3 y la frase de lon_main 9.e4.

Uso:
  python tools/verify_254.py                 # informe en tools/verify_254_report.md
  python tools/verify_254.py --engine RUTA   # Stockfish en otra ruta
  Las evaluaciones se guardan en tools/verify_254_cache.json (ignorado por git).
"""
import argparse, json, os, sys, time
import chess, chess.engine
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify_250 import check_tactical_claims, check_em_dash, key4, find_stockfish, load_data, INDEX_HTML

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_MD = os.path.join(REPO_DIR, "tools", "verify_254_report.md")
CACHE_JSON = os.path.join(REPO_DIR, "tools", "verify_254_cache.json")
# Rama nueva: desde qué jugada (índice en moves) se verifica con motor. Antes de 5...Qb6 son las mismas posiciones de esl_nc3.
NEW_FROM = {"esl_nc3_5qb3": 9}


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
            opt = {"Hash": 256}
            th = self._e.options.get("Threads")
            if th is not None:
                opt["Threads"] = max(1, min(os.cpu_count() or 2, th.max or 1))
            self._e.configure(opt)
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


def board_after(seq):
    b = chess.Board()
    for s in seq.split(): b.push_san(s)
    return b


def structure(D, fails):
    tmap = {"w": {}, "b": {}}
    for op in D["REP"]:
        for h in check_em_dash(op, op["key"]): fails.append("[RAYA] " + h)
    for op in D["REP"]:
        col = "w" if op["color"] == "white" else "b"; ut = chess.WHITE if col == "w" else chess.BLACK
        for br in op["branches"]:
            b = chess.Board()
            if op["key"] in ("londres", "eslava", "otras_b") and (not br["moves"] or not br["moves"][-1].get("isUser")):
                fails.append("[FIN] %s no termina en jugada tuya" % br["id"])
            for idx, m in enumerate(br["moves"]):
                if bool(m.get("isUser")) != (b.turn == ut): fails.append("[TURNO] %s ply %d" % (br["id"], idx + 1))
                try: mv = b.parse_san(m["n"])
                except Exception: fails.append("[ILEGAL] %s ply %d %s" % (br["id"], idx + 1, m["n"])); break
                if m.get("isUser"):
                    k = key4(b); sc = b.san(mv).rstrip("+#")
                    if k in tmap[col] and tmap[col][k][0] != sc:
                        fails.append("[TRANSPOSICION] %s juega %s y %s juega %s" % (tmap[col][k][1], tmap[col][k][0], br["id"], sc))
                    tmap[col].setdefault(k, (sc, br["id"]))
                    for w in m.get("wrongs", []) + m.get("alt", []):
                        try: b.parse_san(w["n"])
                        except Exception: fails.append("[ILEGAL W/A] %s %s" % (br["id"], w["n"]))
                b.push(mv)
    return sum(len(v) for v in tmap.values())


def main():
    ap = argparse.ArgumentParser(description="Verifica los cambios de contenido de v2.5.4 con Stockfish.")
    ap.add_argument("--depth", type=int, default=22)
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", ""))
    ap.add_argument("--report", default=REPORT_MD)
    a = ap.parse_args()
    D = load_data(INDEX_HTML)
    fails, rows, claims = [], [], []
    npos = structure(D, fails)
    ev = Ev(a.engine or find_stockfish(), a.depth, CACHE_JSON)
    eng_name = ev.e.id.get("name", "Stockfish")

    # 2. Rama nueva
    nu = nw = na = 0
    B = {b["id"]: b for o in D["REP"] for b in o["branches"]}
    for bid, start in NEW_FROM.items():
        if bid not in B: fails.append("[FALTA] rama %s" % bid); continue
        b = chess.Board()
        for idx, m in enumerate(B[bid]["moves"]):
            mv = b.parse_san(m["n"])
            if idx >= start and m.get("isUser"):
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
                if not ok: fails.append("[MOTOR] %s %d...%s" % (bid, b.fullmove_number, m["n"]))
                rows.append("| `%s` | `%d%s%s` | %+.2f | `%s` (%+.2f) | %+.2f | **%s** | %s |" % (
                    bid, b.fullmove_number, "." if b.turn == chess.WHITE else "...", m["n"], uv / 100, bsan, bv / 100, -d + 0.0,
                    "OK" if ok else "FALLA", " · ".join(det)))
                ev.save()
            b.push(mv)

    # 3. Afirmaciones de texto
    def claim(desc, ok, detail):
        claims.append("| %s | **%s** | %s |" % (desc, "OK" if ok else "FALLA", detail))
        if not ok: fails.append("[TEXTO] " + desc)

    def delta(b, san):
        bu, bv, _ = ev.best(b); v, _ = ev.move(b, b.parse_san(san)); return (bv - v) / 100, b.san(chess.Move.from_uci(bu)), bv / 100

    p = board_after("d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 Qb3")
    dq, best, bv = delta(p, "Qb6"); dc, _, _ = delta(p, "Bc8")
    claim("Regla B con c6 sosteniendo d5 (5.Qb3): Qb6 a 0,30 o menos de la mejor y Bc8 al menos 0,50 peor",
          dq <= 0.30 and dc >= 0.50, "mejor `%s` (%+.2f) · Qb6 %+.2f · Bc8 %+.2f (respecto de la mejor)" % (best, bv, -dq + 0.0, -dc + 0.0))
    p = board_after("d4 d5 c4 c6 Nc3 Nf6 e3 Bf5 cxd5 cxd5 Qb3")
    dc, best, bv = delta(p, "Bc8"); dq, _, _ = delta(p, "Qb6")
    qm = p.parse_san("Qb6"); _, qpv = ev.move(p, qm); t = p.copy(); line = []
    for u in qpv:
        mm = chess.Move.from_uci(u)
        if mm not in t.legal_moves: break
        line.append(t.san(mm)); t.push(mm)
    mat = sum({1: 1, 2: 3, 3: 3, 4: 5, 5: 9}.get(x.piece_type, 0) * (1 if x.color else -1) for x in t.piece_map().values())
    claim("Regla B tras cxd5 cxd5 con Nc3 (6.Qb3): Bc8 a 0,30 o menos de la mejor; tras Qb6 el blanco responde Nxd5 y gana un peón",
          dc <= 0.30 and dq >= 0.50 and len(line) > 1 and line[1] == "Nxd5" and mat >= 1,
          "mejor `%s` (%+.2f) · Bc8 %+.2f · Qb6 %+.2f (respecto de la mejor) · línea %s · material blancas %+d" % (best, bv, -dc + 0.0, -dq + 0.0, " ".join(line[:5]), mat))
    p = chess.Board()
    for m in B["sc_2nc3"]["moves"]: p.push_san(m["n"])
    legal = {p.san(x) for x in p.legal_moves}
    ds = {s: delta(p, s)[0] for s in ("Nec6", "f6", "Qd6")}
    _, best, bv = delta(p, "Nec6")
    claim("Final de sc_2nc3: Be7 y Bd6 no son legales; Nec6, f6 y Qd6 a 0,30 o menos de la mejor",
          "Be7" not in legal and "Bd6" not in legal and all(v <= 0.30 for v in ds.values()),
          "mejor `%s` (%+.2f) · " % (best, bv) + " · ".join("%s %+.2f" % (k, -v + 0.0) for k, v in ds.items()) + " (respecto de la mejor)")
    p = board_after("d4 d5 Bf4 Nf6 e3 e6 Nd2 c5 c3 Nc6 Ngf3 Bd6 Bg3 O-O Bd3 b6 e4")
    pd, pf = p.piece_at(chess.D6), p.piece_at(chess.F6)
    claim("lon_main 9.e4: e5 atacaría a la vez su alfil de d6 y su caballo de f6",
          bool(pd and pd.symbol() == "b" and pf and pf.symbol() == "n"), "d6=%s · f6=%s" % (pd, pf))
    ev.close()

    L = ["# Verificación v2.5.4 · Regla B, rama 5.Qb3 Qb6 y textos", "",
         "%s prof. %d · %d posiciones con jugada tuya en todo DATA.REP · %d jugadas nuevas · %d wrongs · %d alts · %s" % (
             eng_name, a.depth, npos, nu, nw, na, "todo OK" if not fails else "%d FALLAS" % len(fails)), "",
         "Estructura de todo DATA.REP: legalidad, turnos, final en jugada tuya, transposiciones y textos sin raya larga.", ""]
    if fails: L += ["## Fallas", ""] + ["- " + f for f in fails] + [""]
    L += ["## Rama nueva", "", "| Rama | Jugada | Eval | Mejor | Delta | Estado | Detalles |", "|---|---|---:|---|---:|---|---|"] + rows
    L += ["", "## Afirmaciones de texto", "", "| Afirmación | Estado | Detalle |", "|---|---|---|"] + claims
    open(a.report, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not fails else "FALLAS: %d" % len(fails)); sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
