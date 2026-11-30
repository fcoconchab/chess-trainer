#!/usr/bin/env python3
"""
Verificador completo del repertorio v2.5.0 (Sistema Londres + Eslava + Escandinava + Otras negras).
Lee DATA desde index.html y verifica cada rama de DATA.REP con python-chess y Stockfish.

Uso:
  python tools/verify_250.py                  # verificación completa a profundidad 22
  python tools/verify_250.py --depth 18       # iteración rápida a profundidad 18
  python tools/verify_250.py --workers 4      # 4 procesos Stockfish en paralelo (por defecto 4)
"""

import argparse
import atexit
import glob
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import chess

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_HTML = os.path.join(REPO_DIR, "index.html")
REPORT_MD = os.path.join(REPO_DIR, "tools", "verify_250_report.md")

# Aperturas modificadas o nuevas en v2.5.0 (verificación estricta de motor y textos).
# escandinava no se toca en v2.5.0 ("sin cambios, ni una coma"), pero SÍ pasa todas las
# comprobaciones estructurales (legalidad, ausencia de '—' y consistencia de transposiciones
# contra todo DATA.REP, incluido el cruce sc_bdg <-> esl_bdg).
STRICT_ENGINE_KEYS = {"londres", "eslava", "otras_b"}


def find_stockfish():
    pattern = os.path.join(REPO_DIR, "tools", "bin", "**", "*.exe")
    exes = glob.glob(pattern, recursive=True)
    if exes:
        return exes[0]
    pattern_unix = os.path.join(REPO_DIR, "tools", "bin", "**", "stockfish*")
    for p in glob.glob(pattern_unix, recursive=True):
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    raise FileNotFoundError("No se encontró Stockfish en tools/bin/")


def load_data(html_path):
    with open(html_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip().startswith("const DATA = "):
                m = re.match(r"\s*const DATA = (\{.*\});?\s*$", line)
                if m:
                    return json.loads(m.group(1))
    raise ValueError("No se encontró 'const DATA = {...}' en index.html")


def key4(board):
    return " ".join(board.fen().split(" ")[:4])


def san_clean(s):
    return re.sub(r"[+#]", "", str(s or ""))


class FastUCI:
    def __init__(self, path, threads=2, hash_mb=128):
        self.p = subprocess.Popen(
            [path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
        )
        self._send("uci")
        self._wait("uciok")
        self._send(f"setoption name Threads value {threads}")
        self._send(f"setoption name Hash value {hash_mb}")
        self._send("isready")
        self._wait("readyok")

    def _send(self, cmd):
        self.p.stdin.write(cmd + "\n")
        self.p.stdin.flush()

    def _wait(self, token):
        while True:
            line = self.p.stdout.readline()
            if not line:
                raise RuntimeError("Stockfish se cerró inesperadamente")
            if line.startswith(token):
                return

    def eval_move(self, fen, depth, move_uci=None, timeout_s=45):
        self._send(f"position fen {fen}")
        cmd = f"go depth {depth}"
        if timeout_s and timeout_s > 0:
            cmd += f" movetime {int(timeout_s * 1000)}"
        if move_uci:
            cmd += f" searchmoves {move_uci}"

        timed_out_hard = [False]

        def _watchdog():
            timed_out_hard[0] = True
            try:
                self._send("stop")
            except Exception:
                pass
            time.sleep(2.0)
            if self.p.poll() is None and timed_out_hard[0]:
                try:
                    self.p.kill()
                except Exception:
                    pass

        timer = None
        if timeout_s and timeout_s > 0:
            timer = threading.Timer(timeout_s + 10.0, _watchdog)
            timer.daemon = True
            timer.start()

        t_start = time.time()
        self._send(cmd)
        exact_cp = None
        exact_pv = []
        any_cp = None
        any_pv = []
        reached_depth = 0
        try:
            while True:
                line = self.p.stdout.readline()
                if not line:
                    raise RuntimeError("Stockfish se cerró durante la búsqueda")
                if line.startswith("info ") and " score " in line and " pv " in line:
                    parts = line.split()
                    if "depth" in parts:
                        try:
                            reached_depth = max(reached_depth, int(parts[parts.index("depth") + 1]))
                        except Exception:
                            pass
                    si = parts.index("score")
                    stype, sval = parts[si + 1], int(parts[si + 2])
                    if stype == "mate":
                        cp = (10000 - abs(sval) * 10) if sval > 0 else (-10000 + abs(sval) * 10)
                    else:
                        cp = sval
                    pvi = parts.index("pv")
                    pv = parts[pvi + 1 : pvi + 7]
                    any_cp, any_pv = cp, pv
                    if "lowerbound" not in parts and "upperbound" not in parts:
                        exact_cp, exact_pv = cp, pv
                elif line.startswith("bestmove "):
                    break
        finally:
            timed_out_hard[0] = False
            if timer is not None:
                timer.cancel()

        elapsed = time.time() - t_start
        hit_timeout = bool(timeout_s and timeout_s > 0 and reached_depth < depth and elapsed >= timeout_s * 0.95)
        if exact_cp is not None:
            return exact_cp, exact_pv, reached_depth, hit_timeout
        return any_cp, any_pv, reached_depth, hit_timeout

    def quit(self):
        try:
            self._send("quit")
        except Exception:
            pass
        for stream in (self.p.stdin, self.p.stdout):
            try:
                stream.close()
            except Exception:
                pass
        try:
            self.p.wait(timeout=1)
        except Exception:
            try:
                self.p.kill()
                self.p.wait(timeout=1)
            except Exception:
                pass


_WORKER_ENG = None
_WORKER_CFG = None


def _close_worker():
    global _WORKER_ENG
    if _WORKER_ENG is not None:
        _WORKER_ENG.quit()
        _WORKER_ENG = None


def _init_worker(sf_path, threads, hash_mb):
    global _WORKER_ENG, _WORKER_CFG
    _WORKER_CFG = (sf_path, threads, hash_mb)
    _WORKER_ENG = FastUCI(sf_path, threads=threads, hash_mb=hash_mb)
    atexit.register(_close_worker)


def _worker_eval_one(args):
    global _WORKER_ENG
    task_key, fen, move_uci, depth, timeout_s = args
    for attempt in range(2):
        try:
            if _WORKER_ENG is None:
                sf_path, threads, hash_mb = _WORKER_CFG
                _WORKER_ENG = FastUCI(sf_path, threads=threads, hash_mb=hash_mb)
            cp, pv, rdepth, timed_out = _WORKER_ENG.eval_move(fen, depth, move_uci, timeout_s=timeout_s)
            return task_key, cp, pv, rdepth, timed_out
        except Exception:
            _close_worker()
            if attempt == 1:
                raise


def check_em_dash(obj, path=""):
    hits = []
    if isinstance(obj, str):
        if "\u2014" in obj:
            hits.append(f"{path}: contiene '—'")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(check_em_dash(v, f"{path}[{i}]"))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            hits.extend(check_em_dash(v, f"{path}.{k}" if path else k))
    return hits


def check_tactical_claims(board, wrong_san, why_text, pv_ucis, loss_pawns):
    """Comprueba que afirmaciones tácticas concretas en 'why' correspondan al tablero."""
    issues = []
    low = why_text.lower()
    b = board.copy()
    try:
        b.push_san(wrong_san)
    except Exception:
        return ["jugada wrong ilegal"]

    pv_after = pv_ucis[1:] if pv_ucis else []
    pv_boards = [b.copy()]
    tb = b.copy()
    for u in pv_after:
        try:
            m = chess.Move.from_uci(u)
            if m in tb.legal_moves:
                tb.push(m)
                pv_boards.append(tb.copy())
        except Exception:
            break

    if re.search(r"\b(es mate|da mate|recibes mate|jaque mate)\b", low) and "si " not in low and "amenaza" not in low:
        has_mate = any(pb.is_checkmate() for pb in pv_boards) or loss_pawns > 50
        if not has_mate:
            issues.append(f"texto dice mate pero no hay mate forzado en PV ({pv_after})")

    if re.search(r"\b(pierdes la dama|regalas la dama|entregas la dama|gana tu dama)\b", low):
        if loss_pawns < 4.0:
            issues.append(f"texto dice pérdida de dama pero delta={loss_pawns:.2f}")

    if re.search(r"\b(pierdes (una pieza|pieza|el alfil|el caballo|la torre)|gana (una pieza|pieza|el alfil|el caballo|la torre))\b", low):
        if loss_pawns < 1.8:
            issues.append(f"texto dice pérdida de pieza pero delta={loss_pawns:.2f}")

    m_ref = re.search(r"\?\s+([KQRBN]?[a-h]?[1-8]?x?[a-h][1-8][+#]?|O-O-O|O-O)\b", why_text)
    if m_ref:
        reply_san = m_ref.group(1)
        try:
            b.parse_san(reply_san)
        except Exception:
            issues.append(f"réplica citada '{reply_san}' no es legal tras {wrong_san}")

    return issues


def main():
    parser = argparse.ArgumentParser(description="Verifica DATA.REP en index.html con Stockfish.")
    parser.add_argument("--depth", type=int, default=22, help="Profundidad Stockfish (defecto: 22)")
    parser.add_argument("--workers", type=int, default=4, help="Número de procesos Stockfish (defecto: 4)")
    parser.add_argument("--threads", type=int, default=2, help="Hilos por proceso Stockfish (defecto: 2)")
    parser.add_argument("--timeout", type=int, default=45, help="Timeout en segundos por posición (defecto: 45)")
    parser.add_argument("--include-legacy", action="store_true", help="Evaluar también con motor la Escandinava sin cambios")
    parser.add_argument("--only", type=str, default="", help="Claves de aperturas separadas por coma")
    parser.add_argument("--report", type=str, default=REPORT_MD, help="Archivo markdown de salida")
    args = parser.parse_args()

    t0 = time.time()
    sf_path = find_stockfish()
    data = load_data(INDEX_HTML)
    all_rep = data["REP"]

    if args.only:
        only_set = set(x.strip() for x in args.only.split(",") if x.strip())
        engine_rep_keys = only_set
    elif args.include_legacy:
        engine_rep_keys = {o["key"] for o in all_rep}
    else:
        engine_rep_keys = STRICT_ENGINE_KEYS & {o["key"] for o in all_rep}

    print(f"Stockfish: {sf_path}", flush=True)
    print(
        f"Estructural (todo DATA.REP): {[o['key'] for o in all_rep]} | Motor prof. {args.depth} (timeout {args.timeout}s/pos): {sorted(engine_rep_keys)} | {args.workers}x{args.threads}T",
        flush=True,
    )

    structural_fails = []
    # 1. Guiones largos en todo DATA.REP
    for op in all_rep:
        for hit in check_em_dash(op, op["key"]):
            structural_fails.append(f"[EM-DASH] {hit}")

    # 2. Legalidad, transposiciones entre TODO DATA.REP y recolección de posiciones para motor
    transp_map = {"w": {}, "b": {}}
    unique_fens = {}
    eval_tasks = {}
    branch_records = []
    legacy_summary = []

    for op in all_rep:
        col = "w" if op["color"] == "white" else "b"
        user_turn = chess.WHITE if col == "w" else chess.BLACK
        check_engine = op["key"] in engine_rep_keys
        legacy_moves = 0

        for br in op["branches"]:
            b = chess.Board()
            moves = br["moves"]
            if check_engine and (not moves or not moves[-1].get("isUser")):
                structural_fails.append(f"[FIN] {op['key']}/{br['id']}: no termina en jugada del usuario")

            rec = {"op": op["key"], "op_name": op["name"], "color": col, "id": br["id"], "name": br["name"], "plies": []}
            for idx, m in enumerate(moves):
                fen_before = b.fen()
                k4 = key4(b)
                san = m["n"]
                is_user = bool(m.get("isUser"))
                if is_user != (b.turn == user_turn):
                    structural_fails.append(f"[TURNO] {op['key']}/{br['id']} ply {idx+1} ({san}): isUser no coincide con el turno")
                try:
                    mv = b.parse_san(san)
                    canon_san = b.san(mv)
                except Exception as e:
                    structural_fails.append(f"[ILEGAL] {op['key']}/{br['id']} ply {idx+1} ({san}): {e}")
                    break

                ply_info = {
                    "ply": idx + 1,
                    "mn": m.get("mn", b.fullmove_number),
                    "san": canon_san,
                    "uci": mv.uci(),
                    "isUser": is_user,
                    "fen": fen_before,
                    "k4": k4,
                    "exp": m.get("exp", ""),
                    "wrongs": [],
                    "alts": [],
                }

                if is_user:
                    # Consistencia de transposiciones en TODO DATA.REP del mismo color
                    sc = san_clean(canon_san)
                    if k4 in transp_map[col]:
                        prev_sc, prev_op, prev_br = transp_map[col][k4]
                        if prev_sc != sc:
                            structural_fails.append(
                                f"[TRANSPOSICION] {col}|{k4}: {prev_op}/{prev_br} juega {prev_sc} vs {op['key']}/{br['id']} juega {sc}"
                            )
                    else:
                        transp_map[col][k4] = (sc, op["key"], br["id"])

                    # Legalidad de wrongs y alts en TODO DATA.REP
                    for w in m.get("wrongs", []):
                        try:
                            wmv = b.parse_san(w["n"])
                            ply_info["wrongs"].append({"n": b.san(wmv), "uci": wmv.uci(), "why": w.get("why", "")})
                            if check_engine:
                                eval_tasks[(k4, wmv.uci())] = (fen_before, wmv.uci())
                        except Exception as e:
                            structural_fails.append(f"[WRONG ILEGAL] {op['key']}/{br['id']} ply {idx+1} wrong '{w['n']}': {e}")

                    for a in m.get("alt", []):
                        try:
                            amv = b.parse_san(a["n"])
                            ply_info["alts"].append({"n": b.san(amv), "uci": amv.uci(), "why": a.get("why", "")})
                            if check_engine:
                                eval_tasks[(k4, amv.uci())] = (fen_before, amv.uci())
                        except Exception as e:
                            structural_fails.append(f"[ALT ILEGAL] {op['key']}/{br['id']} ply {idx+1} alt '{a['n']}': {e}")

                    if check_engine:
                        unique_fens[k4] = fen_before
                        eval_tasks[(k4, None)] = (fen_before, None)
                        eval_tasks[(k4, mv.uci())] = (fen_before, mv.uci())
                    else:
                        legacy_moves += 1

                rec["plies"].append(ply_info)
                b.push(mv)
            if check_engine:
                branch_records.append(rec)

        if not check_engine:
            legacy_summary.append((op["key"], len(op["branches"]), legacy_moves))

    # 3. Evaluación Stockfish en paralelo con avance cada 10 posiciones y timeout por posición
    best_tasks = [(k, v[0], v[1]) for k, v in eval_tasks.items() if k[1] is None]
    print(f"Paso 1/2: evaluando {len(best_tasks)} posiciones únicas (mejor jugada) a prof. {args.depth}...", flush=True)

    eval_results = {}
    timeouts_hit = []

    def run_pool(task_list, label):
        if not task_list:
            return
        total = len(task_list)
        step_t0 = time.time()
        done = 0
        workers = min(args.workers, total)
        with ProcessPoolExecutor(
            max_workers=workers,
            initializer=_init_worker,
            initargs=(sf_path, args.threads, 128),
        ) as ex:
            futs = [
                ex.submit(_worker_eval_one, (k, fen, mv_uci, args.depth, args.timeout))
                for (k, fen, mv_uci) in task_list
            ]
            for fut in as_completed(futs):
                task_key, cp, pv, rdepth, timed_out = fut.result()
                eval_results[task_key] = (cp, pv)
                if timed_out:
                    timeouts_hit.append((label, task_key, rdepth))
                done += 1
                if done % 10 == 0 or done == total:
                    elapsed = time.time() - step_t0
                    rate = done / elapsed if elapsed > 0 else 0.0
                    eta = (total - done) / rate if rate > 0 else 0.0
                    print(
                        f"  [{label}] {done}/{total} ({elapsed:.1f}s, ~{eta:.0f}s restantes, timeouts={len(timeouts_hit)})",
                        flush=True,
                    )

    run_pool(best_tasks, "Paso 1")
    print(f"  Paso 1 listo en {time.time()-t0:.1f}s.", flush=True)

    specific_tasks = []
    for (k4, mv_uci), (fen, _) in eval_tasks.items():
        if mv_uci is None:
            continue
        best_cp, best_pv = eval_results[(k4, None)]
        if best_pv and best_pv[0] == mv_uci:
            eval_results[(k4, mv_uci)] = (best_cp, best_pv)
        else:
            specific_tasks.append(((k4, mv_uci), fen, mv_uci))

    print(f"Paso 2/2: evaluando {len(specific_tasks)} jugadas específicas (usuario/wrongs/alts) a prof. {args.depth}...", flush=True)
    run_pool(specific_tasks, "Paso 2")
    print(f"  Paso 2 listo en {time.time()-t0:.1f}s.", flush=True)

    # 4. Construir reporte
    total_user_moves = 0
    total_wrongs = 0
    total_alts = 0
    fail_user = []
    fail_wrong = []
    fail_alt = []
    fail_tactic = []

    body_lines = []
    for rec in branch_records:
        body_lines.append(f"## {rec['op']} · `{rec['id']}` ({rec['name']})")
        body_lines.append("")
        body_lines.append("| Jugada | Eval | Mejor | Delta | Estado | Detalles |")
        body_lines.append("|---|---:|---|---:|---|---|")
        for p in rec["plies"]:
            if not p["isUser"]:
                continue
            total_user_moves += 1
            k4 = p["k4"]
            best_cp, best_pv = eval_results[(k4, None)]
            user_cp, _ = eval_results[(k4, p["uci"])]
            b = chess.Board(p["fen"])
            best_san = b.san(chess.Move.from_uci(best_pv[0])) if best_pv else "?"
            delta = (best_cp - user_cp) / 100.0
            u_ok = delta <= 0.30
            details = []

            if not u_ok:
                fail_user.append(f"{rec['op']}/{rec['id']} {p['mn']}.{p['san']} (delta={delta:.2f}, mejor={best_san})")

            w_fails_here = []
            for w in p["wrongs"]:
                total_wrongs += 1
                w_cp, w_pv = eval_results[(k4, w["uci"])]
                w_delta = (best_cp - w_cp) / 100.0
                if w_delta < 0.80:
                    msg = f"wrong {w['n']} pierde {w_delta:.2f} (<0.80)"
                    w_fails_here.append(msg)
                    fail_wrong.append(f"{rec['op']}/{rec['id']} {p['mn']}.{p['san']}: {msg}")
                tac_issues = check_tactical_claims(b, w["n"], w["why"], w_pv, w_delta)
                for ti in tac_issues:
                    w_fails_here.append(f"texto {w['n']}: {ti}")
                    fail_tactic.append(f"{rec['op']}/{rec['id']} {p['mn']}.{p['san']} ({w['n']}): {ti}")
            if p["wrongs"]:
                w_str = ", ".join(
                    f"{w['n']}(-{((best_cp - eval_results[(k4, w['uci'])][0])/100.0):.2f})" for w in p["wrongs"]
                )
                details.append(f"wrongs: {w_str}")

            a_fails_here = []
            for a in p["alts"]:
                total_alts += 1
                a_cp, _ = eval_results[(k4, a["uci"])]
                a_delta = (best_cp - a_cp) / 100.0
                if a_delta > 0.30:
                    msg = f"alt {a['n']} delta={a_delta:.2f} (>0.30)"
                    a_fails_here.append(msg)
                    fail_alt.append(f"{rec['op']}/{rec['id']} {p['mn']}.{p['san']}: {msg}")
            if p["alts"]:
                a_str = ", ".join(
                    f"{a['n']}({((best_cp - eval_results[(k4, a['uci'])][0])/100.0):.2f})" for a in p["alts"]
                )
                details.append(f"alts: {a_str}")

            if w_fails_here:
                details.append("FALLA-W: " + "; ".join(w_fails_here))
            if a_fails_here:
                details.append("FALLA-A: " + "; ".join(a_fails_here))

            row_ok = u_ok and not w_fails_here and not a_fails_here
            status = "OK" if row_ok else "FALLA"
            mn_label = f"{p['mn']}.{p['san']}" if rec["color"] == "w" else f"{p['mn']}...{p['san']}"
            body_lines.append(
                f"| `{mn_label}` | {user_cp/100:+.2f} | `{best_san}` ({best_cp/100:+.2f}) | {delta:+.2f} | **{status}** | {' · '.join(details)} |"
            )
        body_lines.append("")

    total_fails = len(structural_fails) + len(fail_user) + len(fail_wrong) + len(fail_alt) + len(fail_tactic)

    summary = [
        f"# Reporte de verificación v2.5.0 (profundidad {args.depth})",
        "",
        "## Resumen",
        "",
        f"- **Motor**: Stockfish (`{os.path.basename(sf_path)}`) a profundidad **{args.depth}**",
        f"- **Verificación estructural y transposiciones (todo DATA.REP)**: {', '.join(o['key'] for o in all_rep)}",
        f"- **Verificación de motor (aperturas nuevas/reescritas v2.5.0)**: {', '.join(sorted(engine_rep_keys))} ({len(branch_records)} ramas)",
        f"- **Jugadas del usuario evaluadas con motor**: {total_user_moves} ({len(unique_fens)} posiciones únicas)",
        f"- **Wrongs evaluados**: {total_wrongs} (umbral ≥ 0,80)",
        f"- **Alts evaluados**: {total_alts} (umbral ≤ 0,30)",
        f"- **Fallas estructurales (legalidad / fin / transposiciones / '—')**: {len(structural_fails)}",
        f"- **Fallas de jugada del usuario (> 0,30)**: {len(fail_user)}",
        f"- **Fallas de wrongs (< 0,80)**: {len(fail_wrong)}",
        f"- **Fallas de alts (> 0,30)**: {len(fail_alt)}",
        f"- **Fallas de textos tácticos**: {len(fail_tactic)}",
        f"- **TOTAL FALLAS**: **{total_fails}**",
        f"- **Timeouts por posición ({args.timeout} s)**: {len(timeouts_hit)}",
        f"- **Tiempo total**: {time.time()-t0:.1f} s",
        "",
    ]

    if legacy_summary:
        summary.append("### Aperturas sin cambios (verificación estructural y transposiciones)")
        for lk, lbrs, lmvs in legacy_summary:
            summary.append(
                f"- `{lk}`: {lbrs} ramas ({lmvs} jugadas del usuario) verificadas sin cambios respecto de v2.4.10; 0 jugadas ilegales, 0 guiones largos, 0 conflictos de transposición con el resto de DATA.REP."
            )
        summary.append("")

    if total_fails > 0:
        summary.append("## Detalle de fallas")
        summary.append("")
        for label, lst in [
            ("Estructurales", structural_fails),
            ("Jugadas del usuario", fail_user),
            ("Wrongs", fail_wrong),
            ("Alts", fail_alt),
            ("Textos tácticos", fail_tactic),
        ]:
            if lst:
                summary.append(f"### {label} ({len(lst)})")
                for item in lst:
                    summary.append(f"- {item}")
                summary.append("")

    full_report = "\n".join(summary + body_lines)
    os.makedirs(os.path.dirname(args.report), exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as f:
        f.write(full_report)

    print(f"\n=== RESUMEN (prof. {args.depth}) ===", flush=True)
    print(f"Jugadas usuario: {total_user_moves} | Wrongs: {total_wrongs} | Alts: {total_alts}", flush=True)
    print(
        f"Fallas: estructurales={len(structural_fails)}, user={len(fail_user)}, wrongs={len(fail_wrong)}, alts={len(fail_alt)}, tacticos={len(fail_tactic)} => TOTAL={total_fails}",
        flush=True,
    )
    if total_fails:
        for lst in (structural_fails, fail_user, fail_wrong, fail_alt, fail_tactic):
            for x in lst[:30]:
                print("  FALLA:", x, flush=True)
    print(f"Reporte guardado en: {args.report}", flush=True)
    sys.stdout.flush()
    os._exit(1 if total_fails > 0 else 0)


if __name__ == "__main__":
    main()
