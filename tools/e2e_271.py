#!/usr/bin/env python3
"""
Pruebas v2.7.1: vuelves a jugar el momento, sin aviso.

  1. Datos: 4 mates del Taller y 15 posiciones normales; Stockfish completo confirma lo que se acepta y lo que se rechaza.
  2. A ciegas: la pregunta es igual en un error y en una posición normal; nada en pantalla delata la jugada ni el error.
  3. Respuesta: el castigo se juega en el tablero; qué pasó, la buena, la señal y el tiempo real; repetir no cuenta.
  4. Dos aciertos en días distintos (eran tres hasta la 2.10.0): el segundo del mismo día no suma, fallar no borra lo ganado, y resuelta deja de salir.
  5. Partida nueva (sintética): las jugadas sin tabla las juzga el motor del teléfono; motor caído no castiga.
  6. Paso real desde la 2.6.3 (publicada) y la 2.7.0 con el progreso intacto.

Uso: python tools/e2e_271.py   (informe en tools/e2e_271_report.md)
"""
import asyncio, json, math, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
import datos, e2e_254 as E, e2e_264 as E4, e2e_270 as E7
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_271_report.md"); SF = "/usr/games/stockfish"
W = lambda c: 100 if c >= 9000 else 0 if c <= -9000 else 50 + 50 * (2 / (1 + math.exp(-0.00368208 * max(-1000, min(1000, c)))) - 1)


def test_data(R):
    G = "Datos"; M = datos.load_data(REPO)["MOMENTOS"]; k = [m["k"] for m in M]
    R.check(G, "38 errores, 4 mates del Taller y 15 posiciones normales", (k.count("err"), k.count("mate"), k.count("ok")) == (38, 4, 15), (k.count("err"), k.count("mate"), k.count("ok")))
    bad = [m["id"] for m in M if m["k"] == "ok" and m["m"][chess.Board(m["fen"]).parse_san(m["played"]).uci()][0] != 0]
    R.check(G, "en las normales, lo que jugó en la partida está entre las buenas", not bad, bad)
    bad = []
    for m in M:
        if m["k"] != "mate": continue
        b = chess.Board(m["fen"]); b.push_san(m["best"]); b.is_checkmate() or bad.append(m["id"])
        c = chess.Board(m["fen"]); c.push_san(m["played"]); not c.is_checkmate() or bad.append(m["id"])
    R.check(G, "los 4 mates son mate y lo que jugó no lo era", not bad, bad)
    if not os.path.exists(SF): return
    e = chess.engine.SimpleEngine.popen_uci(SF); bad = []; n = 0
    for m in M:  # muestra independiente: la buena, lo jugado y hasta 3 aceptadas y 3 rechazadas por posición
        b = chess.Board(m["fen"]); sc = lambda x: x["score"].pov(b.turn).score(mate_score=10000); lim = chess.engine.Limit(depth=18); top = W(sc(e.analyse(b, lim)))
        ks = [u for u, v in m["m"].items() if v[0] == 0][:3] + [u for u, v in m["m"].items() if v[0] == 2][:3]
        for u in ks:
            loss = top - W(sc(e.analyse(b, lim, root_moves=[chess.Move.from_uci(u)]))); n += 1
            # desde la 2.11.0 la tabla sale de Stockfish 19. En una posición ganada con las dos jugadas (más de 3 puntos arriba, 75 % o más) este motor, más viejo, marca más distancia
            if (m["m"][u][0] == 0 and loss > (10 if top - loss < 75 else 16)) or (m["m"][u][0] == 2 and loss < 9): bad.append((m["id"], u, m["m"][u][0], round(loss)))
    e.quit(); R.check(G, "Stockfish completo coincide con la tabla en %d jugadas" % n, len(bad) == 0, bad[:6])


async def play(page, uci, wait=True):
    await E.play(page, uci[:2], uci[2:4])
    if wait: await page.wait_for_function("run && run.answered && !document.querySelector('.moving')", timeout=40000); await page.wait_for_timeout(120)

pick = lambda page, cls: page.evaluate("k => { const m = curItem().mom; return (Object.keys(m.m).find(u => m.m[u][0] === k && (k !== 2 || m.m[u][1])) || '').slice(0, 4); }", cls)


async def test_app(p, R):
    srv = E.Server(REPO); net = E7.Net(); cur = time.strftime("%Y/%m", time.gmtime())
    try:
        b, ctx, page, errs = await E7.open_app(p, srv, net); await E7.idle(page)
        # ── a ciegas ──
        G = "A ciegas"; await page.evaluate("go('errores')"); await page.click("#rev"); await page.wait_for_timeout(250)
        it = await page.evaluate("run.items.map(i => ({ id: i.id, err: !!i.card, ask: i.steps[0].ask, hint: i.steps[0].hint, line: i.line.replace(/[0-9]+/, 'N') }))")
        R.check(G, "tanda de 6: 4 con error y 2 normales", len(it) == 6 and sum(x["err"] for x in it) == 4, [x["err"] for x in it])
        R.check(G, "la pregunta es idéntica en las dos clases", len({(x["ask"], x["hint"], x["line"]) for x in it}) == 1)
        leak = []; orders = set()
        for i in range(6):
            t = await E.text(page, "#view"); m = await page.evaluate("({ p: curItem().mom.played, b: bestOf(curItem()), marks: document.querySelectorAll('#board svg path, #board .good, #board .bad').length })")
            if m["p"] in t or m["b"] in t or m["marks"] or re.search(r"\b(errores?|fallaste|normal|mate)\b", t.lower()): leak.append((i, t[:120], m))
            await play(page, await page.evaluate("(() => { const it = curItem(), m = new Chess(it.fen).move(bestOf(it)); return m.from + m.to; })()"))
            await page.click("#next"); await page.wait_for_timeout(200)
        R.check(G, "antes de responder nada delata la jugada, la buena ni el error", not leak, leak[:1])
        for _ in range(12): orders.add(await page.evaluate("momentSet(6).map(i => i.card ? 1 : 0).join('')"))
        R.check(G, "el orden cambia: no se aprende dónde van las normales", len(orders) > 3, sorted(orders)[:4])
        R.check(G, "resultado: 6 de 6 y barra de resueltas", await page.evaluate("scr.r.ok === 6 && !!document.querySelector('.solved')"))
        # ── cada respuesta ──
        G = "Respuesta"; start = "id => { run = null; startMoments({ items: [momentItem(S.cards.find(c => c.mo === id))] }); }"; D = datos.load_data(REPO)["MOMENTOS"]; err = [m for m in D if m["k"] == "err"]; bad = []; texts = []
        for m in err + [x for x in D if x["k"] == "mate"]:  # las 42: repetir la jugada de la partida
            await page.evaluate(start, m["id"]); await page.wait_for_timeout(60); u = chess.Board(m["fen"]).parse_san(m["played"]).uci(); await play(page, u)
            s = await page.evaluate("({ h: document.querySelector('.verdict h3').textContent, dt: [...document.querySelectorAll('dl.teach dt')].map(x => x.textContent), foot: document.querySelector('.esa').textContent, red: document.querySelectorAll('#board svg g.r').length, cls: document.getElementById('panel').className })")
            ok = (s["dt"] == ["Qué pasó", "La buena", "Señal"] and s["red"] == 1 and "bad" in s["cls"]) if m["k"] == "err" else ("había mate" in s["h"] and "good" in s["cls"])
            if not ok or "En la partida: la misma" not in s["foot"] or "%d s" % m["secs"] not in s["foot"]: bad.append((m["id"], s))
        R.check(G, "repetir tu jugada en las 42: castigo en el tablero, qué pasó, la buena, la señal y tu tiempo real", not bad, bad[:2])
        bad = []
        for m in D:  # otra jugada mala, otra regular y otra buena en cada posición
            for k in (2, 1, 0):
                if m["k"] == "ok": await page.evaluate("id => { run = null; const m = DATA.MOMENTOS.find(x => x.id === id); startMoments({ items: [{ id: 'no:' + m.id, fen: m.fen, orient: m.color, last: m.last, line: 'x', hide: true, mom: m, steps: [{ kind: 'momento', ask: 'x', hint: '' }] }] }); }", m["id"])
                else: await page.evaluate(start, m["id"])
                await page.wait_for_timeout(30); u = await pick(page, k)
                if not u: continue
                await page.evaluate("u => judgeMomento(u.slice(0, 2), u.slice(2, 4))", u); await page.wait_for_function("run && run.answered", timeout=20000)
                t = await E.text(page, "#panel"); cl = await page.evaluate("document.getElementById('panel').className"); texts.append(t)
                if ("bad" in cl) != (k == 2) or any(w in t for w in ("undefined", "NaN", "null", "[object")): bad.append((m["id"], u, k, t[:160]))
        R.check(G, "cada clase de jugada recibe el veredicto de la tabla (%d jugadas)" % len(texts), not bad, bad[:3])
        long = [t for t in texts if len(t) > 460]; R.check(G, "ninguna explicación pasa de 460 letras", not long, long[:1])
        # repetir
        m = err[0]; await page.evaluate(start, m["id"]); await page.wait_for_timeout(60); await play(page, chess.Board(m["fen"]).parse_san(m["played"]).uci())
        await page.click("#seeNext"); await page.click("#pfwd"); await page.wait_for_timeout(500); await page.click("#seeNext")
        n0 = await page.evaluate("JSON.stringify(S.cards.find(c => c.mo === '%s'))" % m["id"]); await page.click("#retryM"); await page.wait_for_timeout(150); u = chess.Board(m["fen"]).parse_san(m["best"]).uci(); await E.play(page, u[:2], u[2:4]); await page.wait_for_function("document.querySelector('#panel h3') && document.querySelector('#panel h3').textContent === 'Esa es'", timeout=8000)
        R.check(G, "Repetir deja jugar la buena y no cambia tu avance", n0 == await page.evaluate("JSON.stringify(S.cards.find(c => c.mo === '%s'))" % m["id"])); await page.click("#next"); await page.wait_for_timeout(200)
        R.check(G, "la que fallaste vuelve mañana y sale en el resultado", await page.evaluate("scr.r.misses.length === 1 && /mañana/.test(document.getElementById('view').textContent)"))
        # ── dos aciertos en días distintos (eran tres hasta la 2.10.0) ──
        G = "Dos aciertos"; r = await page.evaluate("""() => { const c = S.cards.find(c => c.mo && !c.box && !c.done) || S.cards.find(c => c.mo); c.box = 0; c.hitDay = null; c.done = 0; const D0 = Date, out = []; let off = new D0().setHours(12, 0, 0, 0) - D0.now();
          class FD extends D0 { constructor(...a) { if (a.length) super(...a); else super(D0.now() + off); } static now() { return D0.now() + off; } } window.Date = FD;
          const go = k => { const h = scheduleMoment(c, k); out.push([h.n, h.done]); }, toca = d => { off += d * DAY; out.push(dueCards().includes(c)); };
          go(0); go(0); toca(1); toca(2); go(2); toca(1); go(0); const left = JSON.parse(JSON.stringify(c)); toca(400); window.Date = D0; return { out, done: left.done, due: left.due, lab: dueLabel(c), row: cardRow(c).includes('Resuelta'), solved: solved() }; }""")
        o = r["out"]; R.check(G, "el mismo día no suma; el primero la aleja 3 días; fallar no borra lo ganado y vuelve al día siguiente; el segundo la resuelve", o[:7] == [[1, False], [1, False], False, True, [1, False], True, [2, True]], o)
        R.check(G, "resuelta no vuelve a salir y se cuenta", o[7] is False and r["done"] == 1 and r["due"] and r["lab"] == "resuelta" and r["row"] and r["solved"] >= 1, r)
        # ── partida nueva: motor en vivo ──
        G = "Partida nueva"; await page.evaluate("() => { run = null; go('hoy'); }"); net.games[cur] = [E7.ccgame(990000000001, "fcoconchab1", "RivalUno", E7.MOVES)]; await page.evaluate("syncChesscom({ manual: true })"); await E7.idle(page, 240000)
        s = await page.evaluate("({ norm: S.norm, cs: S.cards.filter(c => c.gameId === 'cc990000000001').length, tot: S.cards.length })"); ns = s["norm"]
        ok = 1 <= len(ns) <= 2 and all(chess.Board(x["fen"]).parse_san(x["played"]).uci() in [u[:4] for u in x["ok"]] and all(chess.Move.from_uci(u) in chess.Board(x["fen"]).legal_moves for u in x["ok"]) for x in ns)
        R.check(G, "deja 1 o 2 posiciones normales donde jugó bien", ok and s["cs"] == 3, [(x["ply"], x["played"], x["ok"]) for x in ns])
        c = await page.evaluate("(() => { const c = S.cards.find(c => c.gameId === 'cc990000000001'); startMoments({ items: [momentItem(c)] }); return { fen: c.fen, san: c.san, alts: c.alts, played: c.played }; })()")
        e = chess.engine.SimpleEngine.popen_uci(SF); bd = chess.Board(c["fen"]); sc = lambda x: x["score"].pov(bd.turn).score(mate_score=10000); top = W(sc(e.analyse(bd, chess.engine.Limit(depth=18)))); wrong = None; good = None
        for mv in bd.legal_moves:
            sn = bd.san(mv); L = top - W(sc(e.analyse(bd, chess.engine.Limit(depth=14), root_moves=[mv])))
            if L > 30 and sn != c["played"] and not mv.promotion: wrong = wrong or mv.uci()
            if L < 2 and sn not in [c["san"]] + c["alts"]: good = good or mv.uci()
        e.quit(); await play(page, wrong); t = await E.text(page, "#panel"); R.check(G, "una jugada mala que no está guardada: la juzga el motor y muestra el castigo", await page.evaluate("document.getElementById('panel').classList.contains('bad') && document.querySelectorAll('#board svg g.r').length === 1") and "Qué pasó" in t, (wrong, t[:200]))
        if good:
            await page.evaluate("() => { const c = S.cards.find(c => c.gameId === 'cc990000000001'); startMoments({ items: [momentItem(c)] }); }"); await play(page, good); R.check(G, "una buena que no está guardada también se acepta", await page.evaluate("document.getElementById('panel').classList.contains('good')"), good)
        await page.evaluate("() => { const c = S.cards.find(c => c.gameId === 'cc990000000001'); window.__ef = evalFen; evalFen = async () => { throw new Error('x'); }; startMoments({ items: [momentItem(c)] }); }"); n0 = await page.evaluate("JSON.stringify(S.cards)")
        await E.play(page, wrong[:2], wrong[2:4]); await page.wait_for_timeout(700); t = await E.text(page, "#panel"); R.check(G, "motor caído: lo dice, deja probar otra y no cuenta", "no cuenta" in t and not await page.evaluate("run.answered") and n0 == await page.evaluate("JSON.stringify(S.cards)"), t); await page.evaluate("() => { evalFen = window.__ef; }")
        # salir a mitad no rompe nada
        await page.evaluate("() => { startMoments(); const u = Object.keys(curItem().mom.m || {})[0]; if (u) judgeMomento(u.slice(0, 2), u.slice(2, 4)); run = null; go('hoy'); }"); await page.wait_for_timeout(1500)
        R.check(G, "salir mientras responde no rompe la pantalla", await page.evaluate("scr.name === 'hoy' && !document.getElementById('next')"))
        real = [x for x in errs if "ERR_FAILED" not in x]; R.check("General", "sin errores en consola", not real, real[:3])
        # ── pantallas ──
        G = "Pantallas"; bad = []
        for w, h in ((320, 568), (375, 667), (393, 852), (430, 932)):
            await page.set_viewport_size({"width": w, "height": h})
            for m in (max(err, key=lambda x: len(x["que"]) + len(x["por"]) + len(x["sen"])), err[0]):
                await page.evaluate(start, m["id"]); await page.wait_for_timeout(80); await page.evaluate("u => judgeMomento(u.slice(0, 2), u.slice(2, 4))", chess.Board(m["fen"]).parse_san(m["played"]).uci()); await page.wait_for_function("run && run.answered"); await page.wait_for_timeout(60)
                s = await page.evaluate("({ over: document.documentElement.scrollWidth > innerWidth, nx: Math.round(document.getElementById('next').getBoundingClientRect().bottom), ih: innerHeight, cut: [...document.querySelectorAll('.two .act')].some(b => b.scrollWidth > b.clientWidth + 1) })")
                if s["over"] or s["cut"] or (h >= 852 and s["nx"] > s["ih"] + 40): bad.append((w, h, s))
        R.check(G, "sin desborde ni botones cortados; en iPhone normal Siguiente queda a la vista", not bad, bad[:3])
        await b.close()
    finally: srv.close()


async def test_progress(p, R):
    """Momentos ya practicados en la 2.7.0: conservan sus aciertos; desde la 2.10.0, con 2 quedan resueltos."""
    G = "Avance de la 2.7.0"; srv = E.Server(REPO); D = datos.load_data(REPO)["MOMENTOS"]; m = [x for x in D if x["k"] == "err"][:2]
    mk = lambda x, box: {"id": "mo:" + x["id"], "mo": x["id"], "src": "imp", "rule": "M", "tipo": x["tipo"], "gameId": x["g"], "ply": x["ply"], "mn": 9, "fen": x["fen"], "orient": x["color"], "played": x["played"], "cat": "tactica", "last": x["last"], "from": "a1", "to": "a2", "san": x["best"], "alts": [], "note": "", "eng": 1, "box": box, "due": 9e12, "created": 1, "lapses": 2}
    init = json.dumps({"days": {}, "seed270": 1, "games": [], "cards": [mk(m[0], 2), mk(m[1], 3)], "set": {"sound": False}})
    try:
        b, ctx, page, errs = await E7.open_app(p, srv, E7.Net(), init); s = await page.evaluate("S.cards.map(c => [c.mo, c.box, c.done || 0, c.lapses || 0])")
        R.check(G, "con 2 o 3 aciertos quedan resueltas, sin perder la cuenta, y llegan los 4 mates", s[0][1:] == [2, 1, 2] and s[1][1:] == [3, 1, 2] and len(s) == 6, s); await page.reload(); await page.wait_for_timeout(500)
        R.check(G, "abrir de nuevo no agrega nada", await page.evaluate("S.cards.length") == 6); await b.close()
    finally: srv.close()


async def main():
    R = E.Results(); test_data(R)
    async with async_playwright() as p:
        for fn in (test_app, test_progress, lambda p, R: E4.test_upgrade(p, R), lambda p, R: E4.test_upgrade(p, R, base="origin/v2.7.0", v0="2.7.0")):
            try: await fn(p, R)
            except Exception as ex: R.check(getattr(fn, "__name__", "paso"), "la prueba terminó sin excepción", False, repr(ex)[:400])
    E4.write_report(R, REPORT, "Pruebas v2.7.1 (vuelves a jugar el momento)")

if __name__ == "__main__":
    asyncio.run(main())
