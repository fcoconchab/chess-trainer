#!/usr/bin/env python3
"""
Alarga las líneas que se cortaban a mitad de un cambio (v2.9.2). El paso a paso y los textos dan una cuenta solo cuando la posición
final está tranquila: ninguno de los dos puede ganar 2 puntos o más comiendo (tools/tablero.py, cierre). Aquí se siguen con Stockfish las que no
llegaban, hasta 24 medias jugadas, y se guardan en tools/lineas_292_datos.json. Los generadores de siempre las aplican.

  python tools/lineas_292.py RUTA_DE_STOCKFISH     calcula y escribe (después: momentos_270.py y amenazas_280.py)
  python tools/lineas_292.py --check               confirma que en data/ no queda ninguna línea abierta
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
import datos
from tablero import cierre as _cierre, recorre
from amenazas_280 import other
cierre = lambda b, li, mi: _cierre(b, li, mi, 99)  # aquí se busca dónde se asienta, aunque quede lejos; la app no da cifras si pasan de 10
REPO = datos.REPO_DIR; OUT = os.path.join(REPO, "tools", "lineas_292_datos.json"); MAX = 24


def todas():
    """(clave, posición, línea completa desde ahí, cuántas jugadas del comienzo no se guardan, cuántas se muestran siempre)"""
    lee = lambda f: json.load(open(os.path.join(REPO, "data", f + ".json"), encoding="utf-8")); D = {}
    for f in ("radar", "contar", "motivos", "defend", "castiga", "remontar", "segura"):
        if os.path.exists(os.path.join(REPO, "data", f + ".json")): D.update({it["id"]: it for it in lee(f)})
    for k, v in lee("lineas").items(): f = D[k.split(":")[0]]["fen"]; yield "lineas:" + k, other(f) if v[0] else f, v[1:], 0, 1
    for f, pre in (("momentos", ""), ("amenazas", "am:")):
        for m in lee(f):
            b = chess.Board(m["fen"]); yield pre + m["id"] + ":line", m["fen"], m["line"] or [b.parse_san(m["best"]).uci()], 0, 1
            for u, v in m["m"].items():
                if v[0] == 2: yield pre + m["id"] + ":" + u, m["fen"], [u] + v[1:], 1, 2
            for u, v in m.get("th", {}).items(): yield pre + m["id"] + ":th:" + u, other(m["fen"]), [u] + v[1:], 1, 1


def main():
    L = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}; ab = [t for t in todas() if cierre(chess.Board(t[1]), t[2], t[4]) is None]
    if "--check" in sys.argv: print("todas asentadas" if not ab else "%d abiertas: %s" % (len(ab), [a[0] for a in ab][:5])); sys.exit(1 if ab else 0)
    e = chess.engine.SimpleEngine.popen_uci(sys.argv[1]); e.configure({"Hash": 256}); lin = json.load(open(os.path.join(REPO, "data", "lineas.json"), encoding="utf-8")); falta = []
    for k, fen, li, salta, mi in ab:
        P = recorre(chess.Board(fen), li); li = [z.move_stack[-1].uci() for z in P[1:]]
        while cierre(chess.Board(fen), li, mi) is None and len(li) < MAX:
            b = recorre(chess.Board(fen), li)[-1]; pv = e.analyse(b, chess.engine.Limit(depth=18)).get("pv", [])
            if not pv: break
            for m in pv:  # la línea más corta que ya se asienta
                li.append(m.uci())
                if cierre(chess.Board(fen), li, mi) is not None or len(li) >= MAX: break
        if cierre(chess.Board(fen), li, mi) is None: falta.append(k)
        if k.startswith("lineas:"): lin[k[7:]] = [lin[k[7:]][0]] + li
        else: L[k] = li[salta:]
    e.quit(); open(OUT, "w", encoding="utf-8").write(json.dumps(L, ensure_ascii=False, indent=0, sort_keys=True) + "\n"); open(os.path.join(REPO, "data", "lineas.json"), "w", encoding="utf-8").write(datos.fmt(lin)); print(len(ab), "alargadas; sin asentar:", falta)

if __name__ == "__main__": main()
