#!/usr/bin/env python3
"""
Pruebas v2.7.2: cómo vas (patrón de errores, un foco por semana y si mejora).

  1. Cifras: la pantalla coincide con un cálculo aparte sobre data/partidas.json (tasa, tipos, semanas y medición del plan).
  2. Tendencia: con pocas partidas no afirma nada; mejora y empeora solo con diferencia clara.
  3. Foco: uno solo, sale de las últimas 8, fijo hasta el domingo y nuevo el lunes; la tanda lo pone primero sin delatarlo.
  4. Partida nueva: suma sola a las cifras, incluida la dama regalada.
  5. Sin partidas, tamaños de iPhone y paso real desde la 2.6.3 y la 2.7.1 con el progreso intacto.

Uso: python tools/e2e_272.py   (informe en tools/e2e_272_report.md)
"""
import asyncio, collections, datetime, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datos, e2e_254 as E, e2e_264 as E4, e2e_270 as E7
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_272_report.md"); DAY = 86400000
G = lambda t, n, graves, castle=8, i=0: {"id": "x%d" % i, "src": "chesscom", "t": t, "color": "w", "result": "g", "n": n, "castle": castle, "graves": [{"ply": 20 + 2 * k, "tipo": x, "loss": 30, "q": 0} for k, x in enumerate(graves)], "eventIds": []}
rate = lambda gs: round(sum(g["n"] for g in gs) / max(1, sum(len(g["graves"]) for g in gs)))
monday = lambda t: (lambda d: (d - datetime.timedelta(days=d.weekday())).strftime("%d/%m"))(datetime.datetime.fromtimestamp(t / 1000))


async def test_app(p, R):
    srv = E.Server(REPO); net = E7.Net(); cur = time.strftime("%Y/%m", time.gmtime())
    P = sorted(datos.load_data(REPO)["PARTIDAS"], key=lambda g: g["t"]); now, bef = P[-8:], P[-16:-8]
    try:
        b, ctx, page, errs = await E7.open_app(p, srv, net); await E7.idle(page)
        A = "Cifras"; R.check(A, "3 damas regaladas en las primeras 12, como en el plan", sum(any(x.get("q") for x in g["graves"]) for g in P[:12]) == 3 and not any(x.get("q") for g in P[12:] for x in g["graves"]))
        await page.evaluate("go('hoy')"); await page.wait_for_timeout(150); order = await page.evaluate("[...document.getElementById('view').children].map(x => x.className.split(' ')[0] + (x.classList.contains('plan4') ? ' plan4' : ''))")
        R.check("Hoy", "el foco va justo bajo el plan y no queda otra regla", order[0].endswith("plan4") and order[1] == "regla" and await page.evaluate("document.querySelectorAll('.regla').length === 1"), order)
        await page.click(".regla.foco"); await page.wait_for_timeout(150); t = await E.text(page, "#vasTop")
        R.check(A, "un error grave cada N jugadas: últimas 8 y las 8 anteriores", "cada%d jugadas" % rate(now) in t.replace("\n", "") and "1 cada %d" % rate(bef) in t, (rate(now), rate(bef), t))
        rows = await page.evaluate("[...document.querySelectorAll('.card:not(#cuando) .tr')].map(r => [r.querySelector('span').textContent, +r.querySelector('b').textContent, +r.querySelector('small').textContent.replace('antes ', '')])"); T = await page.evaluate("TIPOS")
        cnt = lambda gs: collections.Counter(x["tipo"] for g in gs for x in g["graves"]); cn, cb = cnt(now), cnt(bef)
        R.check(A, "por tipo, ahora y antes", {r[0]: (r[1], r[2]) for r in rows} == {T[k]: (cn[k], cb[k]) for k in set(cn) | set(cb)}, rows)
        W = collections.OrderedDict()
        for g in P: W.setdefault(monday(g["t"]), []).append(g)
        wk = await page.evaluate("[[...document.querySelectorAll('.wb span')].map(x => +x.textContent), [...document.querySelectorAll('.wl > span')].map(x => x.firstChild.textContent)]")
        R.check(A, "semana a semana", wk == [[rate(g) for g in list(W.values())[-6:]], list(W)[-6:]], wk)
        M = [g for g in P if g["t"] >= datetime.datetime(2026, 12, 17).timestamp() * 1000][:12]; pm = await page.evaluate("[...document.querySelectorAll('.pm b')].map(x => x.textContent)")
        R.check(A, "medición del plan: dama, enroque antes de la 11 y error grave", pm == ["0 de %d" % len(M), "%d de %d" % (sum(1 for g in M if g["castle"] and g["castle"] < 11), len(M)), "1 cada %d" % rate(M)] and "Van %d de 12" % len(M) in await E.text(page, "#view"), pm)
        # ── foco ──
        A = "Foco"; best = max(("cae", "suelta", "amenaza", "mate"), key=lambda k: cn[k]); f = await page.evaluate("S.foco")
        R.check(A, "es el tipo que más se repite en las últimas 8", f and f["tipo"] == best and await page.evaluate("document.querySelectorAll('.card:not(#cuando) .tr.on').length === 1"), f)
        s = await page.evaluate("""() => { const D0 = Date, out = []; let off = 0; class FD extends D0 { constructor(...a) { if (a.length) super(...a); else super(D0.now() + off); } static now() { return D0.now() + off; } } window.Date = FD;
          const save0 = JSON.stringify([S.foco, S.focos, S.games]); const mon = () => { const d = new Date(); return (8 - d.getDay()) % 7 || 7; }; const w0 = new Date(); const to = mon();
          S.foco = { w: weekKey(), d: 'ayer', tipo: 'cae' }; out.push(weekFocus().tipo); // ya fijo: no cambia aunque los datos digan otra cosa
          off = to * DAY; const n = weekFocus(); out.push(n.tipo, n.w !== weekKey(w0), S.focos.length); 
          for (let i = 0; i < 8; i++) S.games.push({ id: 'z' + i, src: 'chesscom', t: Date.now() - 1000 * i, n: 30, graves: [{ ply: 9, tipo: 'regalo', loss: 30 }], color: 'w', result: 'g' }); S.foco.d = dayKey(); out.push(weekFocus().tipo); S.foco.d = 'ayer';
          [S.foco, S.focos, S.games] = JSON.parse(save0); window.Date = D0; save(); return out; }""")
        R.check(A, "fijo durante la semana, nuevo el lunes, y puede ser 'no aprovechas' si eso domina", s[0] == "cae" and s[1] == best and s[2] and s[4] == "regalo", s)
        n = await page.evaluate("[...Array(20)].map(() => { const it = momentSet(6); return [it.filter(i => i.card && i.card.tipo === S.foco.tipo).length, it.filter(i => !i.card).length, it.length]; })")
        R.check(A, "la tanda trae al menos 2 del foco, 2 normales y otras: no se adivina", all(x[0] >= 2 and x[0] < 6 and x[1] == 2 and x[2] == 6 for x in n), n[:3])
        # ── tendencia ──
        A = "Tendencia"; t0 = int(time.time() * 1000); mk = lambda n, ks, off: [G(t0 - (off + i) * DAY, 30, ["cae"] * ks, i=off + i) for i in range(n)]
        for name, a, b_, want in (("8 contra 8, de 4 errores a 1", 1, 4, "bien"), ("de 1 a 4", 4, 1, "mal"), ("de 3 a 3", 3, 3, "igual"), ("de 3 a 2: parece, pero no lo afirma", 2, 3, "igual")):
            k = await page.evaluate("([a, b]) => trend(a, b).k", [mk(8, a, 0), mk(8, b_, 8)]); R.check(A, name, k == want, k)
        R.check(A, "menos de 6 partidas: dice que son pocas", await page.evaluate("([a, b]) => trend(a, b).k", [mk(5, 0, 0), mk(8, 4, 8)]) == "poco")
        # ── partida nueva ──
        A = "Partida nueva"; n0 = await page.evaluate("[counted().length, planMeasure().n]"); net.games[cur] = [E7.ccgame(990000000001, "fcoconchab1", "RivalUno", E7.MOVES)]; await page.evaluate("syncChesscom({ manual: true })"); await E7.idle(page, 240000)
        s = await page.evaluate("(() => { const g = S.games.find(x => x.id === 'cc990000000001'); return { n: [counted().length, planMeasure().n], q: g.graves.map(x => x.q), wk: weekGames(weekKey(g.t)).includes(g) }; })()")
        R.check(A, "suma sola a las cifras y cada error trae el dato de la dama", s["n"] == [n0[0] + 1, n0[1] + 1] and s["q"] and all(x in (0, 1) for x in s["q"]) and s["wk"], s)
        q = await page.evaluate("[queenGone({ fen: '3r2k1/5ppp/8/8/8/8/5PPP/3Q2K1 w - - 0 1', uci: 'd1d5', pun: ['d8d5'], color: 'w' }), queenGone({ fen: '3qr1k1/5ppp/8/8/8/8/5PPP/3QR1K1 w - - 0 1', uci: 'g1f1', pun: ['d8d1', 'e1d1'], color: 'w' })]")
        R.check(A, "dama regalada sí, cambio de damas no", q == [1, 0], q)
        s = await page.evaluate("(() => { const g = S.games.find(x => x.id === 'cc990000000001'), c = S.cards.filter(c => c.gameId === g.id); return { g: g.graves.map(x => x.loss), c: c.map(x => x.loss), in: c.every(x => g.graves.some(y => y.ply === x.ply)) }; })()")
        R.check(A, "cuenta desde 17 (misma vara que las 16 verificadas), enseña desde 20", min(s["g"]) >= 17 and min(s["c"]) >= 20 and s["in"], s)
        # ── entradas y tamaños ──
        A = "Pantallas"; await page.evaluate("tab = 'errores', go('errores')"); await page.click(".card.vas"); await page.wait_for_timeout(100); ok = await page.evaluate("scr.name === 'vas'"); await page.click("#backBtn"); R.check(A, "se entra desde Partidas y se vuelve ahí", ok and await page.evaluate("scr.name === 'errores'"))
        bad = []
        for w, h in ((320, 568), (375, 667), (430, 932)):
            await page.set_viewport_size({"width": w, "height": h}); await page.evaluate("go('vas')"); await page.wait_for_timeout(100)
            if await page.evaluate("document.documentElement.scrollWidth > innerWidth || [...document.querySelectorAll('.wb span, .wl span, .pm b, .tr b')].some(x => x.scrollWidth > x.clientWidth + 2)"): bad.append(w)
        t = await E.text(page, "#view"); R.check(A, "sin desborde ni texto raro", not bad and not any(x in t for x in ("undefined", "NaN", "null", "Infinity")), bad)
        await page.evaluate("() => { S.games = []; S.foco = null; save(); go('vas'); }"); a = await E.text(page, "#view"); await page.evaluate("go('hoy')"); h = await E.text(page, ".regla")
        R.check(A, "sin partidas: lo dice, y Hoy muestra la pregunta de siempre", "Todavía no hay partidas" in a and "¿Qué amenaza él?" in h, a[:80])
        await page.evaluate("() => { for (let i = 1; i <= PLAN4.days; i++) { const d = new Date(); d.setDate(d.getDate() - i); p4day(dayKey(d)).app = true; } go('hoy'); }"); await page.click(".card.vas"); R.check(A, "al terminar el plan, lleva a la medición", await page.evaluate("scr.name === 'vas'"))
        real = [x for x in errs if "ERR_FAILED" not in x]; R.check("General", "sin errores en consola", not real, real[:3]); await b.close()
        # ── guardado en la 2.7.0, sin el dato de la dama ──
        old = [dict(g, src="chesscom", eventIds=[], graves=[{k: v for k, v in x.items() if k != "q"} for x in g["graves"]]) for g in P]
        b, ctx, page, errs = await E7.open_app(p, srv, E7.Net(), json.dumps({"days": {}, "seed270": 1, "seed271": 1, "games": old, "cards": [], "set": {"sound": False}}))
        R.check("Avance anterior", "a las partidas ya guardadas se les agrega el dato de la dama", await page.evaluate("S.games.filter(g => g.graves.some(x => x.q)).length") == 3); await b.close()
    finally: srv.close()


async def main():
    R = E.Results()
    async with async_playwright() as p:
        for fn in (test_app, lambda p, R: E4.test_upgrade(p, R), lambda p, R: E4.test_upgrade(p, R, base="origin/v2.7.1", v0="2.7.1")):
            try: await fn(p, R)
            except Exception as ex: R.check(getattr(fn, "__name__", "paso"), "la prueba terminó sin excepción", False, repr(ex)[:400])
    E4.write_report(R, REPORT, "Pruebas v2.7.2 (cómo vas)")

if __name__ == "__main__":
    asyncio.run(main())
