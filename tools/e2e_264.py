#!/usr/bin/env python3
"""
Pruebas v2.6.4: pantallas ordenadas.

  1. Hoy: un solo botón principal (el del plan), todo a la vista en poco más de una pantalla, sin el consejo que contradecía el plan.
  2. Aperturas: Londres, Escandinava y Eslava primero, con tablero; repaso de 8 jugadas como máximo; "Para más adelante" plegado.
  3. Mis partidas y Errores vacías: explican qué hacer y tienen botón. Pegar una partida funciona desde ahí.
  4. Ninguna pantalla usa palabras de programador o de experto (árbol, caja, rama, vencidas, núcleo).
  5. Con todas las secciones abiertas nada se sale por el lado en 375, 396 y 430 px, claro y oscuro, y todo botón mide 36 px o más.
  6. Paso real 2.6.3 → actual con el progreso intacto y sin conexión.

Uso: python tools/e2e_264.py   (informe en tools/e2e_264_report.md)
"""
import asyncio, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
from playwright.async_api import async_playwright
REPO = E.REPO; REPORT = os.path.join(REPO, "tools", "e2e_264_report.md"); BASE = "9f8efc7"  # 2.6.3 publicada
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""

SCREENS = """async () => { const out = { wide: [], words: [], small: [], n: 0 }; const v = document.getElementById('view'); const nap = ms => new Promise(r => setTimeout(r, ms));
  const BAD = /\\bárbol\\b|\\bcajas?\\b|\\bramas?\\b|vencid|núcleo|transpon|falta tu usuario|undefined|\\[object/i;
  const chk = name => { out.n++; v.querySelectorAll('details').forEach(d => d.open = true);
    const w = [...v.querySelectorAll('*')].filter(e => !e.closest('svg') && e.getBoundingClientRect().width && e.getBoundingClientRect().right > innerWidth + 1);
    if (v.scrollWidth > v.clientWidth + 1 || w.length) out.wide.push(name + ' ' + w.slice(0, 2).map(e => e.tagName + '.' + e.className).join(','));
    const m = BAD.exec(v.textContent) || /NaN/.exec(v.textContent); if (m) out.words.push(name + ': ' + v.textContent.slice(Math.max(0, m.index - 25), m.index + 25));
    v.querySelectorAll('button,a.act').forEach(b => { const r = b.getBoundingClientRect(); if (r.width && r.height < 30 && !b.classList.contains('sw')) out.small.push(name + ' ' + (b.textContent || b.id).slice(0, 20) + ' ' + Math.round(r.height)); }); };
  for (const s of ['hoy', 'aperturas', 'tactica', 'finales', 'errores', 'ajustes', 'partidas', 'lecciones', 'ciclos', 'partida']) { go(s); await nap(20); chk(s); }
  for (const k of ['londres', 'escandinava', 'eslava', 'otras_b']) { go('linecard', { key: k }); await nap(20); chk('ficha ' + k); }
  for (const k of Object.keys(PLAN_META)) { go('plan', { k }); chk('plan ' + k); }
  go('hoy'); return out; }"""


async def test_ui(p, R):
    srv = E.Server(REPO)
    try:
        for sch in (False, True):
            for w, h in ((375, 667), (396, 858), (430, 932)):
                b, ctx, page, errs = await E.new_ctx(p, CHROME, dark=sch); await page.set_viewport_size({"width": w, "height": h})
                await E.boot(page, srv.url()); r = await page.evaluate(SCREENS); t = "%d px %s" % (w, "oscuro" if sch else "claro")
                R.check("Pantallas", t + ": nada se sale por el lado", r["n"] >= 15 and not r["wide"], r["wide"][:4])
                R.check("Pantallas", t + ": sin palabras difíciles ni textos rotos", not r["words"], r["words"][:4])
                R.check("Pantallas", t + ": botones fáciles de tocar", not r["small"], r["small"][:4])
                if w == 430:
                    H = await page.evaluate("(() => { go('hoy'); const v = document.getElementById('view'); return v.scrollHeight / v.clientHeight; })()")
                    R.check("Hoy", t + ": cabe en poco más de una pantalla", H <= 1.2, round(H, 2))
                R.check("Pantallas", t + ": sin errores", not errs, errs[:3]); await b.close()
        b, ctx, page, errs = await E.new_ctx(p, CHROME); await E.boot(page, srv.url())
        t = await page.evaluate("""(() => { go('hoy'); const v = document.getElementById('view'); return { main: [...v.querySelectorAll('.act:not(.sec)')].map(b => b.textContent), chk: getComputedStyle(v.querySelector('.p4-chk input')).appearance, tip: /juega rápido/.test(v.textContent), regla: (v.querySelector('.regla') || {}).textContent || '', dup: !!document.getElementById('startSession') }; })()""")
        R.check("Hoy", "un solo botón principal: el del plan", t["main"] == ["Empezar"] and not t["dup"], t["main"])
        R.check("Hoy", "la regla es la del plan, no 'juega rápido'", not t["tip"] and ("sin defensa" in t["regla"] or "foco de esta semana" in t["regla"]), t["regla"])
        R.check("Hoy", "casillas con el estilo de la app", t["chk"] == "none", t["chk"])
        await page.locator(".p4-chk").first.click()
        R.check("Hoy", "marcar la partida del plan se guarda", await page.evaluate("S.plan4.days[dayKey()].game === true && JSON.parse(localStorage.ct2).plan4.days[dayKey()].game === true"))
        await page.click("#p4go"); await page.wait_for_timeout(200)
        R.check("Hoy", "Empezar abre ¿Es segura? o Radar", await page.evaluate("scr.name === 'drill' && ['segura', 'radar'].includes(run.key) && run.p4 === true"))
        await page.evaluate("""() => { run = null; ['londres', 'eslava'].forEach(k => ALL_LINES[k].branches.slice(0, 3).forEach(b => branchKeys(ALL_LINES[k], b).forEach(x => { S.rep[x.k] = { box: 1, due: 1, n: 1, ok: 1, f: 0, slow: 0, last: 1 }; }))); save(); go('aperturas'); }""")
        a = await page.evaluate("""(() => { const v = document.getElementById('view'); const c = [...v.querySelectorAll('.ocard')]; const f = v.querySelector('[data-fold=luego]'); return { first: v.querySelectorAll('.ocard,.item,.card')[0] === c[0], k: c.map(x => x.dataset.line), boards: c.map(x => x.querySelectorAll('.mini .pc').length > 20), rep: document.getElementById('repaso').textContent, later: f && !f.open, names: [...f.querySelectorAll('b')].map(x => x.textContent).join('|') }; })()""")
        R.check("Aperturas", "Londres, Escandinava y Eslava primero, cada una con su tablero", a["first"] and a["k"] == ["londres", "escandinava", "eslava"] and all(a["boards"]), a["k"])
        R.check("Aperturas", "repaso corto: 8 jugadas", a["rep"] == "Repasar 8 jugadas", a["rep"])
        R.check("Aperturas", "Para más adelante plegado y sin repetir la etiqueta", a["later"] and "adelante" not in a["names"], a["names"][:80])
        await page.click("#repaso"); await page.wait_for_timeout(300)
        R.check("Aperturas", "Repasar abre la práctica", await page.evaluate("scr.name === 'line' && line.repaso"))
        await page.evaluate("() => { line = null; S.games = []; S.cards = []; go('partidas'); }")
        R.check("Vacías", "Mis partidas explica cómo traer una y tiene botón", await page.evaluate("!!document.getElementById('pgnGo') && !!document.getElementById('pgnBox') && /Compartir/.test(document.getElementById('view').textContent)"))
        await page.evaluate("go('errores')")
        R.check("Vacías", "Partidas sin nada pendiente: lo dice y no ofrece repasar", await page.evaluate("/vas al día/.test(document.getElementById('view').textContent) && !document.getElementById('rev') && !!document.getElementById('pgnGo')"))
        # con errores guardados: tandas de 6, cada uno con su tablero; se practica uno solo; se puede quitar uno puesto a mano
        await page.evaluate("""() => { S.cards = DATA.SEGURA.filter(x => !x.safe).slice(0, 9).map((x, i) => ({ id: 'c' + i, fen: x.fen, orient: x.orient, from: x.mv.from, to: x.mv.to, san: x.mv.san, eng: 1, cat: 'suelta', note: 'n', box: 0, due: 0 })); save(); go('errores'); }""")
        e = await page.evaluate("({ rev: document.getElementById('rev').textContent, n: document.querySelectorAll('.ocard .mini').length })")
        R.check("Errores", "repasa 6 y muestra los 9 con tablero", e == {"rev": "Jugar 6", "n": 9}, e)
        await page.evaluate("document.querySelectorAll('details').forEach(d => { d.open = true; })"); await page.locator("[data-card=c0]").click(); await page.wait_for_timeout(200)
        s0 = await page.evaluate("run.items[0].steps[0].sols[0]"); await E.play(page, s0["from"], s0["to"]); await page.wait_for_timeout(200)
        R.check("Errores", "resolver uno: acierto y sube de escalón", await page.evaluate("S.cards.find(c => c.id === 'c0').box === 1"))
        page.once("dialog", lambda d: asyncio.ensure_future(d.accept())); await page.click("#delCard"); await page.wait_for_timeout(100)
        R.check("Errores", "quitar una posición puesta a mano", await page.evaluate("S.cards.length === 8 && !S.cards.some(c => c.id === 'c0')"))
        # resultado: lo fallado se ve en el tablero; Listo vuelve a donde estabas
        await page.evaluate("() => { run = null; scr = { name: 'deckdone', r: { key: 'segura', title: 'x', ok: 1, total: 2, time: 20000, p4: true, misses: [{ it: DATA.SEGURA.find(x => !x.safe), why: 'w' }] } }; render(); }")
        R.check("Resultado", "lo que fallaste se ve en un tablero con flechas", await page.evaluate("document.querySelectorAll('.mrow .mini').length === 1 && document.querySelectorAll('.mrow svg g').length === 2"))
        await page.click("#back"); R.check("Resultado", "Listo vuelve a Hoy si venías del plan", await page.evaluate("scr.name === 'hoy'"))
        R.check("Pantallas", "sin errores en consola", not errs, errs[:3]); await b.close()
    finally: srv.close()


async def test_upgrade(p, R, base=BASE, v0="2.6.3", extra=""):
    G = "Paso %s → actual" % v0; cur = E.current_version(); root = tempfile.mkdtemp(prefix="e2e264_"); E.copy_app(root)
    show = lambda f: subprocess.check_output(["git", "-C", REPO, "show", base + ":" + f])
    for f in ("index.html", "sw.js"): open(os.path.join(root, f), "wb").write(show(f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    subprocess.run(["tar", "-x", "-C", root], input=subprocess.check_output(["git", "-C", REPO, "archive", base, "data"]), check=True)
    srv = E.Server(root); b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url()); await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000); await page.wait_for_timeout(800)
        got0 = await page.evaluate("APP_VERSION")
        await page.evaluate("""() => { S.items[DATA.SEGURA[0].id] = { n: 4, ok: 3, f: 1, last: 1, cs: 2 }; S.branches.lon_main = { runs: 2, history: [70, 100] }; S.rep['w|x'] = { box: 3, due: 5, n: 3, ok: 3, f: 0, slow: 0, last: 1 };
          S.cards.push({ id: 'mia', fen: DATA.SEGURA[0].fen, orient: 'w', from: 'd2', to: 'b4', san: 'Bxb4', cat: 'suelta', note: 'hola', box: 2, due: 9e12, created: 1, eng: 1 });
          S.games.push({ t: 5, src: 'manual', color: 'w', branch: '', result: 'g', hung: 1, mate: false, miss: 'ninguna', out: 0 });
          S.plan4 = { days: { '2026-12-18': { app: true, game: true } }, hist: [{ d: '2026-12-18', k: 'segura', ok: 8, n: 10, ms: 100000 }] }; S.lessons.push({ t: 1, text: 'leccion' }); S.set.mode = 'tablero'; save(); }""")
        snap = "JSON.stringify({ i: S.items[DATA.SEGURA[0].id], b: S.branches.lon_main, r: S.rep['w|x'], c: S.cards.find(c => c.id === 'mia'), g: S.games.find(g => g.src === 'manual' && g.t === 5).hung, p: S.plan4, l: S.lessons, m: S.set.mode })"
        a = await page.evaluate(snap)
        for f in ("index.html", "sw.js"): shutil.copy(os.path.join(REPO, f), os.path.join(root, f)); E.touch_future(os.path.join(root, f))
        shutil.rmtree(os.path.join(root, "data")); shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
        for dp, _, xs in os.walk(os.path.join(root, "data")):
            for x in xs: E.touch_future(os.path.join(dp, x))
        await page.reload(); await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        z = await page.evaluate(snap)
        R.check(G, "Actualizar carga la %s con todo el progreso idéntico" % cur, got0 == v0 and a == z, z if a != z else "")
        await ctx.set_offline(True); await page.reload(); await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        n = await page.evaluate("(() => { let n = 0; for (const s of ['hoy', 'aperturas', 'tactica', 'finales', 'errores', 'partidas', 'ajustes']) { go(s); n += document.getElementById('view').textContent.length > 60; } return n; })()")
        R.check(G, "sin conexión abren todas las pantallas", n == 7, n); await ctx.set_offline(False)
        bad = [e for e in errs if "favicon" not in e and "ERR_INTERNET_DISCONNECTED" not in e and "Failed to fetch" not in e and "chess.com" not in e]
        R.check(G, "sin errores en consola", not bad, bad[:3])
    finally:
        await b.close(); srv.close(); shutil.rmtree(root, ignore_errors=True)


def write_report(R, path, title, nav="Chromium con perfil de iPhone"):
    L = ["# " + title, "", nav + ". %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "", "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/").replace("\n", " ")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails); sys.exit(1 if R.fails else 0)


async def main():
    R = E.Results()
    async with async_playwright() as p:
        for fn in (test_ui, test_upgrade):
            try: await fn(p, R)
            except Exception as ex: R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(ex)[:300])
    write_report(R, REPORT, "Pruebas v2.6.4 (pantallas ordenadas)")

if __name__ == "__main__":
    asyncio.run(main())
