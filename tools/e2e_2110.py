#!/usr/bin/env python3
"""
Pruebas v2.11.0: quitar lo que sobra y aceptar las jugadas buenas. Corren en WebKit (el motor de Safari) y en Chromium.

  1. Lo que se quitó no está en ninguna pantalla ni se descarga: Castiga, Remontar, Escaneo, Ciclos, Sesión mezclada, Como en partida,
     «Anotar solo el resultado», los mazos sin datos, «Para más adelante» y el Nivel. Táctica queda con 6 entradas.
  2. Lo que se juntó: Contar sale en Radar, los mates en dos en Mates y Convertir en Finales, con su historial.
  3. El historial de lo quitado sigue guardado y sale en la copia.
  4. Ninguna jugada que pierda menos de 6 puntos cuenta como fallo: se prueban una por una todas las jugadas legales de todos los ejercicios
     y de todas las posiciones de las aperturas contra tools/buenas_2110_datos.json (Stockfish 19). Las que pierden 15 o más sí cuentan.
  5. Una posición puesta a mano también acepta otra jugada buena (la juzga el motor del teléfono).
  6. Con 3 aciertos seguidos una posición de apertura se pregunta sin opciones.
  7. Un repaso corto no cuenta como vuelta completa de la variante.
  8. «Poner una posición» acepta coronar.
  9. Todo lo que se toca mide 44 px o más, ninguna letra baja de 11 px y los rojos se leen en oscuro.
 10. Paso real desde la 2.10.0 con el progreso idéntico.

Solo posiciones de los ejercicios y partidas sintéticas. Uso: python tools/e2e_2110.py [prueba…]   (informe en tools/e2e_2110_report.md)
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chess
import e2e_254 as E, e2e_264 as E4, e2e_291 as E1
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_2110_report.md"); MOTORES = ("webkit", "chromium")
BASE, V0 = "origin/v2.10.0", "2.10.0"
ESTADO = dict(E1.PROGRESO, set=dict(E1.PROGRESO["set"], auto=False))
FUERA = ("Castiga su apertura", "Remontar", "Escaneo", "Ciclos", "Sesión mezclada", "Como en partida", "Anotar solo el resultado", "Para más adelante", "Mates con nombre", "Seguridad del rey", "Finales de torre", "Jugadas candidatas", "Qué cambiar y cuándo", "Planes y estructura", "Visualización")
# un progreso con historial en todo lo que se quita
VIEJO = dict(ESTADO, items={"cas_6b423242": {"n": 2, "ok": 1, "f": 1, "last": 5, "cs": 0}, "rem_b879d0b8": {"n": 1, "ok": 1, "f": 0, "last": 5, "cs": 1}, "esc_x": {"n": 1, "ok": 0, "f": 1, "last": 5, "cs": 0}, "nada_7d31bdec": {"n": 4, "ok": 4, "f": 0, "last": 5, "cs": 4}},
             lines={"italiana": {"runs": 3, "history": [80, 90, 100]}, "londres": {"runs": 2, "history": [70, 100]}}, branches={"ita_main": {"runs": 3, "history": [80, 90, 100]}, "lon_main": {"runs": 2, "history": [70, 100]}},
             cycles={"set": ["a", "b"], "hist": [{"n": 1, "ok": 30, "total": 40, "pct": 75, "ms": 1000, "t": 5}], "target": None},
             games=[{"t": 1764500000000, "src": "manual", "color": "w", "branch": "ita_main", "result": "g", "hung": 1, "mate": False, "mateMissed": 0, "miss": "clavada", "out": 0}])
AVISOS = ("buena", "sirve", "no es mala", "La pregunta es qué te comes")
datos = lambda: json.load(open(os.path.join(REPO, "tools", "buenas_2110_datos.json"), encoding="utf-8"))  # posición -> {jugada: puntos que pierde}
key4 = lambda fen: " ".join(fen.split(" ")[:4])

abre = lambda p, motor, url, estado=ESTADO, **k: E1.abrir(p, motor, url, estado, **k)
RECORRE = """async () => { const out = {}, v = document.getElementById('view'), mira = (n, f) => { f(); document.querySelectorAll('#view details').forEach(d => { d.open = true; }); out[n] = v.innerText; };
  for (const s of ['hoy', 'aperturas', 'tactica', 'finales', 'errores', 'ajustes']) mira(s, () => go(s)); return out; }"""


async def test_quitar(p, R, motor):
    G = "Lo que sobra ya no está · " + motor; srv = E.Server(REPO); pedidos = []
    b, page, errs = await abre(p, motor, srv.url(), VIEJO)
    try:
        t = await page.evaluate(RECORRE); esta = [(s, x) for s in t for x in FUERA if x.lower() in t[s].lower()]
        R.check(G, "ninguna pantalla lo ofrece", not esta, esta)
        d = await page.evaluate("(() => { go('tactica'); return [...document.querySelectorAll('#view [data-deck]')].map(e => e.dataset.deck); })()")
        R.check(G, "Táctica tiene 6 entradas", d == ["segura", "dos", "radar", "motivos", "remates", "defiende"], d)
        R.check(G, "y los golpes de a uno", await page.evaluate("document.querySelectorAll('#view [data-th]').length") >= 5)
        R.check(G, "Ajustes ya no pregunta el nivel, que no cambiaba nada", "Nivel" not in t["ajustes"] and "Tu Elo" not in t["ajustes"], t["ajustes"][:80])
        idx = [f for x in json.load(open(os.path.join(REPO, "data", "indice.json"), encoding="utf-8")) for f in (x.get("archivos") or [x["archivo"]])]
        R.check(G, "la app no descarga esos datos, y los archivos ya no están", not [f for f in idx if f.startswith("mas-adelante") or f in ("castiga.json", "remontar.json", "escaneo.json", "nada.json")] and not any(os.path.exists(os.path.join(REPO, "data", f)) for f in ("mas-adelante", "castiga.json", "remontar.json", "escaneo.json", "nada.json")), idx)
        n = await page.evaluate("['startSession', 'sessionPlan', 'startCycle', 'escaneoItem', 'partidaItems', 'judgeMulti', 'judgeMixed', 'visItems', 'STAGE_DECKS', 'stageOf', 'worstMetric'].filter(x => { try { return typeof eval(x) !== 'undefined'; } catch (e) { return false; } })")
        R.check(G, "tampoco queda su código", not n, n); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_juntar(p, R, motor):
    G = "Lo que se juntó · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        r = await page.evaluate("""() => { const v = k => { S.items = {}; const s = new Set(); for (let i = 0; i < 60; i++) selectItems(DECKS[k].items, DECKS[k].n).forEach(x => s.add(x.id)); return s; }, de = (s, d) => d.filter(i => s.has(i.id)).length;
          const a = v('radar'), m = v('remates'); return { radar: [de(a, DATA.RADAR), de(a, DATA.CONTAR)], mates: [de(m, DATA.MATE1), de(m, DATA.MATE2)] }; }""")
        R.check(G, "Radar trae también las de contar", r["radar"][0] > 20 and r["radar"][1] > 10, r); R.check(G, "Mates trae en una y en dos", r["mates"][0] > 15 and r["mates"][1] >= 4, r)
        await page.evaluate("() => { S.items = {}; DATA.CONTAR.slice(0, 10).forEach((i, k) => logItem(i.id, k > 1, 5000)); go('tactica'); }"); t = await E.text(page, "[data-deck=radar]")
        R.check(G, "lo que ya habías hecho en Contar cuenta en Radar", "80%" in t, t)
        await page.evaluate("go('finales')"); await page.click("[data-deck=convertir]"); R.check(G, "Convertir se abre desde Finales", await page.evaluate("run && run.key === 'convertir' && scr.name === 'drill'"))
        await page.click("#backBtn"); R.check(G, "y al salir vuelves a Finales", await page.evaluate("scr.name === 'finales'")); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_historial(p, R, motor):
    G = "Tu historial · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url(), VIEJO)
    try:
        ve = """() => { const o = JSON.parse(localStorage.getItem('ct2')); return { items: ['cas_6b423242', 'rem_b879d0b8', 'esc_x', 'nada_7d31bdec'].map(k => o.items[k] && o.items[k].n), cyc: o.cycles && o.cycles.hist.length, lin: (o.lines.italiana || {}).runs, br: (o.branches.ita_main || {}).runs, man: o.games.filter(g => g.src === 'manual').length }; }"""
        bien = {"items": [2, 1, 1, 4], "cyc": 1, "lin": 3, "br": 3, "man": 1}
        await page.evaluate("() => { logItem(DATA.SEGURA[0].id, true, 5000); save(); }"); r = await page.evaluate(ve); R.check(G, "lo que hiciste en los mazos quitados sigue guardado", r == bien, r)
        await page.reload(); await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')"); await page.evaluate("save()"); r = await page.evaluate(ve); R.check(G, "también al volver a abrir", r == bien, r)
        r = await page.evaluate("""() => { const out = []; S.txtVer = '2.10.0'; const L = DATA.MOMENTOS.filter(m => m.k === 'err').map(m => ({ id: 'mo:' + m.id, mo: m.id, fen: m.fen, orient: m.color, played: m.played, san: m.best, alts: Object.keys(m.m).filter(u => m.m[u][0] < 2).map(u => sanFromUci(m.fen, u)), box: 1, due: 5 })), antes = S.cards;
          S.cards = L; rewriteCards(); for (const c of S.cards) { const T = MO[c.mo].m; for (const x of c.alts) { const m = new Chess(c.fen).move(x), k = T[m.from + m.to] || T[m.from + m.to + 'q']; if (!k || k[0]) out.push([c.mo, x]); } } const n = S.cards.length, ig = S.cards.every(c => c.box === 1 && c.due === 5); S.cards = antes; return { n, out, ig }; }""")
        R.check(G, "en tus %d errores, las jugadas que se aceptan son solo las buenas de la tabla nueva, sin tocar aciertos ni fechas" % r["n"], r["n"] >= 30 and not r["out"] and r["ig"], (len(r["out"]), r["out"][:4]))
        await page.evaluate("saveCopy()"); c = json.loads(await page.evaluate("window.__compartido[0]")); R.check(G, "y sale en la copia", c["items"]["cas_6b423242"]["n"] == 2 and c["cycles"]["hist"] and c["lines"]["italiana"]["runs"] == 3)
        await page.evaluate("() => { go('errores'); document.querySelectorAll('#view details').forEach(d => { d.open = true; }); }"); t = await page.evaluate("document.getElementById('view').innerText"); R.check(G, "la partida que anotaste a mano sigue en la lista", "anotada a mano" in t, t[-200:]); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


# Prueba una por una las jugadas legales de una pregunta. Devuelve por jugada: si gastó intento, si quedó respondida, si quedó como fallo y el texto
JUECES = """() => { window.__juzga = (key, it, step, fen, us) => us.map(u => { run = null; startDeck(key, { items: [it] }); const R = run; R.cons = false; if (step || fen !== it.fen) { R.step = step; R.ch = new Chess(fen); Board.set(fen, it.orient); drillStep(); }
    const st = curStep(), f = u.slice(0, 2), t = u.slice(2, 4); (st.kind === 'take' ? judgeTake : judgeMove)(f, t); const x = { u, at: R.attempts, an: R.answered, ok: R.itemClean, t: document.getElementById('panel').textContent };
    if (!R.answered) { judgeOtra(u); x.ver = !!document.getElementById('verResp'); } clearTimeout(R.timer); return x; });
  window.judgeOtra = u => { const st = curStep(); (st.kind === 'take' ? judgeTake : judgeMove)(u.slice(0, 2), u.slice(2, 4)); };
  // todas las preguntas donde hay que mover, con su posición
  window.__preguntas = () => { const out = []; const pon = (key, it, step, fen) => out.push({ key, id: it.id, step, fen });
    for (const k of ['defiende', 'motivos', 'remates', 'conceptos', 'radar']) for (const it of DECKS[k].items) it.steps.forEach((st, s) => { if (st.kind === 'move' || st.kind === 'take') pon(k, it, s, it.fen); });
    for (const it of PLAN_ITEMS) { const k = it.plan, ch = new Chess(it.fen); it.steps.forEach((st, s) => { (st.frames || []).forEach(f => { if (f.mv) ch.move(f.mv.san); }); if (st.kind === 'move') pon('plan_' + k, it, s, ch.fen()); const s0 = (st.sols || [])[0]; if (s0) { ch.move(s0.san); if (st.opp) ch.move(st.opp.san); } }); }
    return out; }; }"""


# aquí hay algo mucho mejor que defenderse (te llevas la dama, una torre o das mate): las demás buenas no son fallo, pero se pide esa
PIDE_MAS = {"def_fa1acee4", "def_3fb8badd", "def_19e6da86"}


async def test_buenas(p, R, motor):
    G = "Las buenas nunca son fallo · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url()); D = datos()
    try:
        motor_tel = []
        async def corta(r): motor_tel.append(r.request.url); await r.abort()
        await page.route("**/sf/**", corta)  # sin el motor del teléfono
        await page.evaluate(JUECES); Q = await page.evaluate("__preguntas()"); por = {}; faltan = []; mal = []; malas = []; textos = []
        for q in Q:
            bd = chess.Board(q["fen"]); L = D.get(key4(bd.fen())); us = [m.uci() for m in bd.legal_moves if not m.promotion or m.promotion == chess.QUEEN]
            if L is None: faltan.append((q["key"], q["id"], q["step"])); continue
            key = "plan" if q["key"].startswith("plan_") else q["key"]; c = por.setdefault(key, [0, 0, 0])
            for x in await page.evaluate("([q, us]) => __juzga(q.key, (/^plan_/.test(q.key) ? PLAN_ITEMS : DECKS[q.key].items).find(i => i.id === q.id), q.step, q.fen, us)", [q, us]):
                loss = L.get(x["u"], 99); c[0] += 1
                if loss < 6:
                    c[1] += 1; toma = "La pregunta es qué te comes" in x["t"]  # en Radar se pide comer: mover otra cosa solo avisa
                    if x["at"] or (x["an"] and not x["ok"]): mal.append((q["key"], q["id"], q["step"], x["u"], loss, x["t"][-110:]))
                    if key == "defiende" and q["id"] not in PIDE_MAS and not (x["an"] and x["ok"]): mal.append((q["key"], q["id"], x["u"], loss, "no la da por buena"))
                    if (key != "defiende" or q["id"] in PIDE_MAS) and not x["an"]:
                        textos.append((key, x["t"]))
                        if not toma and not x["ver"]: mal.append((q["key"], q["id"], x["u"], "sin salida tras dos buenas"))
                elif loss >= 15 and key != "radar":
                    c[2] += 1
                    if not x["at"]: malas.append((q["key"], q["id"], q["step"], x["u"], loss, x["t"][-110:]))
        R.check(G, "todas las posiciones donde se pide mover están analizadas", not faltan, faltan[:5])
        R.check(G, "ninguna jugada que pierde menos de 6 cuenta como fallo %s" % {k: "%d de %d" % (v[1], v[0]) for k, v in por.items()}, not mal, (len(mal), mal[:4]))
        R.check(G, "todo eso se juzgó sin pedir el motor del teléfono", not motor_tel, motor_tel[:2])
        R.check(G, "las que pierden 15 o más sí cuentan", not malas and sum(v[2] for v in por.values()) > 300, (len(malas), malas[:4]))
        R.check(G, "el aviso dice que es buena y qué buscar", textos and all(any(x in t for x in AVISOS) for _, t in textos), [x for x in textos if not any(y in x[1] for y in AVISOS)][:3])
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_aviso(p, R, motor):
    """Con toques de verdad: una buena que no es la del ejercicio, la salida y la respuesta."""
    G = "Otra jugada buena · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        await page.evaluate("() => { startDeck('defiende', { items: [DATA.DEFEND.find(i => i.id === 'def_6fd919ba')] }); }"); await E.play(page, "d5", "e5"); t = await E.text(page, "#panel")
        R.check(G, "Defiende: Qe5+ (pierde 3,5) ahora es correcta", "Correcto" in t and "good" in await page.evaluate("document.getElementById('panel').className"), t[:160])
        await page.evaluate("() => { const it = PLAN_ITEMS.find(i => i.id === 'pl_l_qh5'); startDeck('plan_londres', { items: [it] }); }"); await E.play(page, "d1", "e2"); t = await E.text(page, "#panel")
        R.check(G, "Plan de juego: Qe2 «es buena, pero busca la del plan», sin gastar intento", "es buena, pero busca la del plan" in t and await page.evaluate("run.attempts === 0 && !run.answered"), t[-160:])
        a = await page.evaluate("!!document.getElementById('verResp')"); await E.play(page, "c3", "c4"); b2 = await page.evaluate("!!document.getElementById('verResp')")
        R.check(G, "después de dos buenas aparece «Ver la respuesta»", not a and b2, (a, b2)); await page.click("#verResp"); await page.wait_for_timeout(300); t = await E.text(page, "#panel")
        R.check(G, "y muestra la del plan", "h5" in t and await page.evaluate("run.answered"), t[:140])
        await page.evaluate("() => { const it = DATA.MATE1[0]; startDeck('remates', { items: [it] }); }"); d = datos(); it = await page.evaluate("({ fen: curItem().fen, sols: curStep().sols.map(s => s.from + s.to) })")
        otra = next((u for u, x in d[key4(it["fen"])].items() if x < 6 and u[:4] not in it["sols"]), None)
        if otra: await E.play(page, otra[:2], otra[2:4]); t = await E.text(page, "#panel"); R.check(G, "Mates: ganar de otra forma no cuenta como fallo y pide el mate", "aquí hay mate" in t and await page.evaluate("run.attempts === 0"), t[-120:])
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_aperturas(p, R, motor):
    G = "Aperturas · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url()); D = datos()
    try:
        r = await page.evaluate("""D => { const mal = [], malas = [], falta = [], delata = [], opc = []; let n = 0, buenas = 0; const k4 = f => f.split(' ').slice(0, 4).join(' ');
          for (const op of DATA.REP) for (const br of op.branches) { const ch = new Chess(); br.moves.forEach((mv, i) => { if (mv.isUser) { const fen = ch.fen(), L = D[k4(fen)]; if (!L) { falta.push(br.id + ':' + i); } else {
              (mv.wrongs || []).forEach(w => { const m = new Chess(fen).move(w.n), u = m && m.from + m.to + (m.promotion || ''); if (u && L[u] < 6) opc.push([br.id, i, w.n, L[u]]); });
              startLine(op.key, { branch: br, mode: 'tablero' }); clearTimeout(line.timer);
              for (const m of new Chess(fen).moves({ verbose: true })) { if (m.promotion && m.promotion !== 'q') continue; const u = m.from + m.to + (m.promotion || ''), loss = u in L ? L[u] : 99; if (loss >= 6 && loss < 15 && !(mv.wrongs || []).some(w => w.n === m.san)) continue;
                line.ch = new Chess(fen); line.idx = i; line.rival = null; line.answered = false; line.misses = []; line.relearn = []; const k = repKey(line.my, GA.key4(fen)); S.rep[k] = { box: 2, due: 0, n: 2, ok: 2, f: 0, slow: 0, last: 1 }; lineAsk(mv, false); const Q = line.q; lineJudge(m.from, m.to, null); clearTimeout(line.timer); n++; const t = document.getElementById('panel').textContent;
                if (loss < 6) { buenas++; if (Q.noted || line.misses.length || S.rep[k].box < 2) mal.push([br.id, i, m.san, loss, t.slice(-90)]); else if (m.san !== mv.n && (new RegExp('(^|[^A-Za-z0-9-])' + mv.n.replace(/[+#=]/g, '.') + '([^A-Za-z0-9-]|$)').test(document.getElementById('fb').textContent) || /enroca/.test(document.getElementById('fb').textContent) && /^O-O/.test(mv.n))) delata.push([br.id, i, m.san, t.slice(-120)]); }
                else if (m.san !== mv.n && !(mv.alt || []).some(a => a.n === m.san) && !Q.noted) malas.push([br.id, i, m.san, loss]); } } }
            ch.move(mv.n); }); } line = null; return { n, buenas, mal: mal.slice(0, 6), nmal: mal.length, malas: malas.slice(0, 6), falta: falta.slice(0, 6), delata: delata.slice(0, 4), opc: opc.slice(0, 8), nopc: opc.length }; }""", D)
        R.check(G, "todas las posiciones están analizadas", not r["falta"], r["falta"])
        R.check(G, "ninguna de las %d jugadas que pierden menos de 6 cuenta como fallo (%d probadas)" % (r["buenas"], r["n"]), not r["nmal"], (r["nmal"], r["mal"]))
        R.check(G, "las que pierden 15 o más sí, y las opciones malas también", not r["malas"], r["malas"]); R.check(G, "el aviso no dice cuál era la tuya", not r["delata"], r["delata"])
        R.check(G, "ninguna opción «mala» de las que se muestran pierde menos de 6", not r["nopc"], (r["nopc"], r["opc"]))
        # a mano, en una página nueva (la espera de Playwright se queda pegada en WebKit después de un minuto de cuentas seguidas): una buena que no es la tuya, y después la tuya
        R.check(G, "sin errores en el recorrido", not errs, errs[:3]); await b.close(); b, page, errs = await abre(p, motor, srv.url())
        await page.evaluate("() => { const op = ALL_LINES.londres; S.rep = {}; startLine('londres', { branch: op.branches[0], mode: 'tablero' }); }"); await E.wait_q(page)
        u = await page.evaluate("(() => { const alt = (line.q.mv.alt || []).map(a => a.n), ch = new Chess(); return DATA.BUENAS[GA.key4(ch.fen())].split('/')[0].split(' ').find(u => { const m = new Chess().move(uciMv(u)); return m.san !== line.q.mv.n && !alt.includes(m.san); }); })()")
        await E.play(page, u[:2], u[2:4]); t = await E.text(page, "#fb"); x = await page.evaluate("({ m: line.misses.length, at: line.attempts, k: line.q.k })")
        R.check(G, "una buena que no es la tuya: «no es mala, pero no es la de tu repertorio», sin fallo", "no es mala, pero no es la de tu repertorio" in t and "d4" not in t and x["m"] == 0 and x["at"] == 0, (u, t, x))
        await E.play(page, "e2", "e4"); t = await E.text(page, "#fb"); x = await page.evaluate("({ m: line.misses.length, at: line.attempts, k: line.q.k })")
        R.check(G, "1.e4 en el Londres: dice que es excelente, no cuenta y no dice cuál es la tuya", "excelente" in t and "Busca la tuya" in t and "d4" not in t and x["m"] == 0 and x["at"] == 0, (t, x))
        await E.play(page, "d2", "d4"); await page.wait_for_timeout(100); s = await page.evaluate("k => ({ box: S.rep[k].box, ok: S.rep[k].ok, f: S.rep[k].f, l: line.ok })", x["k"])
        R.check(G, "después juegas la tuya: cuenta como acierto, pero el repaso no la aleja más", s == {"box": 0, "ok": 1, "f": 0, "l": 1}, s)
        await page.evaluate("() => { line = null; startLine('londres', { branch: ALL_LINES.londres.branches[0], mode: 'examen' }); }"); await E.wait_q(page); await E.play(page, "e2", "e4"); t = await E.text(page, "#panel"); x = await page.evaluate("({ m: line.misses.length, ok: line.ok })")
        R.check(G, "en Examen tampoco cuenta como fallo: muestra la tuya y sigue", x == {"m": 0, "ok": 1} and "d4" in t and "no cuenta como fallo" in t.lower(), (x, t[:160])); await E.wait_q(page, 2); R.check(G, "y la partida sigue con la tuya", await page.evaluate("line.ch.history()[0]") == "d4")
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_opciones(p, R, motor):
    G = "Sin opciones desde 3 aciertos · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url(), dict(ESTADO, set=dict(ESTADO["set"], mode="guiado"), rep={}))
    try:
        abre_ = "box => { line = null; const op = ALL_LINES.londres, k = repKey('w', GA.key4(new Chess().fen())); S.rep[k] = { box, due: 0, n: 5, ok: 5, f: 0, slow: 0, last: 1 }; startLine('londres', { branch: op.branches[0] }); }"
        for box, hay in ((0, True), (2, True), (3, False), (5, False)):
            await page.evaluate(abre_, box); await E.wait_q(page); n = await page.evaluate("document.querySelectorAll('#opts .opt').length"); t = await E.text(page, "#panel")
            R.check(G, "con %d aciertos seguidos %s" % (box, "salen las 3 opciones" if hay else "se juega en el tablero, y lo dice"), (n == 3 and "sin opciones" not in t) if hay else (n == 0 and "sin opciones" in t), (n, t[-120:]))
        await E.play(page, "a2", "a4"); await E.play(page, "d2", "d4"); await page.wait_for_timeout(100)
        await page.evaluate(abre_, 3); await E.wait_q(page); await page.evaluate("() => { line.idx = 0; lineNote('h4'); line.rq = { list: [0], i: 0 }; lineAsk(line.br.moves[0], true); }"); n = await page.evaluate("document.querySelectorAll('#opts .opt').length"); R.check(G, "si la fallas, vuelven las opciones", n == 3, n)
        R.check(G, "la pista sigue ahí", await page.evaluate("() => { line = null; S.rep = {}; startLine('londres', { branch: ALL_LINES.londres.branches[0] }); return true; }")); await E.wait_q(page); R.check(G, "hay botón de pista", await page.evaluate("!!document.getElementById('hintBtn')")); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_repaso(p, R, motor):
    G = "Repaso corto · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        r = await page.evaluate("""() => { const op = ALL_LINES.londres, br = op.branches[0], foto = () => JSON.stringify([S.lines.londres, S.branches[br.id]]), a = foto(); let fin = null;
          startLine('londres', { branch: br, review: new Set([0]), mode: 'tablero', onDone: x => { fin = x; } }); line.ok = 1; lineFinish(); const b = foto(), dia = S.days[dayKey()].n; startLine('londres', { branch: br, mode: 'tablero' }); line.ok = line.total; lineFinish(); const c = JSON.parse(foto()); return { igual: a === b, fin, dia, runs: c.map(x => x.runs), h: c.map(x => x.history.slice(-1)[0]) }; }""")
        R.check(G, "repasar 1 jugada no suma una vuelta ni un 100 % a la variante", r["igual"] is True, r); R.check(G, "pero sí cuenta como práctica del día", r["dia"] == 1 and r["fin"] == {"pct": 100, "ok": 1, "total": 1}, r)
        R.check(G, "la variante completa sí suma", r["runs"] == [3, 3] and r["h"] == [100, 100], r); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_corona(p, R, motor):
    G = "Poner una posición · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        await page.evaluate("startCompose()"); await page.fill("#fen", "8/4P1k1/8/8/8/8/6K1/8 w - - 0 1"); await page.click("#useFen"); await page.wait_for_timeout(100); await E.play(page, "e7", "e8"); t = await E.text(page, "#panel")
        R.check(G, "coronar guarda dama, no caballo", "e8=Q" in t, t); await page.click("#next"); await page.click("#saveCard"); await page.wait_for_function("S.cards.some(c => !c.src && c.eng)", timeout=60000)
        c = await page.evaluate("(() => { const c = S.cards.find(c => !c.src); return { san: c.san, f: c.from, t: c.to, id: c.id }; })()"); R.check(G, "queda guardada y comprobada por el motor", c["san"] == "e8=Q" and c["f"] == "e7", c)
        # otra jugada igual de buena en una posición puesta a mano. Si la posición está en la lista de buenas, sin motor; si no, la juzga el motor del teléfono
        await page.evaluate("""() => { const c = (id, fen, from, to, san) => ({ id, fen, orient: 'w', from, to, san, cat: 'plan', note: '', box: 0, due: 0, created: 1, eng: 1, alts: [] });
          S.cards.push(c('lista', 'r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3', 'f1', 'b5', 'Bb5'), c('mano', '8/8/8/4k3/8/8/8/K6Q w - - 0 1', 'h1', 'e1', 'Qe1+'));
          window.__abre = id => { run = null; startDeck('errores', { deck: { title: 'x' }, items: [cardItem(S.cards.find(c => c.id === id))] }); }; window.__ef = evalFen; evalFen = async () => { throw new Error('x'); }; __abre('lista'); }""")
        lista = await page.evaluate("[valeDe(curItem().fen, new Chess(curItem().fen).move('Nc3')), valeDe('8/8/8/4k3/8/8/8/K6Q w - - 0 1', new Chess('8/8/8/4k3/8/8/8/K6Q w - - 0 1').move('Kb2'))]")
        await E.play(page, "b1", "c3"); await page.wait_for_function("run && (run.answered || run.attempts)", timeout=5000); t = await E.text(page, "#panel")
        R.check(G, "otra buena que está en la lista vale sin usar el motor", lista == [2, 0] and await page.evaluate("run.answered && run.itemClean") and "también" in t, (lista, t[:160]))
        await page.evaluate("__abre('mano')"); await E.play(page, "a1", "b2"); await page.wait_for_timeout(500); t = await E.text(page, "#panel")
        R.check(G, "si no está en la lista y el motor no responde, lo dice y no cuenta", "no cuenta" in t and await page.evaluate("run.attempts === 0 && !run.answered"), t[-140:])
        await page.evaluate("() => { evalFen = window.__ef; __abre('mano'); }"); await E.play(page, "a1", "b2"); await page.wait_for_function("run && (run.answered || run.attempts || run.casi)", timeout=60000); t = await E.text(page, "#panel")
        R.check(G, "con el motor, otra jugada que gana igual también vale", await page.evaluate("run.answered && run.itemClean") and "también" in t, t[:160])
        await page.evaluate("__abre('mano')"); await E.play(page, "h1", "e4"); await page.wait_for_function("run && (run.answered || run.attempts || run.casi)", timeout=60000)
        R.check(G, "una que regala la dama no", await page.evaluate("run.attempts === 1 && !run.answered"), await E.text(page, "#panel")); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_tablas(p, R, motor):
    """Tus posiciones y Dos preguntas: el veredicto guardado de cada jugada coincide con Stockfish 19."""
    if motor == "webkit": return
    G = "Tus posiciones"; D = datos(); mal = []; n = 0
    for f in ("momentos.json", "amenazas.json"):
        for m in json.load(open(os.path.join(REPO, "data", f), encoding="utf-8")):
            L = D.get(key4(m["fen"]))
            if L is None: mal.append((m["id"], "sin analizar")); continue
            for u, v in m["m"].items():
                loss = L.get(u, L.get(u + "q", 99)); n += 1
                if v[0] == 2 and loss < 6: mal.append((m["id"], u, "falla", loss))
                if v[0] == 0 and loss >= 8: mal.append((m["id"], u, "buena", loss))
            for u in m.get("ok") or []:
                if L.get(u, 99) >= 6: mal.append((m["id"], u, "en ok", L.get(u, 99)))
    R.check(G, "ninguna jugada que pierde menos de 6 está como fallo, y ninguna que pierde 8 o más como buena (%d veredictos)" % n, not mal, (len(mal), mal[:6]))


MIDE = """() => { const out = { toque: [], letra: [] }, ve = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' ? r : null; };
  document.querySelectorAll('button, a[href], summary, select, input:not([type=hidden]), textarea').forEach(e => { if (e.closest('#board') || e.closest('.mini')) return; const r = ve(e); if (r && (r.height < 43.5 || r.width < 43.5)) out.toque.push([(e.id || e.className || e.tagName) + '', e.textContent.trim().slice(0, 24), Math.round(r.width), Math.round(r.height)]); });
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let x; while ((x = w.nextNode())) { if (!x.textContent.trim()) continue; const p = x.parentElement; if (!ve(p) || p.closest('script, style')) continue; const f = parseFloat(getComputedStyle(p).fontSize); if (f < 10.95) out.letra.push([p.className + '', x.textContent.trim().slice(0, 16), f]); } return out; }"""
PANTALLAS = {
    "Hoy": "go('hoy')", "Aperturas": "go('aperturas')", "Ficha": "go('linecard', { key: 'londres' })", "Ficha Escandinava": "go('linecard', { key: 'escandinava' })", "Táctica": "go('tactica')", "Finales": "go('finales')", "Partidas": "go('errores')", "Cómo vas": "go('vas')", "Ajustes": "go('ajustes')", "Una partida": "go('partidadet', { gi: S.games.length - 1 })", "Plan": "go('plan', { k: 'londres' })", "Lecciones": "go('lecciones')",
    "Segura": "startDeck('segura', { items: [DATA.SEGURA.find(i => !i.safe)] }); judgeSafe(true)", "Radar": "startDeck('radar', { items: [DATA.RADAR[0]] }); { const st = curStep(); judgeSquare(st.answer); }", "Momento": "startMoments({ n: 3 })", "Dos preguntas": "startDos()", "Apertura con opciones": "S.rep = {}; startLine('londres', { branch: ALL_LINES.londres.branches[0], mode: 'guiado' })",
    "Castigo": "S.rep = {}; startLine('londres', { branch: ALL_LINES.londres.branches[0], mode: 'guiado' }); lineJudge(null, null, line.br.moves[0].wrongs[0].n)",
    "Paso a paso": "startDeck('segura', { items: [DATA.SEGURA.find(i => !i.safe)] }); judgeSafe(true); document.getElementById('seeNext').click()", "Explicación corta": "startDeck('segura', { items: [DATA.SEGURA.find(i => i.safe)] }); judgeSafe(true)",
    "Otra buena": "startDeck('plan_londres', { items: [PLAN_ITEMS.find(i => i.id === 'pl_l_qh5')] }); otraBuena('d1', 'e2', 'x'); otraBuena('d1', 'e2', 'x')", "Tarjeta a mano": "S.cards.push({ id: 'm', fen: 'r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3', orient: 'w', from: 'f1', to: 'b5', san: 'Bb5', cat: 'plan', note: '', box: 0, due: 0, created: 1, eng: 1, alts: [] }); startDeck('errores', { deck: { title: 'x' }, items: [cardItem(S.cards.find(c => c.id === 'm'))] }); judgeMove('f1', 'b5')",
    "Elegir la jugada": "startCompose(); comp.pgnMoves = (() => { const c = new Chess(); ['e4', 'e5', 'Nf3', 'Nc6'].forEach(m => c.move(m)); return c.history({ verbose: true }); })(); comp.stage = 'pick'; render()",
    "Rey y peón": "startKpk()", "Mate con dama": "startEndgame('kq')", "Poner una posición": "startCompose()", "Resultado": "scr = { name: 'deckdone', r: { key: 'segura', title: 'x', ok: 3, total: 4, time: 9000, misses: [{ it: DATA.SEGURA[0], why: 'x' }] } }; render()"}


async def test_tamano(p, R, motor):
    G = "Tamaños y colores · " + motor; srv = E.Server(REPO); chicos = {}; letras = {}
    try:
        for ancho in (375, 430):
            b, page, errs = await abre(p, motor, srv.url(), dict(ESTADO, lessons=[{"t": 1, "text": "miro sus jaques"}]), tam=(ancho, 812))
            for n, js in PANTALLAS.items():
                await page.evaluate("() => { run = null; line = null; endg = null; comp = null; %s; document.querySelectorAll('#view details').forEach(d => { d.open = true; }); }" % js); await page.wait_for_timeout(450 if "startLine" in js else 60)
                m = await page.evaluate(MIDE)
                for x in m["toque"]: chicos.setdefault("%s %s" % (n, x[0]), (x[1], x[2], x[3]))
                for x in m["letra"]: letras.setdefault("%s %s" % (n, x[0]), (x[1], x[2]))
            await page.evaluate("() => { run = null; line = null; go('hoy'); }"); over = await page.evaluate("document.documentElement.scrollWidth > innerWidth"); R.check(G, "a %d px no se desborda" % ancho, not over); await b.close()
        R.check(G, "todo lo que se toca mide 44 px o más", not chicos, (len(chicos), dict(list(chicos.items())[:14]))); R.check(G, "ninguna letra baja de 11 px", not letras, (len(letras), dict(list(letras.items())[:14])))
        b, page, errs = await abre(p, motor, srv.url(), ESTADO, oscuro=True)
        await page.evaluate("() => { go('ajustes'); document.querySelectorAll('details').forEach(d => { d.open = true; }); }")
        c = await page.evaluate("""() => ['.badge', '#reset'].map(s => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return [s, c.color, c.backgroundColor]; })""")
        num = lambda t: [int(float(x)) for x in t[t.index("(") + 1:-1].split(",")[:3]]; K = {x[0]: round(E.contrast(num(x[1]), num(x[2])), 1) for x in c if x}
        R.check(G, "en oscuro, el globo rojo y «Borrar todo el progreso» se leen (4,5 o más)", len(K) == 2 and all(v >= 4.5 for v in K.values()), K); await b.close()
    finally: srv.close()


async def test_upgrade(p, R, motor):
    if motor == "webkit": return
    await E4.test_upgrade(p, R, BASE, V0)


TODAS = (test_quitar, test_juntar, test_historial, test_buenas, test_aviso, test_aperturas, test_opciones, test_repaso, test_corona, test_tablas, test_tamano, test_upgrade)
async def main():
    R = E.Results(); quiero = sys.argv[1:]; fns = [f for f in TODAS if not quiero or f.__name__[5:] in quiero]
    async with async_playwright() as p:
        for fn in fns:
            for motor in ((os.environ["MOTOR"],) if os.environ.get("MOTOR") else MOTORES):
                try: await fn(p, R, motor)
                except Exception as ex: R.check(fn.__name__ + " · " + motor, "la prueba terminó sin excepción", False, repr(ex)[:400])
    if quiero: print("OK" if not R.fails else "FALLAS: %d" % R.fails); sys.exit(1 if R.fails else 0)
    E4.write_report(R, REPORT, "Pruebas v2.11.0 (quitar lo que sobra y aceptar las jugadas buenas)", nav="WebKit y Chromium con perfil de iPhone")

if __name__ == "__main__":
    asyncio.run(main())
