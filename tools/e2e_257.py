#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.5.7 (ramas principales del Londres y la Escandinava, planes de medio juego).
Playwright + Chrome con perfil de iPhone.

  1. Aperturas: lon_main, lon_qb6 y lon_2c5 terminan con tu enroque; sc_8ne4 y sc_8nd5 se juegan enteras;
     los textos corregidos salen al fallar; al final de cada rama aparece el plan que corresponde.
  2. Planes: Londres "El ataque e4-e5" (fases historia, ejecuta, castiga y plan B), Escandinava nuevo; la historia
     se juega entera; captura al paso; la ronda mixta no mezcla el plan B; entradas desde Aperturas y la ficha.
  3. Datos: solo cambian repertorio/londres.json, repertorio/escandinava.json, plan.json y plan_meta.json respecto de
     la 2.5.6; el contenido se regenera igual con tools/contenido_257.py.
  4. Paso real 2.5.6 → 2.5.7 con el aviso "Hay una versión nueva", progreso intacto y sin conexión.

Uso: python tools/e2e_257.py   (informe en tools/e2e_257_report.md)
"""
import asyncio, json, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
import datos
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_257_report.md")
BASE_256 = "3d189e5"  # main con la 2.5.6 publicada (merge del PR #13)
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""
CHANGED_FILES = {"repertorio/londres.json", "repertorio/escandinava.json", "plan.json", "plan_meta.json", "repertorio/eslava.json", "repertorio/otras_b.json"}  # las dos últimas, en la 2.9.2
TEXTOS_292 = {"radar.json", "motivos.json", "segura.json", "convertir.json", "conceptos.json", "defend.json", "mate1.json", "mate2.json"}  # 2.9.2: textos corregidos y una posición menos (los comprueba tools/verify_textos.py)


def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", rev + ":" + path])


def root_256():
    root = tempfile.mkdtemp(prefix="e2e257_")
    E.copy_app(root)
    for f in ("index.html", "sw.js"):
        open(os.path.join(root, f), "wb").write(git_show(BASE_256, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    arch = subprocess.check_output(["git", "-C", REPO, "archive", BASE_256, "data"])
    subprocess.run(["tar", "-x", "-C", root], input=arch, check=True)
    return root


def deploy_current(root):
    for f in ("index.html", "sw.js"):
        shutil.copy(os.path.join(REPO, f), os.path.join(root, f)); E.touch_future(os.path.join(root, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
    for dp, _, fs in os.walk(os.path.join(root, "data")):
        for x in fs: E.touch_future(os.path.join(dp, x))


async def play_line(page, key, bid, wrong_at=None):
    """Juega una rama entera en modo tablero respondiendo siempre la jugada de la línea.
    wrong_at: (índice de jugada en la rama, SAN equivocada) para probar un texto de error. Devuelve el feedback."""
    await page.evaluate("""a => { S.set.auto = false; line = null; run = null; session = null; window.__ld = null;
      startLine(a.key, { branch: ALL_LINES[a.key].branches.find(b => b.id === a.bid), mode: 'tablero' }); }""",
                        {"key": key, "bid": bid})
    fb = None
    for _ in range(120):
        st = await page.evaluate("({ done: !line || !!(document.getElementById('finish') && document.getElementById('finish').innerHTML.length), q: !!(line && line.q && !line.answered), i: line && line.q ? line.idx : null, n: line && line.q ? line.q.mv.n : null })")
        if st["done"]:
            break
        if st["q"]:
            if wrong_at and st["i"] == wrong_at[0] and fb is None:
                await page.evaluate("s => lineJudge(null, null, s)", wrong_at[1])
                await page.wait_for_timeout(150)
                fb = await E.text(page, "#panel")
            await page.evaluate("lineJudge(null, null, line.q.mv.n)")
        elif await page.locator("#next").count():
            await page.click("#next")
        await page.wait_for_timeout(120)
    return fb


async def test_lines(page, R):
    G = "Aperturas"
    for key, bid, last, plan in (("londres", "lon_main", "O-O", "El ataque e4-e5"), ("londres", "lon_qb6", "O-O", "El ataque e4-e5"),
                                 ("londres", "lon_2c5", "O-O", "El ataque e4-e5"), ("escandinava", "sc_8ne4", "Nh5", "Torre a d8"),
                                 ("escandinava", "sc_8nd5", "Qxf6", "Torre a d8"), ("escandinava", "sc_nf3", "O-O", "Torre a d8")):
        info = await page.evaluate("a => { const b = ALL_LINES[a.key].branches.find(x => x.id === a.bid); const m = b.moves[b.moves.length - 1]; return { last: m.n, user: m.isUser }; }",
                                   {"key": key, "bid": bid})
        await play_line(page, key, bid)
        body = await page.evaluate("(document.getElementById('finish') || {}).textContent || ''")
        R.check(G, "%s: termina en tu %s y al final ofrece el plan (%s)" % (bid, last, plan),
                info["last"] == last and info["user"] and plan in body, (info, body[:160]))
    # textos corregidos, vistos al fallar en la app
    for key, bid, idx_san, wrong, frag in (("londres", "lon_main", "Nd2", "Qg4", "Nxg4"),
                                           ("escandinava", "sc_nf3", "Nbd7", "g6", "Bxf6 lo gana"),
                                           ("escandinava", "sc_bd2c6", "Bf5", "b5", "adelantado en desarrollo"),
                                           ("escandinava", "sc_8nd5", "Qd8", "cxd5", "te come la dama"),
                                           ("escandinava", "sc_8ne4", "Qd8", "Nxe4", "te come la dama")):
        i = await page.evaluate("a => ALL_LINES[a.key].branches.find(x => x.id === a.bid).moves.findIndex(m => m.isUser && m.n === a.n)",
                                {"key": key, "bid": bid, "n": idx_san})
        fb = await play_line(page, key, bid, wrong_at=(i, wrong))
        R.check(G, "%s: al jugar %s sale el texto corregido" % (bid, wrong), fb is not None and frag in fb, (fb or "")[:160])
    await page.evaluate("() => { line = null; go('hoy'); }")


async def test_plans(page, R):
    G = "Planes"
    await page.evaluate("go('plan', { k: 'londres' })")
    await page.wait_for_timeout(250)
    info = await page.evaluate("""(() => ({ h: document.querySelector('.plan-title h2').textContent, rules: document.querySelectorAll('.rule').length,
      ph: [...document.querySelectorAll('[data-ph]')].map(b => b.dataset.ph + ':' + b.querySelector('.n').textContent), mini: document.querySelectorAll('.mini .c').length }))()""")
    R.check(G, "Londres: El ataque e4-e5, 8 reglas, fases historia, ejecuta, castiga y plan B", info["h"] == "El ataque e4-e5" and info["rules"] == 8 and
            [p.split(":")[0] for p in info["ph"]] == ["historia", "ejecuta", "castiga", "planb"] and info["mini"] == 16, info)
    mix = await page.evaluate("DECKS.plan_londres.items.map(i => i.phase)")
    R.check(G, "la ronda mixta del Londres no mezcla el plan B ni la historia", mix and all(p in ("ejecuta", "castiga") for p in mix) and len(mix) == 8, mix)
    await page.evaluate("go('plan', { k: 'escandinava' })")
    await page.wait_for_timeout(250)
    info = await page.evaluate("""(() => ({ h: document.querySelector('.plan-title h2') ? document.querySelector('.plan-title h2').textContent : null,
      ph: [...document.querySelectorAll('[data-ph]')].map(b => b.dataset.ph), color: (document.querySelector('.plan-hero .eyebrow') || {}).textContent }))()""")
    R.check(G, "Escandinava: plan nuevo con negras y 4 fases", info["h"] == "Torre a d8 y la ruptura c5" and info["ph"] == ["historia", "momento", "ejecuta", "castiga"] and "negras" in (info["color"] or ""), info)
    await page.evaluate("go('aperturas')")
    await page.wait_for_timeout(200)
    plans = await page.evaluate("[...document.querySelectorAll('[data-plan]')].map(b => b.dataset.plan)")
    R.check(G, "Aperturas lista los 3 planes", sorted(set(plans)) == ["escandinava", "eslava", "londres"], plans)
    await page.evaluate("go('linecard', { key: 'escandinava' })")
    await page.wait_for_timeout(200)
    lk = await page.evaluate("[...document.querySelectorAll('[data-plan]')].map(b => b.dataset.plan)")
    R.check(G, "la ficha de la Escandinava enlaza su plan", "escandinava" in lk, lk)
    # historias completas
    for iid, n_q in (("pl_l2_hist", 3), ("pl_s_hist", 2)):
        await page.evaluate("""id => { window.__done = null; session = null; const it = DATA.PLAN.find(i => i.id === id);
          startDeck('plan_' + it.plan, { items: [it], onDone: r => { window.__done = r; } }); }""", iid)
        await page.wait_for_function("run && document.getElementById('panel')", timeout=4000)
        asked = 0
        for _ in range(40):
            if await page.evaluate("!!window.__done"):
                break
            k = await page.evaluate("run && curStep() ? curStep().kind : null")
            if k == "move" and await page.evaluate("!run.answered"):
                sol = await page.evaluate("curStep().sols[0]")
                await E.play(page, sol["from"], sol["to"]); asked += 1
            elif await page.locator("#next").count():
                await page.click("#next")
            await page.wait_for_timeout(500)
        done = await page.evaluate("window.__done")
        R.check(G, "%s: la historia se juega entera y limpia (%d preguntas)" % (iid, n_q), done and done["ok"] == 1 and asked == n_q, (done, asked))
    # captura al paso
    await page.evaluate("""() => { const it = DATA.PLAN.find(i => i.id === 'pl_l2_f5'); startDeck('plan_londres', { items: [it] }); }""")
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=4000)
    await E.play(page, "e5", "f6")
    ep = await page.evaluate("({ h: document.querySelector('#panel h3').textContent, f5: Board.pieceAt('f5') || null, f6: Board.pieceAt('f6') || null })")
    R.check(G, "captura al paso (exf6): correcta y el peón de f5 desaparece", ep["h"] == "Correcto · exf6" and ep["f5"] is None and ep["f6"] == "wP", ep)
    # castiga: varias recapturas valen
    await page.evaluate("""() => { const it = DATA.PLAN.find(i => i.id === 'pl_l2_nxe5'); startDeck('plan_londres', { items: [it] }); }""")
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=4000)
    await E.play(page, "d4", "e5")
    h = await E.text(page, "#panel h3")
    R.check(G, "Castiga: dxe5 también recupera la pieza", h == "Correcto · dxe5", h)
    await page.evaluate("() => { run = null; go('hoy'); }")


def sin_errores(raw):
    """Una apertura sin los campos wrongs (2.6.1, tools/errores_261.py) ni laminas (2.6.2, tools/laminas_262.py)."""
    return json.loads(raw, object_hook=lambda d: {k: v for k, v in d.items() if k not in ("wrongs", "laminas")})


def test_static(R):
    G = "Datos"
    changed = []
    for f in datos.old_files(REPO):
        a = subprocess.check_output(["git", "-C", REPO, "show", BASE_256 + ":data/" + f])
        b = open(os.path.join(REPO, "data", f), "rb").read()
        if a != b and not (f.split("/")[0] in ("repertorio", "mas-adelante") and sin_errores(a) == sin_errores(b)):
            changed.append(f)
    R.check(G, "respecto de la 2.5.6 solo cambian los archivos esperados", set(changed) == CHANGED_FILES | TEXTOS_292, changed)
    before = {f: open(os.path.join(REPO, "data", f), "rb").read() for f in CHANGED_FILES}
    tmp = tempfile.mkdtemp(prefix="c257_")
    try:
        subprocess.run(["git", "-C", REPO, "archive", BASE_256, "data", "-o", os.path.join(tmp, "d.tar")], check=True)
        work = os.path.join(tmp, "repo"); os.makedirs(work)
        subprocess.run(["tar", "-x", "-C", work, "-f", os.path.join(tmp, "d.tar")], check=True)
        for f in ("datos.py", "contenido_257.py", "planes_257.py"):
            os.makedirs(os.path.join(work, "tools"), exist_ok=True); shutil.copy(os.path.join(REPO, "tools", f), os.path.join(work, "tools", f))
        subprocess.run([sys.executable, os.path.join(work, "tools", "contenido_257.py")], check=True, capture_output=True)
        # Versiones posteriores que tocan estos archivos se aplican encima, en orden (2.5.8: mapa de la apertura; 2.5.9: rama 2.Qf3).
        for later in ("mapa_258.py", "rama_259.py", "errores_261.py", "laminas_262.py", "textos_aperturas_292.py", "ajustes_2110.py"):  # 2.6.1: errores creíbles (usa tools/errores_261_datos.json)
            if os.path.exists(os.path.join(REPO, "tools", later)):
                shutil.copy(os.path.join(REPO, "tools", later), os.path.join(work, "tools", later))
                if later == "rama_259.py": shutil.copy(os.path.join(REPO, "tools", "fines_292.py"), os.path.join(work, "tools", "fines_292.py"))  # los textos finales (2.9.2)
                if later == "errores_261.py": [shutil.copy(os.path.join(REPO, "tools", x), os.path.join(work, "tools", x)) for x in ("errores_261_datos.json", "tablero.py")]
                if later == "textos_aperturas_292.py": [shutil.copy(os.path.join(REPO, "tools", x), os.path.join(work, "tools", x)) for x in ("igual_292_datos.json",)]
                if later == "ajustes_2110.py": shutil.copy(os.path.join(REPO, "tools", "buenas_2110_datos.json"), os.path.join(work, "tools", "buenas_2110_datos.json"))
                subprocess.run([sys.executable, os.path.join(work, "tools", later)], check=True, capture_output=True)
        same = all(open(os.path.join(work, "data", f), "rb").read() == before[f] for f in CHANGED_FILES)
        R.check(G, "tools/contenido_257.py (y lo posterior) sobre la 2.5.6 reproduce exactamente data/", same)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


async def test_ui(p, R):
    srv = E.Server(REPO)
    b, ctx, page, errs = await E.new_ctx(p, CHROME)
    try:
        await E.boot(page, srv.url())
        for fn in (test_lines, test_plans):
            try:
                await fn(page, R)
            except Exception as e:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(e)[:300])
        await E.test_smoke(page, errs, R)
        for k in ("escandinava",):
            await page.evaluate("k => go('plan', { k })", k)
            await page.wait_for_timeout(150)
        R.check("General", "sin errores en consola en las pruebas de interfaz", len(errs) == 0, errs[:3])
    finally:
        await b.close(); srv.close()


async def test_upgrade(p, R):
    G = "Paso 2.5.6 → actual"
    cur = E.current_version()
    root = root_256(); srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        await page.evaluate("() => { S.items.pl_l_hist = { n: 2, ok: 2, f: 0, last: 1, cs: 2 }; S.days['2026-12-08'] = { n: 7, ok: 6 }; save(); }")
        deploy_current(root)
        await page.reload()
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=15000)
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        txt = await E.text(page, "#upd")
        R.check(G, "con la 2.5.6 abierta aparece Hay una versión nueva", v0 == "2.5.6" and "versión nueva" in (txt or ""), (v0, txt))
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st = await page.evaluate("""async () => ({ v: APP_VERSION, caches: (await caches.keys()).filter(k => k.indexOf('ajedrez-v') === 0), plans: Object.keys(PLAN_META),
          title: PLAN_META.londres.title, item: S.items.pl_l_hist, day: S.days['2026-12-08'], ends: ALL_LINES.londres.branches.find(b => b.id === 'lon_main').moves.slice(-1)[0].n })""")
        R.check(G, "Actualizar carga la %s con su caché, los planes nuevos y el progreso intacto" % cur,
                st["v"] == cur and st["caches"] == ["ajedrez-v" + cur] and st["plans"] == ["londres", "eslava", "escandinava"] and st["title"] == "El ataque e4-e5"
                and st["item"]["n"] == 2 and st["day"]["n"] == 7 and st["ends"] == "O-O", st)
        await ctx.set_offline(True)
        await page.reload()
        await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        await page.evaluate("go('plan', { k: 'escandinava' })")
        await page.wait_for_timeout(300)
        ok = await page.evaluate("APP_VERSION === '%s' && !!document.querySelector('.plan-title h2')" % cur)
        R.check(G, "sin conexión abre la %s y el plan de la Escandinava" % cur, ok)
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
            except Exception as e:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(e)[:300])
    L = ["# Pruebas de extremo a extremo v2.5.7 (ramas principales y planes de medio juego)", "",
         "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
