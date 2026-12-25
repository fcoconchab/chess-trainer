#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.5.4 (Playwright + Chrome con perfil de iPhone).

Cubre los arreglos urgentes:
  U1  color en un PGN pegado: selector "¿Con qué color jugaste?", "Soy X" guarda tu usuario de Chess.com,
      y analyzeGame no adivina el color (antes asumía blancas).
  U3  pistas en dos niveles, "Ver jugada" desde el segundo fallo, re-pregunta al final de la rama.
  U4  sin avance automático en posiciones nuevas o falladas (botón Siguiente, toque en el panel o Enter);
      automático solo en posiciones consolidadas (caja 3 o más del repaso por jugada).
  U5  service worker: abre desde la copia guardada aunque la red tarde, y avisa cuando hay versión nueva.
  U6  contraste del color de acción en modo oscuro.
  U7  el nombre de la rama no aparece bajo el tablero mientras practicas.
Además: modo Examen, modo Guiado, repaso por jugada (n/total), "también es buena" y rama que termina con jugada del rival.

Uso:
  pip install playwright
  python tools/e2e_254.py                       # usa /usr/bin/google-chrome si existe; si no, el Chromium de Playwright
  python tools/e2e_254.py --chrome RUTA
Informe en tools/e2e_254_report.md. Solo usa PGN sintéticos: ninguna partida real entra al repositorio.
"""
import argparse, asyncio, functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading, time
from playwright.async_api import async_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(REPO, "tools", "e2e_254_report.md")
IPHONE = dict(viewport={"width": 390, "height": 844}, device_scale_factor=3, is_mobile=True, has_touch=True,
              user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
APP_FILES = ["index.html", "sw.js", "manifest.webmanifest", "icon-192.png", "icon-512.png", "apple-touch-icon.png"]
APP_DIRS = ["fonts"]  # v2.6.0: títulos en Zilla Slab (el service worker la guarda con la app)
BASE_253 = "faaaf07"  # commit de la 2.5.3 publicada (merge del PR #10), para probar el paso real a la 2.5.4


def current_version():
    import re
    return re.search(r'const APP_VERSION = "([^"]+)";', open(os.path.join(REPO, "index.html"), encoding="utf-8").read()).group(1)


def touch_future(path):
    """El servidor local valida por fecha con resolución de 1 s: la copia nueva queda con fecha posterior para no recibir un 304 viejo."""
    t = time.time() + 10
    os.utime(path, (t, t))


def copy_app(root):
    for f in APP_FILES:
        shutil.copy(os.path.join(REPO, f), os.path.join(root, f))
    for d in APP_DIRS:
        if os.path.isdir(os.path.join(REPO, d)):
            shutil.copytree(os.path.join(REPO, d), os.path.join(root, d), dirs_exist_ok=True)
    if os.path.isdir(os.path.join(REPO, "data")):  # v2.5.5+: datos fuera de index.html
        shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
    try:
        os.symlink(os.path.join(REPO, "sf"), os.path.join(root, "sf"))
    except OSError:  # Windows sin permiso para enlaces
        shutil.copytree(os.path.join(REPO, "sf"), os.path.join(root, "sf"))


class Server:
    """Servidor local con caché HTTP de 10 minutos (como GitHub Pages) y modo lento para index.html."""
    todos = []  # los que están abiertos, para cortar la red en WebKit

    def __init__(self, root):
        self.root, self.slow = root, 0.0
        srv = self
        class H(http.server.SimpleHTTPRequestHandler):
            def do_GET(self):
                p = self.path.split("?")[0]
                if srv.slow and (p.endswith("/") or p.endswith("index.html")):
                    time.sleep(srv.slow)
                return super().do_GET()
            def end_headers(self):
                self.send_header("Cache-Control", "max-age=600")
                super().end_headers()
            def log_message(self, *a):
                pass
        self.H, self.port = functools.partial(H, directory=root), 0
        self.abre(); Server.todos.append(self)
    def abre(self):
        http.server.ThreadingHTTPServer.allow_reuse_address = True
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", self.port), self.H)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
    def corta(self):
        self.httpd.shutdown(); self.httpd.server_close()
    def url(self, path="index.html"):
        return "http://127.0.0.1:%d/%s" % (self.port, path)
    def close(self):
        self.httpd.shutdown()
        if self in Server.todos: Server.todos.remove(self)


def esqueleto(o):
    """Una apertura sin lo que cambió después sin tocar las jugadas: errores (2.6.1), láminas (2.6.2) y textos (2.9.2). La única jugada
    enseñada que cambió, la 10 de sc_6g4 (2.9.2), se compara aparte en tools/e2e_292.py."""
    o = json.loads(json.dumps(o))
    for br in o.get("branches", []):
        if br["id"] == "sc_6g4": br["moves"][19] = {}
    if "concept" in o: o["concept"].pop("plan", None)
    return json.loads(json.dumps(o), object_hook=lambda d: {k: v for k, v in d.items() if k not in ("wrongs", "laminas", "why", "exp", "end", "name", "d", "alt", "idea", "porque")})
TEXTOS_292 = {"data/" + x for x in ("conceptos.json", "convertir.json", "defend.json", "mate1.json", "mate2.json", "motivos.json", "nada.json", "plan.json", "plan_meta.json", "radar.json", "segura.json")}  # 2.9.2: textos corregidos y una posición menos
QUITADOS_2110 = {"data/%s.json" % x for x in ("castiga", "remontar", "escaneo", "nada")} | {"data/mas-adelante/%s.json" % x for x in ("carokann", "carokann_w", "escandinava_w", "espanola", "francesa", "gambito", "italiana", "otras_b_gdd", "otras_w", "siciliana")}  # 2.11.0


class Results:
    def __init__(self):
        self.rows, self.fails = [], 0
    def check(self, group, name, ok, detail=""):
        self.rows.append((group, name, bool(ok), str(detail)))
        if not ok:
            self.fails += 1
        print(("OK    " if ok else "FALLA ") + group + " · " + name + ((" · " + str(detail)) if detail else ""), flush=True)


JS_SQ = """sq => { const el = document.getElementById('board'); el.scrollIntoView({ block: 'center' });
  const r = el.getBoundingClientRect(); const f = sq.charCodeAt(0) - 97, rk = Number(sq[1]) - 1; const o = Board.getOrient();
  const col = o === 'w' ? f : 7 - f, row = o === 'w' ? 7 - rk : rk;
  return { x: r.left + (col + .5) * r.width / 8, y: r.top + (row + .5) * r.height / 8 }; }"""


async def tap_sq(page, sq):
    p = await page.evaluate(JS_SQ, sq)
    await page.mouse.click(p["x"], p["y"])


async def play(page, frm, to):
    """Jugada en el tablero con dos toques, como en el iPhone."""
    await tap_sq(page, frm)
    await page.wait_for_timeout(80)
    await tap_sq(page, to)
    await page.wait_for_timeout(120)


async def wait_q(page, idx=None, timeout=6000):
    cond = "line && line.q && !line.answered && document.querySelector('#panel .ask') && /Te toca/.test(document.querySelector('#panel .ask').textContent)"
    if idx is not None:
        cond += " && line.idx === %d" % idx
    await page.wait_for_function(cond, timeout=timeout)


async def text(page, sel):
    return await page.evaluate("s => { const e = document.querySelector(s); return e ? e.textContent : null; }", sel)


async def no_chesscom(ctx):
    """v2.7.0: la app lee Chess.com al abrir. En las pruebas responde sin partidas (ninguna petición real)."""
    async def h(route): await route.fulfill(status=200, headers={"access-control-allow-origin": "*", "content-type": "application/json"}, body='{"games":[]}')
    await ctx.route("https://api.chess.com/**", h)


WEBKIT = os.environ.get("MOTOR") == "webkit"  # v2.9.1: MOTOR=webkit corre la misma prueba en el motor de Safari, sin reescribir el informe


async def sin_red(on):
    """En WebKit, set_offline con service worker da un error interno de Playwright: se apaga el servidor, que es lo mismo para la app."""
    for s in Server.todos: s.corta() if on else s.abre()


async def launch(p, chrome=""):
    if WEBKIT: return await p.webkit.launch()
    return await p.chromium.launch(executable_path=chrome or None, args=["--no-sandbox"])


async def new_ctx(p, chrome, dark=False, sw=False):
    b = await launch(p, chrome)
    ctx = await b.new_context(**IPHONE, color_scheme="dark" if dark else "light", service_workers="allow" if sw else "block")
    await no_chesscom(ctx)
    page = await ctx.new_page()
    errs = []
    # en WebKit, lo que pide la página con service worker no pasa por la red simulada: esos avisos son de la prueba, no de la app
    ajeno = lambda t: WEBKIT and sw and re.search(r"api\.chess\.com|Access-Control-Allow-Origin|access control checks|Could not connect", t)
    page.on("pageerror", lambda e: None if ajeno(str(e)) else errs.append("pageerror: " + str(e)))
    page.on("console", lambda m: errs.append("console." + m.type + ": " + m.text) if m.type == "error" and not ajeno(m.text) else None)
    if WEBKIT: ctx.set_offline = sin_red
    return b, ctx, page, errs


async def boot(page, url):
    await page.goto(url)
    await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
    await page.evaluate("() => { S.set.sound = false; save(); }")


# ───────────────────────── recorrido general ─────────────────────────
async def test_smoke(page, errs, R):
    G = "General"
    n0 = len(errs)
    for name in ("hoy", "aperturas", "tactica", "finales", "errores", "ajustes"):
        await page.evaluate("n => go(n)", name)
        await page.wait_for_timeout(250)
    for key in await page.evaluate("Object.keys(ALL_LINES)"):
        await page.evaluate("k => go('linecard', { key: k })", key)
        await page.wait_for_timeout(60)
    for k in ("londres", "eslava"):
        await page.evaluate("k => go('plan', { k })", k)
        await page.wait_for_timeout(150)
    await page.evaluate("() => { go('hoy'); startTarea(); }")
    await page.wait_for_timeout(1500)
    await page.evaluate("() => { line = null; run = null; go('hoy'); }")
    await page.wait_for_timeout(300)
    R.check(G, "recorre pantallas, fichas, planes y una tarea sin errores", len(errs) == n0, errs[n0:n0 + 3])


# ───────────────────────── U3 + U4 + U7: runner de aperturas ─────────────────────────
async def test_runner(page, R):
    G = "Runner"
    await page.evaluate("""() => { S.set.auto = true; S.rep = {}; S.branches = {};
      const ch = new Chess(); ['d4', 'd5', 'c4'].forEach(m => ch.move(m));
      S.rep[repKey('b', GA.key4(ch.fen()))] = { box: 3, due: 0, n: 3, ok: 3, f: 0, slow: 0, last: 0 }; save();
      startLine('eslava', { branch: ALL_LINES.eslava.branches.find(b => b.id === 'esl_nc3_5qb3'), mode: 'tablero' }); }""")
    await wait_q(page, 1)
    foot = await text(page, ".board-foot")
    R.check(G, "U7: sin nombre de la rama bajo el tablero", "Regla B" not in foot and "Juegas con negras" in foot, foot)
    exp0 = await page.evaluate("line.br.moves[0].exp || 'No amenaza nada.'")
    riv = await text(page, "#panel .rival")
    R.check(G, "la jugada del rival y su porqué quedan visibles en tu pregunta", riv is not None and "d4" in riv and exp0 in riv, riv)
    R.check(G, "Pista disponible desde el inicio, Ver jugada todavía no", await page.locator("#hintBtn").count() == 1 and await page.locator("#showBtn").count() == 0)
    # primer fallo: e5 (está en wrongs)
    await play(page, "e7", "e5")
    why = await page.evaluate("line.q.mv.wrongs.find(w => w.n === 'e5').why")
    fb = await text(page, "#fb")
    cls = await page.evaluate("document.getElementById('panel').className")
    R.check(G, "fallo: motivo corto y el tablero sigue activo (sin Reintentar)", "bad" in cls and fb and (fb.startswith("e5 no es.") or (why.startswith("e5?") and fb.startswith(why))) and why in fb and await page.evaluate("!line.answered") and await page.locator("#retry").count() == 0, fb)
    R.check(G, "con un fallo todavía no aparece Ver jugada", await page.locator("#showBtn").count() == 0)
    # segundo fallo: f6
    await play(page, "f7", "f6")
    R.check(G, "U3: Ver jugada aparece desde el segundo fallo", await page.locator("#showBtn").count() == 1)
    await page.click("#hintBtn")
    fb = await text(page, "#fb")
    R.check(G, "pista nivel 1: qué pieza mover", fb == "Pista: mueve un peón.", fb)
    R.check(G, "botón cambia a Otra pista", (await text(page, "#hintBtn")) == "Otra pista")
    await page.click("#hintBtn")
    tgt = await page.evaluate("[...document.querySelectorAll('#board .sq.target')].length")
    R.check(G, "pista nivel 2: marca la casilla de origen", tgt == 1 and (await text(page, "#fb")).startswith("Pista: es la pieza"), tgt)
    await page.click("#showBtn")
    arrow = await page.evaluate("document.querySelectorAll('#board svg.arrows path, #board svg.arrows line, #board svg.arrows polygon').length")
    fb = await text(page, "#fb")
    R.check(G, "Ver jugada: flecha y explicación, y hay que jugarla", arrow > 0 and fb.startswith("Es d5.") and await page.evaluate("!line.answered"), fb)
    await play(page, "d7", "d5")
    pt = await text(page, "#panel")
    R.check(G, "acierto con ayuda: vuelve al final de la rama y mañana", "Te la pregunto otra vez al final y mañana." in pt, pt)
    await page.wait_for_timeout(2600)
    R.check(G, "U4: posición fallada no avanza sola (2,6 s)", await page.evaluate("line.idx === 1 && !!document.getElementById('next')"))
    await page.click("#panel")
    await wait_q(page, 3)
    R.check(G, "U4: tocar el panel avanza", True)
    riv = await text(page, "#panel .rival")
    R.check(G, "rival 2.c4 visible en la pregunta", riv is not None and "c4" in riv, riv)
    # posición consolidada (caja 3): avanza sola
    t0 = time.time()
    await play(page, "c7", "c6")
    await page.wait_for_function("line.idx >= 4", timeout=4000)
    R.check(G, "U4: posición consolidada avanza sola", True, "%.1f s" % (time.time() - t0))
    # posición nueva (caja 0): acierto limpio, no avanza sola, Enter avanza
    await wait_q(page, 5)
    await page.evaluate("lineJudge(null, null, line.q.mv.n)")
    pt = await text(page, "#panel")
    R.check(G, "acierto limpio muestra tiempo y meta 15 s", "meta 15 s" in pt, pt)
    await page.wait_for_timeout(2600)
    R.check(G, "U4: posición nueva no avanza sola (2,6 s)", await page.evaluate("line.idx === 5 && !!document.getElementById('next')"))
    await page.keyboard.press("Enter")
    await wait_q(page, 7)
    R.check(G, "Enter avanza (teclado)", True)
    for idx in (7, 9, 11, 13, 15):
        await wait_q(page, idx)
        await page.evaluate("lineJudge(null, null, line.q.mv.n)")
        await page.click("#next")
    await wait_q(page, 17)
    # "también es buena": f6 no penaliza
    await page.evaluate("lineJudge(null, null, 'f6')")
    fb = await text(page, "#fb")
    R.check(G, "también es buena: sin penalización y sigue la pregunta", fb and fb.startswith("f6 también es buena") and "No cuenta como fallo" in fb and await page.evaluate("!line.answered && line.misses.length === 1 && !line.q.noted"), fb)
    await page.evaluate("lineJudge(null, null, 'Nc6')")
    await page.click("#next")
    # re-pregunta al final
    await page.wait_for_function("line && line.q && line.q.rel && !line.answered", timeout=6000)
    ctx = await text(page, "#panel .ctx")
    fen_ok = await page.evaluate("(() => { const ch = new Chess(); ch.move('d4'); return line.ch.fen() === ch.fen(); })()")
    R.check(G, "U3: re-pregunta lo fallado al final, en su posición", "Antes de terminar" in ctx and fen_ok, ctx)
    await play(page, "d7", "d5")
    R.check(G, "última re-pregunta ofrece Ver resultado", (await text(page, "#next")) == "Ver resultado")
    await page.click("#next")
    await page.wait_for_function("line && line.done && document.querySelector('#finish .card')", timeout=5000)
    fin = await text(page, "#finish")
    head = await text(page, "#panel h3")
    R.check(G, "resumen: puntaje 8/9 y lo fallado", head.endswith("8/9") and "d5 (jugaste e5)" in fin, head)
    R.check(G, "resumen: plan de medio juego y Jugar desde aquí", await page.locator("#finish .plan-link [data-plan]").count() == 1 and await page.locator("#finish a[href*='lichess.org/analysis']").count() == 1)
    rep = await page.evaluate("""(() => { const k = seq => { const ch = new Chess(); seq.forEach(m => ch.move(m)); return S.rep[repKey('b', GA.key4(ch.fen()))]; };
      return { fail: k(['d4']), cons: k(['d4', 'd5', 'c4']), nueva: k(['d4', 'd5', 'c4', 'c6', 'Nc3']), now: Date.now() }; })()""")
    f, c, n = rep["fail"], rep["cons"], rep["nueva"]
    R.check(G, "repaso: la fallada vuelve a caja 0 y mañana", f and f["box"] == 0 and f["f"] == 1 and 0 < f["due"] - rep["now"] <= 86400000 * 1.01, f)
    R.check(G, "repaso: la consolidada sube a caja 4, la nueva a caja 1", c and c["box"] == 4 and n and n["box"] == 1, (c and c["box"], n and n["box"]))
    R.check(G, "la re-pregunta no cambia el repaso", f and f["n"] == 1)


async def test_modes(page, R):
    G = "Modos"
    # Examen: sin pistas, el fallo se corrige solo y no hay re-pregunta
    await page.evaluate("startLine('eslava', { branch: ALL_LINES.eslava.branches.find(b => b.id === 'esl_nc3_5qb3'), mode: 'examen' })")
    await wait_q(page, 1)
    riv = await text(page, "#panel .rival")
    R.check(G, "Examen: sin pistas y sin el porqué del rival", await page.locator("#hintBtn").count() == 0 and "Piensa qué amenaza" in (riv or ""), riv)
    await page.evaluate("lineJudge('e7', 'e5', null)")
    R.check(G, "Examen: fallo muestra Era d5 y sigue solo", "Era d5" in (await text(page, "#panel")))
    seen_rel = False
    for _ in range(80):
        st = await page.evaluate("({ done: !!(line && line.done), q: !!(line && line.q && !line.answered), rel: !!(line && line.q && line.q.rel) })")
        seen_rel = seen_rel or st["rel"]
        if st["done"]:
            break
        if st["q"]:
            await page.evaluate("lineJudge(null, null, line.q.mv.n)")
        await page.wait_for_timeout(150)
    head = await text(page, "#panel h3")
    R.check(G, "Examen: termina sin re-pregunta con 8/9", not seen_rel and head and head.endswith("8/9"), head)
    # Guiado: opciones, el fallo deshabilita la opción y aparece la pista
    await page.evaluate("startLine('eslava', { branch: ALL_LINES.eslava.branches.find(b => b.id === 'esl_nc3_5qb3'), mode: 'guiado' })")
    await wait_q(page, 1)
    n = await page.locator("#opts .opt").count()
    await page.locator("#opts .opt", has_text="e5").click()
    bad = await page.evaluate("(() => { const b = [...document.querySelectorAll('#opts .opt')].find(x => /e5/.test(x.textContent)); return b.disabled && b.classList.contains('no'); })()")
    R.check(G, "Guiado: 3 opciones, la errada queda marcada y hay pista", n == 3 and bad and await page.locator("#hintBtn").count() == 1, n)
    await page.locator("#opts .opt", has_text="d5").click()
    vis = await page.evaluate("(() => { const b = document.getElementById('next'); if (!b) return null; const r = b.getBoundingClientRect(); return { n: document.querySelectorAll('#opts .opt').length, bottom: Math.round(r.bottom), h: innerHeight }; })()")
    R.check(G, "Guiado: tras acertar, las opciones se van y Siguiente queda a la vista", vis and vis["n"] == 0 and vis["bottom"] <= vis["h"], vis)
    # pantalla chica (iPhone SE): el panel tocable y Siguiente siguen a la vista sin scroll
    await page.set_viewport_size({"width": 375, "height": 667})
    await page.evaluate("startLine('eslava', { branch: ALL_LINES.eslava.branches.find(b => b.id === 'esl_nc3_5qb3'), mode: 'tablero' })")
    await wait_q(page, 1)
    await page.evaluate("lineJudge(null, null, line.q.mv.n)")
    vis = await page.evaluate("(() => { const r = id => document.getElementById(id).getBoundingClientRect(); return { panelTop: Math.round(r('panel').top), nextBottom: Math.round(r('next').bottom), h: innerHeight, scroll: document.getElementById('view').scrollTop }; })()")
    R.check(G, "iPhone SE: tras acertar, panel y Siguiente a la vista sin scroll", vis["nextBottom"] <= vis["h"] and vis["scroll"] == 0, vis)
    await page.set_viewport_size(IPHONE["viewport"])
    # Repaso por jugada: n/total correcto
    await page.evaluate("""() => { window.__rev = null; startLine('eslava', { branch: ALL_LINES.eslava.branches.find(b => b.id === 'esl_nc3_5qb3'), review: new Set([3, 5]), mode: 'tablero', onDone: r => { window.__rev = r; } }); }""")
    await wait_q(page, 3, timeout=8000)
    a1 = await text(page, "#panel .ask")
    await page.evaluate("lineJudge(null, null, line.q.mv.n)")
    await page.click("#next")
    await wait_q(page, 5, timeout=8000)
    a2 = await text(page, "#panel .ask")
    await page.evaluate("lineJudge(null, null, line.q.mv.n)")
    await page.click("#next")
    await page.wait_for_function("window.__rev", timeout=20000)
    rv = await page.evaluate("window.__rev")
    R.check(G, "Repaso: cuenta 1/2 y 2/2 y termina 2/2", a1.endswith("1 de 2") and a2.endswith("2 de 2") and rv["ok"] == 2 and rv["total"] == 2, (a1, a2, rv))
    # Rama que termina con jugada del rival (escandinava sc_2nc3): se lee antes del resumen
    await page.evaluate("startLine('escandinava', { branch: ALL_LINES.escandinava.branches.find(b => b.id === 'sc_2nc3'), mode: 'tablero' })")
    last = None
    for _ in range(200):
        st = await page.evaluate("({ q: !!(line && line.q && !line.answered), nx: document.getElementById('next') ? document.getElementById('next').textContent : null, done: !!(line && line.done) })")
        if st["nx"] == "Ver resultado":
            last = await text(page, "#panel .rival")
            break
        if st["q"]:
            await page.evaluate("lineJudge(null, null, line.q.mv.n)")
        elif st["nx"]:
            await page.click("#next")
        await page.wait_for_timeout(120)
    R.check(G, "rama que termina con el rival: muestra su jugada y Ver resultado", last is not None and "h3" in last, last)
    if last is not None:
        await page.click("#next")
        await page.wait_for_function("line && line.done", timeout=5000)
        R.check(G, "y luego el resumen", (await text(page, "#panel h3")).endswith("10/10"))
    await page.evaluate("() => { line = null; go('hoy'); }")


# ───────────────────────── U1: color del PGN ─────────────────────────
PGN_HDR = '[Event "Live Chess"]\n[Site "Chess.com"]\n[Date "2026.11.%02d"]\n[White "%s"]\n[Black "%s"]\n[Result "%s"]\n[TimeControl "600"]\n[Termination "%s"]\n\n'
def pgn(day, white, black, result, moves, term):
    return PGN_HDR % (day, white, black, result, term) + moves + " " + result + "\n\n"

G1 = pgn(20, "TestUser", "Rival1", "1-0", "1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7#", "TestUser won by checkmate")
G2 = pgn(21, "Rival2", "TestUser", "0-1", "1. f3 e5 2. g4 Qh4#", "TestUser won by checkmate")
G3 = pgn(22, "Rival3", "TestUser", "1-0", "1. e4 e5 2. Qh5 Nc6 3. Bc4 Nf6 4. Qxf7#", "Rival3 won by checkmate")
G4 = pgn(23, "Ana", "Beto", "1/2-1/2", "1. d4 d5 2. c4 c6 3. Nf3 Nf6", "Game drawn by agreement")


async def paste_pgn(page, text_):
    await page.evaluate("() => { line = null; go('partidas'); }")  # v2.6.4: pegar una partida vive en Partidas
    await page.fill("#pgnBox", text_)
    await page.click("#pgnGo")


async def test_pgn(page, R):
    G = "U1 PGN"
    # el análisis sin motor basta para probar el color (los mates en 1 son exactos)
    await page.evaluate("""() => { S.set.lichessUser = ''; S.set.chesscomUser = ''; save();
      Engine.boot = async () => { throw new Error('sin motor en la prueba'); };
      engineAnalysis = async () => { throw new Error('sin motor en la prueba'); };
      // v2.7.0: lo pegado de Chess.com pasa por ccAnalyze, que exige motor; aquí responde uno neutro (solo se prueba el color)
      Engine.boot = async () => {}; const real = ccAnalyze; ccAnalyze = async (g, say) => { const ea = engineAnalysis; engineAnalysis = async s => s.map(() => ({ eval: 0 })); try { return await real(g, say); } finally { engineAnalysis = ea; } }; }""")
    err = await page.evaluate("""(() => { try { GA.analyzeGame({ id: 'x', moves: 'e4 e5', players: { white: { user: { name: 'a' } }, black: { user: { name: 'b' } } } }, ['c'], TREE); return 'sin error'; } catch (e) { return e.message; } })()""")
    R.check(G, "analyzeGame no adivina el color", err == "no sé con qué color jugaste", err)
    gs = await page.evaluate("t => pgnToGames(t, []).map(g => g.myColor)", G1 + G2)
    R.check(G, "pgnToGames sin usuarios: color desconocido (antes: blancas)", gs == [None, None], gs)
    gs = await page.evaluate("t => pgnToGames(t, ['testuser']).map(g => g.myColor)", G1 + G2)
    R.check(G, "pgnToGames con usuario: blancas y negras", gs == ["w", "b"], gs)
    await paste_pgn(page, G1 + G2)
    await page.wait_for_function("scr.name === 'pgncolor'", timeout=5000)
    h1 = await text(page, "#hdr h1")
    soy = await page.locator("[data-me]").all_text_contents()
    dis = await page.evaluate("document.getElementById('pgnColorGo').disabled")
    R.check(G, "sin usuario: pregunta el color y propone Soy TestUser", h1 == "¿Con qué color jugaste?" and soy == ["Soy TestUser"] and dis, (h1, soy, dis))
    await page.click("[data-me]")
    pressed = await page.evaluate("[...document.querySelectorAll('[data-g]')].map(b => b.dataset.c + ':' + b.getAttribute('aria-pressed'))")
    saved = await page.evaluate("S.set.chesscomUser")
    R.check(G, "Soy TestUser: marca blancas en una y negras en otra y guarda el usuario", pressed == ["w:true", "b:false", "w:false", "b:true"] and saved == "TestUser", (pressed, saved))
    n0 = await page.evaluate("S.games.length")
    await page.click("#pgnColorGo")
    await page.wait_for_function("S.games.length >= %d" % (n0 + 2), timeout=20000)
    got = await page.evaluate("['Rival1', 'Rival2'].map(n => (g => g && g.color + g.result)(S.games.find(g => g.opponent === n)))")
    R.check(G, "partidas guardadas con tu color y resultado", got == ["wg", "bg"], got)
    # con el usuario guardado ya no pregunta
    await paste_pgn(page, G3)
    await page.wait_for_function("S.games.length >= %d" % (n0 + 3), timeout=20000)
    got = await page.evaluate("(g => g && g.color + g.result)(S.games.find(g => g.opponent === 'Rival3'))")
    R.check(G, "con tu usuario de Chess.com guardado no pregunta", got == "bp", got)
    # una partida de otros: elegir color a mano
    await paste_pgn(page, G4)
    await page.wait_for_function("scr.name === 'pgncolor'", timeout=5000)
    R.check(G, "partida sin tu usuario: sin atajo Soy X", await page.locator("[data-me]").count() == 0)
    await page.click("[data-g='0'][data-c='b']")
    await page.click("#pgnColorGo")
    await page.wait_for_function("S.games.length >= %d" % (n0 + 4), timeout=20000)
    got = await page.evaluate("(g => g && g.color + g.result)(S.games.find(g => g.opponent === 'Ana'))")
    R.check(G, "elegir Con negras a mano", got == "be", got)
    await page.evaluate("() => { go('ajustes'); }")
    val = await page.evaluate("document.getElementById('chesscomUser').value")
    R.check(G, "Ajustes muestra Tus cuentas con Chess.com", val == "TestUser" and await page.locator("h3", has_text="Tus cuentas").count() == 1, val)


# ───────────────────────── U6: contraste en modo oscuro ─────────────────────────
def lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)

def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)

async def test_dark(p, chrome, url, R):
    G = "U6 oscuro"
    b, ctx, page, errs = await new_ctx(p, chrome, dark=True)
    await boot(page, url)
    cols = await page.evaluate("""(() => { const rgb = s => s.match(/\\d+/g).slice(0, 3).map(Number);
      const mk = cls => { const e = document.createElement(cls[0]); e.className = cls[1]; e.textContent = '1'; document.body.appendChild(e); const c = getComputedStyle(e); const r = { bg: rgb(c.backgroundColor), fg: rgb(c.color) }; e.remove(); return r; };
      const card = document.createElement('div'); card.className = 'card'; document.body.appendChild(card); const cardBg = rgb(getComputedStyle(card).backgroundColor); card.remove();
      return { act: mk(['button', 'act']), dot: mk(['div', 'dot7 on']), desk: rgb(getComputedStyle(document.body).backgroundColor), card: cardBg }; })()""")
    a, d = cols["act"], cols["dot"]
    R.check(G, "botón principal: texto 4,5:1 o más", contrast(a["fg"], a["bg"]) >= 4.5, "%.2f" % contrast(a["fg"], a["bg"]))
    R.check(G, "botón principal se distingue del fondo y de las tarjetas (3:1)", contrast(a["bg"], cols["desk"]) >= 3 and contrast(a["bg"], cols["card"]) >= 3,
            "fondo %.2f · tarjeta %.2f" % (contrast(a["bg"], cols["desk"]), contrast(a["bg"], cols["card"])))
    R.check(G, "racha (día hecho) se distingue de la tarjeta (3:1)", contrast(d["bg"], cols["card"]) >= 3, "%.2f" % contrast(d["bg"], cols["card"]))
    R.check(G, "sin errores en consola (modo oscuro)", not errs, errs[:3])
    await b.close()


# ───────────────────────── U5: service worker ─────────────────────────
async def test_sw(p, chrome, R):
    G = "U5 SW"
    root = tempfile.mkdtemp(prefix="e2e254_")
    copy_app(root)
    srv = Server(root)
    b, ctx, page, errs = await new_ctx(p, chrome, sw=True)
    try:
        await boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(500)
        R.check(G, "primera visita: sin aviso de versión nueva", not await page.evaluate("document.getElementById('upd').classList.contains('on')"))
        # red lenta (8 s para index.html): la app abre desde la copia guardada
        srv.slow = 8.0
        t0 = time.time()
        await page.reload(wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=20000)
        dt = time.time() - t0
        R.check(G, "con la red lenta abre al instante desde la copia guardada", dt < 3, "%.1f s (red: 8 s)" % dt)
        srv.slow = 0.0
        await page.wait_for_timeout(8500)  # deja terminar la revalidación lenta en segundo plano
        # se publica una versión nueva
        cur = current_version()
        sw_old = "const VERSION = '%s';" % cur if "const VERSION = '" in open(os.path.join(root, "sw.js"), encoding="utf-8").read() else "'ajedrez-v%s'" % cur
        sw_new = sw_old.replace(cur, "9.9.9")
        for f, a, z in (("index.html", 'const APP_VERSION = "%s";' % cur, 'const APP_VERSION = "9.9.9";'), ("sw.js", sw_old, sw_new)):
            s = open(os.path.join(root, f), encoding="utf-8").read()
            assert a in s, (f, a)
            open(os.path.join(root, f), "w", encoding="utf-8").write(s.replace(a, z))
            touch_future(os.path.join(root, f))
        await page.evaluate("navigator.serviceWorker.getRegistration().then(r => r.update())")
        await page.wait_for_function("document.getElementById('upd').classList.contains('on')", timeout=20000)
        R.check(G, "versión nueva publicada: aparece Hay una versión nueva", True)
        await page.click("#updGo")
        # se espera a la versión nueva: con el equipo ocupado, la página vieja sigue a la vista un momento antes de recargar
        try: await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '9.9.9' && document.querySelector('#tabbar button')", timeout=20000)
        except Exception: pass
        v = await page.evaluate("APP_VERSION")
        on = await page.evaluate("document.getElementById('upd').classList.contains('on')")
        R.check(G, "Actualizar recarga con la versión nueva y sin aviso", v == "9.9.9" and not on, v)
        R.check(G, "sin errores en consola (service worker)", not [e for e in errs if "favicon" not in e], errs[:3])
    finally:
        await b.close()
        srv.close()
        shutil.rmtree(root, ignore_errors=True)


async def test_sw_upgrade(p, chrome, R):
    """Paso real de la 2.5.3 (primero la red) a la 2.5.4: sin aviso falso y queda solo el caché nuevo."""
    G = "U5 SW"
    root = tempfile.mkdtemp(prefix="e2e254u_")
    copy_app(root)
    for f in ("index.html", "sw.js"):
        open(os.path.join(root, f), "wb").write(subprocess.check_output(["git", "-C", REPO, "show", BASE_253 + ":" + f]))
    srv = Server(root)
    b, ctx, page, errs = await new_ctx(p, chrome, sw=True)
    try:
        await boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        v0 = await page.evaluate("APP_VERSION")
        for f in ("index.html", "sw.js"):
            shutil.copy(os.path.join(REPO, f), os.path.join(root, f))
            touch_future(os.path.join(root, f))
        await page.reload()
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=15000)
        ks = []
        for _ in range(40):
            ks = await page.evaluate("caches.keys()")
            if ks == ["ajedrez-v" + current_version()]:
                break
            await page.wait_for_timeout(250)
        await page.wait_for_timeout(500)
        v1 = await page.evaluate("APP_VERSION")
        on = await page.evaluate("document.getElementById('upd').classList.contains('on')")
        cur = current_version()
        R.check(G, "de la 2.5.3 a la %s: carga la nueva, sin aviso falso, solo caché nuevo" % cur, v0 == "2.5.3" and v1 == cur and not on and ks == ["ajedrez-v" + cur], (v0, v1, on, ks))
        srv.slow = 8.0
        t0 = time.time()
        await page.reload(wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=20000)
        dt = time.time() - t0
        R.check(G, "después del cambio ya abre desde la copia guardada", dt < 3 and await page.evaluate("APP_VERSION") == current_version(), "%.1f s" % dt)
        srv.slow = 0.0
        await page.wait_for_timeout(8500)
    finally:
        await b.close()
        srv.close()
        shutil.rmtree(root, ignore_errors=True)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chrome", default="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else "")
    args = ap.parse_args()
    R = Results()
    srv = Server(REPO)
    async with async_playwright() as p:
        b, ctx, page, errs = await new_ctx(p, args.chrome)
        await boot(page, srv.url())
        try:
            await test_smoke(page, errs, R)
        except Exception as e:
            R.check("test_smoke", "la prueba terminó sin excepción", False, repr(e)[:300])
        for fn in (test_runner, test_modes, test_pgn):
            try:
                await fn(page, R)
            except Exception as e:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(e)[:300])
        R.check("General", "sin errores en consola (modo claro)", not errs, errs[:3])
        await b.close()
        for fn, a in ((test_dark, (args.chrome, srv.url())), (test_sw, (args.chrome,)), (test_sw_upgrade, (args.chrome,))):
            try:
                await fn(p, *a, R)
            except Exception as e:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(e)[:300])
    srv.close()
    L = ["# Pruebas de extremo a extremo (suite U1 a U7 de la 2.5.4) sobre la versión " + current_version(), "",
         "Chrome con perfil de iPhone (390×844, táctil). %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", d.replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
