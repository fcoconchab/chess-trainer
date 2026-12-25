#!/usr/bin/env python3
"""
Pruebas v2.9.1: no perder el progreso. Cada una corre en WebKit (el motor de Safari) y en Chromium.

  1. Guardado: si el teléfono no puede guardar, aparece un aviso fijo en todas las pantallas y la copia sale completa,
     también con lo que se respondió después de la falla. Si vuelve a poder guardar, el aviso se va solo.
  2. Copia: se anota cuándo se guardó la última (cancelar no cuenta) y a los 14 días sin copia lo recuerda en Hoy.
  3. Permanencia: al abrir se le pide al teléfono que no borre los datos, y Ajustes dice qué respondió.
  4. Después de "Borrar todo" o de cargar una copia antigua, una partida nueva se revisa completa con el motor real.
  5. Paso real desde la 2.9.0 publicada con el progreso idéntico.

Solo partidas sintéticas en la red simulada. Uso: python tools/e2e_291.py   (informe en tools/e2e_291_report.md)
"""
import asyncio, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E, e2e_264 as E4, e2e_270 as E7
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_291_report.md"); CHROME = E4.CHROME
MOTORES = ("webkit", "chromium")
BASE, V0 = "981ac20", "2.9.0"  # versión publicada antes de esta

# Controles de la prueba: bloquear el guardado, y capturar lo que se comparte o se copia
CONTROL = """(() => {
  const real = Storage.prototype.setItem; window.__bloqueo = %s;
  Storage.prototype.setItem = function (k, v) { if (window.__bloqueo && this === localStorage) throw new DOMException('lleno', 'QuotaExceededError'); return real.call(this, k, v); };
  window.__compartido = []; window.__copiado = []; window.__cancelar = false; window.__permiso = %s; window.__pedidos = 0;
  Object.defineProperty(navigator, 'share', { configurable: true, value: async d => { if (window.__cancelar) throw new DOMException('cerrada', 'AbortError'); window.__compartido.push(d.text); } });
  Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async t => { window.__copiado.push(t); } } });
  Object.defineProperty(navigator, 'storage', { configurable: true, value: { persisted: async () => false, persist: async () => { window.__pedidos++; return window.__permiso; } } });
})();"""

# Un progreso inventado, con algo en cada parte que no se puede perder
PROGRESO = {"v": 4, "days": {"2026-12-20": {"n": 12, "ok": 9, "s": 0}, "2026-12-21": {"n": 30, "ok": 27, "s": 0}}, "items": {"seg_prueba": {"n": 3, "ok": 2, "f": 1, "last": 1, "cs": 1}},
            "rep": {"w|x": {"box": 3, "due": 5, "n": 3, "ok": 3, "f": 0, "slow": 0, "last": 1}}, "branches": {"lon_main": {"runs": 2, "history": [70, 100]}}, "lines": {"londres": {"runs": 2, "history": [70, 100]}},
            "lessons": [{"t": 1, "text": "miro sus jaques"}], "set": {"mode": "tablero", "sound": False}}


async def abrir(p, motor, url, estado=None, bloqueo=False, permiso=True, net=None, tam=(393, 852), oscuro=False, sw="block", extra=""):
    b = await (p.webkit.launch() if motor == "webkit" else p.chromium.launch(executable_path=CHROME or None, args=["--no-sandbox"]))
    ctx = await b.new_context(viewport={"width": tam[0], "height": tam[1]}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme="dark" if oscuro else "light",
                              service_workers=sw, user_agent=E.IPHONE["user_agent"])
    if net: await ctx.route("https://api.chess.com/**", net.handler)
    else: await E.no_chesscom(ctx)
    if estado is not None:
        await ctx.add_init_script("if (!sessionStorage.getItem('_i')) { localStorage.setItem('ct2', %s); sessionStorage.setItem('_i', '1'); }" % json.dumps(json.dumps(estado)))
    await ctx.add_init_script(CONTROL % (json.dumps(bloqueo), json.dumps(permiso)))
    if extra: await ctx.add_init_script(extra)
    page = await ctx.new_page(); errs = []
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    page.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
    page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
    await page.goto(url); await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000); await page.wait_for_timeout(150)
    return b, page, errs


se_ve = lambda page, sel: page.evaluate("s => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 100 && r.height > 20 && r.top >= 0 && r.bottom <= innerHeight; }", sel)
responder = "startDeck('segura', { items: DATA.SEGURA.slice(%d, %d) })"


async def test_guardado(p, R, motor):
    G = "Guardado · " + motor; srv = E.Server(REPO)
    try:
        # falla a la mitad: aviso en todas las pantallas y copia completa
        b, page, errs = await abrir(p, motor, srv.url(), PROGRESO)
        R.check(G, "en uso normal no hay aviso", not await se_ve(page, "#nosave"))
        await page.evaluate("() => { window.__bloqueo = true; " + responder % (0, 2) + "; judgeSafe(true); }"); await page.wait_for_timeout(200)
        t = await E.text(page, "#nosave"); R.check(G, "al fallar una respuesta, el aviso aparece en el ejercicio", await se_ve(page, "#nosave") and t and "No se está guardando" in t and "copia" in t, t)
        falta = []
        for s in ("hoy", "aperturas", "tactica", "finales", "errores", "ajustes", "vas"):
            await page.evaluate("s => { run = null; go(s); }", s)
            if not await se_ve(page, "#nosave"): falta.append(s)
        R.check(G, "sigue a la vista en las 7 pantallas", not falta, falta)
        await page.click("#nosaveGo"); await page.wait_for_timeout(150)
        c = await page.evaluate("(() => { const o = JSON.parse(window.__compartido[0] || 'null'), d = JSON.parse(localStorage.getItem('ct2')); return o && { hoy: (o.days[dayKey()] || {}).n, disco: (d.days[dayKey()] || {}).n || 0, dias: Object.keys(o.days).length, l: o.lessons.length, rep: !!o.rep['w|x'] }; })()")
        R.check(G, "la copia trae todo, también lo respondido después de la falla", c == {"hoy": 1, "disco": 0, "dias": 3, "l": 1, "rep": True}, c)
        # vuelve a poder guardar
        await page.evaluate("() => { window.__bloqueo = false; save(); }")
        R.check(G, "cuando vuelve a guardar, el aviso se va y queda en el teléfono", not await se_ve(page, "#nosave") and await page.evaluate("localStorage.getItem('ct2') === JSON.stringify(S)"))
        R.check(G, "sin errores", not errs, errs[:3]); await b.close()
        # no puede guardar desde que abre: igual muestra tu progreso y la copia no sale vacía
        b, page, errs = await abrir(p, motor, srv.url(), PROGRESO, bloqueo=True)
        R.check(G, "bloqueado desde el inicio: aviso apenas abre", await se_ve(page, "#nosave"))
        await page.click("#nosaveGo"); await page.wait_for_timeout(150)
        c = await page.evaluate("(() => { const o = JSON.parse(window.__compartido[0] || 'null'); return o && [Object.keys(o.days).length, o.lessons.length, !!o.branches.lon_main]; })()")
        R.check(G, "bloqueado desde el inicio: la copia trae tu progreso, no uno vacío", c == [2, 1, True], c); await b.close()
        # sin almacenamiento de ningún tipo
        b, page, errs = await abrir(p, motor, srv.url(), extra="Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('no', 'SecurityError'); } });")
        await page.evaluate("() => { " + responder % (0, 1) + "; judgeSafe(true); }"); await page.wait_for_timeout(100)
        R.check(G, "sin almacenamiento: la app funciona y avisa", await se_ve(page, "#nosave") and await page.evaluate("S.days[dayKey()].n === 1") and not errs, errs[:2]); await b.close()
        # cargar una copia mientras no puede guardar: queda la copia, no el progreso viejo
        b, page, errs = await abrir(p, motor, srv.url(), PROGRESO)
        otra = dict(PROGRESO, lessons=[{"t": 1, "text": "a"}, {"t": 2, "text": "b"}])
        await page.evaluate("() => { window.__bloqueo = true; go('ajustes'); }"); await page.click("#imp"); await page.fill("#impBox", json.dumps(otra)); await page.click("#impGo"); await page.wait_for_timeout(200)
        R.check(G, "cargar una copia sin poder guardar: manda la copia", await page.evaluate("S.lessons.length") == 2 and await se_ve(page, "#nosave")); await b.close()
    finally: srv.close()


async def test_copia(p, R, motor):
    G = "Copia · " + motor; srv = E.Server(REPO)
    try:
        b, page, errs = await abrir(p, motor, srv.url(), PROGRESO)
        R.check(G, "el día que instalas la versión no molesta", not await se_ve(page, "#copia"))
        await page.evaluate("go('ajustes')"); t0 = await E.text(page, "#copiaInfo"); await page.evaluate("window.__cancelar = true"); await page.click("#exp"); await page.wait_for_timeout(150)
        R.check(G, "si cierras el menú de compartir, no cuenta como copia", t0 is not None and await E.text(page, "#copiaInfo") == t0 and await page.evaluate("!S.copia.t && !window.__copiado.length"), t0)
        await page.evaluate("window.__cancelar = false"); await page.click("#exp"); await page.wait_for_timeout(150); t1 = await E.text(page, "#copiaInfo")
        R.check(G, "al guardarla, Ajustes dice que fue hoy", t1 and "hoy" in t1.lower(), t1)
        R.check(G, "la copia se puede volver a cargar y queda idéntica", await page.evaluate("""() => { const a = window.__compartido[0]; go('ajustes'); document.getElementById('imp').click(); document.getElementById('impBox').value = a; document.getElementById('impGo').click();
          const x = JSON.parse(a), k = o => { const y = Object.assign({}, o); delete y.copia; return JSON.stringify(y, Object.keys(y).sort()); }; return ['days', 'items', 'rep', 'branches', 'lines', 'lessons', 'games', 'cards', 'set', 'norm', 'amz'].filter(q => JSON.stringify(x[q]) !== JSON.stringify(S[q])).join(); }""") == "")
        # recordatorio a los 14 días
        atras = lambda d: page.evaluate("d => { S.copia.desde = Date.now() - d * DAY; if (S.copia.t) S.copia.t = S.copia.desde; save(); run = null; go('hoy'); }", d)
        await atras(13); a = await se_ve(page, "#copia"); await atras(14.1); c = await se_ve(page, "#copia"); t = await E.text(page, "#copia")
        R.check(G, "a los 13 días nada; a los 14 lo recuerda en Hoy", not a and c and "14 días" in (t or ""), (a, c, t))
        await page.evaluate(responder % (0, 1)); d = await se_ve(page, "#copia"); await page.evaluate("() => { run = null; go('tactica'); }"); e = await se_ve(page, "#copia")
        R.check(G, "no interrumpe ejercicios ni otras pantallas", not d and not e, (d, e))
        await page.evaluate("go('hoy')"); await page.click("#copiaNo"); a = await se_ve(page, "#copia"); await atras(14.1); c = await se_ve(page, "#copia")
        R.check(G, "«Ahora no» lo calla otros 14 días", not a and c, (a, c))
        n = await page.evaluate("window.__compartido.length"); await page.click("#copiaGo"); await page.wait_for_timeout(150)
        R.check(G, "guardar desde el recordatorio lo cierra", not await se_ve(page, "#copia") and await page.evaluate("window.__compartido.length") == n + 1)
        # sin menú de compartir: portapapeles; sin ninguno de los dos, el texto completo queda a la vista
        await page.evaluate("() => { Object.defineProperty(navigator, 'share', { configurable: true, value: undefined }); go('ajustes'); }"); await page.click("#exp"); await page.wait_for_timeout(100)
        R.check(G, "sin menú de compartir, queda copiada y dice dónde pegarla", await page.evaluate("window.__copiado.length === 1 && JSON.parse(window.__copiado[0]).lessons.length === 1") and "Notas" in (await E.text(page, "#toast")), await E.text(page, "#toast"))
        await page.evaluate("() => { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: async () => { throw new Error('no'); } } }); go('hoy'); saveCopy(); }"); await page.wait_for_timeout(200)
        R.check(G, "si nada funciona, el texto completo queda en pantalla para copiarlo a mano", await page.evaluate("scr.name === 'ajustes' && !document.getElementById('impBox').classList.contains('hidden') && JSON.parse(document.getElementById('impBox').value).lessons.length === 1"))
        R.check(G, "sin errores", not errs, errs[:3]); await b.close()
        # permanencia
        for permiso, palabra in ((True, "no lo borr"), (False, "podría borrar")):
            b, page, errs = await abrir(p, motor, srv.url(), PROGRESO, permiso=permiso); await page.evaluate("go('ajustes')"); await page.wait_for_timeout(100); t = await E.text(page, "#keepInfo")
            R.check("Permanencia · " + motor, "lo pide al abrir y Ajustes dice que el teléfono " + ("lo protege" if permiso else "no lo asegura"), await page.evaluate("window.__pedidos") == 1 and t and palabra in t, t); await b.close()
        b, page, errs = await abrir(p, motor, srv.url(), PROGRESO, extra="Object.defineProperty(navigator, 'storage', { configurable: true, value: undefined });"); await page.evaluate("go('ajustes')")
        R.check("Permanencia · " + motor, "un teléfono sin esa función abre igual y no afirma nada", not errs and not await E.text(page, "#keepInfo"), errs[:2]); await b.close()
    finally: srv.close()


PARTIDA = lambda n: E7.ccgame(n, "fcoconchab1", "Rival%d" % n, E7.MOVES)
mes = lambda: time.strftime("%Y/%m", time.gmtime(time.time() - 3600))


async def buscar(page):
    await page.evaluate("go('errores')"); await page.click("[data-cc=sync]"); await page.wait_for_function("CC.busy", timeout=5000); await page.wait_for_function("!CC.busy", timeout=240000); await page.wait_for_timeout(200)
    return await page.evaluate("""() => { const g = S.games.find(x => x.id === 'cc900001'); return { err: CC.err, n: CC.found, partida: !!g && Array.isArray(g.graves) && g.graves.length >= 3, momentos: S.cards.filter(c => c.gameId === 'cc900001').length,
      normales: (S.norm || []).filter(m => m.g === 'cc900001').length, amenazas: (S.amz || []).filter(m => m.g === 'cc900001').length, texto: /no pudo revisarla/.test(document.getElementById('view').textContent) }; }""")


async def test_partida(p, R, motor):
    """Los tres caminos terminan igual: sin tocar nada, tras Borrar todo y tras cargar copias de versiones anteriores."""
    G = "Partida nueva · " + motor; srv = E.Server(REPO)
    try:
        control = None
        viejas = {"una copia de la 2.7 (sin posiciones tranquilas ni amenazas)": lambda o: [o.pop(k, None) for k in ("amz", "norm", "copia")],
                  "una copia de la 2.4 (sin nada de lo nuevo)": lambda o: [o.pop(k, None) for k in ("amz", "norm", "copia", "seed270", "seed271", "seed272", "foco", "focos", "plan4", "rep250", "rep251", "exitVer", "imp", "games", "cards")]}
        for caso in ("sin tocar nada", "Borrar todo") + tuple(viejas):
            net = E7.Net(); b, page, errs = await abrir(p, motor, srv.url(), PROGRESO, net=net); await page.wait_for_timeout(1200); await E7.idle(page)
            if caso == "Borrar todo":
                await page.evaluate("() => { go('ajustes'); document.querySelectorAll('details').forEach(d => { d.open = true; }); }"); await page.click("#reset"); await page.wait_for_timeout(200)
                R.check(G, "Borrar todo deja el progreso en cero", await page.evaluate("Object.keys(S.days).length === 0 && S.lessons.length === 0"))
            elif caso in viejas:
                o = json.loads(await page.evaluate("JSON.stringify(S)")); viejas[caso](o)
                await page.evaluate("go('ajustes')"); await page.click("#imp"); await page.fill("#impBox", json.dumps(o)); await page.click("#impGo"); await page.wait_for_timeout(300)
                R.check(G, "carga " + caso, await page.evaluate("S.lessons.length === 1 && S.days['2026-12-21'].n === 30"))
            net.games[mes()] = [PARTIDA(900001)]; r = await buscar(page); r2 = {k: r[k] for k in ("err", "n", "partida", "momentos", "texto")}
            bien = {"err": "", "n": 1, "partida": True, "momentos": 3, "texto": False}
            R.check(G, caso + ": se revisa con el motor y deja 3 momentos", r2 == bien, r)
            if control is None: control = r; R.check(G, "de esa partida salen también una posición tranquila y una con amenaza o calma", r["normales"] > 0 and r["amenazas"] > 0, r)
            else: R.check(G, caso + ": también entran sus posiciones tranquilas y amenazas", r["normales"] > 0 and r["amenazas"] > 0, r)
            R.check(G, caso + ": queda guardado", await page.evaluate("JSON.parse(localStorage.getItem('ct2')).games.some(g => g.id === 'cc900001')") and not errs, errs[:2]); await b.close()
    finally: srv.close()


async def main():
    R = E.Results(); solo = sys.argv[1:]
    async with async_playwright() as p:
        for motor in MOTORES:
            for fn in (test_guardado, test_copia, test_partida):
                if solo and fn.__name__ not in solo: continue
                try: await fn(p, R, motor)
                except Exception as ex: R.check(fn.__name__ + " · " + motor, "la prueba terminó sin excepción", False, repr(ex)[:400])
        if not solo or "test_upgrade" in solo:
            try: await E4.test_upgrade(p, R, base=BASE, v0=V0)
            except Exception as ex: R.check("Paso", "la prueba terminó sin excepción", False, repr(ex)[:400])
    E4.write_report(R, REPORT, "Pruebas v2.9.1 (no perder el progreso)", "WebKit y Chromium con perfil de iPhone")

if __name__ == "__main__":
    asyncio.run(main())
