#!/usr/bin/env python3
"""
Pruebas v2.6.3: ninguna pantalla se sale por el lado y el encabezado evita el difuminado de iOS 26.

  1. Barrido de pantallas (menús, 14 fichas, mazos abiertos y respondidos) en 375, 396 y 430 px: nada más ancho que la pantalla.
  2. Táctica: ¿Es segura? va primero, cada tema es una fila que abre su mazo, sin temas vacíos.
  3. Encabezado fijo y opaco, barra de estado normal, y el alto no se fuerza cuando la app ya empieza bajo la hora.

Uso: python tools/e2e_263.py   (informe en tools/e2e_263_report.md)
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e2e_254 as E
from playwright.async_api import async_playwright
REPORT = os.path.join(E.REPO, "tools", "e2e_263_report.md")
CHROME = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else ""

SWEEP = """async () => { const out = []; let n = 0; const v = document.getElementById('view'); const nap = ms => new Promise(r => setTimeout(r, ms));
  const chk = name => { n++; document.querySelectorAll('details').forEach(d => d.open = true);
    const w = [...v.querySelectorAll('*')].filter(e => !e.closest('svg') && !e.closest('.moves') && e.getBoundingClientRect().width && e.getBoundingClientRect().right > innerWidth + 1);
    if (v.scrollWidth > v.clientWidth + 1 || w.length) out.push(name + ' ' + v.scrollWidth + '>' + v.clientWidth + ' ' + w.slice(0, 2).map(e => e.tagName + '.' + e.className).join(',')); };
  for (const s of ['hoy', 'aperturas', 'tactica', 'finales', 'errores', 'ajustes', 'partidas', 'lecciones', 'ciclos']) { go(s); await nap(30); chk(s); }
  for (const k of Object.keys(ALL_LINES)) { go('linecard', { key: k }); chk('ficha ' + k); }
  for (const k of Object.keys(DECKS)) { if (!DECKS[k].items || !DECKS[k].items.length) continue; startDeck(k); await nap(60); chk('mazo ' + k);
    const o = document.querySelector('#opts .opt, .yn button, [data-safe]'); if (o) { o.click(); await nap(120); chk('mazo ' + k + ' respondido'); } }
  return { n, out }; }"""


async def main():
    R = E.Results(); srv = E.Server(E.REPO)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME or None, args=["--no-sandbox"])
        for w, h in ((375, 667), (396, 858), (430, 932)):
            ctx = await b.new_context(viewport={"width": w, "height": h}, is_mobile=True, has_touch=True, service_workers="block")
            await E.no_chesscom(ctx)
            page = await ctx.new_page(); errs = []; page.on("pageerror", lambda e: errs.append(str(e)))
            await E.boot(page, srv.url()); r = await page.evaluate(SWEEP)
            R.check("Ancho", "%d px: %d pantallas, ninguna se sale por el lado" % (w, r["n"]), r["n"] > 35 and not r["out"], r["out"][:4])
            R.check("Ancho", "%d px: sin errores" % w, not errs, errs[:3])
        await page.evaluate("go('tactica')")
        t = await page.evaluate("({ first: document.querySelector('#view .item b').textContent, th: [...document.querySelectorAll('.th')].map(e => [e.dataset.th, DATA.MOTIVOS.filter(i => i.theme === e.dataset.th).length]), chips: document.querySelectorAll('#view .chip').length })")
        R.check("Táctica", "¿Es segura? es lo primero", t["first"] == "¿Es segura?", t["first"])
        R.check("Táctica", "temas en filas, ninguno vacío, sin botones sueltos", len(t["th"]) >= 5 and all(n for _, n in t["th"]) and not t["chips"], t)
        await page.locator(".th").first.click(); await page.wait_for_timeout(200)
        R.check("Táctica", "tocar un tema abre su mazo", await page.evaluate("scr.name === 'drill'"))
        for sch in ("light", "dark"):
            await page.emulate_media(color_scheme=sch)
            s = await page.evaluate("(() => { const c = getComputedStyle(document.getElementById('hdr')); return { p: c.position, bg: c.backgroundColor, b: getComputedStyle(document.body).backgroundColor, w: document.getElementById('hdr').offsetWidth >= innerWidth * .9, bf: c.backdropFilter || 'none', m: document.querySelector('meta[name=apple-mobile-web-app-status-bar-style]').content }; })()")
            R.check("Encabezado", "%s: fijo, opaco, ancho completo, barra de estado normal" % sch, s["p"] == "sticky" and s["bg"] == s["b"] and s["bg"].startswith("rgb(") and s["w"] and s["bf"] == "none" and s["m"] == "default", s)
        ctx = await b.new_context(viewport={"width": 430, "height": 873}, screen={"width": 430, "height": 932}, service_workers="block")
        await E.no_chesscom(ctx)
        await ctx.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true })")
        page = await ctx.new_page(); await E.boot(page, srv.url())
        g = await page.evaluate("({ h: document.documentElement.style.height, b: Math.round(document.getElementById('tabbar').getBoundingClientRect().bottom), i: innerHeight })")
        R.check("Encabezado", "instalada con barra de estado normal: la barra de abajo queda dentro de la pantalla", g["h"] == "" and g["b"] <= g["i"], g)
        await b.close()
    srv.close()
    L = ["# Pruebas v2.6.3 (ancho y encabezado)", "", "%d pruebas · %s" % (len(R.rows), "todo OK" if not R.fails else "%d con falla" % R.fails), "", "| Grupo | Prueba | Estado | Detalle |", "|---|---|---|---|"]
    L += ["| %s | %s | **%s** | %s |" % (g, n, "OK" if ok else "FALLA", str(d).replace("|", "/")[:160]) for g, n, ok, d in R.rows]
    open(REPORT, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("OK" if not R.fails else "FALLAS: %d" % R.fails); sys.exit(1 if R.fails else 0)

if __name__ == "__main__":
    asyncio.run(main())
