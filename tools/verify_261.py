#!/usr/bin/env python3
"""
Verificador v2.6.1: cada error de Aperturas que cambió respecto de la 2.6.0, revisado de nuevo con Stockfish a más
profundidad que al generarlo (criterios de verify_257):
  - el error es al menos 0,40 peor que la mejor jugada de la posición;
  - la réplica que cita el texto ("X? Y: ...") es legal y está a 0,30 o menos de la mejor réplica.
Además, en todo DATA.REP y DATA.LATER: las jugadas de las ramas no cambiaron y cada error es legal en su posición.

Uso: python tools/verify_261.py [--depth 18] [--engine RUTA] [--workers 2]
La memoria del motor se limpia en cada evaluación: el resultado es repetible.
Informe: tools/verify_261_report.md
"""
import argparse, json, os, re, subprocess, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
import datos

REPO = datos.REPO_DIR
REPORT = os.path.join(REPO, "tools", "verify_261_report.md")
BASE = "3fc767f"  # main con la 2.6.0 publicada (merge del PR #17)
WRONG, REPLY = 40, 30


def load_base():
    tmp = subprocess.check_output(["git", "-C", REPO, "archive", BASE, "data"])
    import tarfile, io, tempfile
    d = tempfile.mkdtemp(prefix="v261_")
    tarfile.open(fileobj=io.BytesIO(tmp)).extractall(d)
    os.makedirs(os.path.join(d, "tools"), exist_ok=True)
    return datos.load_data(d)


def walk(D):
    for grp in ("REP", "LATER"):
        for op in D.get(grp) or []:
            for br in op["branches"]:
                b = chess.Board()
                for i, m in enumerate(br["moves"]):
                    yield grp, op["key"], br["id"], i, m, b.copy()
                    b.push_san(m["n"])


_e = None
def init(path, depth):
    global _e, _d
    _e = chess.engine.SimpleEngine.popen_uci(path); _e.configure({"Threads": 1, "Hash": 256}); _d = depth


def check(job):
    tag, fen, n, why = job
    b = chess.Board(fen); lim = chess.engine.Limit(depth=_d)
    best = _e.analyse(b, lim, game=object())["score"].pov(b.turn).score(mate_score=100000)
    mv = b.parse_san(n)
    r = _e.analyse(b, lim, root_moves=[mv], game=object())
    v = r["score"].pov(b.turn).score(mate_score=100000)
    out = {"key": " ".join(fen.split()[:4]), "tag": tag, "n": n, "loss": best - v, "ok": best - v >= WRONG, "why": why}
    g = re.match(r"^\S+\?\s+([^\s:,.;]+)", why)
    if g:
        a = b.copy(); a.push(mv)
        try:
            ym = a.parse_san(g.group(1))
        except ValueError:
            out.update(ok=False, err="réplica ilegal"); return out
        bb = _e.analyse(a, lim, game=object())["score"].pov(a.turn).score(mate_score=100000)
        yv = _e.analyse(a, lim, root_moves=[ym], game=object())["score"].pov(a.turn).score(mate_score=100000)
        out["reply_gap"] = bb - yv
        if bb - yv > REPLY and not (bb > 5000 and yv > 5000): out.update(ok=False, err="réplica %d peor que la mejor" % (bb - yv))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depth", type=int, default=18)
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", "/usr/games/stockfish"))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--drop", action="store_true", help="marca en errores_261_datos.json los que fallan, para que errores_261.py no los use")
    a = ap.parse_args()
    D, B = datos.load_data(REPO), load_base()
    fails = []
    old = {(g, k, bid, i): m for g, k, bid, i, m, _ in walk(B)}
    jobs, seen = [], set()
    for g, k, bid, i, m, b in walk(D):
        o = old.get((g, k, bid, i))
        if not o or o["n"] != m["n"] or o["isUser"] != m["isUser"]:
            fails.append("[RAMA] %s %s jugada %d cambió" % (k, bid, i)); continue
        for w in m.get("wrongs", []):
            try: b.parse_san(w["n"])
            except ValueError: fails.append("[ILEGAL] %s %s %s" % (bid, m["n"], w["n"])); continue
            if w not in o.get("wrongs", []):
                key = (b.fen(), w["n"], w["why"])
                if key in seen: continue
                seen.add(key); jobs.append(("%s %d %s" % (bid, m["mn"], m["n"]), b.fen(), w["n"], w["why"]))
    print("errores nuevos a revisar: %d" % len(jobs), flush=True)
    with Pool(a.workers, initializer=init, initargs=(a.engine, a.depth)) as pool:
        res = list(pool.imap_unordered(check, jobs, chunksize=4))
    bad = [r for r in res if not r["ok"]]
    for r in bad: fails.append("[ERROR] %s · %s · pierde %d %s" % (r["tag"], r["n"], r["loss"], r.get("err", "")))
    if a.drop and bad:
        p = os.path.join(REPO, "tools", "errores_261_datos.json"); c = json.load(open(p, encoding="utf-8"))
        for r in bad:
            for x in c[r["key"]]["c"]:
                if x["n"] == r["n"]: x["drop"] = True
        json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0, sort_keys=True)
    L = ["# Verificación v2.6.1 · errores creíbles en Aperturas", "",
         "Stockfish, profundidad %d. %d errores nuevos revisados · %s" % (a.depth, len(res), "todo OK" if not fails else "%d fallas" % len(fails)), "",
         "Criterios: el error pierde al menos 0,40 frente a la mejor; la réplica citada está a 0,30 o menos de la mejor réplica; las jugadas de las ramas no cambian.", ""]
    if fails: L += ["## Fallas", ""] + ["- " + f for f in fails] + [""]
    L += ["| Dónde | Error | Pierde | Texto |", "|---|---|---:|---|"]
    L += ["| %s | %s | %s | %s |" % (r["tag"], r["n"], ("%+.2f" % (-r["loss"] / 100)).replace(".", ","), r["why"].replace("|", "/")) for r in sorted(res, key=lambda x: x["tag"])]
    open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not fails else "FALLAS: %d" % len(fails))
    for f in fails[:40]: print("  " + f)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
