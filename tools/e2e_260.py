#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.6.0 (el castigo se ve en el tablero, Hoy con el plan y aspecto del Taller).

  1. Datos: respecto de la 2.5.9 no cambia ningún archivo de data/ (mismos identificadores, mismo progreso).
  2. Enseñanza: las 72 posiciones de ¿Es segura? y los 152 pasos de Radar arman su panel (rival, por qué, señal,
     la próxima) sin textos vacíos, con flechas en casillas válidas; en las que regalan algo, tu jugada y la del rival
     son legales en orden (lo que juega "Ver cómo sigue").
  3. App: ¿Es segura? (regala y segura), Radar, error de apertura con "Ver el castigo", tarjeta del plan en Hoy
     (empezar, terminar, hecho hoy, barras de acierto, casillas que se guardan), modo oscuro con contraste.
  4. Paso real 2.5.9 → 2.6.0 con "Hay una versión nueva": progreso intacto y sin conexión.

Uso: python tools/e2e_260.py   (informe en tools/e2e_260_report.md)
"""
import asyncio, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_260_report.md")
BASE_259 = "765c533"  # rama v2.5.9 (PR #16)
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""


def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", rev + ":" + path])


def root_259():
    root = tempfile.mkdtemp(prefix="e2e260_")
    E.copy_app(root)
    for f in ("index.html", "sw.js"):
        open(os.path.join(root, f), "wb").write(git_show(BASE_259, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    subprocess.run(["tar", "-x", "-C", root], input=subprocess.check_output(["git", "-C", REPO, "archive", BASE_259, "data"]), check=True)
    return root


def deploy_current(root):
    for f in ("index.html", "sw.js"):
        shutil.copy(os.path.join(REPO, f), os.path.join(root, f)); E.touch_future(os.path.join(root, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
    for dp, _, fs in os.walk(os.path.join(root, "data")):
        for x in fs: E.touch_future(os.path.join(dp, x))


def test_static(R):
    changed = subprocess.check_output(["git", "-C", REPO, "diff", "--name-only", BASE_259, "--", "data"], text=True).split()
    later = subprocess.check_output(["git", "-C", REPO, "diff", "--name-only", "3fc767f", "--", "data"], text=True).split()  # 2.6.1: errores creíbles
    R.check("Datos", "respecto de la 2.5.9 no cambia nada en data/ (salvo lo de versiones posteriores)", set(changed) <= set(later), changed)


SWEEP = """() => { const bad = [], sq = /^[a-h][1-8]$/; let n = 0, rep = 0;
  const chk = (id, T) => { n++;
    if (!T || !T.rows || T.rows.length < 3) { bad.push(id + ': sin panel'); return; }
    T.rows.forEach(r => { if (!r[1] || /undefined|null|NaN/.test(r[1])) bad.push(id + ': ' + r[0] + ' vacío o raro'); });
    if (!T.rows.some(r => r[2] === 'sen')) bad.push(id + ': sin señal');
    (T.arrows || []).forEach(a => { if (!sq.test(a[0]) || !sq.test(a[1]) || !'rgy'.includes(a[2])) bad.push(id + ': flecha ' + a.join('-')); });
    if (T.replay) { rep++; try { const c = new Chess(T.fen); T.replay.forEach(m => { if (!c.move({ from: m.from, to: m.to, promotion: 'q' })) throw 0; }); } catch (e) { bad.push(id + ': ver cómo sigue no es legal'); } } };
  DATA.SEGURA.forEach(it => chk(it.id, teachSegura(it)));
  DATA.RADAR.forEach(it => it.steps.forEach(st => chk(it.id + ':' + st.kind, teachRadar(it, st))));
  return { n, rep, bad, unsafe: DATA.SEGURA.filter(i => !i.safe).length }; }"""


async def test_ui(p, R):
    srv = E.Server(REPO)
    b, ctx, page, errs = await E.new_ctx(p, CHROME)
    try:
        await E.boot(page, srv.url())
        G = "Enseñanza"
        sw = await page.evaluate(SWEEP)
        R.check(G, "72 de ¿Es segura? y 152 pasos de Radar con panel completo y flechas válidas", sw["n"] == 72 + 152 and not sw["bad"], sw["bad"][:5])
        R.check(G, "cada posición que regala algo tiene 'Ver cómo sigue' legal", sw["rep"] == sw["unsafe"] and sw["rep"] > 0, (sw["rep"], sw["unsafe"]))

        G = "¿Es segura?"
        await page.evaluate("() => { run = null; startDeck('segura', { items: [DATA.SEGURA.find(i => i.id === 'seg_f8d448f3')] }); }")
        await page.wait_for_timeout(400)
        await page.locator("#opts .opt", has_text="Segura").click()
        await page.wait_for_timeout(300)
        st = await page.evaluate("""(() => ({ dts: [...document.querySelectorAll('#panel dl.teach dt')].map(x => x.textContent),
          sen: (document.querySelector('#panel dd.sen') || {}).textContent || '', r: document.querySelectorAll('#board svg.arrows g.r').length,
          y: document.querySelectorAll('#board svg.arrows g.y').length, see: !!document.getElementById('seeNext'), next: !!document.getElementById('next') }))()""")
        R.check(G, "regala la dama: panel Rival · Por qué · Señal · La próxima, flecha roja de Bxg4 y amarilla de tu Qg4",
                st["dts"] == ["Rival", "Por qué", "Señal", "La próxima"] and "c8" in st["sen"] and "diagonal" in st["sen"] and st["r"] == 1 and st["y"] == 1 and st["see"] and st["next"], st)
        await page.click("#seeNext"); await page.click("#pfwd"); await page.wait_for_timeout(500); await page.click("#pfwd")  # v2.9.0: paso a paso
        await page.wait_for_function("Board.pieceAt('g4') === 'bB' && Board.pieceAt('d1') === null", timeout=6000)
        R.check(G, "Ver cómo sigue juega Qg4 y Bxg4 en el tablero", await page.evaluate("Board.pieceAt('g4') === 'bB' && Board.pieceAt('d1') === null && /Volver/.test(document.getElementById('seeNext').textContent) && /Pierdes: dama/.test(document.getElementById('paso').textContent)"))
        await page.click("#next"); await page.wait_for_timeout(300)
        R.check(G, "Siguiente sigue funcionando (resultado del mazo)", await page.evaluate("scr.name === 'deckdone'"))
        await page.evaluate("() => { run = null; startDeck('segura', { items: [DATA.SEGURA.find(i => i.id === 'seg_1cee4525')] }); }")
        await page.wait_for_timeout(400)
        await page.locator("#opts .opt", has_text="Segura").click()
        await page.wait_for_timeout(300)
        st = await page.evaluate("""(() => ({ why: (document.querySelector('#panel dl.teach dd') || {}).textContent || '', g: document.querySelectorAll('#board svg.arrows g.g').length,
          r: document.querySelectorAll('#board svg.arrows g.r').length, see: !!document.getElementById('seeNext') }))()""")
        R.check(G, "segura: dice quién ataca y quién defiende, con flechas verdes y rojas (sin 'Ver cómo sigue')",
                "defienden" in st["why"] and st["g"] == 2 and st["r"] == 1 and not st["see"], st)

        G = "Radar"
        await page.evaluate("() => { run = null; startDeck('radar', { items: [DATA.RADAR.find(i => i.id === 'rv22rwy')] }); }")
        await page.wait_for_timeout(400)
        await E.tap_sq(page, "e4"); await page.wait_for_timeout(300)
        st = await page.evaluate("""(() => ({ sen: (document.querySelector('#panel dd.sen') || {}).textContent || '', r: document.querySelectorAll('#board svg.arrows g.r').length }))()""")
        R.check(G, "pieza en peligro: flecha roja de quien ataca y la cuenta atacantes/defensores", st["r"] == 1 and "1 atacante" in st["sen"], st)
        await page.click("#next"); await page.wait_for_timeout(500)
        R.check(G, "al pasar a la pregunta siguiente se borran las flechas", await page.evaluate("document.querySelectorAll('#board svg.arrows g').length === 0"))
        await page.evaluate("() => { run = null; go('hoy'); }")

        G = "Aperturas"
        await page.evaluate("""() => { S.set.auto = false; line = null; run = null; const op = ALL_LINES.escandinava;
          startLine('escandinava', { branch: op.branches.find(b => b.id === 'sc_2qf3'), mode: 'tablero' }); }""")
        await E.wait_q(page)
        await page.evaluate("lineJudge(null, null, line.q.mv.n)"); await page.wait_for_timeout(300)
        await page.click("#next"); await E.wait_q(page)
        await page.evaluate("lineJudge(null, null, 'Bg4')"); await page.wait_for_timeout(300)
        st = await page.evaluate("({ a: document.querySelectorAll('#board svg.arrows g').length, btn: !!document.getElementById('seePun'), fb: document.getElementById('fb').textContent })")
        R.check(G, "error Bg4: flechas de tu jugada y de Qxg4, con 'Ver el castigo' y sin 'Bg4 no es.' repetido", st["a"] == 2 and st["btn"] and st["fb"].startswith("Bg4? Qxg4") and "no es." not in st["fb"], st)
        await page.click("#seePun")
        await page.wait_for_function("Board.pieceAt('g4') === 'wQ'", timeout=5000)
        await page.wait_for_function("Board.pieceAt('c8') === 'bB' && Board.pieceAt('f3') === 'wQ'", timeout=6000)
        R.check(G, "Ver el castigo juega Bg4 y Qxg4 y vuelve a la posición", True)
        await page.evaluate("lineJudge(null, null, 'dxe4')"); await page.wait_for_timeout(300)
        R.check(G, "después, la jugada correcta (dxe4) se acepta", await page.evaluate("line.answered && Board.pieceAt('e4') === 'bP'"))
        await page.evaluate("() => { line = null; go('hoy'); }")

        G = "Hoy"
        await page.evaluate("() => { delete S.plan4; save(); go('hoy'); }"); await page.wait_for_timeout(300)
        st = await page.evaluate("""(() => { const c = document.querySelector('#view .card'); return { first: !!c && c.id === 'plan4', k: c ? c.querySelector('.p4-k').textContent : '',
          t: c ? c.querySelector('.p4-t').textContent : '', chk: document.querySelectorAll('#plan4 [data-p4]').length }; })()""")
        R.check(G, "la tarjeta del plan va primero: semana y día, ¿Es segura? y 2 casillas para después", st["first"] and "semana" in st["k"] and st["t"] == "¿Es segura?" and st["chk"] == 2, st)
        await page.click("#p4go"); await page.wait_for_timeout(300)
        st = await page.evaluate("({ k: run && run.key, n: run && run.items.length, p4: run && run.p4 })")
        R.check(G, "Empezar abre ¿Es segura? con 10 posiciones", st["k"] == "segura" and st["n"] == 10 and st["p4"], st)
        await page.evaluate("() => { run.ok = 8; run.total = 10; run.time = 120000; deckFinish(); }"); await page.wait_for_timeout(200)
        await page.evaluate("go('hoy')"); await page.wait_for_timeout(300)
        st = await page.evaluate("""(() => ({ done: (document.querySelector('#plan4 .p4-done') || {}).textContent || '', bars: document.querySelectorAll('#avance .av-bars i').length,
          cap: (document.querySelector('#avance > .tiny') || {}).textContent || '', app: !!(S.plan4.days[dayKey()] || {}).app }))()""")
        R.check(G, "al terminar: hecho hoy, una barra de 80% y 12 s por posición", st["done"].startswith("Hecho hoy") and st["bars"] == 1 and "12 s" in st["cap"] and st["app"], st)
        await page.locator("#plan4 [data-p4='game']").check()
        await page.reload(); await page.wait_for_function("typeof S === 'object' && document.querySelector('#plan4')", timeout=15000)
        R.check(G, "la casilla de la partida queda marcada al recargar", await page.evaluate("document.querySelector(\"#plan4 [data-p4='game']\").checked"))
        await page.evaluate("() => { delete S.plan4; save(); }")
        # iPhone SE: la señal primero, "Ver por qué" abre el resto y Siguiente queda a la vista sin scroll
        await page.set_viewport_size({"width": 375, "height": 667})
        await page.evaluate("() => { run = null; startDeck('segura', { items: [DATA.SEGURA.find(i => i.id === 'seg_f8d448f3')] }); }")
        await page.wait_for_timeout(400)
        await page.locator("#opts .opt", has_text="Segura").click(); await page.wait_for_timeout(300)
        vis = await page.evaluate("""(() => { const r = document.getElementById('next').getBoundingClientRect(); const dts = [...document.querySelectorAll('#panel dl.teach dt')].filter(x => getComputedStyle(x).display !== 'none').map(x => x.textContent);
          return { bottom: Math.round(r.bottom), h: innerHeight, dts, more: !!document.getElementById('teachMore') }; })()""")
        R.check("Pantalla chica", "iPhone SE: se ve la Señal y Siguiente sin scroll; 'Ver por qué' abre el resto", vis["bottom"] <= vis["h"] and vis["dts"] == ["Señal"] and vis["more"], vis)
        await page.click("#teachMore"); await page.wait_for_timeout(150)
        R.check("Pantalla chica", "Ver por qué muestra Rival, Por qué, Señal y La próxima",
                await page.evaluate("[...document.querySelectorAll('#panel dl.teach dt')].filter(x => getComputedStyle(x).display !== 'none').length === 4 && run.answered"))
        await page.evaluate("() => { run = null; go('hoy'); }")
        await page.set_viewport_size(E.IPHONE["viewport"])
        await E.test_smoke(page, errs, R)
        R.check("General", "sin errores en consola", len(errs) == 0, errs[:3])
    finally:
        await b.close(); srv.close()
    # modo oscuro: contraste y tarjeta del plan
    b, ctx, page, errs = await E.new_ctx(p, CHROME, dark=True)
    srv = E.Server(REPO)
    try:
        await E.boot(page, srv.url())
        await page.evaluate("go('hoy')"); await page.wait_for_timeout(300)
        c = await page.evaluate("""(() => { const rgb = s => s.match(/\\d+/g).slice(0, 3).map(Number); const e = document.querySelector('#plan4');
          return { bg: rgb(getComputedStyle(e).backgroundColor), fg: rgb(getComputedStyle(e.querySelector('.p4-s')).color), btn: rgb(getComputedStyle(e.querySelector('#p4go')).backgroundColor), bfg: rgb(getComputedStyle(e.querySelector('#p4go')).color) }; })()""")
        R.check("Oscuro", "tarjeta del plan legible (texto 4,5:1, botón 4,5:1)", E.contrast(c["fg"], c["bg"]) >= 4.5 and E.contrast(c["bfg"], c["btn"]) >= 4.5,
                "%.1f · %.1f" % (E.contrast(c["fg"], c["bg"]), E.contrast(c["bfg"], c["btn"])))
        R.check("Oscuro", "sin errores en consola", not errs, errs[:3])
    finally:
        await b.close(); srv.close()


async def test_upgrade(p, R):
    G = "Paso 2.5.9 → actual"
    cur = E.current_version()
    root = root_259(); srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        seed = await page.evaluate("""() => { const s = DATA.SEGURA[0].id, r = DATA.RADAR[0].id;
          S.items[s] = { n: 4, ok: 3, f: 1, last: 1, cs: 2 }; S.items[r] = { n: 5, ok: 5, f: 0, last: 1, cs: 3 };
          S.branches.sc_2qf3 = { runs: 1, history: [100] }; save(); return { s, r }; }""")
        deploy_current(root)
        await page.reload()
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=15000)
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        R.check(G, "con la 2.5.9 abierta aparece Hay una versión nueva", v0 == "2.5.9" and "versión nueva" in (await E.text(page, "#upd") or ""), v0)
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st = await page.evaluate("""async a => ({ v: APP_VERSION, caches: (await caches.keys()).filter(k => k.indexOf('ajedrez-v') === 0),
          plan: !!document.getElementById('plan4'), s: S.items[a.s], r: S.items[a.r], br: S.branches.sc_2qf3 })""", seed)
        R.check(G, "Actualizar carga la %s con la tarjeta del plan y el progreso intacto" % cur,
                st["v"] == cur and st["caches"] == ["ajedrez-v" + cur] and st["plan"] and st["s"]["n"] == 4 and st["r"]["cs"] == 3 and st["br"]["runs"] == 1, st)
        await ctx.set_offline(True)
        await page.reload()
        await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        await page.evaluate("() => { run = null; startDeck('segura', { items: [DATA.SEGURA.find(i => i.id === 'seg_f8d448f3')] }); }")
        await page.wait_for_timeout(400)
        await page.locator("#opts .opt", has_text="Segura").click(); await page.wait_for_timeout(300)
        R.check(G, "sin conexión: ¿Es segura? muestra el panel y las flechas", await page.evaluate("APP_VERSION === '%s' && !!document.querySelector('#panel dl.teach') && document.querySelectorAll('#board svg.arrows g').length === 2" % cur))
        await ctx.set_offline(False)
        bad = [e for e in errs if "favicon" not in e and "ERR_INTERNET_DISCONNECTED" not in e]
        R.check(G, "sin errores en consola", not bad, bad[:3])
    finally:
        await b.close(); srv.close(); shutil.rmtree(root, ignore_errors=True)


async def main():
    R = E.Results()
    test_static(R)
    async with async_playwright() as p:
        for fn in (test_ui, test_upgrade):
            try:
                await fn(p, R)
            except Exception as ex:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(ex)[:300])
    L = ["# Pruebas de extremo a extremo v2.6.0 (el castigo en el tablero, Hoy con el plan, aspecto del Taller)", "",
         "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
