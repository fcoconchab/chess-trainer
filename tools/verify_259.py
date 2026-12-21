#!/usr/bin/env python3
"""
Verificador v2.5.9: rama nueva sc_2qf3 (Escandinava contra 2.Qf3).

Usa los mismos criterios que tools/verify_257.py (estructura de todo DATA.REP y, con Stockfish, cada jugada tuya,
alternativa, error y jugada del rival de la rama). Excepción declarada: 2.Qf3 misma es un error del blanco (la razón
de la rama), así que su aviso de "jugada del rival poco razonable" se informa como AVISO y no como falla.

Uso: python tools/verify_259.py [--depth 22] [--engine RUTA]
Informe: tools/verify_259_report.md
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
import verify_257 as V
from verify_254 import Ev, find_stockfish, structure

V.TOUCHED = {"escandinava": ["sc_2qf3"]}
REPORT = os.path.join(V.REPO, "tools", "verify_259_report.md")
CACHE = os.path.join(V.REPO, "tools", "verify_259_cache.json")
RIVAL_ERROR = "sc_2qf3 2 Qf3"  # la jugada que da origen a la rama


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--depth", type=int, default=22)
    ap.add_argument("--engine", default=os.environ.get("STOCKFISH", ""))
    a = ap.parse_args()
    D = datos.load_data(V.REPO)
    fails, rows = [], []
    n = structure(D, fails)
    eng = a.engine or find_stockfish()
    E = V.Eng(Ev(eng, a.depth, CACHE), 0)
    E.deep = Ev(eng, a.depth + V.DEEP, CACHE.replace(".json", "_deep.json"))
    V.check_rep(D, E, rows, fails)
    E.ev.close(); E.deep.close()
    avisos = [f for f in fails if RIVAL_ERROR in f]
    fails = [f for f in fails if RIVAL_ERROR not in f]
    rows = [r[:4] + ("AVISO", r[5] + " · error del blanco a propósito: es la rama") if RIVAL_ERROR in r[0] and r[4] == "FALLA" else r for r in rows]
    L = ["# Verificación v2.5.9 · rama sc_2qf3 (Escandinava contra 2.Qf3)", "",
         "Stockfish (%s), profundidad %d (+%d en dudas). %d posiciones tuyas revisadas en la estructura de DATA.REP. %d comprobaciones · %s" %
         (os.path.basename(eng), a.depth, V.DEEP, n, len(rows), "todo OK" if not fails else "%d fallas" % len(fails)),
         "", "Criterios de verify_257: tu jugada y alternativas a 0,30 o menos de la mejor; errores al menos 0,40 peores y su réplica "
         "citada a 0,30 o menos de la mejor réplica; jugadas del rival a 1,00 o menos de su mejor, salvo 2.Qf3 (aviso declarado).", ""]
    if fails:
        L += ["## Fallas", ""] + ["- " + f for f in fails] + [""]
    if avisos:
        L += ["## Avisos", ""] + ["- " + f for f in avisos] + [""]
    L += ["| Dónde | Qué | Eval | Mejor | Estado | Detalle |", "|---|---|---:|---|---|---|"]
    L += ["| %s | %s | %s | %s | **%s** | %s |" % r for r in rows]
    open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not fails else "FALLAS: %d" % len(fails))
    for f in fails + avisos: print("  " + f)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
