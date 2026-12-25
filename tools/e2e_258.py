#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.5.8 (mapa de la apertura en la ficha del Londres y la Escandinava).

  1. Datos: op.mapa en londres y escandinava; cada tablero es una posición de su rama (rama + jugadas);
     el tronco es el comienzo de las dos ramas; tools/mapa_258.py reproduce data/ exacto; respecto de la 2.5.7
     solo cambian repertorio/londres.json y repertorio/escandinava.json.
  2. Ficha: el mapa sale primero, con tronco, momento de decidir, variantes A y B (tablero con flechas, qué haces
     y por qué), la diferencia en una frase y el final común con el plan (una sola entrada al plan).
     "Practicar la variante" abre esa rama. Las aperturas sin mapa (Eslava) quedan como antes.
  3. Paso real 2.5.7 → 2.5.8 con el aviso "Hay una versión nueva", progreso intacto y sin conexión.

Uso: python tools/e2e_258.py   (informe en tools/e2e_258_report.md)
"""
import asyncio, json, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
import datos
import chess
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_258_report.md")
BASE_257 = "a1c9edb"  # main con la 2.5.7 publicada (merge del PR #14)
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""
CHANGED_FILES = {"repertorio/londres.json", "repertorio/escandinava.json"}


def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", rev + ":" + path])


def root_257():
    root = tempfile.mkdtemp(prefix="e2e258_")
    E.copy_app(root)
    for f in ("index.html", "sw.js"):
        open(os.path.join(root, f), "wb").write(git_show(BASE_257, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    subprocess.run(["tar", "-x", "-C", root], input=subprocess.check_output(["git", "-C", REPO, "archive", BASE_257, "data"]), check=True)
    return root


def deploy_current(root):
    for f in ("index.html", "sw.js"):
        shutil.copy(os.path.join(REPO, f), os.path.join(root, f)); E.touch_future(os.path.join(root, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
    for dp, _, fs in os.walk(os.path.join(root, "data")):
        for x in fs: E.touch_future(os.path.join(dp, x))


def test_static(R):
    G = "Datos"
    D = datos.load_data(REPO)
    probs = []
    for key in ("londres", "escandinava"):
        op = next(o for o in D["REP"] if o["key"] == key)
        M = op.get("mapa")
        if not M or len(M["variantes"]) != 2:
            probs.append(key + ": sin mapa de 2 variantes"); continue
        tr = [x for x in M["tronco"]["jugadas"].replace(".", ". ").split() if not x[0].isdigit()]
        for v in M["variantes"]:
            br = next(b for b in op["branches"] if b["id"] == v["rama"])
            b = chess.Board(); found = False
            for m in br["moves"]:
                if b.fen() == v["fen"]: found = True; break
                b.push_san(m["n"])
            if not found and b.fen() != v["fen"]: probs.append("%s: el tablero no es una posición de %s" % (key, v["rama"]))
            if [m["n"] for m in br["moves"][:len(tr)]] != tr: probs.append("%s: el tronco no es el comienzo de %s" % (key, v["rama"]))
            for a in v["flechas"]:
                chess.parse_square(a[0]); chess.parse_square(a[1])
            for f in ("si", "tu", "porque", "pie"):
                if not v.get(f): probs.append("%s %s: falta %s" % (key, v["rama"], f))
        if "—" in json.dumps(M, ensure_ascii=False): probs.append(key + ": raya larga")
    R.check(G, "mapas del Londres y la Escandinava: tableros de sus ramas, tronco común, textos completos", not probs, probs)
    changed = [f for f in datos.old_files(REPO)
               if subprocess.check_output(["git", "-C", REPO, "show", BASE_257 + ":data/" + f]) != open(os.path.join(REPO, "data", f), "rb").read()]
    later = {x[len("data/"):] for x in subprocess.check_output(["git", "-C", REPO, "diff", "--name-only", "c0b7865", "--", "data"], text=True).split()}  # lo que cambiaron versiones posteriores
    R.check(G, "respecto de la 2.5.7 solo cambian los 2 archivos del repertorio (más lo de versiones posteriores)", CHANGED_FILES <= set(changed) <= CHANGED_FILES | later, changed)
    tmp = tempfile.mkdtemp(prefix="m258_")
    try:
        work = os.path.join(tmp, "repo"); os.makedirs(os.path.join(work, "tools"))
        subprocess.run(["tar", "-x", "-C", work], input=subprocess.check_output(["git", "-C", REPO, "archive", BASE_257, "data"]), check=True)
        for f in ("datos.py", "mapa_258.py"):
            shutil.copy(os.path.join(REPO, "tools", f), os.path.join(work, "tools", f))
        subprocess.run([sys.executable, os.path.join(work, "tools", "mapa_258.py")], check=True, capture_output=True)
        # Versiones posteriores que tocan estos archivos se aplican encima, en orden (2.5.9: rama 2.Qf3).
        for later in ("rama_259.py", "errores_261.py", "laminas_262.py", "textos_aperturas_292.py", "ajustes_2110.py"):  # 2.6.1: errores creíbles (usa tools/errores_261_datos.json)
            if os.path.exists(os.path.join(REPO, "tools", later)):
                shutil.copy(os.path.join(REPO, "tools", later), os.path.join(work, "tools", later))
                if later == "rama_259.py": shutil.copy(os.path.join(REPO, "tools", "fines_292.py"), os.path.join(work, "tools", "fines_292.py"))  # los textos finales (2.9.2)
                if later == "errores_261.py": [shutil.copy(os.path.join(REPO, "tools", x), os.path.join(work, "tools", x)) for x in ("errores_261_datos.json", "tablero.py")]
                if later == "textos_aperturas_292.py": [shutil.copy(os.path.join(REPO, "tools", x), os.path.join(work, "tools", x)) for x in ("igual_292_datos.json",)]
                if later == "ajustes_2110.py": shutil.copy(os.path.join(REPO, "tools", "buenas_2110_datos.json"), os.path.join(work, "tools", "buenas_2110_datos.json"))
                subprocess.run([sys.executable, os.path.join(work, "tools", later)], check=True, capture_output=True)
        same = all(open(os.path.join(work, "data", f), "rb").read() == open(os.path.join(REPO, "data", f), "rb").read() for f in CHANGED_FILES)
        R.check(G, "tools/mapa_258.py (y lo posterior) sobre la 2.5.7 reproduce exactamente data/", same)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


async def test_card(page, R):
    G = "Ficha"
    for key, plan in (("londres", "londres"), ("escandinava", "escandinava")):
        await page.evaluate("k => go('linecard', { key: k })", key)
        await page.wait_for_timeout(300)
        info = await page.evaluate("""k => { const m = document.querySelector('.card.mapa'); const op = ALL_LINES[k]; if (!m) return null;
          return { first: [...document.querySelectorAll('#view .card')].filter(c => !c.classList.contains('lam') && !c.closest('details:not([data-fold=mapa])'))[0] === m, vars: m.querySelectorAll('.mp-var').length, boards: m.querySelectorAll('.mini').length,
            arrows: [...m.querySelectorAll('.mp-var')].map(x => x.querySelectorAll('svg.arrows g').length),
            q: m.querySelector('.mp-q').textContent, diff: m.querySelector('.mp-diff').textContent, trunk: m.querySelector('.mp-trunk b').textContent,
            plans: [...document.querySelectorAll('#view [data-plan]')].map(b => b.dataset.plan), planCards: document.querySelectorAll('#view .plan-link').length,
            dos: [...m.querySelectorAll('.mp-do')].map(x => x.textContent), coords: m.querySelectorAll('.mini .c').length,
            want: op.mapa.variantes.map(v => v.flechas.length), wq: op.mapa.pregunta, wd: op.mapa.diferencia }; }""", key)
        ok = (info and info["first"] and info["vars"] == 2 and info["boards"] == 2 and info["arrows"] == info["want"] and info["wq"] in info["q"]
              and info["wd"] in info["diff"] and info["plans"] == [plan] and info["planCards"] == 0 and all(d.startswith("Tú:") for d in info["dos"]) and info["coords"] == 32)
        R.check(G, "%s: mapa primero, 2 variantes con tablero, flechas y coordenadas, diferencia y una sola entrada al plan" % key, ok, info)
        for i in (0, 1):
            await page.evaluate("k => go('linecard', { key: k })", key)
            await page.wait_for_timeout(200)
            want = await page.evaluate("a => ALL_LINES[a.k].mapa.variantes[a.i].rama", {"k": key, "i": i})
            await page.evaluate("document.querySelectorAll('details').forEach(d => { d.open = true; })")  # v2.6.4: el mapa va plegado
            await page.locator(".mp-var button[data-mapa-b]").nth(i).click()
            await page.wait_for_function("line && line.br", timeout=4000)
            got = await page.evaluate("line.br.id")
            R.check(G, "%s: Practicar la variante %s abre %s" % (key, "AB"[i], want), got == want, got)
            await page.evaluate("() => { line = null; go('hoy'); }")
        await page.evaluate("k => go('linecard', { key: k })", key)
        await page.wait_for_timeout(200)
        await page.locator(".card.mapa [data-plan]").click()
        await page.wait_for_timeout(300)
        R.check(G, "%s: el final del mapa abre el plan de medio juego" % key, await page.evaluate("k => scr.k === k && !!document.querySelector('.plan-title h2')", plan))
    await page.evaluate("go('linecard', { key: 'eslava' })")
    await page.wait_for_timeout(250)
    e = await page.evaluate("({ mapa: !!document.querySelector('.card.mapa'), planCards: document.querySelectorAll('#view .plan-link').length })")
    R.check(G, "Eslava (sin mapa) queda como antes: con su tarjeta de plan", not e["mapa"] and e["planCards"] == 1, e)
    await page.evaluate("go('hoy')")


async def test_ui(p, R):
    srv = E.Server(REPO)
    b, ctx, page, errs = await E.new_ctx(p, CHROME)
    try:
        await E.boot(page, srv.url())
        try:
            await test_card(page, R)
        except Exception as ex:
            R.check("Ficha", "la prueba terminó sin excepción", False, repr(ex)[:300])
        await page.set_viewport_size({"width": 375, "height": 667})
        await page.evaluate("go('linecard', { key: 'escandinava' })")
        await page.wait_for_timeout(250)
        w = await page.evaluate("(() => { const v = document.getElementById('view'); return { sw: v.scrollWidth, cw: v.clientWidth, mini: Math.round(document.querySelector('.card.mapa .mini').getBoundingClientRect().width) }; })()")
        R.check("Pantalla chica", "iPhone SE: el mapa no desborda a lo ancho y los tableros se ven enteros", w["sw"] <= w["cw"] and w["mini"] >= 250, w)
        await page.set_viewport_size(E.IPHONE["viewport"])
        await E.test_smoke(page, errs, R)
        R.check("General", "sin errores en consola", len(errs) == 0, errs[:3])
    finally:
        await b.close(); srv.close()


async def test_upgrade(p, R):
    G = "Paso 2.5.7 → actual"
    cur = E.current_version()
    root = root_257(); srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        await page.evaluate("() => { S.items.pl_l2_hist = { n: 1, ok: 1, f: 0, last: 1, cs: 1 }; S.branches.lon_main = { runs: 3, history: [80, 90, 100] }; save(); }")
        deploy_current(root)
        await page.reload()
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=15000)
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        R.check(G, "con la 2.5.7 abierta aparece Hay una versión nueva", v0 == "2.5.7" and "versión nueva" in (await E.text(page, "#upd") or ""), v0)
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st = await page.evaluate("""async () => ({ v: APP_VERSION, caches: (await caches.keys()).filter(k => k.indexOf('ajedrez-v') === 0),
          mapa: !!ALL_LINES.londres.mapa && !!ALL_LINES.escandinava.mapa, item: S.items.pl_l2_hist, br: S.branches.lon_main })""")
        R.check(G, "Actualizar carga la %s con su caché, los mapas y el progreso intacto" % cur,
                st["v"] == cur and st["caches"] == ["ajedrez-v" + cur] and st["mapa"] and st["item"]["n"] == 1 and st["br"]["runs"] == 3, st)
        await ctx.set_offline(True)
        await page.reload()
        await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        await page.evaluate("go('linecard', { key: 'londres' })")
        await page.wait_for_timeout(300)
        R.check(G, "sin conexión abre la %s y el mapa del Londres" % cur, await page.evaluate("APP_VERSION === '%s' && !!document.querySelector('.card.mapa .mini')" % cur))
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
    L = ["# Pruebas de extremo a extremo v2.5.8 (mapa de la apertura)", "",
         "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
