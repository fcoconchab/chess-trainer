#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.5.5 (E5: datos fuera de index.html). Playwright + Chrome con perfil de iPhone.

  1. Igualdad exacta: los datos que arma la app (loadData) y los que usa después de arrancar son idénticos,
     en el navegador, a los de la 2.5.4 (JSON.stringify igual, mismo orden de claves).
  2. Paso real 2.5.4 → 2.5.5: con la app 2.5.4 instalada se publica la 2.5.5; al volver a abrir aparece
     "Hay una versión nueva"; Actualizar carga la 2.5.5 completa y queda solo el caché nuevo.
  3. Sin conexión después de actualizar: abre igual (index.html y datos salen juntos de la copia guardada).
  4. Si falta un archivo de datos: mensaje claro con Reintentar, nunca pantalla en blanco.
  5. Coherencia: versión de sw.js = APP_VERSION, índice completo y formato estándar (tools/datos.py).

Uso: python tools/e2e_255.py   (informe en tools/e2e_255_report.md). Complementa a tools/e2e_254.py.
"""
import asyncio, os, re, shutil, subprocess, sys, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
import datos
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_255_report.md")
BASE_254 = "606c439"  # main con la 2.5.4 publicada (merge del PR #11)
# Claves de DATA que cambiaron a propósito después de la 2.5.5 (su cambio se prueba en el e2e de esa versión).
# 2.5.6: RADAR (pregunta 2 como jugada real, ver tools/radar_256.py y tools/e2e_256.py).
# 2.5.7: REP, PLAN y PLAN_META (ramas principales y planes de medio juego, ver tools/contenido_257.py y tools/e2e_257.py).
# 2.6.1: LATER y REP, solo el campo wrongs (tools/errores_261.py; e2e_261.py comprueba que nada más cambió).
CHANGED = ["RADAR", "REP", "PLAN", "PLAN_META", "SEGURA", "MOTIVOS", "CONVERTIR", "MATE1", "MATE2", "DEFEND", "CONCEPTOS"]  # desde SEGURA, en la 2.9.2: textos corregidos
GONE = ["LATER", "ESCANEO", "NADA", "CASTIGA", "REMONTAR"]  # salieron de la app en la 2.11.0


def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", rev + ":" + path])


def old_data_text():
    """DATA de la 2.5.4, tal como estaba en su index.html (una línea)."""
    for line in git_show(BASE_254, "index.html").decode("utf-8").split("\n"):
        if line.startswith("const DATA = "):
            return line[len("const DATA = "):].rstrip(";")
    raise ValueError("sin DATA en la 2.5.4")


def root_254():
    """Carpeta servida con la 2.5.4 tal como se publicó (index.html y sw.js de ese commit)."""
    root = tempfile.mkdtemp(prefix="e2e255_")
    E.copy_app(root)
    for f in ("index.html", "sw.js"):
        open(os.path.join(root, f), "wb").write(git_show(BASE_254, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)  # la 2.5.4 no tenía data/
    return root


def deploy_current(root):
    """Publica la versión actual del repo sobre la carpeta servida."""
    for f in ("index.html", "sw.js"):
        shutil.copy(os.path.join(REPO, f), os.path.join(root, f))
        E.touch_future(os.path.join(root, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
    for dp, _, fs in os.walk(os.path.join(root, "data")):
        for x in fs:
            E.touch_future(os.path.join(dp, x))


async def test_equal(p, chrome, R):
    G = "Igualdad"
    old = old_data_text()
    D = datos.load_data(REPO)
    O = json.loads(old)
    D2 = {k: v for k, v in D.items() if k not in datos.NEW_KEYS}
    for k in CHANGED: D2[k] = O[k]
    for k in GONE: O.pop(k)
    R.check(G, "Python: data/ rearmado es byte a byte la línea DATA de la 2.5.4 (salvo %s, cambiadas después, y %s, que ya no están)" % (", ".join(CHANGED), ", ".join(GONE)), datos.compact(D2) == datos.compact(O), "%d bytes" % len(old.encode()))
    srv = E.Server(REPO)
    root = root_254()
    srv_old = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, chrome)
    try:
        await E.boot(page, srv.url())
        raw = await page.evaluate("async a => { const D = await loadData(); const n = Object.keys(D).length; delete D.MOMENTOS; delete D.PARTIDAS; delete D.AMENAZAS; delete D.LINEAS; delete D.BUENAS; const O = JSON.parse(a.old); a.gone.forEach(k => delete O[k]); a.ch.forEach(k => { D[k] = O[k]; }); return { same: JSON.stringify(D) === JSON.stringify(O), keys: n }; }", {"old": old, "ch": CHANGED, "gone": GONE})
        R.check(G, "navegador: loadData() es idéntico a DATA de la 2.5.4 (mismo orden, salvo %s)" % ", ".join(CHANGED), raw["same"] and raw["keys"] == 19, raw)
        live_new = await page.evaluate("JSON.stringify(DATA)")
        await E.boot(page, srv_old.url())
        v_old = await page.evaluate("APP_VERSION")
        live_old = await page.evaluate("JSON.stringify(DATA)")
        Ln, Lo = json.loads(live_new), json.loads(live_old)
        for k in GONE: Lo.pop(k, None)
        for k in CHANGED: Ln[k] = Lo[k]
        for k in datos.NEW_KEYS: Ln.pop(k, None)
        R.check(G, "navegador: DATA ya arrancada la app es idéntico en 2.5.4 y en la actual (salvo %s)" % ", ".join(CHANGED), v_old == "2.5.4" and json.dumps(Ln, ensure_ascii=False) == json.dumps(Lo, ensure_ascii=False), "%d caracteres" % len(live_new))
        R.check(G, "sin errores en consola", not errs, errs[:3])
    finally:
        await b.close()
        srv.close()
        srv_old.close()
        shutil.rmtree(root, ignore_errors=True)


async def test_upgrade(p, chrome, R):
    G = "Paso 2.5.4 → actual"
    cur = E.current_version()
    root = root_254()
    srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, chrome, sw=True)
    try:
        await E.boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        deploy_current(root)
        # reabrir la app (como al tocar el ícono): la 2.5.4 abre desde su copia y detecta la versión nueva
        await page.reload()
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=15000)
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        v_banner = await page.evaluate("APP_VERSION")
        R.check(G, "con la 2.5.4 abierta aparece Hay una versión nueva", v0 == "2.5.4" and v_banner == "2.5.4", (v0, v_banner))
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st = await page.evaluate("""async () => ({ v: APP_VERSION, keys: Object.keys(DATA).length, lines: Object.keys(ALL_LINES).length, on: document.getElementById('upd').classList.contains('on'),
          caches: (await caches.keys()).filter(k => k.indexOf('ajedrez-v') === 0) })""")
        R.check(G, "Actualizar carga la %s completa, sin aviso y solo con su caché" % cur, st["v"] == cur and st["keys"] == 19 and st["lines"] == 4 and not st["on"] and st["caches"] == ["ajedrez-v" + cur], st)
        cached = await page.evaluate("""async () => { const c = await caches.open('ajedrez-v' + APP_VERSION); return (await c.keys()).map(r => new URL(r.url).pathname.split('/').slice(-2).join('/') + new URL(r.url).search); }""")
        n_data = sum(1 for u in cached if "?v=" + cur in u)
        R.check(G, "la copia guardada tiene index.html y los %d archivos de datos con ?v=%s" % (len(datos.files_of(datos.load_index(REPO))) + 1, cur),
                n_data == len(datos.files_of(datos.load_index(REPO))) + 1 and any(u.endswith("index.html") for u in cached), "%d datos" % n_data)
        # sin conexión: abre igual
        await ctx.set_offline(True)
        await page.reload()
        await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        off = await page.evaluate("({ v: APP_VERSION, keys: Object.keys(DATA).length })")
        R.check(G, "sin conexión abre igual (index y datos desde la copia guardada)", off["v"] == cur and off["keys"] == 19, off)
        await ctx.set_offline(False)
        await page.evaluate("() => { go('aperturas'); }")
        await page.wait_for_timeout(300)
        bad = [e for e in errs if "favicon" not in e and "ERR_INTERNET_DISCONNECTED" not in e]
        R.check(G, "sin errores en consola", not bad, bad[:3])
    finally:
        await b.close()
        srv.close()
        shutil.rmtree(root, ignore_errors=True)


async def test_missing(p, chrome, R):
    G = "Falla de datos"
    root = tempfile.mkdtemp(prefix="e2e255m_")
    E.copy_app(root)
    os.remove(os.path.join(root, "data", "radar.json"))
    srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, chrome)
    try:
        await page.goto(srv.url())
        await page.wait_for_function("document.querySelector('#view h3')", timeout=10000)
        t = await E.text(page, "#view")
        R.check(G, "si falta un archivo: mensaje claro y Reintentar (no pantalla en blanco)", "No pude cargar los datos" in t and "radar.json" in t and await page.locator("#view button", has_text="Reintentar").count() == 1, t[:120])
    finally:
        await b.close()
        srv.close()
        shutil.rmtree(root, ignore_errors=True)


def test_static(R):
    G = "Coherencia"
    html = open(os.path.join(REPO, "index.html"), encoding="utf-8").read()
    sw = open(os.path.join(REPO, "sw.js"), encoding="utf-8").read()
    v_html = re.search(r'const APP_VERSION = "([^"]+)";', html).group(1)
    v_sw = re.search(r"const VERSION = '([^']+)';", sw).group(1)
    R.check(G, "sw.js y index.html declaran la misma versión", v_html == v_sw, (v_html, v_sw))
    R.check(G, "index.html ya no trae DATA adentro", "const DATA = {" not in html and len(html.encode()) < 500000, "%d bytes" % len(html.encode()))
    _, probs = datos.check(REPO)
    R.check(G, "índice completo y todos los archivos en formato estándar (indentados)", not probs, probs[:3])
    one_line = [f for f in datos.files_of(datos.load_index(REPO)) if open(os.path.join(REPO, "data", f), encoding="utf-8").read().count("\n") < 3]
    R.check(G, "ningún archivo de datos va en una sola línea", not one_line, one_line)


async def main():
    chrome = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""
    R = E.Results()
    test_static(R)
    async with async_playwright() as p:
        for fn in (test_equal, test_upgrade, test_missing):
            try:
                await fn(p, chrome, R)
            except Exception as e:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(e)[:300])
    L = ["# Pruebas de extremo a extremo v2.5.5 (datos fuera de index.html)", "",
         "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", d.replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
