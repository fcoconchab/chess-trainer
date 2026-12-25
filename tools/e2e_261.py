#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.6.1 (errores creíbles en Aperturas).

  1. Datos: tools/errores_261.py --check reproduce data/; respecto de la 2.6.0 solo cambian los errores (las jugadas,
     alternativas, textos de cada jugada y finales de rama quedan iguales); quedan pocos errores de borde con fórmula.
  2. App: en el modo guiado de la rama 2.Qf3 y de la línea principal, ninguna opción es una jugada de borde (b5, g5...);
     al elegir un error nuevo sale su texto y "Ver el castigo".
  3. Paso real 2.6.0 → 2.6.1 con "Hay una versión nueva" y el progreso intacto.

Uso: python tools/e2e_261.py   (informe en tools/e2e_261_report.md)
"""
import asyncio, glob, json, os, re, shutil, subprocess, sys, tempfile, io, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
import errores_261 as X
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_261_report.md")
BASE_260 = "3fc767f"
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""


def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", rev + ":" + path])


def strip(o):
    return json.loads(json.dumps(o), object_hook=lambda d: {k: v for k, v in d.items() if k not in ("wrongs", "laminas")})


def test_static(R):
    G = "Datos"
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "errores_261.py"), "--check"], capture_output=True, text=True)
    R.check(G, "errores_261.py --check: data/ coincide con los resultados guardados del motor", r.returncode == 0, r.stdout.strip())
    diff = []
    for f in sorted(glob.glob(os.path.join(REPO, "data", "repertorio", "*.json")) + glob.glob(os.path.join(REPO, "data", "mas-adelante", "*.json"))):
        rel = os.path.relpath(f, REPO)
        if E.esqueleto(strip(json.load(open(f, encoding="utf-8")))) != E.esqueleto(strip(json.loads(git_show(BASE_260, rel)))): diff.append(rel)
    other = [x for x in subprocess.check_output(["git", "-C", REPO, "diff", "--name-only", BASE_260, "--", "data"], text=True).split() if "/repertorio/" not in x and "/mas-adelante/" not in x and x not in {"data/indice.json", "data/momentos.json", "data/partidas.json", "data/amenazas.json", "data/lineas.json"} | E.TEXTOS_292]  # 2.7.0 y 2.9.2
    R.check(G, "respecto de la 2.6.0 solo cambian los errores (ramas, textos y finales iguales; ningún otro archivo)", not diff and not other, (diff, other))
    edge = tot = two = 0
    for f in glob.glob(os.path.join(REPO, "data", "repertorio", "*.json")) + glob.glob(os.path.join(REPO, "data", "mas-adelante", "*.json")):
        for b in json.load(open(f, encoding="utf-8"))["branches"]:
            for m in b["moves"]:
                if not m["isUser"]: continue
                tot += 1; ws = m.get("wrongs", []); two += len(ws) >= 2
                edge += sum(1 for w in ws if X.replaceable(w))
    R.check(G, "quedan menos de 80 errores de borde (antes 374) y casi todas las jugadas tienen 2 opciones malas", edge < 80 and two >= 0.95 * tot, "borde %d · con 2: %d de %d" % (edge, two, tot))


async def guided_opts(page, key, bid, upto):
    await page.evaluate("""a => { S.set.auto = false; line = null; run = null; const op = ALL_LINES[a.key];
      startLine(a.key, { branch: op.branches.find(b => b.id === a.bid), mode: 'guiado' }); }""", {"key": key, "bid": bid})
    seen = []
    for _ in range(upto):
        await E.wait_q(page)
        opts = await page.evaluate("[...document.querySelectorAll('#opts .opt')].map(b => b.textContent.replace(/^\\d+/, '').trim())")
        q = await page.evaluate("({ fen: line.ch.fen(), mv: line.q.mv.n, alt: (line.q.mv.alt || []).map(x => x.n), wrongs: line.q.mv.wrongs || [] })")
        seen.append((opts, q))
        await page.evaluate("lineJudge(null, null, line.q.mv.n)"); await page.wait_for_timeout(200)
        if await page.locator("#next").count(): await page.click("#next")
        await page.wait_for_timeout(250)
        if await page.evaluate("!line || !!(document.getElementById('finish') && document.getElementById('finish').innerHTML.length)"): break
    return seen


async def test_ui(p, R):
    G = "Guiado"
    srv = E.Server(REPO)
    b, ctx, page, errs = await E.new_ctx(p, CHROME)
    cache = json.load(open(X.CACHE, encoding="utf-8"))
    def left(q):  # error de borde con fórmula que quedó aunque el motor tenía una alternativa creíble sin usar
        cands = [c["n"] for c in cache.get(" ".join(q["fen"].split()[:4]), {}).get("c", [])]
        used = {q["mv"]} | set(q["alt"]) | {w["n"] for w in q["wrongs"]}
        return [w["n"] for w in q["wrongs"] if X.replaceable(w)] if any(c not in used for c in cands) else []
    try:
        await E.boot(page, srv.url())
        for key, bid, n in (("escandinava", "sc_2qf3", 7), ("escandinava", "sc_nf3", 12), ("londres", "lon_main", 8)):
            seen = await guided_opts(page, key, bid, n)
            bad = [x for opts, q in seen for x in left(q)]
            R.check(G, "%s: %d preguntas, sin errores de borde de fórmula donde había uno creíble, y 2 o más opciones" % (bid, len(seen)),
                    seen and not bad and all(len(o) >= 2 for o, q in seen), (bad, [o for o, q in seen][:4]))
        await page.evaluate("""() => { S.set.auto = false; line = null; const op = ALL_LINES.escandinava;
          startLine('escandinava', { branch: op.branches.find(b => b.id === 'sc_2qf3'), mode: 'tablero' }); }""")
        await E.wait_q(page)
        w = await page.evaluate("line.q.mv.wrongs.find(x => /\\? \\S+: /.test(x.why) && !/^b5/.test(x.n))")
        if w:
            await page.evaluate("s => lineJudge(null, null, s)", w["n"]); await page.wait_for_timeout(300)
            fb = await E.text(page, "#fb")
            R.check(G, "1...%s (error nuevo): sale su texto y 'Ver el castigo'" % w["n"], fb and w["why"] in fb and await page.locator("#seePun").count() == 1, fb)
        else:
            R.check(G, "1...d5 tiene un error nuevo con réplica", False, await page.evaluate("line.q.mv.wrongs"))
        await page.evaluate("() => { line = null; go('hoy'); }")
        R.check("General", "sin errores en consola", not errs, errs[:3])
    finally:
        await b.close(); srv.close()


async def test_upgrade(p, R):
    G = "Paso 2.6.0 → actual"
    cur = E.current_version()
    root = tempfile.mkdtemp(prefix="e2e261_"); E.copy_app(root)
    for f in ("index.html", "sw.js"): open(os.path.join(root, f), "wb").write(git_show(BASE_260, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    subprocess.run(["tar", "-x", "-C", root], input=subprocess.check_output(["git", "-C", REPO, "archive", BASE_260, "data"]), check=True)
    srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        await page.evaluate("() => { S.items[DATA.SEGURA[0].id] = { n: 4, ok: 3, f: 1, last: 1, cs: 2 }; S.plan4 = { days: { [dayKey()]: { app: true, game: true } }, hist: [{ d: dayKey(), k: 'segura', ok: 8, n: 10, ms: 100000 }] }; save(); }")
        for f in ("index.html", "sw.js"):
            shutil.copy(os.path.join(REPO, f), os.path.join(root, f)); E.touch_future(os.path.join(root, f))
        shutil.rmtree(os.path.join(root, "data")); shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
        for dp, _, fs in os.walk(os.path.join(root, "data")):
            for x in fs: E.touch_future(os.path.join(dp, x))
        await page.reload()
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        R.check(G, "con la 2.6.0 abierta aparece Hay una versión nueva", v0 == "2.6.0", v0)
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st = await page.evaluate("({ v: APP_VERSION, s: S.items[DATA.SEGURA[0].id], p: S.plan4, done: (document.querySelector('#plan4 .p4-done') || {}).textContent || '' })")
        R.check(G, "Actualizar carga la %s con el progreso y el plan del día intactos" % cur, st["v"] == cur and st["s"]["n"] == 4 and st["p"]["days"] and st["done"].startswith("Hecho hoy"), st)
        bad = [e for e in errs if "favicon" not in e]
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
    L = ["# Pruebas de extremo a extremo v2.6.1 (errores creíbles en Aperturas)", "",
         "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
