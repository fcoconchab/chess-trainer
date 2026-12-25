// Saca los textos tal como se ven en pantalla, para compararlos con el tablero (lo usa tools/verify_textos.py).
// Responde cada ejercicio de verdad (startDeck, judgeSafe, judgeMomento...) y lee el panel y el paso a paso. Sin esperas ni animaciones.
(() => {
  window.setTimeout = (f, ms, ...a) => { Promise.resolve().then(() => f(...a)); return 0; };
  Board.animate = (f, t, cb) => { if (cb) cb(); }; beep = () => {}; toast = () => {}; Object.defineProperty(window, "innerHeight", { value: 900 });
  S.set.auto = false;
  const txt = e => (e ? e.textContent.replace(/\s+/g, " ").trim() : "");
  const listo = async () => { for (let i = 0; i < 400 && !(run && run.answered); i++) await null; return !!(run && run.answered); };
  function panel() {
    const v = document.querySelector("#panel .verdict"); if (!v) return null; const h = v.querySelector("h3").cloneNode(true); h.querySelectorAll("button").forEach(b => b.remove());
    const dl = v.querySelector("dl.teach"), rows = dl ? [...dl.querySelectorAll("dt")].map(d => [txt(d), txt(d.nextElementSibling)]) : [...v.querySelectorAll("p")].filter(p => !p.classList.contains("tiny") && !p.classList.contains("esa") && !p.classList.contains("hits")).map(p => ["", txt(p)]);
    const out = { t: txt(h), rows, esa: txt(v.querySelector(".esa")) }; const b = document.getElementById("seeNext");
    if (b) { b.click(); const K = pasoKeep; if (K && K.P) { const me = curItem().orient; out.tabs = K.P.tabs.map(X => ({ t: X.t || "", fen: X.w[0].fen, u: X.w.slice(1).map(s => uciOf(s.mv)), caps: X.w.slice(1).map(s => pasoCaption(s, me)), end: X.w.length > 1 ? pasoEnd(X.w, me, X.harm, X.saves) : "" })); } const c = document.getElementById("seeNext"); if (c && document.getElementById("paso")) c.click(); }
    return out;
  }
  const base = (src, it, extra) => Object.assign({ src, id: it.id, fen: it.fen, me: it.orient, full: ((DATA.LINEAS || {})[it.id + ":" + ((extra && extra.step) || 0)] || [0]).slice(1) }, extra);
  const out = []; const push = (src, it, extra, P) => out.push(Object.assign(base(src, it, extra), P || { t: "(sin panel)", rows: [] }));
  const abre = (k, it) => { run = null; startDeck(k, { items: [it], deck: { title: "x" } }); };
  const uci = m => m.from + m.to + (m.promotion || "");
  async function seguras() { for (const it of DATA.SEGURA) { abre("segura", it); judgeSafe(!it.safe); await listo(); push("segura", it, { u: uci(it.mv), safe: it.safe, pun: it.punish ? [uci(it.punish)] : [] }, panel()); } }
  async function radar() {
    for (const it of DATA.RADAR) for (let s = 0; s < it.steps.length; s++) {
      const st = it.steps[s], ir = () => { abre("radar", it); for (let k = 0; k < s; k++) { run.step++; } if (s) render(); };
      ir(); if (st.kind === "square") judgeSquare(st.answer); else if (st.answer) { const m = new Chess(it.fen).move(st.take); judgeTake(m.from, m.to); } else judgeTake(null, null);
      await listo(); push("radar", it, { step: s, kind: st.kind, answer: st.answer, take: st.take || null, otra: it.steps[1] && it.steps[1].take || null }, panel());
      for (const x of st.takeAlso || []) { ir(); judgeTake(x.from, x.to); await listo(); push("radar", it, { step: s, kind: "also", answer: st.answer, take: st.take, u: x.from + x.to }, panel()); }
      for (const x of st.takeLose || []) out.push(base("radar", it, { step: s, kind: "lose", answer: st.answer, u: x.from + x.to, t: "", rows: [["", x.why]] }));
    }
  }
  async function simples(k, D) {
    for (const it of D) for (let s = 0; s < it.steps.length; s++) {
      abre(k, it); if (s) { run.step = s; render(); } const st = it.steps[s], s0 = (st.sols || [])[0];
      if (st.kind === "choice") judgeChoice(st.answer); else if (st.kind === "square") judgeSquare(st.answer); else if (s0) judgeMove(s0.from, s0.to); else if (st.kind === "mixed") judgeMixed(null, null); else continue;
      if (s0 && s0.reply) { push(k, it, { step: s, u: uci(s0), san: s0.san }, { t: "", rows: [["", st.why]] }); continue; }
      await listo(); push(k, it, { step: s, kind: st.kind, u: s0 ? uci(s0) : null, san: s0 ? s0.san : null, hint: st.hint || "", ask: st.ask, target: it.target || null, take: it.take || null, quiet: it.quiet || null, answer: st.answer || null, att: st.att || null, def: st.def || null }, panel());
    }
  }
  const itemDe = m => { const c = S.cards.find(x => x.mo === m.id); return c ? momentItem(c) : { id: "no:" + m.id, fen: m.fen, orient: m.color, last: m.last, line: "x", hide: true, mom: m, steps: [{ kind: "momento", ask: "x", hint: "" }] }; };
  const clase = (m, u) => (m.m && m.m[u] ? m.m[u][0] : -1);
  // de cada posición: todas las jugadas que fallan; de las demás, la mejor, la de la partida, una buena y una regular
  function jugadas(m, todas) { const us = Object.keys(m.m), ch = u => new Chess(m.fen).move(uciMv(u)).san; const b = us.find(u => ch(u) === m.best), p = us.find(u => ch(u) === m.played); const o = new Set([b, p, us.find(u => clase(m, u) === 0 && u !== b), us.find(u => clase(m, u) === 1)].filter(Boolean)); if (todas) us.filter(u => clase(m, u) === 2).forEach(u => o.add(u)); return [...o].filter(u => u.length === 4 || u[4] === "q"); }
  async function momentos(M, src) { for (const m of M) { const it = itemDe(m); for (const u of jugadas(m, true)) { run = null; startMoments({ items: [it] }); judgeMomento(u.slice(0, 2), u.slice(2, 4)); await listo(); push(src, it, { mo: m.id, u, k: clase(m, u), pun: (m.m[u] || []).slice(1), best: m.best, played: m.played, ppun: m.pun || [], bline: m.line || [], tipo: m.tipo || "" }, panel()); } } }
  async function dos(M) {
    for (const m of M) {
      const it = dosItem(m), ir = s => { run = null; startDeck("dos", { items: [it] }); if (s) { run.step = 1; render(); } };
      for (const u of m.amz ? Object.keys(m.th).filter(u => m.th[u][0] === 0 && (u.length === 4 || u[4] === "q")) : [null]) { ir(0); if (u) judgeSuya(u.slice(0, 2), u.slice(2, 4)); else judgeSuya(null); await listo(); push("dos-amenaza", it, { mo: m.id, u, amz: m.amz, amzpun: m.amz && m.th[m.amz] ? m.th[m.amz].slice(1) : [], pun: u ? m.th[u].slice(1) : [] }, panel()); }
      for (const u of jugadas(m, true)) { ir(1); judgeMomento(u.slice(0, 2), u.slice(2, 4)); await listo(); push("dos", it, { mo: m.id, u, k: clase(m, u), pun: (m.m[u] || []).slice(1), best: m.best, played: m.played, bline: m.line || [], amz: m.amz }, panel()); }
    }
  }
  // lo que escribiría el teléfono si cada posición llegara en una partida nueva: qué pasó, por qué la buena y la señal
  function nuevas(M) {
    for (const m of M) { const us = Object.keys(m.m), ch = u => new Chess(m.fen).move(uciMv(u)).san, b = us.find(u => ch(u) === m.best);
      for (const u of us.filter(u => clase(m, u) === 2 && (ch(u) === m.played || m.k !== "err")).slice(0, m.k === "err" ? 1 : 4)) {
        const o = { color: m.color, fen: m.fen, uci: u, played: ch(u), pun: m.m[u].slice(1), line: m.line && m.line.length ? m.line : [b], alts: [], scBest: m.ev ? m.ev[0] : 0, scAfter: m.ev && ch(u) === m.played ? m.ev[1] : -400 }; let x; try { o.tipo = tipoDe(o); x = autoTexts(o); } catch (e) { x = { que: "ERROR " + e, por: "", sen: "" }; }
        out.push({ src: "nueva", id: m.id, fen: m.fen, me: m.color, u, k: 2, pun: o.pun, best: m.best, played: ch(u), bline: o.line, tipo: o.tipo, s0: o.scBest, sa: o.scAfter, t: "", rows: [["Qué pasó", x.que || ""], ["La buena", x.por || ""], ["Señal", x.sen || ""]] }); } }
  }
  // lo que un teléfono guardó de partidas nuevas ({ cards, norm, amz } o solo la lista de tarjetas): los textos guardados y lo que sale al responder
  async function tarjetas(L) {
    const X = Array.isArray(L) ? { cards: L } : L, uciDe = (fen, san) => uciOf(new Chess(fen).move(san));
    for (const c of X.cards || []) {
      const u = uciDe(c.fen, c.played), x = { u, k: 2, pun: c.pun || [], best: c.san, played: c.played, ppun: c.pun || [], bline: c.line || [], tipo: c.tipo, s0: c.ev ? c.ev[0] : 0, sa: c.ev ? c.ev[1] : 0 };
      out.push(Object.assign({ src: "tarjeta", id: c.id, fen: c.fen, me: c.orient, t: "", rows: [["Qué pasó", c.que || ""], ["La buena", c.por || ""], ["Señal", c.sen || ""]] }, x));
      for (const r of [u, uciDe(c.fen, c.san)]) { const it = momentItem(c); run = null; startMoments({ items: [it] }); judgeMomento(r.slice(0, 2), r.slice(2, 4)); await listo(); push("tarjeta", it, Object.assign({}, x, { u: r, k: r === u ? 2 : 0, pun: r === u ? x.pun : [] }), panel()); }
    }
    for (const m of X.norm || []) { const it = itemDe(m), u = uciDe(m.fen, m.best); run = null; startMoments({ items: [it] }); judgeMomento(u.slice(0, 2), u.slice(2, 4)); await listo(); push("tarjeta", it, { u, k: 0, best: m.best, played: m.played, bline: m.line || [] }, panel()); }
    for (const m of X.amz || []) {
      const it = dosItem(m), ir = s => { run = null; startDeck("dos", { items: [it] }); if (s) { run.step = 1; render(); } }, u = uciDe(m.fen, m.best);
      for (const a of m.amz ? Object.keys(m.th).filter(q => m.th[q][0] === 0 && (q.length === 4 || q[4] === "q")) : [null]) { ir(0); if (a) judgeSuya(a.slice(0, 2), a.slice(2, 4)); else judgeSuya(null); await listo(); push("dos-amenaza", it, { mo: m.id, u: a, amz: m.amz, amzpun: m.amz && m.th[m.amz] ? m.th[m.amz].slice(1) : [], pun: a ? m.th[a].slice(1) : [] }, panel()); }
      ir(1); judgeMomento(u.slice(0, 2), u.slice(2, 4)); await listo(); push("dos", it, { mo: m.id, u, k: 0, pun: [], best: m.best, played: m.played, bline: m.line || [], amz: m.amz }, panel());
    }
  }
  window.__textos = async (solo, extra) => {
    out.length = 0; const q = k => !solo || solo.includes(k);
    if (q("segura")) await seguras(); if (q("radar")) await radar();
    if (q("contar")) await simples("contar", DATA.CONTAR); if (q("motivos")) await simples("motivos", DATA.MOTIVOS); if (q("remates")) await simples("remates", DATA.MATE1); if (q("mate2")) await simples("mate2", DATA.MATE2);
    if (q("defiende")) await simples("defiende", DATA.DEFEND); if (q("convertir")) await simples("convertir", DATA.CONVERTIR || []); if (q("conceptos")) await simples("conceptos", DATA.CONCEPTOS);
    if (q("nada")) await simples("nada", (DATA.NADA || []).map(raw => Object.assign({}, raw, { steps: [{ kind: "mixed", sols: null, why: "No había nada. Aquí toca jugar normal, por ejemplo " + raw.quiet + "." }] })));
    if (q("momentos")) await momentos(DATA.MOMENTOS, "momentos"); if (q("dos")) await dos(DATA.AMENAZAS); if (q("nuevas")) { nuevas(DATA.MOMENTOS); nuevas(DATA.AMENAZAS); } if (extra) await tarjetas(extra);
    run = null; return out;
  };
})();
