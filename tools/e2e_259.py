#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.5.9 (rama nueva de la Escandinava contra 2.Qf3).

  1. Datos: tools/rama_259.py --check (data/ tiene la rama tal cual); respecto de la 2.5.8 solo cambia
     repertorio/escandinava.json, y solo por la rama nueva (las demás ramas, el concepto y el mapa quedan iguales).
  2. App: la ficha de la Escandinava muestra la rama como "extra"; tocarla la abre; se juega entera en modo tablero
     y termina en tu 7...Nc6 con su propio plan (ownPlan: sin la tarjeta del plan c6-e6, que no corresponde);
     la línea principal sigue ofreciendo su plan; al jugar 2...e6 sale la explicación de tu partida.
  3. Paso real 2.5.8 → 2.5.9 con "Hay una versión nueva": progreso de ¿Es segura?, Radar y ramas intacto, y sin conexión.

Uso: python tools/e2e_259.py   (informe en tools/e2e_259_report.md)
"""
import asyncio, json, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
import e2e_257
import datos
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_259_report.md")
BASE_258 = "c0b7865"  # main con la 2.5.8 publicada (merge del PR #15)
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""
BID = "sc_2qf3"


def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", rev + ":" + path])


def root_258():
    root = tempfile.mkdtemp(prefix="e2e259_")
    E.copy_app(root)
    for f in ("index.html", "sw.js"):
        open(os.path.join(root, f), "wb").write(git_show(BASE_258, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    subprocess.run(["tar", "-x", "-C", root], input=subprocess.check_output(["git", "-C", REPO, "archive", BASE_258, "data"]), check=True)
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
    r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "rama_259.py"), "--check"], capture_output=True, text=True)
    R.check(G, "rama_259.py --check: data/ tiene la rama tal cual", r.returncode == 0, r.stdout.strip())
    changed = subprocess.check_output(["git", "-C", REPO, "diff", "--name-only", BASE_258, "--", "data"], text=True).split()
    later = subprocess.check_output(["git", "-C", REPO, "diff", "--name-only", "765c533", "--", "data"], text=True).split()  # versiones posteriores
    R.check(G, "respecto de la 2.5.8 solo cambia data/repertorio/escandinava.json (más lo de versiones posteriores)", "data/repertorio/escandinava.json" in changed and set(changed) <= {"data/repertorio/escandinava.json"} | set(later), changed)
    old = json.loads(git_show(BASE_258, "data/repertorio/escandinava.json"))
    new = json.load(open(os.path.join(REPO, "data", "repertorio", "escandinava.json"), encoding="utf-8"))
    nw = lambda bs: [dict(b, moves=[{k: v for k, v in m.items() if k != "wrongs"} for m in b["moves"]]) for b in bs]  # 2.6.1 cambió errores
    rest = [b for b in new["branches"] if b["id"] != BID]
    same = E.esqueleto(dict(new, branches=nw(rest))) == E.esqueleto(dict(old, branches=nw(old["branches"])))  # 2.9.2 corrigió textos
    R.check(G, "las demás ramas, el concepto y el mapa de la Escandinava quedan iguales (salvo errores de la 2.6.1 y textos de la 2.9.2)", same)
    br = next(b for b in new["branches"] if b["id"] == BID)
    moves = " ".join(m["n"] for m in br["moves"])
    R.check(G, "la rama es 1.e4 d5 2.Qf3 dxe4 ... y termina en tu 7...Nc6, como extra",
            moves.startswith("e4 d5 Qf3 dxe4") and br["moves"][-1]["n"] == "Nc6" and br["moves"][-1]["isUser"] and br.get("extra") is True, moves)


async def test_ui(p, R):
    G = "App"
    srv = E.Server(REPO)
    b, ctx, page, errs = await E.new_ctx(p, CHROME)
    try:
        await E.boot(page, srv.url())
        await page.evaluate("go('linecard', { key: 'escandinava' })")
        await page.wait_for_timeout(300)
        lbl = await page.evaluate("b => { const e = document.querySelector('[data-b=\"' + b + '\"]'); return e ? e.textContent : null; }", BID)
        R.check(G, "la ficha muestra 2.Qf3 sin marcarla como principal", lbl is not None and "2.Qf3" in lbl and "más te juegan" not in lbl, lbl)
        await page.evaluate("document.querySelectorAll('details').forEach(d => { d.open = true; })")  # v2.6.4: variantes plegadas
        await page.locator("[data-b='%s']" % BID).first.click()
        await page.wait_for_timeout(500)
        opened = await page.evaluate("(line && line.br && line.br.id) || (document.querySelector('#view') || {}).textContent.slice(0, 80)")
        if opened != BID:  # algunas fichas abren primero un menú de modo
            btn = page.locator("#view button", has_text="Practicar")
            if await btn.count():
                await btn.first.click(); await page.wait_for_timeout(400)
                opened = await page.evaluate("(line && line.br && line.br.id) || null")
        R.check(G, "tocar la rama la abre para practicar", opened == BID, opened)
        await page.evaluate("() => { line = null; go('hoy'); }")
        await e2e_257.play_line(page, "escandinava", BID)
        body = await page.evaluate("(document.getElementById('finish') || {}).textContent || ''")
        plan_cards = await page.evaluate("document.querySelectorAll('#finish .plan-link').length")
        R.check(G, "se juega entera en modo tablero y termina con su propio plan (enroque en la 6), sin el plan c6-e6 de la línea principal",
                "jugada 6" in body and "Na5" in body and plan_cards == 0 and "casa firme" not in body, body[:160])
        await e2e_257.play_line(page, "escandinava", "sc_nf3")
        plan_cards = await page.evaluate("document.querySelectorAll('#finish .plan-link').length")
        R.check(G, "la línea principal (sc_nf3) sigue ofreciendo al final el plan Torre a d8", plan_cards == 1, plan_cards)
        i = await page.evaluate("b => ALL_LINES.escandinava.branches.find(x => x.id === b).moves.findIndex(m => m.isUser && m.n === 'dxe4')", BID)
        fb = await e2e_257.play_line(page, "escandinava", BID, wrong_at=(i, "e6"))
        R.check(G, "al jugar 2...e6 sale la explicación de tu partida del 21 dic, sin contar como fallo ni decir cuál era (2.11.0)", fb is not None and "21 dic" in fb and "Come en e4" not in fb and "No cuenta como fallo" in fb, (fb or "")[-260:])
        await page.evaluate("() => { line = null; go('hoy'); }")
        await E.test_smoke(page, errs, R)
        R.check("General", "sin errores en consola", len(errs) == 0, errs[:3])
    finally:
        await b.close(); srv.close()


async def test_upgrade(p, R):
    G = "Paso 2.5.8 → actual"
    cur = E.current_version()
    root = root_258(); srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        seed = await page.evaluate("""() => { const s = DATA.SEGURA[0].id, r = DATA.RADAR[0].id;
          S.items[s] = { n: 4, ok: 3, f: 1, last: 1, cs: 2 }; S.items[r] = { n: 5, ok: 5, f: 0, last: 1, cs: 3 };
          S.branches.sc_nf3 = { runs: 2, history: [70, 100] }; save(); return { s, r }; }""")
        deploy_current(root)
        await page.reload()
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=15000)
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        R.check(G, "con la 2.5.8 abierta aparece Hay una versión nueva", v0 == "2.5.8" and "versión nueva" in (await E.text(page, "#upd") or ""), v0)
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st = await page.evaluate("""async a => ({ v: APP_VERSION, caches: (await caches.keys()).filter(k => k.indexOf('ajedrez-v') === 0),
          rama: !!ALL_LINES.escandinava.branches.find(b => b.id === 'sc_2qf3'), s: S.items[a.s], r: S.items[a.r], br: S.branches.sc_nf3 })""", seed)
        R.check(G, "Actualizar carga la %s con la rama nueva y el progreso de ¿Es segura?, Radar y ramas intacto" % cur,
                st["v"] == cur and st["caches"] == ["ajedrez-v" + cur] and st["rama"] and st["s"]["n"] == 4 and st["r"]["cs"] == 3 and st["br"]["runs"] == 2, st)
        await ctx.set_offline(True)
        await page.reload()
        await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        await page.evaluate("go('linecard', { key: 'escandinava' })")
        await page.wait_for_timeout(300)
        R.check(G, "sin conexión abre la %s y la ficha con la rama 2.Qf3" % cur,
                await page.evaluate("APP_VERSION === '%s' && !!document.querySelector('[data-b=\"sc_2qf3\"]')" % cur))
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
    L = ["# Pruebas de extremo a extremo v2.5.9 (rama 2.Qf3 de la Escandinava)", "",
         "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
