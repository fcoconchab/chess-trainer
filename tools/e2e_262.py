#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.6.2 (láminas: cada apertura en el tablero).

  1. Datos: laminas_262.py --check; respecto de la 2.6.1 solo se agrega el campo laminas en las 14 aperturas.
  2. App: en las 14 aperturas se recorre cada cuadro de las cuatro pestañas (tablero, texto, jugada en palabras, sin errores);
     Siguiente y Anterior; el último botón abre la práctica; el texto queda plegado; el final de una rama abre en Tu plan;
     cabe sin desborde y el botón Siguiente se ve sin bajar (iPhone y iPhone SE); el alto se corrige solo en la app instalada.
  3. Paso real 2.6.1 → 2.6.2 con el progreso intacto y sin conexión.

Uso: python tools/e2e_262.py   (informe en tools/e2e_262_report.md)
"""
import asyncio, glob, json, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
import e2e_257
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_262_report.md")
BASE = "084d0cf"  # rama v2.6.1 (PR #18)
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""


def git_show(path): return subprocess.check_output(["git", "-C", REPO, "show", BASE + ":" + path])


def test_static(R):
    G = "Datos"
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "laminas_262.py"), "--check"], capture_output=True, text=True)
    R.check(G, "laminas_262.py --check: data/ tiene las láminas tal cual", r.returncode == 0, r.stdout.strip())
    fs = [os.path.relpath(f, REPO) for f in glob.glob(REPO + "/data/repertorio/*.json") + glob.glob(REPO + "/data/mas-adelante/*.json")]
    bad = []
    for f in fs:
        d = json.load(open(os.path.join(REPO, f), encoding="utf-8")); L = d.pop("laminas", None)
        if not L or E.esqueleto(d) != E.esqueleto(json.loads(git_show(f))): bad.append(f)  # 2.9.2 corrigió textos
    other = [x for x in subprocess.check_output(["git", "-C", REPO, "diff", "--name-only", BASE, "--", "data"], text=True).split() if x not in fs and x not in {"data/indice.json", "data/momentos.json", "data/partidas.json", "data/amenazas.json", "data/lineas.json"} | E.TEXTOS_292]  # 2.7.0 y 2.9.2
    R.check(G, "las 14 aperturas tienen láminas y nada más cambió en data/", len(fs) == 14 and not bad and not other, (bad, other))


WALK = """() => { const bad = []; let n = 0;
  for (const k of Object.keys(ALL_LINES)) { go('linecard', { key: k });
    if (!document.querySelector('.card.lam')) { bad.push(k + ': sin láminas'); continue; }
    for (const [tab] of LAM_TABS) { const sh = lamSheets(ALL_LINES[k], tab); if (!sh.length) { bad.push(k + ':' + tab + ' vacía'); continue; }
      sh.forEach((s, i) => s.c.forEach((c, f) => { n++; LAM = { key: k, tab, i, f }; lamPaint();
        const el = document.querySelector('.card.lam'), id = [k, tab, i, f].join(':'); const say = el.querySelector('.lam-say').textContent;
        if (el.querySelectorAll('.mini .sq').length !== 64 || el.querySelectorAll('.mini .pc').length < 2) bad.push(id + ' tablero');
        if (!c.di || /undefined|null|NaN/.test(say)) bad.push(id + ' texto: ' + say.slice(0, 60));
        if (c.san && !/^(Rey|Dama|Torre|Alfil|Caballo|Peón|Enroque)/.test(sanWords(c.san))) bad.push(id + ' ' + c.san);
        if (el.scrollWidth > el.clientWidth + 1) bad.push(id + ' desborde'); })); } }
  return { n, bad, ops: Object.keys(ALL_LINES).length }; }"""


async def test_ui(p, R):
    G = "Láminas"; srv = E.Server(REPO)
    b, ctx, page, errs = await E.new_ctx(p, CHROME)
    try:
        await E.boot(page, srv.url())
        w = await page.evaluate(WALK)
        R.check(G, "14 aperturas, cuatro pestañas, cada cuadro con tablero, texto y jugada en palabras", w["ops"] == 14 and not w["bad"], (w["n"], w["bad"][:5]))
        W = await page.evaluate("['Qxb2+','O-O','Ngf3','exd5','Qc1#','O-O-O','Rfe1'].map(sanWords)")
        R.check(G, "la notación se dice en palabras", W == ["Dama come en b2, jaque", "Enroque corto", "Caballo a f3", "Peón come en d5", "Dama a c1, mate", "Enroque largo", "Torre a e1"], W)
        await page.evaluate("go('linecard', { key: 'londres' })"); await page.wait_for_timeout(200)
        first = await page.evaluate("document.querySelector('#view .card').classList.contains('lam') && LAM.tab === 'casa'")
        await page.click("[data-lam=next]"); await page.wait_for_timeout(400)
        t1 = await E.text(page, ".lam-mv b")
        await page.click("[data-lam=prev]"); await page.wait_for_timeout(100)
        R.check(G, "Londres abre con el tablero primero; Siguiente juega 'Peón a d4' y Anterior vuelve", first and t1 == "Peón a d4" and await page.evaluate("LAM.f === 0"), t1)
        await page.locator("[data-lam='tab:cuidado']").click(); await page.click("[data-lam=next]"); await page.wait_for_timeout(400)
        st = await page.evaluate("({ m: document.querySelector('.lam-mv b').textContent, w: document.querySelector('.lam-who').textContent, r: document.querySelectorAll('.lam svg.arrows g.r').length, l: document.querySelectorAll('.lam .sq.last').length })")
        R.check(G, "Cuidado 1: 'Rival · Dama a b6', flecha roja a b2 y casillas marcadas", st == {"m": "Dama a b6", "w": "Rival", "r": 1, "l": 2}, st)
        det = await page.evaluate("(() => { const d = document.querySelector('details.lam-txt'); return { open: d.open, t: d.textContent.includes('Trampa a evitar') }; })()")
        R.check(G, "el texto de antes sigue, plegado", det == {"open": False, "t": True}, det)
        await page.evaluate("() => { const s = lamSheets(ALL_LINES.londres, 'plan'); LAM = { key: 'londres', tab: 'plan', i: s.length - 1, f: s[s.length - 1].c.length - 1 }; lamPaint(); }")
        lab = await E.text(page, "[data-lam=next]"); await page.click("[data-lam=next]"); await page.wait_for_timeout(300)
        R.check(G, "el último botón dice Practicar y abre la práctica", "Practicar" in lab and await page.evaluate("scr.name === 'line' && line.key === 'londres'"), lab)
        await e2e_257.play_line(page, "londres", "lon_main")
        fin = await page.evaluate("({ lam: !!document.querySelector('#finish .card.lam'), tab: LAM && LAM.tab, end: /Dónde terminó esta variante/.test(document.getElementById('finish').textContent) })")
        R.check(G, "al terminar una rama: dónde terminó y las láminas abiertas en Tu plan", fin == {"lam": True, "tab": "plan", "end": True}, fin)
        await page.evaluate("() => { line = null; }")
        for vw, vh, nm in ((393, 760, "iPhone"), (375, 667, "iPhone SE")):
            await page.set_viewport_size({"width": vw, "height": vh})
            await page.evaluate("() => { go('linecard', { key: 'escandinava' }); lamAct('tab:cuidado'); }"); await page.wait_for_timeout(200)
            m = await page.evaluate("({ b: document.querySelector('[data-lam=next]').getBoundingClientRect().bottom, t: document.getElementById('tabbar').getBoundingClientRect().top, sw: document.getElementById('view').scrollWidth, cw: document.getElementById('view').clientWidth })")
            R.check("Pantalla", "%s: tablero y Siguiente a la vista sin bajar, sin desborde" % nm, m["b"] <= m["t"] and m["sw"] <= m["cw"], m)
        R.check("Pantalla", "en el navegador no se toca el alto", await page.evaluate("document.documentElement.style.height === ''"))
        R.check("General", "sin errores en consola", not errs, errs[:3])
    finally:
        await b.close(); srv.close()
    # app instalada (navigator.standalone) con el alto recortado, como en el iPhone
    srv = E.Server(REPO); b = await E.launch(p, CHROME)
    try:
        ctx = await b.new_context(viewport={"width": 402, "height": 818}, screen={"width": 402, "height": 874}, service_workers="block")
        await E.no_chesscom(ctx)
        await ctx.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true }); document.addEventListener('DOMContentLoaded', () => document.documentElement.style.setProperty('--sat', '59px'), { capture: true })")
        page = await ctx.new_page(); await E.boot(page, srv.url()); await page.evaluate("dispatchEvent(new Event('resize'))")
        h = await page.evaluate("Math.round(document.getElementById('app').getBoundingClientRect().height)")
        R.check("Pantalla", "app instalada con el alto recortado: ocupa el alto real (874)", h == 874, h)
    finally:
        await b.close(); srv.close()


async def test_upgrade(p, R):
    G = "Paso 2.6.1 → actual"; cur = E.current_version()
    root = tempfile.mkdtemp(prefix="e2e262_"); E.copy_app(root)
    for f in ("index.html", "sw.js"): open(os.path.join(root, f), "wb").write(git_show(f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    subprocess.run(["tar", "-x", "-C", root], input=subprocess.check_output(["git", "-C", REPO, "archive", BASE, "data"]), check=True)
    srv = E.Server(root); b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url()); await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000); await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        await page.evaluate("() => { S.items[DATA.SEGURA[0].id] = { n: 4, ok: 3, f: 1, last: 1, cs: 2 }; S.branches.lon_main = { runs: 2, history: [70, 100] }; save(); }")
        for f in ("index.html", "sw.js"): shutil.copy(os.path.join(REPO, f), os.path.join(root, f)); E.touch_future(os.path.join(root, f))
        shutil.rmtree(os.path.join(root, "data")); shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
        for dp, _, xs in os.walk(os.path.join(root, "data")):
            for x in xs: E.touch_future(os.path.join(dp, x))
        await page.reload()
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st = await page.evaluate("({ s: S.items[DATA.SEGURA[0].id].n, b: S.branches.lon_main.runs })")
        R.check(G, "Actualizar carga la %s con el progreso intacto" % cur, v0 == "2.6.1" and st == {"s": 4, "b": 2}, st)
        await ctx.set_offline(True); await page.reload()
        await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        await page.evaluate("go('linecard', { key: 'eslava' })")
        R.check(G, "sin conexión se ven las láminas de la Eslava", await page.evaluate("!!document.querySelector('.card.lam .mini')"))
        await ctx.set_offline(False)
        bad = [e for e in errs if "favicon" not in e and "ERR_INTERNET_DISCONNECTED" not in e]
        R.check(G, "sin errores en consola", not bad, bad[:3])
    finally:
        await b.close(); srv.close(); shutil.rmtree(root, ignore_errors=True)


async def main():
    R = E.Results(); test_static(R)
    async with async_playwright() as p:
        for fn in (test_ui, test_upgrade):
            try: await fn(p, R)
            except Exception as ex: R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(ex)[:300])
    L = ["# Pruebas de extremo a extremo v2.6.2 (láminas)", "", "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails); sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
