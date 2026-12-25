#!/usr/bin/env python3
"""
Pruebas v2.10.0: Hoy con una sola tarea, y lo fallado vuelve. Corren en WebKit (el motor de Safari) y en Chromium.

  1. Hoy: un solo botón principal y pocas palabras. Sin ¿Es segura?, sin casillas y sin "Practicarlo".
  2. La tarea: posiciones de tus partidas (errores, una tranquila y una de Dos preguntas), unas 5. Si la cierras a la mitad, sigue donde quedó.
     Una partida nueva entra sola y queda revisada al terminar.
  3. Al terminar: el resultado y a jugar. Ningún otro ejercicio. Con dos derrotas seguidas hoy, no manda a jugar.
  4. Lo fallado se repite al final de la misma ronda, sin nota, y vuelve al día siguiente (simulación de 400 rondas por mazo y de 120 días de tareas).
  5. Dos aciertos en días distintos resuelven una posición; el primero la aleja 3 días.
  6. El plan avanza por días hechos y la racha cuenta solo la tarea. Aperturas: máximo 8 jugadas y 2 días por semana.
  7. Con menos de 10 respuestas no hay porcentajes: dice cuántas llevas.
  8. Paso real desde la 2.9.2 con el progreso idéntico.

Solo partidas sintéticas. Uso: python tools/e2e_2100.py [prueba…]   (informe en tools/e2e_2100_report.md)
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E, e2e_264 as E4, e2e_291 as E1
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_2100_report.md"); MOTORES = ("webkit", "chromium")
BASE, V0 = "origin/v2.9.2", "2.9.2"
ESTADO = dict(E1.PROGRESO, set=dict(E1.PROGRESO["set"], auto=False))

# El reloj se puede adelantar por días sin tocar el del equipo. __dia(n): n días después de hoy, a mediodía
RELOJ = """(() => { const R = Date; window.__off = 0;
  const D = function (...a) { return new.target ? (a.length ? new R(...a) : new R(R.now() + window.__off)) : new R(R.now() + window.__off).toString(); };
  D.now = () => R.now() + window.__off; D.UTC = R.UTC; D.parse = R.parse; D.prototype = R.prototype; window.Date = D;
  window.__dia = n => { const t = new R(R.now()); t.setHours(12, 0, 0, 0); window.__off = t.getTime() + n * 864e5 - R.now(); }; window.__dia(0); })();"""
# Una partida nueva de mentira con sus posiciones: 3 errores (copiados de los verificados), 1 tranquila y 1 con amenaza
PARTIDA = """(id, errores) => { const t = Date.now() - 3600e3, src = (DATA.MOMENTOS || []).filter(m => m.k === 'err').slice(5, 5 + errores);
  S.games.push({ id, src: 'chesscom', t, color: 'w', result: 'p', opponent: 'Rival', hasAnalysis: true, graves: src.map(m => ({ ply: m.ply, tipo: m.tipo, loss: m.loss })), n: 30, castle: 8, eventIds: src.map(m => 'mo:' + id + ':' + m.ply), branchIds: [], sans: ['d4', 'd5'], out: 0 });
  src.forEach(m => { const b = new Chess(m.fen).move(m.best); S.cards.push({ id: 'mo:' + id + ':' + m.ply, src: 'imp', rule: 'M', tipo: m.tipo, gameId: id, ply: m.ply, mn: mnOf(m.ply), fen: m.fen, orient: m.color, played: m.played, cat: 'tactica', last: m.last, secs: 9, loss: m.loss, from: b.from, to: b.to, san: m.best, alts: [], que: m.que, por: m.por, sen: m.sen, line: m.line, pun: m.pun, m: m.m, ev: [0, -400], note: m.que, eng: 1, box: 0, due: Date.now(), created: t }); });
  const ok = DATA.MOMENTOS.find(m => m.k === 'ok'), am = DATA.AMENAZAS.find(m => m.amz); S.norm.push(Object.assign({}, ok, { id: id + ':21', g: id })); S.amz.push(Object.assign({}, am, { id: id + ':25', g: id })); save(); }"""
# Responde la pregunta que está en pantalla con la función de verdad, bien o mal
RESPONDE = """bien => { const it = curItem(), st = curStep(), m = it.mom;
  if (st.kind === 'suya') { if (bien) { if (m.amz) judgeSuya(m.amz.slice(0, 2), m.amz.slice(2, 4)); else judgeSuya(null); } else if (m.amz) { judgeSuya(null); judgeSuya(null); } else { const q = new Chess(otherTurn(it.fen)).moves({ verbose: true }).find(x => !m.th[x.from + x.to]); judgeSuya(q.from, q.to); } return; }
  if (st.kind === 'safe') { judgeSafe(bien === !!it.safe); return bien && !it.safe ? it.accept[0] : null; }  /* si regala algo, después hay que señalar la pieza */
  const u = bien ? uciOf(new Chess(it.fen).move(bestOf(it))) : m.m ? Object.keys(m.m).find(k => m.m[k][0] === 2) : uciOf(new Chess(it.fen).move(it.card.played)); judgeMomento(u.slice(0, 2), u.slice(2, 4)); }"""
VISTA = "() => run ? { id: curItem().id, rep: !!run.rep, step: run.step, pasos: curSteps().length, h: document.querySelector('#hdr h1').textContent, m: (document.getElementById('hdrMeta') || {}).textContent, n: run.items.length } : null"
PALABRAS = "document.getElementById('view').innerText.trim().split(/\\s+/).length"
PRINCIPALES = "[...document.querySelectorAll('#view .act:not(.sec)')].filter(e => e.offsetHeight).map(e => e.textContent.trim())"


async def ronda(page, falla, hasta=None, alt=False):
    """Juega la ronda entera. falla(vista) dice si la primera vez se responde mal; las repeticiones se responden bien (o mal, con alt)."""
    vistas = []
    while True:
        v = await page.evaluate(VISTA)
        if v is None or (hasta is not None and len([x for x in vistas if x["step"] == 0]) >= hasta and v["step"] == 0): return vistas
        mal = (alt if v["rep"] else falla(v)) and v["step"] == 0
        sq = await page.evaluate("(%s)(%s)" % (RESPONDE, "false" if mal else "true"))
        if sq: await E.tap_sq(page, sq)
        await page.wait_for_function("run && run.answered && !run.judging", timeout=15000); await page.wait_for_timeout(40)
        v["panel"] = await E.text(page, "#panel"); v["sig"] = await E.text(page, "#next"); vistas.append(v)
        pos = await page.evaluate("[run.pos, run.step]"); await page.evaluate("advance()")
        await page.wait_for_function("([p, s]) => !run || run.pos !== p || run.step !== s", arg=pos, timeout=8000); await page.wait_for_timeout(30)


async def abre(p, motor, url, estado=ESTADO, **k): return await E1.abrir(p, motor, url, estado, extra=RELOJ, **k)


async def test_hoy(p, R, motor):
    G = "Hoy · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        t = await E.text(page, "#view"); pr = await page.evaluate(PRINCIPALES); w = await page.evaluate(PALABRAS)
        R.check(G, "hay un solo botón principal", pr == ["Empezar"], pr)
        R.check(G, "tiene 40 palabras o menos", w <= 40, w)
        R.check(G, "no pide otras cosas: ni ¿Es segura?, ni casillas, ni «Practicarlo», ni otra ronda", not any(x in t for x in ("segura", "Practicarlo", "Radar", "Otra ronda", "Revisar la partida")) and await page.evaluate("!document.querySelector('#view input')"), t[:200])
        R.check(G, "dice qué es, cuántas y cuánto dura", "tus partidas" in t and "5 posiciones" in t and "8 minutos" in t, t[:160])
        R.check(G, "el foco de la semana sigue a la vista y lleva a Cómo vas", await page.evaluate("(() => { const f = document.querySelector('#view .regla'); return !!f && f.hasAttribute('data-vas'); })()"))
        await page.evaluate("go('tactica')"); t = await E.text(page, "#view")
        R.check(G, "¿Es segura? sigue en Táctica", "¿Es segura?" in t and await page.evaluate("(() => { document.querySelector('[data-deck=segura]').click(); return run.key === 'segura' && run.items.length; })()") == 6)
        await page.evaluate("() => { run = null; go('hoy'); (%s)('cc777', 3); render(); }" % PARTIDA); t = await E.text(page, "#view"); w = await page.evaluate(PALABRAS)
        R.check(G, "con una partida nueva: lo dice y sigue habiendo un solo botón", "Llegó tu partida" in t and "Perdiste contra Rival" in t and await page.evaluate(PRINCIPALES) == ["Empezar"] and w <= 40, (w, t[:160]))
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_tarea(p, R, motor):
    G = "La tarea · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        await page.click("#tareaGo"); ids = await page.evaluate("run.items.map(i => i.id)"); c = lambda x: len([i for i in ids if i.startswith(x)])
        R.check(G, "5 posiciones de tus partidas: errores, una tranquila y una de Dos preguntas", len(ids) == 5 and c("card:") == 3 and c("no:") == 1 and c("am:") == 1, ids)
        R.check(G, "no avisa cuál es un error", "error" not in (await E.text(page, "#view")).lower())
        # se cierra la app a la mitad: sigue donde quedó
        v = await ronda(page, lambda x: False, hasta=2); hechas = {x["id"] for x in v}
        await page.reload(); await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')"); await page.wait_for_timeout(150); t = await E.text(page, "#view")
        R.check(G, "si cierras a la mitad, dice cuántas te quedan", "Te quedan 3 de 5" in t and await page.evaluate(PRINCIPALES) == ["Seguir"], t[:160])
        await page.click("#tareaGo"); resto = await page.evaluate("run.items.map(i => i.id)")
        R.check(G, "y siguen las que faltaban, no otras nuevas", set(resto) == set(ids) - hechas and len(resto) == 3, (ids, sorted(hechas), resto))
        malo = resto[0]; v = await ronda(page, lambda x: x["id"] == malo); t = await E.text(page, "#view")
        R.check(G, "al terminar cuenta las 5, no solo las de ahora", "4 de 5" in t, t[:120])
        d = await page.evaluate("(() => { const k = dayKey(), h = S.plan4.hist.slice(-1)[0]; return { app: S.plan4.days[k].app, h: h && [h.d === k, h.k, h.ok, h.n, h.ms > 0] }; })()")
        R.check(G, "el día queda hecho y anotado", d == {"app": True, "h": [True, "mias", 4, 5, True]}, d)
        # partida nueva
        await page.evaluate("() => { __dia(1); (%s)('cc777', 3); go('hoy'); }" % PARTIDA); await page.click("#tareaGo"); ids = await page.evaluate("run.items.map(i => i.id)")
        R.check(G, "una partida nueva entra en la tarea con sus 3 errores, y también la que fallaste ayer", len([i for i in ids if i.startswith("card:mo:cc777")]) == 3 and malo in ids and 5 <= len(ids) <= 6, (malo, ids))
        R.check(G, "la tranquila es de esa misma partida", "no:cc777:21" in ids or any(i.startswith("no:") and i == malo for i in ids), ids)
        await ronda(page, lambda x: False); R.check(G, "al terminar, la partida queda revisada", await page.evaluate("S.rev.cc777 && S.rev.cc777.done === true && !unreviewed().length"))
        # una partida sin errores graves no necesita tarea propia
        await page.evaluate("() => { __dia(2); (%s)('cc778', 0); go('hoy'); }" % PARTIDA); t = await E.text(page, "#view")
        R.check(G, "si la partida nueva no tuvo errores graves, lo dice y la tarea es la de siempre", "sin errores graves" in t.lower() and await page.evaluate(PRINCIPALES) == ["Empezar"], t[:200])
        # todo resuelto: igual hay tarea con Dos preguntas y tranquilas
        await page.evaluate("() => { S.cards.forEach(c => { c.box = 2; c.done = 1; c.due = 9e15; }); save(); go('hoy'); }"); await page.click("#tareaGo"); ids = await page.evaluate("run.items.map(i => i.id)")
        R.check(G, "si ya no queda ninguna por resolver, la tarea sigue con Dos preguntas y tranquilas", len(ids) == 5 and all(i[:3] in ("am:", "no:") for i in ids), ids)
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_final(p, R, motor):
    G = "Al terminar · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    fin = "() => { startTarea(); const R = run; R.pos = R.items.length; R.items.forEach(i => logItem(i.id, true, 60000)); R.ok = R.total = R.items.length; R.items.filter(i => i.card).forEach(i => scheduleMoment(i.card, 0)); deckFinish(); }"
    try:
        await page.evaluate(fin); t = await E.text(page, "#view"); a = await page.evaluate("[...document.querySelectorAll('#view a, #view button')].map(e => [e.textContent.trim(), e.href || ''])")
        R.check(G, "dice el resultado y manda a jugar", "5 de 5" in t and "15+10" in t and len(a) == 1 and a[0][1].startswith("https://www.chess.com/play"), (t[:200], a))
        R.check(G, "recuerda la pregunta de tu foco y nada más", await page.evaluate("document.getElementById('view').innerText.includes(PREGUNTA[(weekFocus() || {}).tipo] || '¿Qué amenaza él?')") and await page.evaluate(PALABRAS) <= 40, t[:220])
        R.check(G, "no ofrece otro ejercicio", not any(x in t for x in ("Otra", "ronda", "Practicar", "Repasar", "Jugar tus")), t[:200])
        await page.click("#backBtn"); t = await E.text(page, "#view"); pr = await page.evaluate("[...document.querySelectorAll('#view .act:not(.sec)')].map(e => e.href || e.textContent)")
        R.check(G, "con un enlace chico por si la partida tarda en llegar", await page.evaluate("!!document.querySelector('#view [data-cc=sync]')"))
        R.check(G, "de vuelta en Hoy: hecho, y el único botón es jugar", "hecho" in t.lower() and len(pr) == 1 and pr[0].startswith("https://www.chess.com/play") and "Repasar" not in t, (t[:200], pr))
        # llega la partida que jugaste
        await page.evaluate("() => { (%s)('cc779', 2); go('hoy'); }" % PARTIDA); t = await E.text(page, "#view"); pr = await page.evaluate(PRINCIPALES)
        R.check(G, "si ya jugaste y llegó la partida: queda para mañana, y se puede ver ahora", "Llegó tu partida" in t and "añana" in t and not pr and await page.evaluate("!!document.getElementById('revBtn')"), (t[:200], pr))
        await page.click("#revBtn"); R.check(G, "«Verla ahora» abre sus posiciones", await page.evaluate("run && run.items.filter(i => i.id.startsWith('card:mo:cc779')).length") == 2)
        # dos derrotas seguidas hoy
        await page.evaluate("() => { run = null; S.games.forEach(g => { (S.rev[g.id] = S.rev[g.id] || {}).done = true; }); const n = S.games.length; S.games.slice(-2).forEach((g, i) => { g.t = Date.now() - (2 - i) * 60000; g.result = 'p'; }); save(); go('hoy'); }"); t = await E.text(page, "#view")
        R.check(G, "con dos derrotas seguidas hoy, no manda a jugar", "escansa" in t and await page.evaluate("!document.querySelector('#view a[href*=\"chess.com/play\"]')"), t[:200])
        await page.evaluate("() => { delete S.plan4.days[dayKey()]; S.items = {}; go('hoy'); }"); await page.evaluate(fin); t = await E.text(page, "#view")
        R.check(G, "tampoco al cerrar la tarea", "escansa" in t and await page.evaluate("!document.querySelector('#view a[href*=\"chess.com/play\"]')"), t[:200])
        # la app quedó abierta de un día para otro, sin conexión
        await page.evaluate("() => { Object.defineProperty(navigator, 'onLine', { configurable: true, value: false }); window.__off += 864e5; document.dispatchEvent(new Event('visibilitychange')); }"); await page.wait_for_timeout(80)
        R.check(G, "si la app quedó abierta desde ayer, al volver muestra la tarea de hoy", await page.evaluate(PRINCIPALES) == ["Empezar"] and "hecho" not in (await E.text(page, "#view")).lower(), (await E.text(page, "#view"))[:160])
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_repite(p, R, motor):
    G = "Lo fallado se repite · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        await page.click("#tareaGo"); ids = await page.evaluate("run.items.map(i => i.id)"); malas = [i for i in ids if i.startswith("card:")][:2]; v = await ronda(page, lambda x: x["id"] in malas)
        a, z = [x for x in v if not x["rep"]], [x for x in v if x["rep"]]
        R.check(G, "las 2 que fallaste salen otra vez al final de la misma ronda", [x["id"] for x in z if x["step"] == 0] == [i for i in ids if i in malas], ([x["id"] for x in z], malas))
        R.check(G, "avisa que son las que fallaste, con su propia cuenta", z and z[0]["h"] == "Las que fallaste" and z[0]["m"].startswith("1/2") and a[-1]["m"].startswith("5/5"), (z[0]["h"], z[0]["m"], a[-1]["m"]) if z else z)
        R.check(G, "el botón lo anuncia", "Repetir las que fallaste" in a[-1]["sig"], a[-1]["sig"])
        R.check(G, "dice que la repetición no cuenta", all("no cuenta" in x["panel"] for x in z if x["step"] == x["pasos"] - 1), [x["panel"][-90:] for x in z])
        d = await page.evaluate("ids => ({ n: ids.map(i => S.items[i].n), cs: ids.map(i => S.items[i].cs), hoy: S.days[dayKey()].n, box: ids.map(i => S.cards.find(c => 'card:' + c.id === i).box || 0), lap: ids.map(i => S.cards.find(c => 'card:' + c.id === i).lapses), due: ids.map(i => S.cards.find(c => 'card:' + c.id === i).due) })", malas)
        R.check(G, "la repetición no cambia nota, aciertos ni fecha", d["n"] == [1, 1] and d["cs"] == [0, 0] and d["hoy"] == 5 and d["box"] == [0, 0] and d["lap"] == [1, 1], d)
        t = await E.text(page, "#view"); R.check(G, "el resultado es el de la primera vez y dice cuándo vuelven", "3 de 5" in t and "vuelven mañana" in t, t[:140])
        await page.evaluate("() => { __dia(1); go('hoy'); }"); await page.click("#tareaGo"); sig = await page.evaluate("run.items.map(i => i.id)")
        R.check(G, "al día siguiente están las 2 en la tarea", set(malas) <= set(sig), (malas, sig))
        # otro mazo: ¿Es segura?
        await page.evaluate("() => { run = null; startDeck('segura', { n: 4 }); }"); ids = await page.evaluate("run.items.map(i => i.id)"); v = await ronda(page, lambda x: x["id"] == ids[1]); z = [x["id"] for x in v if x["rep"]]; t = await E.text(page, "#view")
        R.check(G, "también en los mazos de Táctica", z == [ids[1]] and "3 de 4" in t and "sale primero desde mañana" in t, (z, t[:140]))
        await page.evaluate("id => { run = null; startDeck('segura', { items: [DATA.SEGURA.find(i => i.id === id)] }); }", ids[0]); v = await ronda(page, lambda x: True)
        R.check(G, "un ejercicio suelto no se repite de inmediato", len(v) == 1, len(v)); R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_vuelve(p, R, motor):
    G = "Lo fallado vuelve · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    try:
        r = await page.evaluate("""() => { const out = {}; for (const k of ['segura', 'radar', 'contar', 'motivos', 'remates', 'mate2', 'defiende', 'convertir', 'conceptos']) { S.items = {}; let falla = 0, falta = 0, prev = [];
          for (let d = 0; d < 400; d++) { __dia(d); const its = selectItems(DECKS[k].items, DECKS[k].n), ids = its.map(i => i.id); if (new Set(ids).size !== ids.length) falta += 1000; prev.forEach(id => { if (!ids.includes(id)) falta++; }); prev = []; ids.forEach(id => { const ok = Math.random() < .55; logItem(id, ok, 9000); if (!ok) { falla++; prev.push(id); } }); }
          out[k] = [falla, falta]; } __dia(0); S.items = {}; return out; }""")
        R.check(G, "simulación de 400 rondas en 9 mazos: el 100 % de lo fallado sale en la primera ronda del día siguiente", all(v[0] > 300 and v[1] == 0 for v in r.values()), r)
        r = await page.evaluate("""() => { S.items = {}; let falla = 0, falta = 0, prev = []; for (let d = 0; d < 400; d++) { __dia(d); startDos(); const ids = run.items.map(i => i.id); run = null; prev.forEach(id => { if (!ids.includes(id)) falta++; }); prev = []; ids.forEach(id => { const ok = Math.random() < .55; logItem(id, ok, 9000); if (!ok) { falla++; prev.push(id); } }); } __dia(0); S.items = {}; return [falla, falta]; }""")
        R.check(G, "Dos preguntas: igual", r[0] > 300 and r[1] == 0, r)
        r = await page.evaluate("""nueva => { nueva = eval(nueva); S.items = {}; let falla = 0, falta = 0, prev = [], tam = []; for (let d = 0; d < 120; d++) { __dia(d); if (d % 3 === 1) nueva('cc8' + (100 + d), 1 + d % 3); startTarea(); const R = run, ids = R.items.map(i => i.id); tam.push(ids.length); prev.forEach(id => { if (!ids.includes(id)) falta++; }); prev = [];
            R.items.forEach(i => { const ok = Math.random() < .5; logItem(i.id, ok, 60000); if (i.card) scheduleMoment(i.card, ok ? 0 : 2); if (!ok) { falla++; prev.push(i.id); } }); run = null; cierraTarea(dayKey()); }
          __dia(0); return { falla, falta, min: Math.min(...tam), max: Math.max(...tam), med: tam.slice().sort((a, b) => a - b)[60], dias: Object.values(S.plan4.days).filter(x => x.app).length, resueltas: S.cards.filter(isDone).length }; }""", PARTIDA)
        R.check(G, "120 días de tareas, con partidas nuevas cada 3 días: todo lo fallado está al día siguiente", r["falla"] > 150 and r["falta"] == 0, r)
        R.check(G, "y la tarea sigue siendo corta: 5 o 6 posiciones casi siempre, nunca más de 8", r["min"] == 5 and r["med"] <= 6 and r["max"] <= 8 and r["dias"] == 120, r)
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_aciertos(p, R, motor):
    G = "Dos aciertos · " + motor; srv = E.Server(REPO); est = dict(ESTADO)
    b, page, errs = await abre(p, motor, srv.url(), est)
    try:
        id = await page.evaluate("S.cards.find(c => momentOf(c)).id"); juega = "id => { const c = S.cards.find(x => x.id === id); startMoments({ items: [momentItem(c)] }); }"
        await page.evaluate(juega, id); await page.evaluate("(%s)(true)" % RESPONDE); await page.wait_for_function("run && run.answered && !run.judging"); t = await E.text(page, "#panel"); d = await page.evaluate("id => { const c = S.cards.find(x => x.id === id); return [c.box, Math.round((c.due - new Date(dayKey() + 'T04:00').getTime()) / DAY), !!c.done, document.querySelectorAll('#panel .hd3 i').length]; }", id)
        R.check(G, "el primer acierto la aleja 3 días", d == [1, 3, False, 2] and "1 acierto de 2" in t and "Vuelve en 3 días" in t, (d, t[-90:]))
        await page.evaluate("() => { run = null; __dia(3); }"); await page.evaluate(juega, id); await page.evaluate("(%s)(true)" % RESPONDE); await page.wait_for_function("run && run.answered && !run.judging"); t = await E.text(page, "#panel")
        R.check(G, "el segundo, otro día, la resuelve", await page.evaluate("id => isDone(S.cards.find(x => x.id === id))", id) and "2 aciertos en días distintos" in t, t[-90:])
        await page.evaluate("() => { run = null; go('errores'); }"); t = await E.text(page, "#view .card"); n = await page.evaluate("S.cards.filter(momentOf).length")
        R.check(G, "Partidas dice cuántas has visto y cuántas resolviste", "1 de %d vistas" % n in t and "1 resuelta" in t and "Con 2 aciertos" in t, t[:260])
        await page.evaluate("() => { const c = S.cards.filter(momentOf); c[3].box = 2; c[3].due = Date.now() + 3 * DAY; c[4].box = 1; c[4].due = Date.now() + DAY; save(); }"); await page.reload(); await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')")
        r = await page.evaluate("S.cards.filter(momentOf).slice(3, 5).map(c => [c.box, isDone(c)])"); R.check(G, "las que ya tenían 2 aciertos quedan resueltas al actualizar; las de 1 siguen igual", r == [[2, True], [1, False]], r)
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_plan(p, R, motor):
    G = "Plan y racha · " + motor; srv = E.Server(REPO); b, page, errs = await abre(p, motor, srv.url())
    hecho = "n => { for (let i = 1; i <= n; i++) { const d = new Date(); d.setDate(d.getDate() - i); (S.plan4.days[dayKey(d)] = S.plan4.days[dayKey(d)] || {}).app = true; } }"
    try:
        await page.evaluate("() => { plan4(); S.days[dayKey(new Date(Date.now() - DAY))] = { n: 40, ok: 30, s: 0 }; go('hoy'); }"); t = await E.text(page, "#view")
        R.check(G, "sin días hechos es el día 1, y practicar aperturas no suma racha", "día 1 de 20" in t and "0 días" in t, t[:200])
        await page.evaluate("() => { __dia(40); go('hoy'); }"); t = await E.text(page, "#view"); R.check(G, "40 días después sigue en el día 1: no avanza solo ni dice que terminó", "día 1 de 20" in t and "erminaste" not in t, t[:200])
        await page.evaluate("() => { __dia(0); (%s)(4); go('hoy'); }" % hecho); t = await E.text(page, "#view"); on = await page.evaluate("document.querySelectorAll('#view .dot7.on').length")
        R.check(G, "con 4 días hechos va en el 5, con racha de 4", "día 5 de 20" in t and "4 días seguidos" in t and on == 4, (t[:200], on))
        await page.evaluate("() => { (%s)(20); go('hoy'); }" % hecho); t = await E.text(page, "#view")
        R.check(G, "con 20 hechos el plan termina, invita a ver las metas y la tarea sigue", "20 días" in t and "metas" in t and await page.evaluate(PRINCIPALES) == ["Empezar"], t[:260])
        # aperturas: 2 días por semana, 8 jugadas
        await page.evaluate("() => { S.plan4.days = {}; const d = new Date(); __dia(8 - (d.getDay() || 7)); go('hoy'); }")  # lunes de la semana que viene
        r = await page.evaluate("""async () => { const out = []; for (let i = 0; i < 9; i++) { go('hoy'); const b = document.getElementById('apGo'); out.push(!!b); if (b) { b.click(); out.push(line && line.review ? line.review.size : 0); line = null; const k = dayKey(); (S.plan4.days[k] = S.plan4.days[k] || {}).ap = true; go('hoy'); if (document.getElementById('apGo')) out.push('repite el mismo día'); } window.__off += 864e5; } return out; }""")
        R.check(G, "el repaso de aperturas aparece 2 días por semana, con 8 jugadas como máximo", [x for x in r if isinstance(x, bool)] == [True, True, False, False, False, False, False, True, True] and all(1 <= x <= 8 for x in r if not isinstance(x, bool)), r)
        await page.evaluate("() => { __dia(0); S.plan4.days = {}; go('hoy'); }"); a = await page.evaluate("!!document.getElementById('apGo')"); await page.evaluate("() => { S.plan4.days[dayKey()] = { app: true }; go('hoy'); }")
        R.check(G, "con la tarea hecha no se ofrece", a and not await page.evaluate("!!document.getElementById('apGo')"))
        await page.evaluate("() => { S.plan4.days = {}; go('aperturas'); document.getElementById('repaso').click(); }")
        for _ in range(60):
            if await page.evaluate("!line || line.done || scr.name !== 'line'"): break
            await page.evaluate("() => { if (line && line.q && !line.answered) lineJudge(line.q.mv.from, line.q.mv.to, line.q.mv.n, null); }"); await page.wait_for_timeout(60); await page.evaluate("() => { const n = document.getElementById('next') || document.getElementById('lnext'); if (n) n.click(); }"); await page.wait_for_timeout(120)
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_muestra(p, R, motor):
    G = "Sin porcentajes engañosos · " + motor; srv = E.Server(REPO); est = dict(ESTADO, items={}, lines={}, branches={})
    b, page, errs = await abre(p, motor, srv.url(), est)
    try:
        await page.evaluate("() => { logItem(DATA.SEGURA[0].id, true, 5000); go('tactica'); }"); f = await E.text(page, "[data-deck=segura]"); n = await page.evaluate("DATA.SEGURA.length")
        R.check(G, "¿Es segura? con 1 respuesta dice «1 de %d», no 100 %%" % n, "1 de %d" % n in f and "%" not in f, f)
        await page.evaluate("() => { DATA.SEGURA.slice(1, 10).forEach((i, k) => logItem(i.id, k > 1, 5000)); go('tactica'); }"); f = await E.text(page, "[data-deck=segura]"); R.check(G, "con 10 respuestas ya muestra el porcentaje", "80%" in f, f)
        await page.evaluate("() => { const o = ALL_LINES.escandinava; S.branches[o.branches[0].id] = { runs: 3, history: [100, 100] }; S.lines.escandinava = { runs: 3, history: [100, 100] }; go('aperturas'); }"); f = await E.text(page, "[data-line=escandinava]"); n = await page.evaluate("ALL_LINES.escandinava.branches.length")
        R.check(G, "Aperturas dice cuántas variantes llevas", "1 de %d variantes" % n in f, f)
        ancho = await page.evaluate("parseFloat(document.querySelector('[data-line=escandinava] .obar i').style.width)"); R.check(G, "y la barra mide variantes, no acierto", abs(ancho - 100 / n) < 1.5, ancho)
        f = await E.text(page, "[data-line=londres]"); R.check(G, "la que no practicaste no inventa nada", "Sin practicar" in f and "%" not in f, f)
        await page.evaluate("() => { go('tactica'); document.querySelector('[data-fold=golpes]').open = true; const t = DATA.MOTIVOS[0]; logItem(t.id, true, 5000); go('tactica'); }"); f = await page.evaluate("[...document.querySelectorAll('[data-th]')].map(e => e.textContent).join(' | ')")
        R.check(G, "los golpes por tema, igual", "100%" not in f and "1 de " in f, f[:200])
        await page.evaluate("() => { logItem(DATA.CONCEPTOS[0].id, true, 5000); go('finales'); }"); f = await E.text(page, "[data-con]"); R.check(G, "las seis ideas de Finales no muestran 100 % por una respuesta", "100%" not in f, f)
        R.check(G, "sin errores", not errs, errs[:3])
    finally: await b.close(); srv.close()


async def test_upgrade(p, R, motor):
    if motor == "webkit": return
    await E4.test_upgrade(p, R, BASE, V0)


async def main():
    R = E.Results(); quiero = sys.argv[1:]; fns = [f for f in (test_hoy, test_tarea, test_final, test_repite, test_vuelve, test_aciertos, test_plan, test_muestra, test_upgrade) if not quiero or f.__name__[5:] in quiero]
    async with async_playwright() as p:
        for fn in fns:
            for motor in ((os.environ["MOTOR"],) if os.environ.get("MOTOR") else MOTORES):
                try: await fn(p, R, motor)
                except Exception as ex: R.check(fn.__name__ + " · " + motor, "la prueba terminó sin excepción", False, repr(ex)[:400])
    if quiero: print("OK" if not R.fails else "FALLAS: %d" % R.fails); sys.exit(1 if R.fails else 0)
    E4.write_report(R, REPORT, "Pruebas v2.10.0 (una sola tarea y lo fallado vuelve)", nav="WebKit y Chromium con perfil de iPhone")

if __name__ == "__main__":
    asyncio.run(main())
