#!/usr/bin/env python3
"""
Pruebas v2.9.0: paso a paso con la cuenta de piezas, y Dos preguntas más fácil de seguir.

  1. Datos: data/lineas.json cubre cada ejercicio, con jugadas legales; Stockfish completo confirma una muestra.
  2. Cuenta: en todas las líneas, el resultado que lee en pantalla coincide con un conteo aparte (python-chess).
  3. Recorrido: Atrás, Adelante, pestañas y Volver; Siguiente sigue funcionando; el tablero nunca queda en otra posición.
  4. Todos los mazos: el botón aparece, se recorre completo y no hay textos rotos.
  5. Dos preguntas: las dos posiciones del reporte del 22 dic, de a 4, directas primero, pista y última jugada marcada.
  6. Paso real desde la 2.8.0 (publicada) y la 2.6.3 con el progreso intacto.

Uso: python tools/e2e_290.py   (informe en tools/e2e_290_report.md)
"""
import asyncio, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess, chess.engine
import datos, lineas_290 as L9, amenazas_280 as A8, e2e_254 as E, e2e_264 as E4, e2e_270 as E7
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_290_report.md"); SF = "/usr/games/stockfish"; W = A8.W
V = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 0}; BAD = ("undefined", "NaN", "null", "[object")


def bal(b, me): return sum(V[p.piece_type] * (1 if p.color == me else -1) for p in b.piece_map().values())


def test_data(R):
    G = "Datos"; D = datos.load_data(REPO); L = D["LINEAS"]; b = L9.check(L); R.check(G, "%d ejercicios con su línea, todas legales" % len(L), not b and len(L) > 150, b[:3])  # 2.11.0: 38 menos, las de Castiga y Remontar
    if not os.path.exists(SF): return
    e = chess.engine.SimpleEngine.popen_uci(SF); bad = []; J = {j[0]: j for j in L9.jobs()}; ks = random.Random(290).sample(sorted(L), 60)
    for k in ks:  # desde la primera respuesta, cada jugada mostrada es buena para quien la hace
        _, turn, fen, seq = J[k]; b = chess.Board(A8.other(fen) if turn else fen); [b.push_uci(u) for u in seq]
        for u in L[k][1 + len(seq):][:3]:
            w = lambda **q: W(e.analyse(b, chess.engine.Limit(depth=16), **q)["score"].pov(b.turn).score(mate_score=10000)); d = w() - w(root_moves=[chess.Move.from_uci(u)])
            if d > 12: bad.append((k, u, round(d)))
            b.push_uci(u)
    e.quit(); R.check(G, "Stockfish completo confirma las respuestas en 60 líneas al azar", not bad, bad[:4])


async def test_app(p, R):
    srv = E.Server(REPO); A = datos.load_data(REPO)["AMENAZAS"]
    try:
        b, ctx, page, errs = await E7.open_app(p, srv, E7.Net()); await E7.idle(page)
        # ── la cuenta ──
        G = "Cuenta"; raw = await page.evaluate("""() => { const out = [], all = {}; for (const d in DECKS) { try { DECKS[d].items.forEach(i => all[i.id] = i); } catch (e) {} }
          for (const k in DATA.LINEAS) { const it = all[k.slice(0, k.lastIndexOf(':'))], L = DATA.LINEAS[k]; if (!it) { out.push([k]); continue; } const f = L[0] ? otherTurn(it.fen) : it.fen, w = settle(f, L.slice(1), it.orient), z = w[w.length - 1]; out.push([k, f, it.orient, w.slice(1).map(s => uciOf(s.mv)), z.bal - w[0].bal, z.bal, pasoEnd(w, it.orient, false), !!z.hot, !!w.open]); } return out; }""")
        bad = []
        for r in raw:
            if len(r) < 2: bad.append((r, "sin ejercicio")); continue
            k, f, o, us, d, tot, txt, hot, abierta = r; bd = chess.Board(f); me = o == "w"; b0 = bal(bd, me); [bd.push_uci(u) for u in us]; dd = bal(bd, me) - b0
            if abierta:  # 2.9.2: si la cuenta se asienta muy lejos, no da cifras
                if txt: bad.append((k, txt))
                continue
            if dd != d or bal(bd, me) != tot or (not bd.is_checkmate() and ((d < 0) != ("menos" in txt) or (d > 0) != ("Ganas" in txt))): bad.append((k, d, dd, txt))
        R.check(G, "%d líneas: puntos y texto iguales a un conteo aparte" % len(raw), not bad, bad[:3])
        # ── las dos posiciones del reporte ──
        G = "Reporte 22 dic"; IT = "i => { run = null; startDeck('dos', { items: [dosItem(DATA.AMENAZAS.find(m => m.id.endsWith(i)))] }); }"
        await page.evaluate(IT, "14004:26"); await page.wait_for_timeout(200); R.check(G, "su última jugada (f4) está marcada en el tablero", await page.evaluate("(() => { const c = [...document.querySelectorAll('.sq.last')]; return c.length === 1; })()"))
        await E.play(page, "d4", "e5"); await page.wait_for_function("run.answered"); await page.wait_for_timeout(150); t = await E.text(page, "#panel")
        # 2.9.2: las piezas se nombran de mayor a menor valor (dama y caballo)
        R.check(G, "dama por dama: dice que igual quedas con 3 puntos menos", "Pierdes dama y caballo; él, dama. Quedas con 3 puntos menos." in t, t)
        n0 = await page.evaluate("JSON.stringify(Board.getPos())"); await page.click("#seeNext"); seen = []
        for _ in range(3): await page.click("#pfwd"); await page.wait_for_timeout(450); seen.append(await page.evaluate("[document.querySelector('.pnav b').textContent, document.querySelector('.pcount').textContent]"))
        R.check(G, "tres pasos: él come el caballo, tú la dama, él la tuya", [s[0] for s in seen] == ["Él: dama come tu caballo", "Tú: dama come su dama", "Él: peón come tu dama"] and "Pierdes: dama y caballo · Él pierde: dama" in seen[2][1], seen)
        await page.click("#pback"); a = await page.evaluate("[Board.pieceAt('e5'), document.getElementById('pfwd').disabled]"); await page.click("#panel"); still = await page.evaluate("!!document.getElementById('paso') && run.answered"); await page.click("#seeNext")
        R.check(G, "Atrás retrocede, tocar el panel no lo salta y Volver deja todo como estaba", a == ["bQ", False] and still and n0 == await page.evaluate("JSON.stringify(Board.getPos())") and await page.evaluate("document.querySelectorAll('#board svg g.r').length === 1"), a)
        await page.click("#seeNext"); await page.click("#pfwd"); await page.click("#next"); await page.wait_for_timeout(700); m = next(x for x in A if x["id"].endswith("14004:26"))
        R.check(G, "Siguiente con el paso a paso abierto: tu turno parte de la posición correcta", await page.evaluate("f => JSON.stringify(Board.getPos()) === JSON.stringify(boardFromFen(f)) && curStep().kind === 'mia' && !document.getElementById('paso')", m["fen"]))
        await page.evaluate(IT, "93316:48"); await page.evaluate("judgeSuya('c4', 'b6')"); await page.wait_for_function("run.answered"); await page.evaluate("advance()"); await page.wait_for_timeout(150); await page.evaluate("judgeMomento('b6', 'd8')"); await page.wait_for_function("run.answered"); t = await E.text(page, "#panel")
        await page.click("#seeNext"); tabs = await page.evaluate("[...document.querySelectorAll('.ptabs button')].map(x => x.textContent)"); await page.click(".ptabs button:last-child")
        for _ in range(3): await page.click("#pfwd"); await page.wait_for_timeout(420)
        e = await E.text(page, ".pend"); R.check(G, "ofrecer el cambio de damas: explica por qué conviene y se ve en el tablero", "con ventaja te conviene" in t and tabs == ["La buena", "Si cambian damas"] and "6 puntos arriba" in e, (t[:160], tabs, e))
        # ── dos preguntas ──
        G = "Dos preguntas"; mix = await page.evaluate("[...Array(20)].map(() => { startDos(); return [run.items.length, run.items.filter(i => i.mom.amz).length, run.items.every(i => !i.mom.amz || isDirect(i.mom))]; })"); R.check(G, "de a 4: 3 directas y 1 tranquila", all(x == [4, 3, True] for x in mix), mix[:3])
        ok = await page.evaluate("(() => { const k = JSON.stringify(S.items); const a = dosReady(); dosAll().filter(isDirect).forEach(m => { S.items['am:' + m.id] = { n: 1, ok: 1, f: 0, cs: 1, last: 1 }; }); const b = dosReady(); S.items = JSON.parse(k); return [a, b]; })()"); R.check(G, "las difíciles llegan cuando las directas ya salen", ok == [False, True], ok)
        await page.evaluate(IT, "14004:26"); await page.click("#dosHint"); s = await page.evaluate("[run.attempts, document.querySelectorAll('.sq.target').length, !!document.getElementById('dosHint'), document.getElementById('panel').textContent]"); R.check(G, "la pista enciende la pieza y gasta el primer intento", s[0] == 1 and s[1] == 1 and not s[2] and "Mira su" in s[3], s)
        # ── todos los mazos ──
        G = "Todos los mazos"; bad = []; n = 0; decks = {}
        for k in ("segura", "radar", "motivos", "defiende"):  # 2.11.0: Radar incluye Cuenta los cambios; Castiga y Remontar salieron
            ids = await page.evaluate("k => DECKS[k].items.filter(i => i.steps.some((s, j) => DATA.LINEAS[i.id + ':' + j]) || DATA.LINEAS[i.id + ':0']).map(i => i.id).slice(0, 12)", k); decks[k] = len(ids)
            for i in ids:
                r = await page.evaluate("""async ([k, id]) => { run = null; const it = DECKS[k].items.find(x => x.id === id); startDeck(k, { items: [it] }); const res = []; const w = ms => new Promise(r => setTimeout(r, ms));
                  for (let s = 0; s < curSteps().length; s++) { const has = !!DATA.LINEAS[id + ':' + run.step]; finishStep(false, 'Era prueba', curStep().why || it.why || 'x'); const b = document.getElementById('seeNext'); if (has && !b) res.push('sin botón ' + s);
                    if (b) { b.click(); let c = 0; while (!document.getElementById('pfwd').disabled && c++ < 12) { document.getElementById('pfwd').click(); await w(5); } const e = document.querySelector('.pend'); if (!e || !e.textContent) res.push('sin resultado ' + s); res.push('T' + document.getElementById('paso').textContent); b.click(); }
                    if (s + 1 < curSteps().length) { advance(); await w(10); } } return res; }""", [k, i]); n += 1
                e = [x for x in r if not x.startswith("T")] + [x for x in r if any(q in x for q in BAD)]
                if e: bad.append((k, i, e[:2]))
        R.check(G, "%d ejercicios de 4 mazos: botón, recorrido y resultado" % n, not bad and all(decks.values()), (bad[:3], decks))
        r = await page.evaluate("""async () => { run = null; const it = DECKS.radar.items.find(i => DATA.LINEAS[i.id + ':0']); startDeck('radar', { items: [it] }); finishStep(false, 'x', 'x'); const p0 = JSON.stringify(Board.getPos()); document.getElementById('seeNext').click(); document.getElementById('pfwd').click(); await new Promise(r => setTimeout(r, 450)); const p1 = JSON.stringify(Board.getPos()); advance(); return [p0 !== p1, p0 === JSON.stringify(Board.getPos()), run.step]; }""")
        R.check(G, "Radar: pasar a la segunda pregunta con el recorrido abierto no cambia la posición", r == [True, True, 1], r)
        bad = []
        for m in [x["id"] for x in datos.load_data(REPO)["MOMENTOS"] if x["k"] == "err"]:
            r = await page.evaluate("""async id => { run = null; startMoments({ items: [momentItem(S.cards.find(c => c.mo === id))] }); const it = curItem(), u = uciOf(new Chess(it.fen).move(it.mom.played)); judgeMomento(u.slice(0, 2), u.slice(2, 4)); while (!run.answered) await new Promise(r => setTimeout(r, 20)); document.getElementById('seeNext').click(); return [[...document.querySelectorAll('.ptabs button')].map(x => x.textContent).join(), document.getElementById('paso').textContent]; }""", m)
            if r[0] != "Tu jugada,La buena" or any(q in r[1] for q in BAD): bad.append((m, r))
        R.check(G, "tus 38 errores: 'Tu jugada' y 'La buena' para comparar", not bad, bad[:2])
        await page.evaluate("() => { run = null; startDeck('motivos', { items: [DECKS.motivos.items.find(i => /Sigue:/.test(i.steps[0].why))] }); const s = curStep(); finishStep(false, 'Era ' + s.sols[0].san, s.why); }"); t = await E.text(page, "#panel"); R.check(G, "la explicación usa palabras: sin la cola en notación", "Sigue:" not in t and "Era " in t and "(" in t, t[:160])
        G = "Pantallas"; bad = []
        for w, h in ((320, 568), (375, 667), (396, 858), (430, 932)):
            await page.set_viewport_size({"width": w, "height": h}); await page.evaluate(IT, "93316:48"); await page.evaluate("judgeSuya('c4', 'b6')"); await page.wait_for_function("run.answered"); await page.click("#seeNext"); await page.wait_for_timeout(100)
            s = await page.evaluate("[document.documentElement.scrollWidth > innerWidth, document.getElementById('pfwd').getBoundingClientRect().bottom, document.getElementById('next').getBoundingClientRect().bottom, innerHeight]")
            if s[0] or s[1] > s[3] or (h >= 858 and s[2] > s[3]): bad.append((w, h, s))
        R.check(G, "flechas siempre a la vista, y Siguiente en iPhone normal", not bad, bad)
        real = [x for x in errs if "ERR_FAILED" not in x]; R.check("General", "sin errores en consola", not real, real[:3]); await b.close()
    finally: srv.close()


async def main():
    R = E.Results(); test_data(R)
    async with async_playwright() as p:
        for fn in (test_app, lambda p, R: E4.test_upgrade(p, R, base="8fa040b", v0="2.8.0"), lambda p, R: E4.test_upgrade(p, R, base="9f8efc7")):
            try: await fn(p, R)
            except Exception as ex: R.check(getattr(fn, "__name__", "paso"), "la prueba terminó sin excepción", False, repr(ex)[:500])
    E4.write_report(R, REPORT, "Pruebas v2.9.0 (paso a paso)")

if __name__ == "__main__":
    asyncio.run(main())
