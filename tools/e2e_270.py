#!/usr/bin/env python3
"""
Pruebas v2.7.0: las partidas de Chess.com llegan solas.

  1. Datos: las 38 posiciones y las 16 partidas; todas las jugadas legales clasificadas; las aceptadas son legales y la errada no.
  2. Primer día: 38 momentos y 16 partidas, una sola vez, sin pisar una tarjeta propia de la misma posición.
  3. Lectura: mes en curso (y el anterior la primera vez), una petición a la vez, espera de 10 minutos, sin repetir partidas.
  4. Una partida nueva (sintética, con 5 errores graves) pasa por el motor real y deja 3 momentos, los de mayor pérdida.
  5. Sin red, con límite (403) o con el motor caído: mensaje claro, queda pegar la partida y nada se pierde.
  6. Revisar la partida, y el paso real desde la 2.6.3 y la 2.6.4 con el progreso intacto.

Solo partidas sintéticas en la red simulada. Uso: python tools/e2e_270.py   (informe en tools/e2e_270_report.md)
"""
import asyncio, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
import datos, e2e_254 as E, e2e_264 as E4
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_270_report.md"); CHROME = E4.CHROME
MOVES = "1. e4 c5 2. Nf3 Nc6 3. Bb5 g6 4. O-O Bg7 5. c3 e5 6. Nd4 Qh4 7. Nf3 Qxe4 8. Ba6 Nd8 9. Re1 Qf5 10. Bd3 Qf6 11. Bf1 d5 12. Bc4 Qb6 13. Nxe5 Ne7 14. Kf1 Bh3 15. Bxd5 Qd6 16. Bc4 Bxg2+ 17. Kxg2 Bxe5 18. d4 cxd4"
BLUNDERS = {11: 40, 15: 34, 19: 33, 23: 38, 27: 39}  # media jugada: puntos perdidos según Stockfish nativo


def ccgame(num, white, black, moves, result="1-0", tc="600", cls="rapid", rules="chess", t=None, wr=400, br=380, link=None):
    t = t or int(time.time()) - 3600; d = time.strftime("%Y.%m.%d", time.gmtime(t)); h = time.strftime("%H:%M:%S", time.gmtime(t)); out = []; clk = [600.0, 600.0]; k = 0
    for w in moves.split():
        if w.endswith("."): out.append(w); continue
        clk[k % 2] -= 7.4; m, s = divmod(clk[k % 2], 60); out.append("%s {[%%clk 0:%02d:%04.1f]}" % (w, m, s)); k += 1
        if k % 2 and k: out.append("%d..." % ((k + 1) // 2))
    if out[-1].endswith("..."): out.pop()
    url = "https://www.chess.com/game/live/%d" % num; uid = "%08d-0000-11f1-85d9-c8405601000f" % (num % 10 ** 8)
    pgn = '[Event "Live Chess"]\n[Site "Chess.com"]\n[Date "%s"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n[UTCDate "%s"]\n[UTCTime "%s"]\n[WhiteElo "%d"]\n[BlackElo "%d"]\n[TimeControl "%s"]\n[Termination "x"]\n[Link "%s"]\n\n%s %s\n' % (d, white, black, result, d, h, wr, br, tc, link or url, " ".join(out), result)
    return {"url": url, "pgn": pgn, "time_control": tc, "end_time": t + 600, "rated": True, "uuid": uid, "time_class": cls, "rules": rules, "white": {"username": white, "rating": wr, "result": "win"}, "black": {"username": black, "rating": br, "result": "resigned"}}


def test_data(R):
    G = "Datos"; D = datos.load_data(REPO)
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "momentos_270.py"), "--check"], capture_output=True, text=True)
    R.check(G, "momentos_270.py --check reproduce data/", r.returncode == 0, (r.stdout + r.stderr).strip()[-120:])
    err = [m for m in D["MOMENTOS"] if m["k"] == "err"]; bad = []
    for m in D["MOMENTOS"]:
        b = chess.Board(m["fen"]); legal = {x.uci() for x in b.legal_moves}; pl = b.parse_san(m["played"]).uci(); be = b.parse_san(m["best"]).uci()
        if set(m["m"]) != legal: bad.append(m["id"] + " faltan jugadas")
        if m["m"][be][0] != 0: bad.append(m["id"] + " la mejor no está aceptada")
        if m["k"] == "err" and m["m"][pl][0] == 0: bad.append(m["id"] + " la errada está aceptada")
        for u, v in m["m"].items():
            if len(v) > 1: c = b.copy(); c.push_uci(u); chess.Move.from_uci(v[1]) in c.legal_moves or bad.append(m["id"] + " réplica ilegal " + u)
        for ln, first in ((m["line"], None), (m.get("pun", []), pl)):
            c = b.copy(); first and c.push_uci(first)
            for u in ln:
                if chess.Move.from_uci(u) not in c.legal_moves: bad.append(m["id"] + " línea ilegal"); break
                c.push_uci(u)
        if m["k"] == "err" and not all(m.get(k) for k in ("que", "por", "sen", "tipo")): bad.append(m["id"] + " sin textos")
    R.check(G, "38 errores con todas sus jugadas clasificadas, líneas legales y textos", len([m for m in err if not m.get("mate1")]) == 38 and not bad, bad[:4])
    R.check(G, "16 partidas, 465 jugadas, 40 errores graves confirmados a profundidad 24", len(D["PARTIDAS"]) == 16 and sum(p["n"] for p in D["PARTIDAS"]) == 465 and sum(len(p["graves"]) for p in D["PARTIDAS"]) == 40)
    raw = "".join(open(os.path.join(REPO, "data", f), encoding="utf-8").read() for f in ("momentos.json", "partidas.json")).lower()
    R.check(G, "sin nombres de rivales en el repositorio", not any(n in raw for n in ("opponent", "opp\"", "white", "black")))


class Net:
    """Chess.com simulado."""
    def __init__(self): self.games, self.mode, self.hits, self.now, self.maxpar = {}, "ok", [], 0, 0
    async def handler(self, route):
        self.now += 1; self.maxpar = max(self.maxpar, self.now); m = route.request.url.split("/games/")[1]; self.hits.append(m); await asyncio.sleep(.05); self.now -= 1
        if self.mode == "red": await route.abort(); return
        st = {"ok": 200, "limite": 403}[self.mode]
        await route.fulfill(status=st, headers={"access-control-allow-origin": "*", "content-type": "application/json"}, body=json.dumps({"games": self.games.get(m, [])}))


async def open_app(p, srv, net, init=""):
    b, ctx, page, errs = await E.new_ctx(p, CHROME); await ctx.unroute("https://api.chess.com/**"); await ctx.route("https://api.chess.com/**", net.handler)
    if init: await ctx.add_init_script("if (!localStorage.ct2) localStorage.setItem('ct2', %s)" % json.dumps(init))
    await E.boot(page, srv.url()); return b, ctx, page, errs

idle = lambda page, t=30000: page.wait_for_function("!CC.busy", timeout=t)


async def test_app(p, R):
    srv = E.Server(REPO); net = Net(); cur, prev = time.strftime("%Y/%m", time.gmtime()), None
    y, m = map(int, cur.split("/")); prev = "%d/%02d" % ((y, m - 1) if m > 1 else (y - 1, 12))
    try:
        # ── primer día ──
        b, ctx, page, errs = await open_app(p, srv, net); G = "Primer día"
        s = await page.evaluate("({ c: S.cards.length, g: S.games.length, due: dueCards().length, un: unreviewed().length, badge: document.querySelector('.badge').textContent, mom: document.getElementById('momBtn').textContent })")
        R.check(G, "38 momentos y 16 partidas; se ofrecen de a 6, no 38", s == {"c": 38, "g": 16, "due": 38, "un": 0, "badge": "6", "mom": "Resolver 6"}, s)
        bad = await page.evaluate("S.cards.filter(c => { const it = cardItem(c), l = new Chess(c.fen).moves({ verbose: true }); return !it.steps[0].sols.length || it.steps[0].sols.some(x => !l.some(z => z.from === x.from && z.to === x.to)) || it.steps[0].sols.some(x => x.san === c.played); }).map(c => c.id)")
        R.check(G, "todas las respuestas aceptadas son legales y ninguna es tu error", not bad, bad[:3])
        await page.wait_for_function("S.imp.cc.last && !CC.busy", timeout=15000)
        R.check("Lectura", "la primera vez pide el mes anterior y el actual, uno a la vez", net.hits == [prev, cur] and net.maxpar == 1, net.hits)
        await page.reload(); await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')"); await page.wait_for_timeout(1800)
        s = await page.evaluate("({ c: S.cards.length, g: S.games.length })")
        R.check(G, "al volver a abrir no se duplica nada", s == {"c": 38, "g": 16}, s)
        R.check("Lectura", "no vuelve a preguntar antes de 10 minutos", len(net.hits) == 2, net.hits)
        # ── resolver ──
        G = "Resolver"; await page.click("#momBtn"); await page.wait_for_timeout(200)
        q = await E.text(page, "#panel"); R.check(G, "la pregunta va en palabras", "En la partida jugaste" in q, q)
        c = await page.evaluate("(() => { const c = curItem().card; return { id: c.id, from: c.from, to: c.to }; })()"); await E.play(page, c["from"], c["to"]); await page.wait_for_timeout(250)
        st = await page.evaluate("({ dt: [...document.querySelectorAll('dl.teach dt')].map(x => x.textContent), g: document.querySelectorAll('#board svg g.g').length, see: (document.getElementById('seeNext') || {}).textContent, ne: !!document.getElementById('notErr') })")
        R.check(G, "acierto: qué pasó, la buena y la señal, con flecha", st["dt"] == ["Jugaste", "Qué pasó", "La buena", "Señal"] and st["g"] == 1 and st["see"] and not st["ne"], st)
        await page.click("#seeNext"); await page.wait_for_function("document.getElementById('seeNext').textContent === 'Otra vez'", timeout=8000)
        R.check(G, "Ver qué pasaba con la tuya juega tu jugada y el castigo", await page.evaluate("document.querySelectorAll('#board .sq.bad').length === 1"))
        R.check(G, "acertada vuelve otro día", await page.evaluate("id => { const c = S.cards.find(x => x.id === id); return c.box === 1 && c.due > Date.now(); }", c["id"]))
        await page.evaluate("() => { run = null; go('hoy'); }")
        # ── llega una partida nueva ──
        G = "Partida nueva"; net.games[cur] = [ccgame(990000000001, "fcoconchab1", "RivalUno", MOVES), ccgame(990000000002, "fcoconchab1", "Otro", MOVES, cls="blitz", tc="180"), ccgame(990000000003, "fcoconchab1", "Otro", MOVES, rules="chess960")]
        n0 = len(net.hits); await page.click("[data-cc=sync]"); await page.wait_for_timeout(400)
        R.check(G, "mientras trabaja muestra el avance", await page.evaluate("CC.busy && !!document.querySelector('.ccbox .progress')")); await idle(page, 240000)
        R.check("Lectura", "después pide solo el mes en curso", net.hits[n0:] == [cur], net.hits[n0:])
        g = await page.evaluate("(() => { const g = S.games.find(x => x.id === 'cc990000000001'); return g && { opp: g.opponent, src: g.src, tc: g.tc, n: g.n, castle: g.castle, res: g.result, elo: g.ratingAfter, gr: g.graves, cards: S.cards.filter(c => c.gameId === g.id).map(c => ({ ply: c.ply, loss: c.loss, secs: c.secs, san: c.san, played: c.played, tipo: c.tipo, que: c.que, por: c.por, sen: c.sen })), total: S.games.length, url: g.url, day: !!(S.plan4.days[dayKey(new Date(g.t))] || {}).game }; })()")
        ok = g and g["opp"] == "RivalUno" and g["src"] == "chesscom" and g["tc"] == "10+0" and g["n"] == 18 and g["castle"] == 4 and g["elo"] == 400 and g["url"].endswith("990000000001") and g["total"] == 17
        R.check(G, "se guarda con rival, reloj 600 = 10+0, enroque y Elo; blitz y variantes quedan fuera", ok, g and {k: g[k] for k in ("opp", "tc", "n", "castle", "elo", "total")})
        plies = {x["ply"] for x in (g or {}).get("gr", [])}
        R.check(G, "el motor del teléfono encuentra los errores graves", len(plies & set(BLUNDERS)) >= 4, sorted(plies))
        cs = g["cards"]; worst = sorted((x["loss"] for x in g["gr"]), reverse=True)
        R.check(G, "como máximo 3 momentos, los de mayor pérdida", len(cs) == 3 and all(x["ply"] in BLUNDERS for x in cs) and min(x["loss"] for x in cs) >= worst[2] - 3, [(x["ply"], x["loss"]) for x in cs])
        R.check(G, "cada momento con tiempo real, tipo y explicación", all(x["secs"] == 7 and x["tipo"] and x["que"] and x["por"] and x["sen"] for x in cs), cs[0])
        nat = subprocess.run(["which", "stockfish"], capture_output=True, text=True).stdout.strip() or ("/usr/games/stockfish" if os.path.exists("/usr/games/stockfish") else "")
        if nat:
            import chess.engine
            e = chess.engine.SimpleEngine.popen_uci(nat); worse = []
            for x in await page.evaluate("S.cards.filter(c => c.gameId === 'cc990000000001').flatMap(c => [c.san].concat(c.alts).map(s => [c.fen, s]))"):
                bd = chess.Board(x[0]); top = e.analyse(bd, chess.engine.Limit(depth=20))["score"].pov(bd.turn).score(mate_score=10000); mv = e.analyse(bd, chess.engine.Limit(depth=20), root_moves=[bd.parse_san(x[1])])["score"].pov(bd.turn).score(mate_score=10000)
                import math; w = lambda c: 50 + 50 * (2 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, c)))) - 1)
                if w(top) - w(mv) > 10: worse.append((x[1], top, mv))  # menos de 10 puntos no es ni un error para Lichess; los motores difieren en eso
            e.quit(); R.check(G, "lo que enseña el teléfono coincide con Stockfish completo a profundidad 20", not worse, worse)
        R.check(G, "la partida del plan se marca sola", g["day"])
        t = await E.text(page, "#newGame"); R.check(G, "Hoy anuncia la partida y cuántos momentos hay", t and "Ganaste contra RivalUno" in t and "3 momentos" in t, t)
        await page.evaluate("S.imp.cc.last = 0"); await page.click("[data-cc=sync]"); await page.wait_for_timeout(300); await idle(page)
        R.check(G, "leerla otra vez no la duplica", await page.evaluate("S.games.length === 17 && S.cards.length === 41"))
        await page.evaluate("() => go('partidas')"); await page.fill("#pgnBox", ccgame(990000000001, "fcoconchab1", "RivalUno", MOVES, link="https://www.chess.com/game/live/90000001-0000-11f1-85d9-c8405601000f")["pgn"]); await page.click("#pgnGo"); await page.wait_for_timeout(600)
        R.check(G, "pegarla a mano tampoco la duplica", await page.evaluate("S.games.length === 17 && S.cards.length === 41"))
        # ── revisar ──
        G = "Revisar"; await page.evaluate("go('hoy')"); await page.click("#revBtn"); await page.wait_for_timeout(200)
        for i in range(3):
            c = await page.evaluate("(() => { const c = curItem().card; return { from: c.from, to: c.to, ply: c.ply }; })()"); await E.play(page, c["from"], c["to"]); await page.wait_for_timeout(250); await page.click("#next"); await page.wait_for_timeout(250)
        R.check(G, "tres momentos en orden y resultado", await page.evaluate("scr.name === 'deckdone' && scr.r.ok === 3 && S.rev.cc990000000001.done === true"))
        await page.fill("#lesson", "miro sus jaques"); await page.click("#saveLesson"); await page.click("#back")
        R.check(G, "la frase queda guardada y Hoy vuelve a tus momentos", await page.evaluate("S.lessons.length === 1 && scr.name === 'hoy' && !document.getElementById('newGame') && S.plan4.days[dayKey()].review === true"))
        # ── fallas ──
        G = "Fallas"; before = await page.evaluate("JSON.stringify([S.games, S.cards])"); net.mode = "red"; await page.click("[data-cc=sync]"); await page.wait_for_timeout(500); await idle(page)
        t = await E.text(page, ".ccbox"); R.check(G, "sin respuesta: lo dice y ofrece pegar la partida", "No pude leer Chess.com" in t and "Pegar la partida" in t, t)
        await page.click("[data-cc=paste]"); await page.wait_for_timeout(150); R.check(G, "Pegar la partida abre el recuadro", await page.locator("#pgnBox").is_visible())
        net.mode = "limite"; await page.evaluate("go('hoy')"); await page.click("[data-cc=sync]"); await page.wait_for_timeout(500); await idle(page); n1 = len(net.hits)
        t = await E.text(page, ".ccbox"); await page.evaluate("syncChesscom({ manual: true })"); await page.wait_for_timeout(200)
        R.check(G, "límite (403): espera una hora sin insistir", "esperar una hora" in t and len(net.hits) == n1, t)
        net.mode = "ok"; net.games[cur].append(ccgame(990000000009, "Rival2", "fcoconchab1", "1. f3 e5 2. g4 Nc6 3. a3 Qh4#", result="0-1", t=int(time.time()) - 900))
        await page.evaluate("() => { S.imp.cc.until = 0; CC.err = ''; window.__boot = Engine.boot; Engine.boot = async () => { throw new Error('x'); }; }"); await page.evaluate("syncChesscom({ manual: true })"); await idle(page)
        t = await E.text(page, ".ccbox"); R.check(G, "motor caído: avisa y no guarda una partida sin revisar", "motor no pudo" in t and await page.evaluate("!S.games.some(g => g.id === 'cc990000000009')"), t)
        R.check(G, "en ninguna falla se pierde nada", before == await page.evaluate("JSON.stringify([S.games, S.cards])"))
        await page.evaluate("() => { Engine.boot = window.__boot; }"); await page.evaluate("syncChesscom({ manual: true })"); await idle(page, 60000)
        g = await page.evaluate("(() => { const g = S.games.find(x => x.id === 'cc990000000009'); return g && { r: g.result, c: g.color, gr: g.graves.length }; })()"); R.check(G, "la próxima vez la toma: ganada con negras", g and g["r"] == "g" and g["c"] == "b", g)
        real = [e for e in errs if "ERR_FAILED" not in e and "403" not in e]; R.check("General", "sin errores en consola", not real, real[:3]); await b.close()

        # ── progreso previo: tarjeta y partida propias que coinciden con las 38 ──
        G = "Sin duplicar"; D = datos.load_data(REPO); m0, p0 = D["MOMENTOS"][0], D["PARTIDAS"][0]
        init = json.dumps({"days": {"2026-12-01": {"n": 3, "ok": 2, "s": 1}}, "cards": [{"id": "mia", "fen": m0["fen"], "orient": m0["color"], "from": "d4", "to": "d5", "san": "d5", "cat": "tactica", "note": "nota mía", "box": 3, "due": 9e12, "created": 1, "eng": 1}],
                           "games": [{"id": "pgnviejo", "src": "lichess", "t": p0["t"], "color": p0["color"], "result": p0["result"], "opponent": "Alguien", "hung": 1, "eventIds": []}, {"t": 7, "src": "manual", "color": "w", "result": "g", "hung": 0}], "set": {"chesscomUser": "fcoconchab1", "sound": False}})
        b, ctx, page, errs = await open_app(p, srv, Net(), init)
        s = await page.evaluate("({ c: S.cards.length, mia: S.cards.find(c => c.id === 'mia'), g: S.games.length, old: S.games.filter(g => g.id === 'pgnviejo').map(g => [g.opponent, (g.graves || []).length]), link: S.cards.filter(c => c.gameId === 'pgnviejo').length })")
        R.check(G, "tu tarjeta de la misma posición queda como estaba (37 nuevas + la tuya)", s["c"] == 38 and s["mia"]["box"] == 3 and s["mia"]["note"] == "nota mía", (s["c"], s["mia"]["box"]))
        R.check(G, "una partida pegada antes se reconoce y se completa, no se repite", s["g"] == 17 and s["old"] == [["Alguien", len(p0["graves"])]], s["old"])
        await b.close()
    finally: srv.close()


async def main():
    R = E.Results(); test_data(R)
    async with async_playwright() as p:
        for fn in (test_app, lambda p, R: E4.test_upgrade(p, R), lambda p, R: E4.test_upgrade(p, R, base="origin/v2.6.4", v0="2.6.4")):
            try: await fn(p, R)
            except Exception as ex: R.check(getattr(fn, "__name__", "paso"), "la prueba terminó sin excepción", False, repr(ex)[:400])
    E4.write_report(R, REPORT, "Pruebas v2.7.0 (tus partidas llegan solas)")

if __name__ == "__main__":
    asyncio.run(main())
