#!/usr/bin/env python3
"""
Pruebas v2.8.0: Dos preguntas (primero él, después tú).

  1. Datos: posiciones legales de las jugadas 11 a 25, sin repetir las de "Vuelve a jugar"; Stockfish completo confirma amenazas, calma y jugadas.
  2. Primera pregunta: cada amenaza vale; las que no lo son gastan un intento; "molesta" no; sin amenaza, el botón es la respuesta.
  3. Segunda pregunta: el tablero vuelve atrás y cada clase de jugada recibe su veredicto; si te hace su amenaza, lo dice.
  4. Hoy, Táctica y Cómo vas: entradas, tanda de 4 con amenaza y 2 sin, y conteo por etapa contra un cálculo aparte.
  5. Partida nueva (sintética): deja posiciones comprobadas por el motor y las juzga en vivo; motor caído no castiga.
  6. Tamaños de iPhone y paso real desde la 2.7.2 (publicada) y la 2.6.3 con el progreso intacto.

Uso: python tools/e2e_280.py   (informe en tools/e2e_280_report.md)
"""
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
import datos, amenazas_280 as A8, e2e_254 as E, e2e_264 as E4, e2e_270 as E7
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_280_report.md"); SF = "/usr/games/stockfish"; W = A8.W


def test_data(R):
    G = "Datos"; D = datos.load_data(REPO); A = D["AMENAZAS"]; bad = []
    R.check(G, "archivo al día con sus fuentes", A == A8.build())
    R.check(G, "hay con amenaza y tranquilas", sum(1 for a in A if a["amz"]) >= 15 and sum(1 for a in A if not a["amz"]) >= 10, (len(A), sum(1 for a in A if a["amz"])))
    for a in A:
        b = chess.Board(a["fen"]); n = chess.Board(A8.other(a["fen"]))
        if not (21 <= a["ply"] <= 50 and b.is_valid() and n.is_valid() and not b.is_check()): bad.append(a["id"])
        if {m.uci() for m in b.legal_moves} != set(a["m"]): bad.append((a["id"], "m incompleta"))
        for tab, bb in ((a["th"], n), (a["m"], b)):
            for u, v in tab.items():
                c = bb.copy()
                for z in [u] + v[1:]:
                    if chess.Move.from_uci(z) not in c.legal_moves: bad.append((a["id"], u, z)); break
                    c.push_uci(z)
    R.check(G, "posiciones, jugadas y líneas legales; tabla completa", not bad, bad[:4])
    mo = {m["fen"].split()[0] for m in D["MOMENTOS"]}; R.check(G, "ninguna repite una de Vuelve a jugar (no delata esas)", not [a["id"] for a in A if a["fen"].split()[0] in mo])
    if not os.path.exists(SF): return
    e = chess.engine.SimpleEngine.popen_uci(SF); bad = []; k = 0; lim = chess.engine.Limit(depth=19)
    for a in A:
        b = chess.Board(a["fen"]); n = chess.Board(A8.other(a["fen"])); me = b.turn; sc = lambda bb, u=None: W(e.analyse(bb, lim, **({"root_moves": [chess.Move.from_uci(u)]} if u else {}))["score"].pov(me).score(mate_score=10000)); s = sc(b)
        if a["amz"]:
            for u in [u for u, v in a["th"].items() if v[0] == 0][:4]:
                d = s - sc(n, u); k += 1
                if d < 10: bad.append((a["id"], u, "no amenaza", round(d)))
        else:
            d = s - sc(n); k += 1
            if d > 11: bad.append((a["id"], "sí había amenaza", round(d)))
        ms = [u for u, v in a["m"].items() if v[0] == 0][:3] + [u for u, v in a["m"].items() if v[0] == 2][:3]
        for u in ms:
            L = s - sc(b, u); k += 1
            if (a["m"][u][0] == 0 and L > 10) or (a["m"][u][0] == 2 and L < 9): bad.append((a["id"], u, a["m"][u][0], round(L)))
    e.quit(); R.check(G, "Stockfish completo coincide en %d comprobaciones" % k, not bad, bad[:6])


START = "id => { run = null; startDeck('dos', { items: [dosItem(DATA.AMENAZAS.find(m => m.id === id))] }); }"
SUYA = "u => judgeSuya(u ? u.slice(0, 2) : null, u ? u.slice(2, 4) : undefined)"
MIA = "u => judgeMomento(u.slice(0, 2), u.slice(2, 4))"


async def test_app(p, R):
    srv = E.Server(REPO); net = E7.Net(); cur = time.strftime("%Y/%m", time.gmtime()); A = datos.load_data(REPO)["AMENAZAS"]
    ans = lambda page: page.wait_for_function("run && run.answered", timeout=30000)
    try:
        b, ctx, page, errs = await E7.open_app(p, srv, net); await E7.idle(page)
        # ── entradas ──
        G = "Entradas"; await page.evaluate("go('hoy')"); await page.wait_for_timeout(150)
        # desde la 2.10.0 Hoy tiene un solo botón: Dos preguntas entra en la tarea, y suelta se abre desde Cómo vas y Táctica
        o = await page.evaluate("[...document.getElementById('view').children].map(x => x.className)"); R.check(G, "Hoy muestra el foco, sin otro botón de práctica", await page.evaluate("document.querySelectorAll('.regla').length === 1 && !document.querySelector('[data-dos]')"), o)
        await page.evaluate("go('vas')"); await page.click("#cuando [data-dos]"); await page.wait_for_timeout(200); R.check(G, "Cómo vas abre Dos preguntas", await page.evaluate("scr.name === 'drill' && run.key === 'dos'")); mix = await page.evaluate("[...Array(15)].map(() => { startDos(); return [run.items.filter(i => i.mom.amz).length, run.items.length]; })")
        R.check(G, "tanda de 4: 3 con amenaza y 1 sin", all(x == [3, 4] for x in mix), mix[:3])
        await page.evaluate("() => { run = null; go('tactica'); }"); await page.click('[data-deck="dos"]'); R.check(G, "también desde Táctica", await page.evaluate("scr.name === 'drill' && run.key === 'dos'"))
        # ── primera pregunta, a mano ──
        G = "Primero él"; a = next(x for x in A if x["id"].endswith("93316:28")); await page.evaluate(START, a["id"]); await page.wait_for_timeout(200)
        t = await E.text(page, "#view"); R.check(G, "no delata si hay amenaza", "No amenaza nada grave" in t and "cxd4" not in t, t[:120])
        n0 = await page.evaluate("Board.pieceAt('d4')"); await E.play(page, "c3", "d4"); await ans(page); await page.wait_for_timeout(150); t = await E.text(page, "#panel")
        R.check(G, "mueves la pieza de él en el tablero y queda la flecha", "eso amenaza" in t and "tu dama de d4" in t and await page.evaluate("document.querySelectorAll('#board svg g.r').length === 1"), t)
        await page.click("#next"); await page.wait_for_timeout(200); R.check(G, "para tu turno el tablero vuelve atrás", await page.evaluate("Board.pieceAt('d4')") == n0 and await page.evaluate("curStep().kind === 'mia'"))
        bad = []
        for a in A:
            zero = [u for u, v in a["th"].items() if v[0] == 0]; one = [u for u, v in a["th"].items() if v[0] == 1]; free = next(m.uci() for m in chess.Board(A8.other(a["fen"])).legal_moves if m.uci() not in a["th"] and not m.promotion)
            for u in zero[:6]:
                await page.evaluate(START, a["id"]); await page.evaluate(SUYA, u[:4]); await ans(page); t = await E.text(page, "#panel")
                if "eso amenaza" not in t or any(w in t for w in ("undefined", "null", "NaN")): bad.append((a["id"], u, t[:100]))
            if a["amz"]:
                await page.evaluate(START, a["id"]); await page.evaluate(SUYA, free); await page.wait_for_function("run.attempts === 1"); await page.wait_for_timeout(760)
                if await page.evaluate("run.answered"): bad.append((a["id"], "segundo intento"))
                await page.evaluate(SUYA, None); await ans(page); t = await E.text(page, "#panel")
                if "Amenazaba" not in t: bad.append((a["id"], "no la muestra", t[:80]))
                if one:
                    await page.evaluate(START, a["id"]); await page.evaluate(SUYA, one[0][:4]); await page.wait_for_timeout(760)
                    if await page.evaluate("run.attempts !== 0 || run.answered"): bad.append((a["id"], "molesta gastó intento"))
            else:
                await page.evaluate(START, a["id"]); await page.evaluate(SUYA, None); await ans(page)
                if "Correcto" not in await E.text(page, "#panel"): bad.append((a["id"], "calma"))
                await page.evaluate(START, a["id"]); await page.evaluate(SUYA, free); await ans(page)
                if "No amenazaba nada" not in await E.text(page, "#panel"): bad.append((a["id"], "calma con jugada"))
        R.check(G, "las %d posiciones: amenaza, no amenaza, molesta y calma" % len(A), not bad, bad[:4])
        # ── segunda pregunta ──
        G = "Ahora tú"; bad = []; was = 0; n = 0
        for a in A:
            for k in (0, 1, 2):
                us = [u for u, v in a["m"].items() if v[0] == k and len(u) == 4]; pun = [u for u in us if k == 2 and a["amz"] and a["m"][u][1] == a["amz"]]; u = (pun or us or [None])[0]
                if not u: continue
                await page.evaluate(START, a["id"]); await page.evaluate(SUYA, a["amz"]); await ans(page); await page.evaluate("advance()"); await page.wait_for_function("curStep().kind === 'mia' && !run.answered"); await page.evaluate(MIA, u); await ans(page); n += 1
                t = await E.text(page, "#panel"); cl = await page.evaluate("document.getElementById('panel').className"); ok = await page.evaluate("run.itemClean"); was += "justo su amenaza" in t
                if ("bad" in cl) != (k == 2) or ok != (k != 2) or (pun and "justo su amenaza" not in t) or any(w in t for w in ("undefined", "null", "NaN")) or len(t) > 420: bad.append((a["id"], u, k, t[:140]))
        R.check(G, "%d jugadas con su veredicto; %d veces era justo su amenaza" % (n, was), not bad and was >= 10, bad[:3])
        await page.evaluate("advance()"); await page.wait_for_timeout(200); R.check(G, "al terminar recuerda la regla para la próxima partida", "desde la jugada 11" in await E.text(page, "#view"))
        it = await page.evaluate("Object.keys(S.items).filter(k => k.startsWith('am:')).length"); R.check(G, "el avance queda guardado por posición", it == len(A), it)
        # ── cómo vas ──
        G = "Cuándo se te va"; P = sorted(datos.load_data(REPO)["PARTIDAS"], key=lambda g: g["t"]); await page.evaluate("go('vas')"); st = lambda gs: [sum(1 for g in gs for x in g["graves"] if lo <= (x["ply"] + 1) // 2 <= hi) for lo, hi in ((1, 10), (11, 25), (26, 999))]
        v = await page.evaluate("[...document.querySelectorAll('#cuando .tr')].map(r => [+r.querySelector('b').textContent, +r.querySelector('small').textContent.replace('antes ', '')])"); R.check(G, "por etapa, igual que un cálculo aparte", v == [list(x) for x in zip(st(P[-8:]), st(P[-16:-8]))], v)
        # ── partida nueva ──
        G = "Partida nueva"; net.games[cur] = [E7.ccgame(990000000001, "fcoconchab1", "RivalUno", E7.MOVES)]; await page.evaluate("syncChesscom({ manual: true })"); await E7.idle(page, 240000)
        s = await page.evaluate("S.amz"); e = chess.engine.SimpleEngine.popen_uci(SF); bad = []
        for a in s:
            bd = chess.Board(a["fen"]); nn = chess.Board(A8.other(a["fen"])); me = bd.turn; f = lambda x: W(e.analyse(x, chess.engine.Limit(depth=18))["score"].pov(me).score(mate_score=10000)); d = f(bd) - f(nn)
            if (a["amz"] and d < 15) or (not a["amz"] and d > 12): bad.append((a["id"], a["amz"], round(d)))
        e.quit(); R.check(G, "deja posiciones y Stockfish completo está de acuerdo", 1 <= len(s) <= 2 and not bad, (len(s), bad))
        if s:
            a = s[0]; LS = "id => { run = null; startDeck('dos', { items: [dosItem(S.amz.find(m => m.id === id))] }); }"; await page.evaluate(LS, a["id"]); await page.evaluate(SUYA, a["amz"]); await ans(page); await page.evaluate("advance()"); await page.wait_for_function("curStep().kind === 'mia'"); await page.evaluate(MIA, a["ok"][0]); await ans(page)
            R.check(G, "se juega completa", await page.evaluate("run.itemClean && run.ok === 1"))
            free = next(m.uci() for m in chess.Board(A8.other(a["fen"])).legal_moves if m.uci() not in a["th"]); await page.evaluate("() => { window.__ef = evalFen; evalFen = async () => { throw new Error('x'); }; }"); await page.evaluate(LS, a["id"]); await page.evaluate(SUYA, free); await page.wait_for_timeout(300)
            R.check(G, "motor caído: lo dice y no cuenta", "no cuenta" in await E.text(page, "#panel") and await page.evaluate("run.attempts === 0 && !run.answered")); await page.evaluate("() => { evalFen = window.__ef; }")
        await page.evaluate("() => { startDos(); const m = curItem().mom; judgeSuya(null); run = null; go('hoy'); }"); await page.wait_for_timeout(900); R.check(G, "salir a mitad no rompe nada", await page.evaluate("scr.name === 'hoy' && !document.getElementById('next')"))
        G = "Pantallas"; bad = []; L = max(A, key=lambda x: len(x.get("txt", "")))["id"]
        for w, h in ((320, 568), (375, 667), (430, 932)):
            await page.set_viewport_size({"width": w, "height": h})
            for nme in ("hoy", "vas", "tactica"):
                await page.evaluate("n => { run = null; go(n); }", nme); await page.wait_for_timeout(80)
                if await page.evaluate("document.documentElement.scrollWidth > innerWidth"): bad.append((w, nme))
            await page.evaluate(START, L); await page.wait_for_timeout(80)
            r = await page.evaluate("[document.getElementById('noAmz').getBoundingClientRect().bottom, innerHeight, document.documentElement.scrollWidth > innerWidth]")
            if r[2] or (h >= 667 and r[0] > r[1]): bad.append((w, r))
        R.check(G, "sin desborde; las dos opciones a la vista", not bad, bad)
        real = [x for x in errs if "ERR_FAILED" not in x]; R.check("General", "sin errores en consola", not real, real[:3]); await b.close()
    finally: srv.close()


async def main():
    R = E.Results(); test_data(R)
    async with async_playwright() as p:
        for fn in (test_app, lambda p, R: E4.test_upgrade(p, R, base="36002c8", v0="2.7.2"), lambda p, R: E4.test_upgrade(p, R, base="9f8efc7", v0="2.6.3")):
            try: await fn(p, R)
            except Exception as ex: R.check(getattr(fn, "__name__", "paso"), "la prueba terminó sin excepción", False, repr(ex)[:400])
    E4.write_report(R, REPORT, "Pruebas v2.8.0 (Dos preguntas)")

if __name__ == "__main__":
    asyncio.run(main())
