#!/usr/bin/env python3
"""
Momentos de las partidas de Francisco (v2.7.0; mates del Taller y posiciones normales, v2.7.1): escribe data/momentos.json y data/partidas.json.

Fuente: sus 16 partidas rápidas de Chess.com (22 sep a 21 dic 2026), pasadas por Stockfish 16. Los números viven en
tools/momentos_270_datos.json: por posición, TODAS las jugadas legales a profundidad 20 y la mejor y la jugada a 24.
Los textos (qué pasó, por qué la buena, la señal) están aquí, escritos y revisados a mano contra esas líneas.
No hay nombres de rivales en el repositorio: la app los completa cuando lee la partida desde Chess.com.

  tipo   cae: la pieza cae donde la comen · suelta: deja otra sin defensa · amenaza: no ve lo que viene
         regalo: no aprovecha · mate: permite mate · matemio: no ve su mate · otro
  k      err: error grave · mate: no vio un mate en una (Taller de errores) · ok: posición normal, sin error
  m      cada jugada legal: [0] buena · [1, línea...] se puede mejor, no regala nada · [2, línea...] falla (línea = cómo sigue el rival)
         buena = pierde menos de 6 puntos de probabilidad de ganar (fórmula de Lichess); falla = 15 o más

Uso: python tools/momentos_270.py          escribe data/
     python tools/momentos_270.py --check  comprueba que data/ coincide
"""
import json, math, os, sys
import chess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos
REPO = datos.REPO_DIR; SRC = os.path.join(REPO, "tools", "momentos_270_datos.json")
GOOD, BAD = 6, 15
# v2.9.2: líneas que se cortaban antes de que la cuenta se asentara, alargadas con Stockfish 19 (tools/lineas_292.py): "<id>:<jugada o line>"
LARGAS = json.load(open(os.path.join(REPO, "tools", "lineas_292_datos.json"), encoding="utf-8")) if os.path.exists(os.path.join(REPO, "tools", "lineas_292_datos.json")) else {}
# v2.9.2: dos posiciones donde el motor ve dos jugadas iguales. Se enseña la que explica el texto (Stockfish 19, profundidad 23)
MEJOR = {("cc184530535664", 38): ["f6g4", "g5f4", "g3f4", "f3g4", "f5e4", "e2f3", "f4g4"], ("cc190364459292", 36): ["f6g5", "f4e5", "c6e5", "d6e5", "g7g8", "h3g5"]}

# (partida, media jugada): tipo, qué pasó, por qué la buena, la señal
T = {
 ("cc184227384064", 15): ("regalo", "No regalaste nada, pero dejaste pasar un alfil gratis.", "Tu peón echa al caballo de c6. Después tu dama da jaque en a4 y se come el alfil de a5.", "Su alfil de a5 solo lo cuidaba el caballo de c6."),
 ("cc184227384064", 17): ("regalo", "Atacaste su dama, pero ella se va a h5 y todo queda parejo.", "Tu caballo tapa el ataque contra g2, ataca su alfil de h3 y se suma a tu alfil contra f7.", "Su alfil de h3 no tenía quién lo cuidara."),
 ("cc184235106022", 6): ("regalo", "Tenías mate en una y le diste tiempo de abrirle salida a su rey.", "Tu dama da jaque por la diagonal de h4 a e1. Nada puede taparla y su rey no tiene adónde ir.", "Movió los peones de f y g: la diagonal hacia su rey quedó abierta."),
 ("cc184235106022", 32): ("regalo", "Su dama estaba atrapada en a6 y la dejaste escapar a a4.", "Tu torre ataca su dama y no le queda una casilla buena. Se la ganas por una torre.", "Su dama estaba sola en tu campo, casi sin casillas."),
 ("cc184235106022", 34): ("regalo", "Su dama seguía atrapada en a6 y otra vez se escapó a a4.", "Tu torre ataca su dama y no le queda una casilla buena. Se la ganas por una torre.", "Era la misma oportunidad de la jugada anterior."),
 ("cc184235106022", 52): ("regalo", "Tenías un mate que no podía parar. Con rey a h8 le diste tiempo de defenderse con el alfil.", "Tu alfil se suma a tu dama contra g2. Amenaza mate y no lo puede evitar.", "Tu dama ya estaba al lado de su rey: solo faltaba otra pieza."),
 ("cc184283286354", 17): ("cae", "Su alfil de e7 se come tu caballo gratis.", "Tu dama ataca b7, que nadie cuida, y f7, donde ya apunta tu alfil.", "Su alfil de e7 llegaba a h4: la diagonal estaba libre."),
 ("cc184522493316", 16): ("regalo", "Había un caballo gratis en c3 y te enrocaste.", "Comes el caballo. Si te come con el alfil, tu dama come en c3 con jaque.", "El caballo de c3 tenía un defensor y tú, dos atacantes en la misma diagonal."),
 ("cc184528118990", 23): ("regalo", "Su caballo de d5 estaba gratis. En vez de comerlo, dejaste que su peón comiera en c3.", "Comes el caballo. Si su dama se come tu alfil, tu dama se la come a ella.", "Tu alfil y tu dama apuntaban a d5. Él solo lo cuidaba con la dama."),
 ("cc184528118990", 25): ("cae", "Su caballo come en c3 y su alfil entra con jaque, atacando también tu torre de a1.", "Te enrocas y tu rey sale de la diagonal de su alfil. Ya no hay jaque en c3.", "Su alfil de a5 miraba a tu rey, que seguía en el centro."),
 ("cc184528118990", 31): ("regalo", "Te llevaste un peón, pero tenías mate en 3.", "Es jaque y su rey no tiene buena salida: después de peón a e6, tu dama da mate en f7.", "No tenía peones en f7 ni en g7: la diagonal hacia su rey estaba abierta."),
 ("cc184528118990", 33): ("otro", "Cambias las damas cuando vas perdiendo y su alfil de a1 se escapa.", "Pones tu rey a salvo. Después tu torre entra en e1 con jaque.", "Su rey también estaba en el centro, con la columna e abierta."),
 ("cc184530167836", 30): ("suelta", "Cambia todo en f6 y te gana una pieza.", "Tu caballo cuida al de f6 y ataca al suyo de e5.", "En f6 él atacaba con 3 piezas y tú defendías con 2."),
 ("cc184530167836", 34): ("regalo", "Dejaste pasar una pieza y su caballo come en f7, al lado de tu rey.", "Comes el alfil. Si su dama te come, tu peón a f6 ataca a la vez su dama y su caballo.", "Su dama y su caballo de e5 podían quedar atacados por un solo peón."),
 ("cc184530167836", 44): ("cae", "Su caballo de e5 se come tu dama.", "Tu caballo ataca al suyo y le ofrece cambiarlo. En d7 lo cuidan tu dama y tu torre.", "Su caballo de e5 ya atacaba d7 antes de que movieras."),
 ("cc184530457996", 13): ("amenaza", "Su caballo come en f2 y ataca a la vez tu dama y tu torre de h1.", "Tu dama ataca su caballo de e4 y amenaza mate en f7.", "Su caballo y su alfil de b6 apuntaban juntos a f2."),
 ("cc184530457996", 23): ("cae", "Su dama se come tu alfil y se te escapa la dama que podías ganar.", "Tu torre ataca su dama, y justo detrás está su rey. No se puede escapar: la ganas.", "Su dama estaba delante de su rey en una columna abierta."),
 ("cc184530535664", 22): ("suelta", "Come tu caballo de f6 y ataca tu dama. Tu alfil de g4 queda sin defensa y pierdes una pieza.", "Tu rey queda a salvo y tu torre también cuida el caballo de f6.", "Tu caballo de f6 era el único que cuidaba g4."),
 ("cc184530535664", 38): ("cae", "Te llevas un peón, pero su alfil de g5 se come tu dama.", "Tu dama y tu caballo apuntan juntos a h2: amenazas mate y tiene que entregar algo.", "Su alfil de g5 defendía h4."),
 ("cc189191357592", 20): ("amenaza", "Cambia damas, come tu alfil de e6 y su caballo salta a f7: ataca a la vez tu rey y tu torre.", "Cambias las damas tú primero y su caballo ya no llega a f7 con ventaja.", "Su caballo de e5 miraba f7, al lado de tu rey."),
 ("cc189191357592", 24): ("cae", "Te llevas el caballo, pero su alfil de f4 se come tu dama.", "Eliminas el caballo que iba a saltar a b5 contra tu dama. Es un cambio parejo.", "Su alfil de f4 defendía al caballo de e5, justo al lado."),
 ("cc189191542844", 33): ("amenaza", "Te comes su alfil, pero su dama come en g5, ataca tu alfil de g6 y entra a e3 con jaque.", "Tu dama cuida el alfil de g6 y su alfil de g5 sigue atacado.", "Tu rey seguía en el centro y su dama podía entrar por e3."),
 ("cc189191542844", 35): ("mate", "Dama a e3 es mate. Tu torre ocupó f1, la única salida de tu rey.", "Sacas a tu rey del centro. Ahora puede escapar a h2.", "Su dama podía entrar a e3 con jaque y tu rey solo tenía f1."),
 ("cc189755640878", 27): ("amenaza", "Su peón come en e4 y ataca a la vez tu alfil de d3 y tu caballo de f3.", "Te comes el peón que iba a atacarte dos piezas.", "Un peón suyo en e4 atacaba d3 y f3 a la vez."),
 ("cc189755640878", 43): ("suelta", "Tu dama dejó solo al alfil de c2 y su dama se lo come gratis.", "Le abres camino a tu alfil de g3, y tu dama sigue cuidando c2.", "Tu dama de d1 era la única que cuidaba al alfil de c2."),
 ("cc189958105790", 25): ("amenaza", "Su peón va a h4 y tu alfil de g3 no tiene adónde ir.", "En h6 tu alfil queda a salvo: nada suyo llega ahí.", "En g3 tu alfil no tenía salida: f4 la cubría su caballo, y h2 y f2 tus peones."),
 ("cc189958105790", 27): ("amenaza", "Su peón a h4 encierra tu alfil de g3. Tu rival no lo vio, pero era una pieza.", "Le abres a tu alfil una salida en h2.", "Tu alfil de g3 seguía sin salida."),
 ("cc189958105790", 29): ("amenaza", "Su peón a h4 seguía encerrando tu alfil de g3.", "Le abres a tu alfil una salida en h2.", "Tu alfil de g3 seguía sin salida, por tercera jugada."),
 ("cc189958105790", 45): ("regalo", "Seguías ganando, pero dejaste pasar el golpe contra su rey.", "Rompes los peones que cuidan a su rey. Si te come, tu dama entra en g6 con jaque.", "Tu dama y tu alfil de e4 apuntaban juntos a g6."),
 ("cc189958105790", 47): ("otro", "Te llevas un peón, pero su torre va a b4 y ataca la tuya. Se te va la ventaja.", "Salvas tu torre y de paso atacas su dama por la columna d.", "Su alfil de a4 atacaba tu torre de c2: había que salvarla, no salir a comer."),
 ("cc190067396474", 24): ("cae", "Su caballo de f3 se come el tuyo: nada cuidaba e5.", "Salvas tu caballo atacado comiéndote el suyo de e4.", "Su peón atacaba tu caballo de f6, y e5 lo defendía su caballo de f3."),
 ("cc190067396474", 34): ("suelta", "Su caballo come en f6 y tu defensa se cae.", "Su caballo de e4 estaba casi gratis. Si su torre te come, tu alfil se come el suyo de g5.", "Al caballo de e4 solo lo cuidaba su torre."),
 ("cc190067396474", 36): ("suelta", "Su caballo come en f6 y se junta con su dama contra tu rey.", "Ofreces cambiar las damas: sin la suya, el ataque se acaba.", "Tu caballo de f6 era tu último defensor cerca del rey."),
 ("cc190364459292", 26): ("suelta", "Atacas su dama, pero ella se come el peón de c7 con jaque y se escapa.", "Tu caballo tapa la columna c y saca una pieza.", "Su dama en c4 apuntaba a c7, y desde ahí daba jaque."),
 ("cc190364459292", 36): ("suelta", "Atacas su dama, pero su peón come en f6 con jaque y su ataque entra con todo.", "Eliminas el peón que iba a comer en f6 con jaque.", "Su dama y su peón de g5 atacaban f6, al lado de tu rey."),
 ("cc190364459292", 42): ("amenaza", "Te llevas un peón, pero su dama da jaque en e6 y te obliga a cambiar damas cuando va ganando.", "Tu dama cuida e6 y ataca su caballo de h3.", "Su dama tenía un jaque en e6."),
 ("cc190364459292", 44): ("otro", "Es un jaque que no lleva a nada: su rey se va a g2 y él sigue atacando.", "Tu caballo ataca su alfil de e5 y destapa tu dama contra él.", "Antes de dar jaque, mira adónde se va su rey."),
 ("cc190364459292", 56): ("mate", "Te comes la torre, pero dama a e6 es mate. Tu rival no lo vio.", "Es jaque y no lo dejas respirar: es mate en 4.", "Su dama amenazaba mate en e6 y tu rey no tenía salida: solo servía dar jaque."),
}

# Mates en una del Taller de errores: seguía ganando, por eso no cuentan como error grave
MATES = {
 ("cc184522493316", 94): ("matemio", "Era jaque, pero su rey escapa a c4. Seguías ganando.", "Tu dama se pega al rey y tu peón de c6 la cuida: no la puede comer.", "Tu peón de c6 cuidaba b5, justo al lado de su rey."),
 ("cc184528118990", 55): ("matemio", "Era jaque, pero su rey escapa a e7. Seguías ganando.", "Tu dama se pega al rey y tu alfil de c6 la cuida. Su propia torre le tapa la salida.", "Tu alfil de c6 cuidaba d7, justo al lado de su rey."),
 ("cc184528118990", 57): ("matemio", "Era jaque, pero su rey escapa a d8. Seguías ganando.", "Tu torre da jaque pegada al rey y tu alfil de c6 la cuida.", "Otra vez tu alfil de c6 cuidaba d7."),
 ("cc189753814004", 46): ("matemio", "Te llevas un caballo, pero su alfil se come tu torre. Seguías ganando.", "Tu dama da jaque por la primera fila. Su caballo no puede comerla: destaparía a tu torre.", "Su caballo de e2 estaba atado por tu torre de e3."),
}
# Posiciones normales de las mismas partidas: jugó bien y hay más de una buena, o una captura natural
NORMAL = [("cc184235106022", 24), ("cc184283286354", 13), ("cc184283286354", 25), ("cc184530167836", 14), ("cc184530167836", 18), ("cc189191542844", 15), ("cc189753814004", 16), ("cc189753814004", 18),
          ("cc189753814004", 20), ("cc189755640878", 15), ("cc189755640878", 21), ("cc189958105790", 21), ("cc189958105790", 37), ("cc190364459292", 14), ("cc190367449362", 23)]
# Otros 3 errores graves confirmados a profundidad 24 que no estaban entre los 38: cuentan en las cifras, no se practican
EXTRA = {("cc184530457996", 17): "otro", ("cc189191542844", 31): "cae", ("cc190364459292", 8): "amenaza"}


def wp(c): return 100.0 if c >= 9000 else 0.0 if c <= -9000 else 50 + 50 * (2 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, c)))) - 1)


# v2.11.0: la medida a fondo manda (tools/buenas_2110.py). Una jugada que pierde menos de 6 puntos nunca queda como fallo, y una que pierde 8 o más no queda como buena
_B = os.path.join(REPO, "tools", "buenas_2110_datos.json"); BUENAS = json.load(open(_B, encoding="utf-8")) if os.path.exists(_B) else {}
def afina(k, fen, u, best):
    L = BUENAS.get(" ".join(fen.split()[:4])); x = L.get(u, 99) if L else None
    return k if x is None else 0 if k == 2 and x < 6 else 1 if k == 0 and x >= 8 and u != best else k


def moment(j, tx, kind="err"):
    b = chess.Board(j["fen"]); best = j["best"][0]; w = wp(best[1]); extra = set(j.get("ok_extra", []))
    m = {}
    for uci, s, pv, dep in j["m"]:
        loss = w - wp(s); mate1 = s >= 9999
        k = 0 if loss < GOOD or (uci in extra and loss < BAD) or uci == best[0] else 1 if loss < BAD else 2
        k = (0 if mate1 else max(k, 1)) if j.get("mate1") else afina(k, j["fen"], uci, (MEJOR.get((j["g"], j["ply"])) or [best[0]])[0])
        m[uci] = [0] if k == 0 else [k] + pv[:1 if k == 1 else 4]
    played = b.parse_san(j["played"]).uci()
    if kind == "err" and not j.get("mate1") and m[played][0] == 0: raise SystemExit("la jugada marcada como error sale buena: %s" % j)
    if kind == "err": m[played] = [2] + j["after"][1][:4]
    gid = "%s:%d" % (j["g"], j["ply"]); alt = MEJOR.get((j["g"], j["ply"]))
    if alt:
        if m[alt[0]][0]: raise SystemExit("la jugada elegida no es de las buenas: %s %s" % (gid, alt))
        best = [alt[0], best[1], alt]
    best = [best[0], best[1], LARGAS.get(gid + ":line") or (alt or best[2][:5])]
    for u in m:
        if m[u][0] == 2 and gid + ":" + u in LARGAS: m[u] = [2] + LARGAS[gid + ":" + u]
    assert len(m) == b.legal_moves.count(), "faltan jugadas"
    o = {"id": "%s:%d" % (j["g"], j["ply"]), "g": j["g"], "ply": j["ply"], "t": j["t"], "fen": j["fen"], "color": j["color"], "last": j["last"], "played": j["played"],
         "secs": j["secs"], "k": kind, "best": b.san(chess.Move.from_uci(best[0])), "line": best[2], "ev": [best[1], j["after"][0] if "after" in j else 9999]}
    if kind == "mate": m[played] = [1] + j["after"][1][:1]
    if kind != "ok":
        o["pun"] = LARGAS.get(gid + ":" + played) or j["after"][1][:5]; o["loss"] = round(w - wp(o["ev"][1]))
        o["tipo"], o["que"], o["por"], o["sen"] = tx
        if j.get("gift"): o["gift"] = 1
    o["m"] = m
    return o


PV = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}


def dama(j):
    """Su respuesta te come la dama y dos medias jugadas después sigues 4 puntos o más abajo (v2.7.2)."""
    b = chess.Board(j["fen"]); me = b.turn; bal = lambda: sum(PV[p.piece_type] * (1 if p.color == me else -1) for p in b.piece_map().values()); b0 = bal()
    b.push_san(j["played"]); pv = j["after"][1]; c = b.piece_at(chess.Move.from_uci(pv[0]).to_square) if pv else None
    if not c or c.piece_type != chess.QUEEN: return False
    for u in pv[:3]: b.push_uci(u)
    return bal() - b0 <= -4


def build():
    D = json.load(open(SRC, encoding="utf-8"))
    J = {(j["g"], j["ply"]): j for j in D["pos"]}
    M = [moment(J[k], T[k]) for k in T] + [moment(J[k], MATES[k], "mate") for k in MATES] + [moment(J[k], None, "ok") for k in NORMAL]
    for o in M:
        if o["k"] == "ok": assert o["m"][chess.Board(o["fen"]).parse_san(o["played"]).uci()][0] == 0, o["id"]
    M.sort(key=lambda o: (o["t"], o["ply"]))
    P = []
    for g in D["games"]:
        gr = [{"ply": o["ply"], "tipo": o["tipo"], "loss": o["loss"], "secs": o["secs"]} for o in M if o["g"] == g["id"] and o["k"] == "err" and o["loss"] >= 20]
        for (gid, ply), tipo in EXTRA.items():
            if gid == g["id"]: j = J[(gid, ply)]; gr.append({"ply": ply, "tipo": tipo, "loss": round(wp(j["best"][0][1]) - wp(j["after"][0])), "secs": j["secs"]})
        for x in gr:
            if dama(J[(g["id"], x["ply"])]): x["q"] = 1
        P.append(dict(g, graves=sorted(gr, key=lambda x: x["ply"])))
    return M, P


def main():
    M, P = build(); D = datos.load_data(REPO); idx = datos.load_index(REPO)
    if "--check" in sys.argv:
        ok = D.get("MOMENTOS") == M and D.get("PARTIDAS") == P
        print("data/momentos.json y data/partidas.json coinciden (%d momentos, %d partidas)" % (len(M), len(P)) if ok else "NO coinciden: corre tools/momentos_270.py"); sys.exit(0 if ok else 1)
    for k, f in (("MOMENTOS", "momentos.json"), ("PARTIDAS", "partidas.json")):
        if not any(e["clave"] == k for e in idx): idx.append({"clave": k, "archivo": f})
    D["MOMENTOS"], D["PARTIDAS"] = M, P
    # solo se escriben los dos archivos nuevos y el índice
    for f, o in (("momentos.json", M), ("partidas.json", P), ("indice.json", idx)):
        open(os.path.join(REPO, "data", f), "w", encoding="utf-8", newline="\n").write(datos.fmt(o))
    from collections import Counter
    print(len(M), "momentos", Counter(o.get("tipo", "normal") for o in M), "·", len(P), "partidas ·", sum(len(p["graves"]) for p in P), "graves en", sum(p["n"] for p in P), "jugadas")

if __name__ == "__main__": main()
