#!/usr/bin/env python3
"""
Pruebas de extremo a extremo v2.5.6 (jugabilidad de mazos y plan). Playwright + Chrome con perfil de iPhone.

  1. Avance sin temporizadores: la explicación queda hasta que tocas Siguiente (bajo la explicación, sin opciones
     encima), el panel o Enter. Automático solo en ejercicios consolidados (3 aciertos limpios seguidos) y con
     respuesta limpia. Plan de juego: el rival responde recién cuando tú sigues. Última posición de una parte de
     la sesión: no salta sola a la parte siguiente.
  2. Radar, pregunta 2 como jugada real (dos toques o arrastre): take, takeAlso (también gana), takeLose (con su
     explicación), "Nada gratis", y gestos que no gastan intento (tocar la pieza rival, jugada que no come).
  3. Modo señalar: aviso "Señala, no muevas" y borde ámbar; casilla vacía, pieza imposible o arrastre no gastan
     intento (Radar 1, ¿Es segura? paso 2, Escaneo, Mis errores sin jugada, pregunta de señalar del plan).
  4. Coordenadas en el tablero chico (miniBoardHtml), con blancas y con negras.
  5. Runner sin envoltorios y datos: solo cambia el paso 2 de Radar respecto de la 2.5.5, verificado (tools/radar_256.py).
  6. Paso real 2.5.5 → 2.5.6 con el aviso "Hay una versión nueva", sin perder el progreso.

Uso: python tools/e2e_256.py   (informe en tools/e2e_256_report.md). Complementa a e2e_254 y e2e_255.
"""
import asyncio, json, os, re, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
import datos
import chess
from playwright.async_api import async_playwright

REPO = E.REPO
REPORT = os.path.join(REPO, "tools", "e2e_256_report.md")
BASE_255 = "1ddaf92"  # main con la 2.5.5 publicada (merge del PR #12)
# archivos de datos que cambian a propósito en versiones posteriores (se prueban en su propio e2e)
LATER = {"repertorio/londres.json", "repertorio/escandinava.json", "plan.json", "plan_meta.json",  # 2.5.7
         "repertorio/eslava.json", "repertorio/otras_b.json", "motivos.json", "segura.json", "nada.json", "convertir.json", "conceptos.json", "defend.json", "mate1.json", "mate2.json"}  # 2.9.2: textos corregidos (tools/verify_textos.py)
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""


def git_show(rev, path):
    return subprocess.check_output(["git", "-C", REPO, "show", rev + ":" + path])


def root_255():
    """Carpeta servida con la 2.5.5 tal como se publicó (index.html, sw.js y data/ de ese commit)."""
    root = tempfile.mkdtemp(prefix="e2e256_")
    E.copy_app(root)
    for f in ("index.html", "sw.js"):
        open(os.path.join(root, f), "wb").write(git_show(BASE_255, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    arch = subprocess.check_output(["git", "-C", REPO, "archive", BASE_255, "data"])
    subprocess.run(["tar", "-x", "-C", root], input=arch, check=True)
    return root


def deploy_current(root):
    for f in ("index.html", "sw.js"):
        shutil.copy(os.path.join(REPO, f), os.path.join(root, f))
        E.touch_future(os.path.join(root, f))
    shutil.rmtree(os.path.join(root, "data"), ignore_errors=True)
    shutil.copytree(os.path.join(REPO, "data"), os.path.join(root, "data"))
    for dp, _, fs in os.walk(os.path.join(root, "data")):
        for x in fs:
            E.touch_future(os.path.join(dp, x))


async def deck(page, key, ids, src="RADAR", extra=""):
    """Mazo con posiciones elegidas. extra: JS que corre antes (por ejemplo, marcar consolidadas)."""
    await page.evaluate("""a => { %s; session = null; line = null;
      const items = a.ids.map(id => DATA[a.src].find(i => i.id === id));
      window.__done = null; startDeck(a.key, { items, onDone: r => { window.__done = r; } }); }""" % extra, {"key": key, "ids": ids, "src": src})
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=5000)


async def drag(page, frm, to):
    a = await page.evaluate(E.JS_SQ, frm)
    b = await page.evaluate(E.JS_SQ, to)
    await page.mouse.move(a["x"], a["y"])
    await page.mouse.down()
    await page.mouse.move((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2, steps=4)
    await page.mouse.move(b["x"], b["y"], steps=4)
    await page.mouse.up()
    await page.wait_for_timeout(150)


async def st(page):
    return await page.evaluate("""() => ({ pos: run ? run.pos : null, step: run ? run.step : null, answered: run ? run.answered : null,
      attempts: run ? run.attempts : null, panel: document.getElementById('panel') ? document.getElementById('panel').className : null,
      fb: document.getElementById('fb') ? document.getElementById('fb').textContent : null,
      next: !!document.getElementById('next'), opts: document.querySelectorAll('#opts button').length,
      point: !!document.querySelector('.board-wrap.point'), ptag: !!document.querySelector('#panel .ptag') })""")


# ───────────────────────── 1. avance ─────────────────────────
async def test_advance(page, R):
    G = "Avance"
    await page.evaluate("() => { S.items = {}; S.set.auto = true; save(); }")
    # Radar nuevo: pregunta 1 limpia, la explicación no se va
    await deck(page, "radar", ["r1jwl1zj", "rlekrrg"])
    await page.locator("#opts .opt").first.click()  # "Ninguna, todo seguro" (correcta en r1jwl1zj: answer null)
    why = await page.evaluate("DATA.RADAR.find(i => i.id === 'r1jwl1zj').steps[0].why")
    await page.wait_for_timeout(2600)
    s = await st(page)
    pt = await E.text(page, "#panel")
    R.check(G, "acierto limpio en ejercicio nuevo: la explicación sigue a los 2,6 s", s["step"] == 0 and s["answered"] and s["next"] and why in pt, s)
    geo = await page.evaluate("(() => { const p = document.getElementById('panel').getBoundingClientRect(), n = document.getElementById('next').getBoundingClientRect(); return { gap: Math.round(n.top - p.bottom), opts: document.querySelectorAll('#opts button').length, bottom: Math.round(n.bottom), h: innerHeight }; })()")
    R.check(G, "Siguiente justo bajo la explicación (sin opciones encima) y a la vista", geo["opts"] == 0 and 0 <= geo["gap"] <= 30 and geo["bottom"] <= geo["h"], geo)
    await page.click("#panel")
    await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=3000)
    R.check(G, "tocar la explicación avanza", True)
    # pregunta 2: Nada gratis es incorrecto aquí (hay Nxg5); juego la captura y Enter avanza
    await E.play(page, "f3", "g5")
    await page.wait_for_timeout(2600)
    s = await st(page)
    R.check(G, "última pregunta de la posición: tampoco se va sola", s["pos"] == 0 and s["answered"] and s["next"], s)
    await page.keyboard.press("Enter")
    await page.wait_for_function("run && run.pos === 1 && !run.answered", timeout=3000)
    R.check(G, "Enter avanza", True)
    cs = await page.evaluate("S.items.r1jwl1zj")
    R.check(G, "posición limpia: suma 1 a los aciertos limpios seguidos", cs and cs.get("cs") == 1 and cs.get("ok") == 1, cs)
    # ejercicio consolidado (3 seguidos): avanza solo en las dos preguntas
    await deck(page, "radar", ["rlekrrg", "r1vjtn67"], extra="S.items.rlekrrg = { n: 3, ok: 3, f: 0, last: 0, cs: 3 }; save()")
    t0 = time.time()
    await page.locator("#opts .opt").first.click()
    await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=4000)
    await page.locator("#opts .opt", has_text="Nada gratis").click()
    await page.wait_for_function("run && run.pos === 1 && !run.answered", timeout=4000)
    R.check(G, "consolidado y limpio: avanza solo (pregunta 1 y 2)", True, "%.1f s" % (time.time() - t0))
    # consolidado pero con la pregunta 1 fallada: nada avanza solo y la posición cuenta como fallada
    await deck(page, "radar", ["r1jwl1zj"], extra="S.items.r1jwl1zj = { n: 3, ok: 3, f: 0, last: 0, cs: 3 }; save()")
    await E.tap_sq(page, "e4")  # pieza tuya que no está en peligro: falla (sin nada que encontrar no hay segundo intento)
    await page.wait_for_timeout(2600)
    s = await st(page)
    R.check(G, "consolidado pero fallado: no avanza solo", s["step"] == 0 and s["answered"] and s["next"] and "bad" in s["panel"], s)
    await page.click("#next")
    await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=3000)
    await E.play(page, "f3", "g5")
    await page.wait_for_timeout(2600)
    s = await st(page)
    R.check(G, "y la pregunta 2 bien tampoco avanza sola (la posición ya no es limpia)", s["answered"] and s["next"] and "good" in s["panel"], s)
    await page.click("#next")
    await page.wait_for_function("window.__done", timeout=3000)
    done = await page.evaluate("window.__done")
    rec = await page.evaluate("S.items.r1jwl1zj")
    R.check(G, "pregunta 1 fallada y 2 bien: la posición cuenta como fallada y reinicia los seguidos", done["ok"] == 0 and done["total"] == 1 and rec["cs"] == 0 and rec["f"] == 1, (done, rec))
    # Plan de juego: la respuesta y su explicación esperan; el rival responde cuando tú sigues
    await page.evaluate("""() => { session = null; window.__done = null; const it = DATA.PLAN.find(i => i.id === 'pl_l_mate');
      startDeck('plan_londres', { items: [it], onDone: r => { window.__done = r; } }); }""")
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=4000)
    await E.play(page, "h5", "h7")
    await page.wait_for_timeout(2600)
    s = await st(page)
    pt = await E.text(page, "#panel")
    R.check(G, "Plan: tras acertar, la explicación sigue y el rival no ha respondido (2,6 s)", s["step"] == 0 and s["answered"] and "Qxh7+" in pt and await page.evaluate("Board.pieceAt('g8') === 'bK'"), pt[:80])
    await page.click("#next")
    await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=4000)
    R.check(G, "Plan: al seguir, el rival responde (Kf8) y llega la pregunta siguiente", await page.evaluate("Board.pieceAt('f8') === 'bK' && /Kf8/.test(document.querySelector('.board-foot').textContent)"))
    await page.evaluate("() => { run = null; go('hoy'); }")
    # Sesión: la última explicación de una parte no salta sola a la parte siguiente
    await page.evaluate("""() => { session = null; window.__next = 0; const it = DATA.MATE1[0];
      startDeck('remates', { items: [it], onDone: () => { window.__next++; } }); }""")
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=4000)
    sol = await page.evaluate("run.items[0].steps[0].sols[0]")
    await E.play(page, sol["from"], sol["to"])
    await page.wait_for_timeout(2600)
    R.check(G, "Sesión: la última explicación de una parte espera (no pasa a la siguiente parte sola)", await page.evaluate("window.__next === 0 && !!document.getElementById('next')"))
    await page.click("#next")
    await page.wait_for_timeout(200)
    R.check(G, "y Siguiente pasa a la parte siguiente", await page.evaluate("window.__next === 1"))
    await page.evaluate("() => { run = null; go('hoy'); }")


# ───────────────────────── 2. Radar 2 como jugada ─────────────────────────
async def to_q2(page, ids, extra=""):
    await deck(page, "radar", ids, extra=extra)
    ans = await page.evaluate("run.items[0].steps[0].answer")
    if ans:
        await E.tap_sq(page, ans)
    else:
        await page.locator("#opts .opt").first.click()
    await page.click("#next")
    await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=3000)


async def test_take(page, R):
    G = "Radar 2"
    await to_q2(page, ["r1jwl1zj"])
    s = await st(page)
    R.check(G, "pregunta 2 es jugada: sin aviso de señalar ni borde ámbar", not s["point"] and not s["ptag"] and s["opts"] == 1, s)
    await E.tap_sq(page, "g5")  # gesto viejo: tocar la pieza rival
    s = await st(page)
    R.check(G, "tocar la pieza rival primero: solo aviso, no gasta intento", s["attempts"] == 0 and not s["answered"] and "toca tu pieza" in (s["fb"] or "") and "bad" not in s["panel"], s)
    await E.play(page, "b1", "c3")  # jugada que no come
    s = await st(page)
    R.check(G, "jugada que no come: aviso, no gasta intento", s["attempts"] == 0 and not s["answered"] and "captura" in (s["fb"] or ""), s)
    await E.play(page, "f3", "g5")
    s = await st(page)
    h = await E.text(page, "#panel h3")
    R.check(G, "take con dos toques (f3 → g5): correcto y el caballo queda en g5", s["answered"] and "good" in s["panel"] and h == "Correcto · Nxg5" and await page.evaluate("Board.pieceAt('g5') === 'wN'"), h)
    # arrastre
    await to_q2(page, ["rv22rwy"])
    await drag(page, "f3", "h4")
    h = await E.text(page, "#panel h3")
    R.check(G, "take arrastrando la pieza (Nxh4)", h == "Correcto · Nxh4", h)
    # takeAlso: r17liotb, Nxf7 también gana (motor)
    await to_q2(page, ["r17liotb"])
    await E.play(page, "g5", "f7")
    pt = await E.text(page, "#panel")
    R.check(G, "otra captura de la misma pieza que también gana (Nxf7): correcta, con la mejor según el motor", "Correcto · Nxf7" in pt and "también gana" in pt and "Bxf7+" in pt and await page.evaluate("run.attempts === 0"), pt[:120])
    # takeLose: r1b0wf16 (negras), Qxd5 pierde la dama
    await to_q2(page, ["r1b0wf16"])
    await E.play(page, "d8", "d5")
    s = await st(page)
    R.check(G, "captura de la misma pieza que pierde (Qxd5): explicación propia y un intento menos", s["attempts"] == 1 and not s["answered"] and "cxd5 te come la dama" in (s["fb"] or "") and "bad" in s["panel"] and await page.evaluate("Board.pieceAt('d8') === 'bQ'"), s["fb"])
    q = await E.text(page, "#panel .ask")
    R.check(G, "tras el intento fallido la pregunta sigue a la vista", q and "gratis" in q, q)
    await E.play(page, "f6", "d5")
    pt = await E.text(page, "#panel")
    R.check(G, "segundo fallo: muestra la correcta jugada (exd5) con las dos explicaciones", "Era peón come en d5 (exd5)" in pt and "cambias caballo por caballo" in pt and await page.evaluate("Board.pieceAt('d5') === 'bP'"), pt[:140])
    # Nada gratis
    await to_q2(page, ["rlekrrg"])
    await page.locator("#opts .opt", has_text="Nada gratis").click()
    R.check(G, "sin nada gratis: el botón Nada gratis es la correcta", (await E.text(page, "#panel h3")) == "Correcto: nada gratis")
    await to_q2(page, ["r1jwl1zj"])
    await page.locator("#opts .opt", has_text="Nada gratis").click()
    s = await st(page)
    R.check(G, "con algo gratis, Nada gratis gasta un intento y deja seguir", s["attempts"] == 1 and not s["answered"] and "Sí hay algo gratis" in (s["fb"] or ""), s)
    await page.evaluate("() => { run = null; go('hoy'); }")


# ───────────────────────── 3. señalar ─────────────────────────
async def test_point(page, R):
    G = "Señalar"
    await deck(page, "radar", ["r1jwl1zj"])
    s = await st(page)
    frame = await page.evaluate("(() => { const w = document.querySelector('.board-wrap'); return getComputedStyle(w).backgroundColor; })()")
    mark = await page.evaluate("getComputedStyle(document.querySelector('.ptag')).backgroundColor")
    R.check(G, "Radar 1: aviso Señala, no muevas y borde ámbar", s["point"] and s["ptag"] and frame == mark and "Señala, no muevas" in (await E.text(page, "#panel .ctx")), (frame, mark))
    await E.tap_sq(page, "e5")  # vacía? no: e5 es peón negro
    s1 = await st(page)
    await E.tap_sq(page, "d4")  # vacía
    s2 = await st(page)
    R.check(G, "Radar 1: tocar una pieza rival o una casilla vacía no gasta intento", s1["attempts"] == 0 and s2["attempts"] == 0 and not s2["answered"] and "pieza tuya" in (s2["fb"] or ""), (s1["fb"], s2["fb"]))
    await drag(page, "f3", "e5")
    s3 = await st(page)
    R.check(G, "Radar 1: arrastrar no gasta intento ni mueve", s3["attempts"] == 0 and "no se mueve" in (s3["fb"] or "") and await page.evaluate("Board.pieceAt('f3') === 'wN'"), s3["fb"])
    await E.tap_sq(page, "e4")
    s4 = await st(page)
    R.check(G, "Radar 1: una pieza tuya equivocada sí gasta intento", s4["attempts"] == 1 and "bad" in s4["panel"], s4)
    # ¿Es segura? paso 2
    seg = await page.evaluate("DATA.SEGURA.find(i => !i.safe && i.accept.length && !i.accept.every(a => Board.pieceAt(a) === undefined)).id")
    await page.evaluate("""id => { window.__done = null; const it = DATA.SEGURA.find(i => i.id === id); startDeck('segura', { items: [it], onDone: r => { window.__done = r; } }); }""", seg)
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=4000)
    await page.locator("#opts .opt", has_text="Regala algo").click()
    s = await st(page)
    empty = await page.evaluate("""(() => { const it = run.items[0]; for (const f of 'abcdefgh') for (let r = 1; r <= 8; r++) { const q = f + r; if (!Board.pieceAt(q) && q !== it.mv.to && !it.accept.includes(q)) return q; } })()""")
    await E.tap_sq(page, empty)
    s2 = await st(page)
    R.check(G, "¿Es segura? paso 2: modo señalar visible y casilla vacía no gasta intento", s["point"] and s["ptag"] and s["opts"] == 0 and s2["attempts"] == 0 and "vacía" in (s2["fb"] or ""), (s, s2["fb"]))
    # Escaneo: pregunta 2 (capturas: solo piezas rivales)
    esc = await page.evaluate("DATA.ESCANEO.find(i => i.caps.length).id")
    await page.evaluate("""id => { const it = DATA.ESCANEO.find(i => i.id === id); startDeck('escaneo', { items: [it] }); }""", esc)
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=4000)
    await page.click("#multiGo")  # paso 1 (lo que sea)
    await page.click("#next")
    await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=3000)
    own = await page.evaluate("(() => { const o = run.items[0].orient; for (const f of 'abcdefgh') for (let r = 1; r <= 8; r++) { const p = Board.pieceAt(f + r); if (p && p[0] === o) return f + r; } })()")
    await E.tap_sq(page, own)
    sel = await page.evaluate("run.sel.slice()")
    fb = await E.text(page, "#fb")
    cap = await page.evaluate("run.items[0].caps[0]")
    await E.tap_sq(page, cap)
    sel2 = await page.evaluate("run.sel.slice()")
    R.check(G, "Escaneo: en capturas, tocar una pieza tuya no se marca (aviso); una rival sí", sel == [] and "rival" in (fb or "") and sel2 == [cap], (sel, sel2, fb))
    # Mis errores sin jugada correcta: "¿qué pieza tuya queda regalada?"
    await page.evaluate("""() => { const c = { id: 'tst1', fen: 'r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3', fenAfter: 'r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3',
      orient: 'w', played: 'Bc4', cat: 'suelta', threatTo: 'c4', note: 'prueba', box: 0, due: 0 };
      const it = cardItem(c); startDeck('revisar', { deck: { title: 'Prueba', items: [it] }, items: [it] }); }""")
    await page.wait_for_function("run && document.querySelector('#panel .ask')", timeout=4000)
    s = await st(page)
    await E.tap_sq(page, "c6")
    s2 = await st(page)
    R.check(G, "Mis errores sin jugada: señalar visible; tocar una pieza rival no gasta intento", s["point"] and s["ptag"] and s2["attempts"] == 0 and "pieza tuya" in (s2["fb"] or ""), s2["fb"])
    # Plan: pregunta de señalar (h7) en la historia del Londres
    await page.evaluate("""() => { const it = DATA.PLAN.find(i => i.id === 'pl_l_hist'); startDeck('plan_londres', { items: [it] }); }""")
    for _ in range(40):
        k = await page.evaluate("run && curStep().kind")
        if k == "square":
            break
        if await page.locator("#next").count():
            await page.click("#next")
        else:
            sol = await page.evaluate("curStep().sols && curStep().sols[0]")
            if sol:
                await E.play(page, sol["from"], sol["to"])
        await page.wait_for_timeout(700)
    s = await st(page)
    own = await page.evaluate("(() => { for (const f of 'abcdefgh') for (let r = 1; r <= 8; r++) { const p = Board.pieceAt(f + r); if (p && p[0] === 'w') return f + r; } })()")
    await E.tap_sq(page, own)
    s2 = await st(page)
    await E.tap_sq(page, "h7")
    h = await E.text(page, "#panel h3")
    R.check(G, "Plan (historia del Londres): pregunta de señalar con aviso; pieza tuya no gasta intento; h7 correcta", s["point"] and s2["attempts"] == 0 and h == "Correcto · h7", (s["point"], s2["fb"], h))
    await page.evaluate("() => { run = null; go('hoy'); }")


# ───────────────────────── 4. tablero chico ─────────────────────────
async def test_mini(page, R):
    G = "Tablero chico"
    res = await page.evaluate("""(() => { const d = document.createElement('div');
      d.innerHTML = miniBoardHtml('rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1', 'w');
      const w = [...d.querySelectorAll('.c.f')].map(x => x.textContent).join(''), wr = [...d.querySelectorAll('.c.r')].map(x => x.textContent).join('');
      d.innerHTML = miniBoardHtml('rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1', 'b');
      const b = [...d.querySelectorAll('.c.f')].map(x => x.textContent).join(''), br = [...d.querySelectorAll('.c.r')].map(x => x.textContent).join('');
      return { w, wr, b, br }; })()""")
    R.check(G, "letras a-h y números 1-8 (blancas abajo)", res["w"] == "abcdefgh" and res["wr"] == "87654321", res)
    R.check(G, "con negras abajo se invierten (h-a, 1-8)", res["b"] == "hgfedcba" and res["br"] == "12345678", res)
    await page.evaluate("go('plan', { k: 'londres' })")
    await page.wait_for_timeout(300)
    n = await page.evaluate("(() => { const m = document.querySelector('.mini'); if (!m) return null; const c = m.querySelector('.c'); return { n: m.querySelectorAll('.c').length, vis: c ? getComputedStyle(c).opacity : null, fs: c ? getComputedStyle(c).fontSize : null }; })()")
    R.check(G, "pantalla del plan del Londres: 16 coordenadas visibles en el tablero chico", n and n["n"] == 16 and float(n["vis"]) > 0.5, n)
    await page.evaluate("go('hoy')")


# ───────────────────────── 5. código y datos ─────────────────────────
def sin_errores(raw):
    """Una apertura sin los campos wrongs (2.6.1, tools/errores_261.py) ni laminas (2.6.2, tools/laminas_262.py)."""
    return json.loads(raw, object_hook=lambda d: {k: v for k, v in d.items() if k not in ("wrongs", "laminas")})


def test_static(R):
    G = "Código y datos"
    html = open(os.path.join(REPO, "index.html"), encoding="utf-8").read()
    wraps = re.findall(r"const\s+_\w+\s*=\s*(finishStep|drillStep|advance|judgeSquare|judgeMove|SCREENS\.drill)\s*;", html)
    reassign = re.findall(r"^\s*(finishStep|drillStep|advance|judgeSquare|judgeMove|SCREENS\.drill)\s*=", html, re.M)
    defs = {f: len(re.findall(r"^function %s\(" % f, html, re.M)) for f in ("finishStep", "drillStep", "advance", "judgeSquare", "judgeMove")}
    R.check(G, "runner sin envoltorios: cada función definida una vez y nunca reasignada", not wraps and reassign == ["SCREENS.drill"] and all(v == 1 for v in defs.values()), (wraps, reassign, defs))
    R.check(G, "sin temporizadores fijos de 1,4 / 1,8 / 1,2 s en el runner", not re.search(r"last \? 1800 : 1400|, 1200\);", html))
    old = json.loads(subprocess.check_output(["git", "-C", REPO, "show", BASE_255 + ":data/radar.json"]))
    cur = json.load(open(os.path.join(REPO, "data", "radar.json"), encoding="utf-8"))
    D5 = {}
    for f in datos.old_files(REPO):
        if f == "radar.json" or f in LATER:
            continue
        a = subprocess.check_output(["git", "-C", REPO, "show", BASE_255 + ":data/" + f])
        b = open(os.path.join(REPO, "data", f), "rb").read()
        if a != b and not (f.split("/")[0] in ("repertorio", "mas-adelante") and sin_errores(a) == sin_errores(b)):
            D5[f] = True
    R.check(G, "datos: fuera de radar.json (y de lo que cambia la 2.5.7) todo idéntico a la 2.5.5", not D5, list(D5)[:3])
    diff_ok, n_take, n_also, n_lose, probs = True, 0, 0, 0, []
    for o, c in zip(old, cur):
        if (o["steps"][0] != c["steps"][0] and o["id"] != "rv22rwy") or {k: v for k, v in o.items() if k != "steps"} != {k: v for k, v in c.items() if k != "steps"}:
            diff_ok = False
        so, sc = o["steps"][1], c["steps"][1]
        rest = {k: v for k, v in sc.items() if k not in ("kind", "hint", "takeAlso", "takeLose")}
        if rest != {k: v for k, v in so.items() if k not in ("kind", "hint")} or sc["kind"] != "take":
            diff_ok = False
        b = chess.Board(c["fen"])
        if sc["answer"]:
            n_take += 1
            plain = lambda x: x.replace("+", "").replace("#", "")
            m = next((m for m in b.legal_moves if plain(b.san(m)) == plain(sc["take"])), None)
            if not m or not b.is_capture(m) or chess.square_name(m.to_square) != sc["answer"]:
                probs.append(c["id"])
            for x in sc.get("takeAlso", []) + sc.get("takeLose", []):
                mv = chess.Move.from_uci(x["from"] + x["to"])
                if mv not in b.legal_moves or not b.is_capture(mv) or x["to"] != sc["answer"] or plain(b.san(mv)) != x["san"]:
                    probs.append(c["id"] + ":" + x["san"])
            n_also += len(sc.get("takeAlso", [])); n_lose += len(sc.get("takeLose", []))
            if any("why" not in x or "—" in x["why"] for x in sc.get("takeLose", [])):
                probs.append(c["id"] + ":why")
    R.check(G, "radar.json: solo cambia la pregunta 2 (kind take, consigna, takeAlso, takeLose)", diff_ok and len(old) == len(cur) == 76)
    R.check(G, "radar.json: take legal y captura en answer; takeAlso/takeLose legales, misma pieza, con explicación", not probs and n_take == 44, (n_take, n_also, n_lose, probs[:3]))


# ───────────────────────── 6. paso real 2.5.5 → 2.5.6 ─────────────────────────
async def test_upgrade(p, R):
    G = "Paso 2.5.5 → actual"
    cur = E.current_version()
    root = root_255()
    srv = E.Server(root)
    b, ctx, page, errs = await E.new_ctx(p, CHROME, sw=True)
    try:
        await E.boot(page, srv.url())
        await page.wait_for_function("navigator.serviceWorker.controller", timeout=15000)
        await page.wait_for_timeout(800)
        v0 = await page.evaluate("APP_VERSION")
        await page.evaluate("() => { S.items.r1jwl1zj = { n: 2, ok: 2, f: 0, last: 1 }; S.days['2026-12-01'] = { n: 9, ok: 7 }; save(); }")
        deploy_current(root)
        await page.reload()
        await page.wait_for_function("document.querySelector('#tabbar button')", timeout=15000)
        await page.wait_for_function("document.getElementById('upd') && document.getElementById('upd').classList.contains('on')", timeout=30000)
        txt = await E.text(page, "#upd")
        R.check(G, "con la 2.5.5 abierta aparece Hay una versión nueva", v0 == "2.5.5" and await page.evaluate("APP_VERSION") == "2.5.5" and "versión nueva" in (txt or ""), (v0, txt))
        await page.click("#updGo")
        await page.wait_for_function("typeof APP_VERSION === 'string' && APP_VERSION === '%s' && typeof S === 'object' && document.querySelector('#tabbar button')" % cur, timeout=20000)
        st_ = await page.evaluate("""async () => ({ v: APP_VERSION, on: document.getElementById('upd').classList.contains('on'), caches: (await caches.keys()).filter(k => k.indexOf('ajedrez-v') === 0),
          kind: DATA.RADAR.find(i => i.id === 'r1jwl1zj').steps[1].kind, item: S.items.r1jwl1zj, day: S.days['2026-12-01'] })""")
        R.check(G, "Actualizar carga la %s, sin aviso y solo con su caché" % cur, st_["v"] == cur and not st_["on"] and st_["caches"] == ["ajedrez-v" + cur], st_)
        R.check(G, "con los datos nuevos (Radar 2 como jugada) y el progreso intacto", st_["kind"] == "take" and st_["item"]["n"] == 2 and st_["day"]["n"] == 9, st_)
        await deck(page, "radar", ["r1jwl1zj"])
        await page.locator("#opts .opt").first.click()
        await page.click("#next")
        await page.wait_for_function("run && run.step === 1 && !run.answered", timeout=3000)
        await E.play(page, "f3", "g5")
        h = await E.text(page, "#panel h3")
        await page.click("#next")
        await page.wait_for_timeout(200)
        rec = await page.evaluate("S.items.r1jwl1zj")
        R.check(G, "tras actualizar, Radar se juega y el contador de seguidos parte desde el progreso viejo", h == "Correcto · Nxg5" and rec["n"] == 3 and rec["cs"] == 1, (h, rec))
        await ctx.set_offline(True)
        await page.reload()
        await page.wait_for_function("typeof S === 'object' && document.querySelector('#tabbar button')", timeout=15000)
        R.check(G, "sin conexión abre la %s" % cur, await page.evaluate("APP_VERSION") == cur)
        await ctx.set_offline(False)
        bad = [e for e in errs if "favicon" not in e and "ERR_INTERNET_DISCONNECTED" not in e]
        R.check(G, "sin errores en consola", not bad, bad[:3])
    finally:
        await b.close()
        srv.close()
        shutil.rmtree(root, ignore_errors=True)


async def test_ui(p, R):
    srv = E.Server(REPO)
    b, ctx, page, errs = await E.new_ctx(p, CHROME)
    try:
        await E.boot(page, srv.url())
        n0 = len(errs)
        for fn in (test_advance, test_take, test_point, test_mini):
            try:
                await fn(page, R)
            except Exception as e:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(e)[:300])
        # pantalla chica: tras responder, Siguiente a la vista sin scroll
        await page.set_viewport_size({"width": 375, "height": 667})
        await deck(page, "radar", ["r1jwl1zj"])
        await page.locator("#opts .opt").first.click()
        vis = await page.evaluate("(() => { const r = document.getElementById('next').getBoundingClientRect(); return { bottom: Math.round(r.bottom), h: innerHeight, scroll: document.getElementById('view').scrollTop }; })()")
        R.check("Pantalla chica", "iPhone SE: tras responder, Siguiente a la vista sin scroll", vis["bottom"] <= vis["h"] and vis["scroll"] == 0, vis)
        await page.set_viewport_size(E.IPHONE["viewport"])
        await page.evaluate("() => { run = null; go('hoy'); }")
        # recorrido general sin errores (también arranca una sesión)
        await E.test_smoke(page, errs, R)
        R.check("General", "sin errores en consola en todas las pruebas de interfaz", len(errs) == 0, errs[:3])
    finally:
        await b.close()
        srv.close()


async def main():
    R = E.Results()
    test_static(R)
    async with async_playwright() as p:
        for fn in (test_ui, test_upgrade):
            try:
                await fn(p, R)
            except Exception as e:
                R.check(fn.__name__, "la prueba terminó sin excepción", False, repr(e)[:300])
    L = ["# Pruebas de extremo a extremo v2.5.6 (jugabilidad de mazos y plan)", "",
         "Chrome con perfil de iPhone. %d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "",
         "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", d.replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    if not E.WEBKIT: open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("OK" if not R.fails else "FALLAS: %d" % R.fails)
    sys.exit(1 if R.fails else 0)


if __name__ == "__main__":
    asyncio.run(main())
