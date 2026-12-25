#!/usr/bin/env python3
"""
Pruebas v2.9.2: que ninguna explicación sea falsa. Corren en WebKit (el motor de Safari) y en Chromium.

  1. Mate en dos: sirve cualquier jugada que da mate, no solo la enseñada.
  2. Datos corregidos: lo que decía algo falso o enseñaba una jugada inferior ya no está.
  3. ¿Es segura?: la señal dice lo que pasa en el tablero y la próxima pregunta sirve para esa jugada.
  4. La cuenta del paso a paso llega hasta que nadie gana nada más; si queda abierta, no da cifras.
  5. Partidas nuevas: el porqué sale del tablero, y si no hay un hecho claro la fila no aparece. Las posiciones tranquilas no son posiciones perdidas.
  6. Lo ya guardado: las tarjetas viejas se vuelven a escribir sin tocar aciertos ni fechas, y el repaso vuelve a cero solo en la jugada que cambió.
  7. Paso real desde la 2.9.1 con el progreso idéntico.

La comparación de todos los textos con el tablero está en tools/verify_textos.py, y la medición de los planes finales en tools/fines_292.py.
Uso: python tools/e2e_292.py [prueba…]   (informe en tools/e2e_292_report.md)
"""
import asyncio, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E, e2e_264 as E4, e2e_291 as E1
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_292_report.md"); MOTORES = ("webkit", "chromium")
BASE, V0 = "origin/v2.9.1", "2.9.1"

ESTADO = dict(E1.PROGRESO, set=dict(E1.PROGRESO["set"], auto=False))  # sin pasar sola a la siguiente, para leer el panel
filas = """() => [...document.querySelectorAll('#panel dl.teach dt')].map(d => [d.textContent.trim(), d.nextElementSibling.textContent.trim()])"""
async def panel(page): return dict(await page.evaluate(filas))
async def responde(page, js, ms=8000): await page.evaluate("() => { %s }" % js); await page.wait_for_function("run && run.answered", timeout=ms); await page.wait_for_timeout(60)


async def test_mate(p, R, motor):
    G = "Mate en dos · " + motor; srv = E.Server(REPO); b, page, errs = await E1.abrir(p, motor, srv.url(), ESTADO)
    try:
        r = await page.evaluate("""() => { const mal = []; let n = 0; for (const it of DATA.MATE2) for (const s of it.steps[0].sols) { if (!s.reply) continue; const ch = new Chess(it.fen); ch.move(s.san); ch.move(s.reply.san);
          const mates = ch.moves({ verbose: true }).filter(m => /#$/.test(m.san) && (!m.promotion || m.promotion === 'q')).map(m => m.from + m.to).sort(), ok = matesIn(ch, s.mate).map(m => m.from + m.to).sort(); n++; if (JSON.stringify(mates) !== JSON.stringify(ok)) mal.push([it.id, s.san, mates, ok]); } return [n, mal]; }""")
        R.check(G, "en las %d respuestas de los 6 problemas se aceptan todos los mates y solo ellos" % r[0], r[0] >= 6 and not r[1], r[1])
        for a, m2 in (("f6f7", "a1h1"), ("f6g6", "a1g7")):
            await page.evaluate("() => { const it = DATA.MATE2.find(i => i.id === 'n1ubk6vo'); run = null; startDeck('mate2', { items: [it] }); judgeMove('%s', '%s'); }" % (a[:2], a[2:]))
            await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=8000); await responde(page, "judgeMove('%s', '%s')" % (m2[:2], m2[2:])); t = await E.text(page, "#panel h3")
            R.check(G, "«%s» y después %s: es mate y cuenta" % (a, m2), await page.evaluate("run.ch ? true : true") and "Era" not in t and await page.evaluate("!run.wrong && (run.ok || 0) >= 1 || /Correcto|Bien|Eso/.test(document.querySelector('#panel h3').textContent)"), t)
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_datos(p, R, motor):
    generador(R, motor); G = "Datos · " + motor; srv = E.Server(REPO); b, page, errs = await E1.abrir(p, motor, srv.url(), ESTADO)
    try:
        R.check(G, "Como en partida ya no trae la posición con una sola jugada buena", await page.evaluate("!(DATA.NADA || []).some(x => x.id === 'nada_b9ed4233') && DATA.NADA.length === 33"))
        r = await page.evaluate("""() => { const br = DATA.REP.escandinava ? DATA.REP.escandinava.branches : Object.values(DATA.REP).flatMap(o => o.branches), b = br.find(x => x.id === 'sc_6g4'), m = b.moves[19], q = br.find(x => x.id === 'sc_2qf3').moves.find((m, i) => m.isUser && i === 9);
          return { n: m.n, alt: (m.alt || []).map(a => a.n), mal: (m.wrongs || []).map(a => a.n), q: [(q.alt || []).map(a => a.n), (q.wrongs || []).map(a => a.n)] }; }""")
        R.check(G, "contra 6.g4 enseña el enroque largo y acepta e6", r["n"] == "O-O-O" and "e6" in r["alt"] and "e6" not in r["mal"], r)
        R.check(G, "contra 2.Qf3, Nc6 ya no es un error", "Nc6" in r["q"][0] and "Nc6" not in r["q"][1], r["q"])
        c = subprocess.run([sys.executable, os.path.join(REPO, "tools", "fines_292.py"), "--check"], capture_output=True, text=True); R.check(G, "los planes con que termina cada variante están medidos con Stockfish y ninguno es inferior", c.returncode == 0, c.stdout[-200:].strip())
        r = await page.evaluate("Object.fromEntries(Object.values(DATA.REP).flatMap(o => o.branches).map(b => [b.id, b.end]))")
        R.check(G, "ya no recomienda Bb7 y Rb8 (regalan una pieza), ni Na5 contra el Londres con 5.Qb3, ni b5 en 2.Nc3", "No lleves el alfil a b7" in r["sc_4b4"] and "Rb8" not in r["sc_4b4"] and "Na5" not in r["esl_london_qb3"] and "b5" not in r["sc_2nc3"], [r["sc_4b4"], r["esl_london_qb3"]])
        r = await page.evaluate("""() => { const mal = [], q = /Antes de cada paso del plan, mira qué amenaza su última jugada\\. Si te ataca algo, eso va primero\\./; let n = 0; for (const o of Object.values(DATA.REP)) for (const b of o.branches) { const d = document.createElement('div'); d.innerHTML = conceptHtml(o, b.end, b);
          const c = d.querySelector('[data-fold=fin]') || d, pide = /Plan|juega |sigue igual/.test(b.end); n += pide; if (q.test(c.textContent) !== pide || !c.textContent.includes(b.end)) mal.push(b.id); } return [n, mal]; }""")
        R.check(G, "junto a cada plan final recuerda mirar primero qué amenaza su última jugada", r[0] >= 57 and not r[1], (r[0], len(r[1]), r[1][:6]))
        r = await page.evaluate("DATA.MATE2.map(i => [i.id, i.steps[0].hint, i.steps[0].sols.some(s => new Chess(i.fen).move(s.san).san.includes('+'))])"); R.check(G, "la pista «busca el jaque» sale solo donde la solución es un jaque", all(("Busca el jaque" in h) == j for _, h, j in r), r)
        r = await page.evaluate("JSON.stringify(DATA.RADAR.find(i => i.id === 'rv22rwy').steps)"); R.check(G, "el Radar que se contradecía ahora nombra siempre la misma jugada (Nxh4)", "la solución es Nxh4" in r and "la solución es Bxf7" not in r, r[:200])
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


# (posición, jugada mala, línea del motor, texto). El generador contaba puntos: decía «dos peones» por un alfil, o «un peón» cuando caía una pieza
GENERA = [
    ("r1bqk2r/pp3ppp/2nbpn2/2pp4/3P1B2/2P1PN2/PP1N1PPP/R2QKB1R w KQkq - 0 7", "Bc4", "Bxf4 exf4 dxc4 Nxc4 O-O O-O", "Bc4? Bxf4 y al final pierdes un alfil por un peón."),
    ("rn1qkb1r/pp2pppp/2p2n2/3p4/3P2b1/3BPN1P/PPP2PP1/RNBQK2R b KQkq - 0 5", "Nbd7", "hxg4 Nxg4 c4 dxc4 Bxc4 e5", "Nbd7? hxg4 y al final pierdes un alfil por un peón."),
    ("rn1qkb1r/pbp2ppp/1p2pn2/3p4/3PP3/3B1N2/PPP1QPPP/RNB1K2R w KQkq - 0 6", "Be3", "dxe4 Bxe4 Nxe4 Nbd2 Nf6 Ne5 Nbd7", "Be3? dxe4 y al final pierdes un alfil."),
    ("rnbqkbnr/ppp1pppp/8/3p2B1/3P4/8/PPP1PPPP/RN1QKBNR b KQkq - 1 2", "e6", "Bxd8 Kxd8 h4", "e6? Bxd8 y al final pierdes la dama por un alfil."),
    ("rnbqkbnr/pppp1ppp/8/4p3/3P4/8/PPP1PPPP/RNBQKBNR w KQkq - 0 2", "Qd2", "exd4 Qxd4 Nc6 Qd1 d5 Nf3", None),
]
def generador(R, motor):
    import chess, errores_261 as X
    G = "Generador de errores · " + motor
    for fen, san, linea, quiere in GENERA:
        b = chess.Board(fen); m = b.parse_san(san); c = b.copy(); c.push(m); pv = []
        for s in linea.split(): z = c.parse_san(s); pv.append(z); c.push(z)
        t = X.explain(b, m, pv, False); R.check(G, "%s: %s" % (san, "sin texto, porque el peón se recupera" if quiere is None else "nombra las piezas que caen"), t == quiere, t)


async def test_segura(p, R, motor):
    G = "¿Es segura? · " + motor; srv = E.Server(REPO); b, page, errs = await E1.abrir(p, motor, srv.url(), ESTADO)
    abre = lambda id, ok: "const it = DATA.SEGURA.find(i => i.id === '%s'); run = null; startDeck('segura', { items: [it] }); judgeSafe(%s);" % (id, ok)
    try:
        await responde(page, abre("seg_4a1509e4", "true")); r = await panel(page)
        R.check(G, "la única que has hecho: la señal dice que tu caballo tapaba la diagonal", r.get("Señal") == "Tu caballo de f3 tapaba la diagonal de su dama de d5 a g2. Al irse, la abriste.", r.get("Señal"))
        await responde(page, abre("seg_fe01f191", "true")); r = await panel(page)
        R.check(G, "si el castigo es un jaque sin comer, la próxima pregunta por jaques", r.get("La próxima") == "Antes de soltar la pieza: ¿qué jaques tiene él?" and "línea hacia tu rey" not in r.get("Por qué", ""), r)
        await responde(page, abre("seg_2dcdb5c7", "true")); r = await panel(page)
        R.check(G, "si queda un defensor, no dice que quedó sin defensa", "Ahora ahí llegan 2 del rival y la cuida solo tu dama de d1." in r.get("Señal", ""), r.get("Señal"))
        r = await page.evaluate("() => { const it = DATA.SEGURA.filter(i => i.safe); let n = 0; for (const i of it) { const T = teachSegura(i, i.why || ''); if (T.rows.some(x => /repertorio/.test(x[1]))) n++; } return n; }")
        R.check(G, "ninguna dice que es de tu repertorio (15 de 17 ya no lo eran)", r == 0, r); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


# Torre y dama contra dama y torre en la columna d: la cuenta entera es +9; cortada en la primera captura queda a mitad
CUENTA = "3r3k/3q4/8/8/8/8/3R4/3R3K w - - 0 1"


async def test_cuenta(p, R, motor):
    G = "La cuenta · " + motor; srv = E.Server(REPO); b, page, errs = await E1.abrir(p, motor, srv.url(), ESTADO)
    try:
        r = await page.evaluate("f => { const c = settle(f, ['d2d7'], 'w'), l = settle(f, ['d2d7', 'd8d7', 'd1d7'], 'w'); return [!!c.open, pasoEnd(c, 'w', false, false), !!l.open, pasoEnd(l, 'w', false, false), l.length]; }", CUENTA)
        R.check(G, "si la línea se corta con un cambio pendiente, no da ninguna cifra", r[0] is True and r[1] == "", r[:2])
        R.check(G, "con el cambio completo, la cifra es la final", r[2] is False and r[3].startswith("Ganas 9 puntos.") and r[4] == 4, r[2:])
        # tu alfil toma un peón y lo pierdes, pero tu peón de f4 ya atacaba su otro alfil: dos jugadas después lo recuperas. "Pierdes alfil" era media verdad
        r = await page.evaluate("""() => { const f = 'r2q3r/pppk4/2n3B1/3pP1bp/Q2P1Pb1/2P3P1/PP1N2P1/R3K2R w KQ - 0 1', l = ['g6h5', 'g4h5', 'a4b5', 'd8g8', 'f4g5']; const w = settle(f, l, 'w', 2), m = DATA.MOMENTOS.concat(DATA.AMENAZAS).find(m => m.m['g6h5'] && m.fen.split(' ')[0] === f.split(' ')[0]), z = m && settle(m.fen, ['g6h5'].concat(m.m['g6h5'].slice(1)), 'w', 2);
          return { corta: [!!w.open, lossText(w)], larga: z && [!!z.open, z[z.length - 1].bal - z[0].bal, z.length - 1, lossText(z)] }; }""")
        R.check(G, "si quien acaba de mover todavía gana algo, la cuenta sigue: no dice «pierdes alfil» cuando después lo recuperas", r["corta"] == [True, ""] and r["larga"] and r["larga"][1] > -2 and r["larga"][3] == "", r)
        # en pantalla: el cierre abierto no deja un hueco ni un número
        await responde(page, "const m = DATA.MOMENTOS.find(x => x.k === 'err'), it = momentItem(S.cards.find(c => c.mo === m.id)); run = null; startMoments({ items: [it] }); const u = Object.keys(m.m).find(u => m.m[u][0] === 2); judgeMomento(u.slice(0, 2), u.slice(2, 4));")
        r = await page.evaluate("f => { const X = [{ t: 'Tu jugada', w: settle(f, ['d2d7'], 'w'), harm: true }]; pasoOpen({ tabs: X, me: 'w' }); document.getElementById('pfwd') && document.getElementById('pfwd').click(); const e = document.querySelector('#paso .pend'), c = document.querySelector('#paso .pcount'); return [!!e, c && c.textContent]; }", CUENTA)
        R.check(G, "en el tablero: muestra lo que cayó y no inventa un total", r[0] is False and "Él pierde: dama" in (r[1] or ""), r)
        # todas las líneas que salen de los datos terminan asentadas
        r = await page.evaluate("""() => { let n = 0, largas = 0; const mal = []; const ve = (id, w) => { n++; if (w.open) { largas++; if (pasoEnd(w, "w", true) !== "" || lossText(w) !== "") mal.push(id); } };
          for (const m of DATA.MOMENTOS) { if (m.line) ve(m.id, settle(m.fen, m.line, m.color)); for (const u in m.m) if (m.m[u][0] === 2 && m.m[u].length > 1) ve(m.id + ' ' + u, settle(m.fen, [u].concat(m.m[u].slice(1)), m.color, 2)); }
          for (const m of DATA.AMENAZAS) { if (m.line) ve(m.id, settle(m.fen, m.line, m.color)); for (const u in m.m) if (m.m[u][0] === 2 && m.m[u].length > 1) ve(m.id + ' ' + u, settle(m.fen, [u].concat(m.m[u].slice(1)), m.color, 2)); } return [n, mal, largas]; }""")
        R.check(G, "las %d líneas de tus posiciones llegan hasta el final de la cuenta; las %d que se asientan después de 10 jugadas no dan cifras" % (r[0], r[2]), r[0] > 1500 and not r[1] and r[2] < r[0] * 0.02, (len(r[1]), r[1][:5], r[2])); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


# Una tarjeta como las que dejaba la 2.9.0 en el teléfono, con una posición inventada: Nd4 deja pasar la amenaza de mate
VIEJA = {"id": "mo:prueba:6", "src": "imp", "rule": "M", "tipo": "mate", "gameId": "prueba", "ply": 6, "mn": 3, "fen": "r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5Q2/PPPP1PPP/RNB1K1NR b KQkq - 3 3", "orient": "b", "played": "Nd4", "cat": "mate", "last": "Qf3", "secs": 4, "loss": 60,
         "from": "g8", "to": "f6", "san": "Nf6", "alts": ["Qf6"], "que": "Dama come en f7 es mate.", "por": "Es la mejor, según el motor.", "sen": "Tenías que mirar qué podía hacer su dama de f3.", "note": "Dama come en f7 es mate.", "line": ["g8f6"], "pun": ["f3f7"], "ev": [10, -9999], "eng": 1, "judged": "Blunder", "judgedSrc": "motor", "box": 1, "due": 123, "hitDay": "2026-12-20", "created": 1}


async def test_guardado(p, R, motor):
    G = "Lo ya guardado · " + motor; srv = E.Server(REPO); b, page, errs = await E1.abrir(p, motor, srv.url(), ESTADO)
    try:
        k = await page.evaluate("(() => { const ch = new Chess(); 'e4 d5 exd5 Qxd5 Nc3 Qa5 d4 Nf6 Nf3 Bf5 g4 Bxg4 h3 Bh5 Rg1 h6 Bd2 Nbd7 Bd3'.split(' ').forEach(m => ch.move(m)); return repKey('b', GA.key4(ch.fen())); })()")
        await b.close(); est = json.loads(json.dumps(ESTADO)); est.update(cards=[VIEJA], games=[{"id": "prueba", "t": 1, "src": "cc", "color": "b", "eventIds": ["mo:prueba:6"]}]); est["rep"][k] = {"box": 4, "due": 9e12, "n": 5, "ok": 5, "f": 0, "slow": 0, "last": 1}
        b, page, errs = await E1.abrir(p, motor, srv.url(), est); c = await page.evaluate("S.cards.find(c => c.id === 'mo:prueba:6')")
        R.check(G, "la tarjeta vieja cambia el relleno por lo que hace la jugada", c["por"] == "Paras su mate: amenazaba dama come en f7 (Qxf7)." and "según el motor" not in json.dumps(c, ensure_ascii=False) and "Tenías que mirar" not in c["sen"], [c["que"], c["por"], c["sen"]])
        iguales = ("id", "box", "due", "hitDay", "fen", "played", "san", "from", "to", "alts", "line", "pun", "ev", "created"); R.check(G, "sin tocar aciertos, fechas ni jugadas", all(c.get(q) == VIEJA.get(q) for q in iguales), {q: (VIEJA.get(q), c.get(q)) for q in iguales if c.get(q) != VIEJA.get(q)})
        R.check(G, "el repaso vuelve a cero solo en la jugada que cambió", await page.evaluate("k => !S.rep[k] && S.rep['w|x'].box === 3", k))
        await page.evaluate("k => { S.rep[k] = { box: 1, due: 5, n: 1, ok: 1, f: 0, slow: 0, last: 1 }; save(); }", k); await page.reload(); await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')"); await page.wait_for_timeout(150)
        R.check(G, "y una sola vez: al volver a abrir no se borra lo nuevo", await page.evaluate("k => !!S.rep[k] && S.rep[k].box === 1", k))
        # una tarjeta de data/ cuya jugada buena cambió queda al día
        r = await page.evaluate("() => { const c = S.cards.find(c => c.mo === 'cc184530535664:38'); c.san = 'Qh3+'; c.from = 'x'; c.box = 2; c.due = 77; S.txtVer = '2.9.1'; rewriteCards(); return [c.san, c.from, c.box, c.due, c.san === MO[c.mo].best]; }")
        R.check(G, "si cambió la buena de una posición tuya, la tarjeta la sigue y conserva sus aciertos", r[0] == "Ng4" and r[2:] == [2, 77, True], r)
        await responde(page, "run = null; startMoments({ items: [momentItem(S.cards.find(c => c.id === 'mo:prueba:6'))] }); judgeMomento('c6', 'd4');"); r = await panel(page)
        R.check(G, "al fallarla: qué pasó, la buena con su porqué y la señal", "es mate" in r.get("Qué pasó", "") and "Paras su mate" in r.get("La buena", "") and "f7" in r.get("Señal", ""), r); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_nuevas(p, R, motor):
    G = "Partidas nuevas · " + motor; srv = E.Server(REPO); b, page, errs = await E1.abrir(p, motor, srv.url(), ESTADO)
    try:
        # 24 jugadas normales; el motor es simulado: así se prueba la regla y no la suerte. Sin amenazas, y la posición vale lo que se pida
        r = {}
        for ev in (-700, -120, 0, 250, 900):
            r[ev] = await page.evaluate("""async ev => { const M = 'e4 e5 Nf3 Nc6 Bc4 Bc5 c3 Nf6 d3 d6 O-O O-O Re1 a6 Bb3 Ba7 h3 h6 Nbd2 Re8 Nf1 Be6 Bc2 d5 exd5 Bxd5 Ng3 Qd7 Be3 Bxe3 Rxe3 Rad8'.split(' '), g = { moves: M.join(' '), myColor: 'w', clocks: [] }; const real = evalFen;
              evalFen = async fen => ({ sc: ev, lines: new Chess(fen).moves({ verbose: true }).slice(0, 5).map(m => ({ sc: ev, uci: uciOf(m), pv: [uciOf(m)] })) });
              try { const out = await pickThreats(g, { id: 'x', t: 1 }, M.map(() => ({ eval: ev })), []); return out.map(o => [o.amz, o.ev[0]]); } finally { evalFen = real; } }""", ev)
        ok = {k: [x for x in v if x[0] is None] for k, v in r.items()}
        R.check(G, "una posición perdida o ya ganada no se usa como «sin amenaza»", not ok[-700] and not ok[900], r); R.check(G, "una pareja sí", all(ok[k] for k in (-120, 0, 250)), {k: r[k] for k in (-120, 0, 250)})
        # sin un hecho claro, no hay fila de relleno
        r = await page.evaluate("""() => { const o = { color: 'w', fen: 'r2qr1k1/pp1bbp2/2p1p1p1/3nP2p/8/2PB2B1/PP1N1PPP/R2QR1K1 w - - 2 15', uci: 'd1c2', played: 'Qc2', pun: ['h5h4'], line: ['h2h3', 'c6c5'], alts: [], scBest: 0, scAfter: -300 }; o.tipo = tipoDe(o); return autoTexts(o); }""")
        R.check(G, "si no se puede explicar con certeza, queda en blanco", r["por"] == "" and "motor" not in json.dumps(r, ensure_ascii=False), r)
        await responde(page, "const m = DATA.AMENAZAS.find(m => { const it = dosItem(m); return !whyBest(m, new Chess(m.fen).move(m.best)); }); run = null; startDeck('dos', { items: [dosItem(m)] }); run.step = 1; render(); const b = new Chess(m.fen).move(m.best); judgeMomento(b.from, b.to);"); r = await panel(page)
        R.check(G, "Dos preguntas: sin porqué cierto, no aparece la fila", "Por qué" not in r and not any("ya no te hace daño" in v for v in r.values()), r)
        await page.set_viewport_size({"width": 375, "height": 667}); await responde(page, "const m = DATA.AMENAZAS.find(m => !whyBest(m, new Chess(m.fen).move(m.best))); run = null; startDeck('dos', { items: [dosItem(m)] }); run.step = 1; render(); const b = new Chess(m.fen).move(m.best); judgeMomento(b.from, b.to);")
        a = await page.evaluate("!!document.getElementById('teachMore')"); await responde(page, "const m = DATA.AMENAZAS.find(m => m.amz && whyBest(m, new Chess(m.fen).move(m.best))); run = null; startDeck('dos', { items: [dosItem(m)] }); run.step = 1; render(); const b = new Chess(m.fen).move(m.best); judgeMomento(b.from, b.to);")
        R.check(G, "en pantalla chica, «Ver por qué» sale solo si hay algo que ver", not a and await page.evaluate("!!document.getElementById('teachMore')"), a)
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_regular(p, R, motor):
    G = "Respuesta regular · " + motor; srv = E.Server(REPO); b, page, errs = await E1.abrir(p, motor, srv.url(), ESTADO)
    try:
        await responde(page, "const m = DATA.MOMENTOS.find(m => m.k === 'err' && m.sen && Object.values(m.m).some(x => x[0] === 1)), u = Object.keys(m.m).find(u => m.m[u][0] === 1); run = null; startMoments({ items: [momentItem(S.cards.find(c => c.mo === m.id))] }); judgeMomento(u.slice(0, 2), u.slice(2, 4));"); r = await page.evaluate(filas); k = [x[0] for x in r]
        R.check(G, "la señal va después de «Esa vez»: habla de la jugada de la partida, no de la que acabas de hacer", "Esa vez" in k and "Señal" in k and k.index("Esa vez") < k.index("Señal"), k)
        R.check(G, "la etiqueta no dice «sin defensa»", await page.evaluate("!/sin defensa/.test(TIPOS.suelta)")); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def main():
    R = E.Results(); solo = sys.argv[1:]
    async with async_playwright() as p:
        for motor in MOTORES:
            for fn in (test_mate, test_datos, test_segura, test_cuenta, test_guardado, test_nuevas, test_regular):
                if solo and fn.__name__ not in solo: continue
                try: await fn(p, R, motor)
                except Exception as ex: R.check(fn.__name__ + " · " + motor, "la prueba terminó sin excepción", False, repr(ex)[:500])
        if not solo or "test_upgrade" in solo:
            try: await E4.test_upgrade(p, R, base=BASE, v0=V0)
            except Exception as ex: R.check("Paso", "la prueba terminó sin excepción", False, repr(ex)[:400])
    E4.write_report(R, REPORT, "Pruebas v2.9.2 (que ninguna explicación sea falsa)", "WebKit y Chromium con perfil de iPhone")

if __name__ == "__main__":
    asyncio.run(main())
