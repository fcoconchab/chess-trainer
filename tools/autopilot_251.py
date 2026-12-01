#!/usr/bin/env python3
"""
Simulador de piloto automático + cobertura de repertorio v2.5.1.
Para cada setup de las tablas de Londres (blancas) y Eslava/Otras (negras):
- Juega el sistema en automático (orden del esquema; si el rival acaba de capturar,
  recaptura con la mejor captura del motor).
- En cada posición que exista en DATA.REP del mismo color, usa la jugada del repertorio
  en lugar de la automática (marcándola como cubierta).
- Evalúa cada jugada del usuario con Stockfish y reporta en tools/autopilot_251_report.md
  las jugadas con delta > 0,30 que NO estén cubiertas por el repertorio. Meta: 0.

Uso:
  python tools/autopilot_251.py
  python tools/autopilot_251.py --depth 18 --workers 4
  python tools/autopilot_251.py --html path/to/index.html --report path/to/report.md --cache path/to/cache.json
"""

import argparse
import os
import sys
import time
import chess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
# Permitir ejecutar desde scratch importando verify_250 del repo
TOOLS_DIR = os.path.join(os.path.abspath("chess-trainer"), "tools")
if os.path.isdir(TOOLS_DIR) and TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import verify_250 as v

DEFAULT_HTML = os.path.join(REPO_DIR, "index.html")
DEFAULT_REPORT = os.path.join(REPO_DIR, "tools", "autopilot_251_report.md")
DEFAULT_CACHE = os.path.join(REPO_DIR, "tools", "verify_250_cache.json")

# Orden del esquema en piloto automático (sin DATA.REP)
AUTO_PLAN = {
    "w": ["d4", "Bf4", "e3", "Nf3", "c3", "Bd3", "Nbd2", "Nd2", "O-O", "h3"],
    "b": ["d5", "c6", "Nf6", "Bf5", "e6", "Be7", "Nbd7", "Nd7", "O-O", "h6"],
}

# Setups de las dos tablas de v2.5.1 (y variantes de transposición)
SETUPS = [
    # --- LONDRES (blancas) ---
    {
        "id": "L1a_c6_qb6",
        "pattern": "L1 · Dama ataca b2 (...Qb6)",
        "color": "w",
        "desc": "1.d4 d5 2.Bf4 Nf6 3.e3 c6 4.Nf3 Qb6",
        "opp": ["d5", "Nf6", "c6", "Qb6", "Bf5", "e6", "Be7", "O-O"],
        "max_user_moves": 9,
    },
    {
        "id": "L1b_2c5_nc6_qb6",
        "pattern": "L1 · Dama ataca b2 (...Qb6)",
        "color": "w",
        "desc": "1.d4 d5 2.Bf4 c5 3.e3 Nf6 ... Nc6 ... Qb6",
        "opp": ["d5", "c5", "Nf6", "Nc6", "Qb6", "c4", "e6", "Be7", "O-O"],
        "max_user_moves": 10,
    },
    {
        "id": "L1b_2c5_4qb6",
        "pattern": "L1 · Dama ataca b2 (...Qb6)",
        "color": "w",
        "desc": "1.d4 d5 2.Bf4 c5 3.e3 Nf6 4.c3 Qb6",
        "opp": ["d5", "c5", "Nf6", "Qb6", "c4", "Nc6", "e6", "Be7", "O-O"],
        "max_user_moves": 10,
    },
    {
        "id": "L1c_d6_qb6",
        "pattern": "L1 · Dama ataca b2 (...Qb6)",
        "color": "w",
        "desc": "1.d4 d6 2.Bf4 Nf6 3.e3 c5 4.Nf3 Qb6",
        "opp": ["d6", "Nf6", "c5", "Qb6", "g6", "Bg7", "O-O"],
        "max_user_moves": 8,
    },
    {
        "id": "L1d_bd6_qb6",
        "pattern": "L1 · Dama ataca b2 (...Qb6)",
        "color": "w",
        "desc": "1.d4 e6 2.Bf4 d5 3.e3 Nf6 ... c5 ... Bd6 ... Qb6",
        "opp": ["e6", "d5", "Nf6", "c5", "Bd6", "Bxf4", "O-O", "Qb6", "h6", "Nbd7"],
        "max_user_moves": 10,
    },
    {
        "id": "L2_bf5_bd3",
        "pattern": "L2 · Bd3 + Nbd2 con su alfil en f5",
        "color": "w",
        "desc": "1.d4 Nc6 ... d5 ... Bf5 ... e6 ... Bd6 Bxf4 Nce7",
        "opp": ["Nc6", "d5", "Bf5", "e6", "Bd6", "Bxf4", "Nce7", "Nf6"],
        "max_user_moves": 9,
    },
    {
        "id": "L3a_g6_nh5",
        "pattern": "L3 · ...Nh5 / fianchetto caza Bf4",
        "color": "w",
        "desc": "1.d4 g6 ... Bg7 ... d6 ... Nf6 ... O-O ... Nh5",
        "opp": ["g6", "Bg7", "d6", "Nf6", "O-O", "Nh5", "Nf6", "c6"],
        "max_user_moves": 9,
    },
    {
        "id": "L3b_b6_nh5",
        "pattern": "L3 · ...Nh5 / fianchetto caza Bf4",
        "color": "w",
        "desc": "1.d4 b6 ... Bb7 ... e6 ... Nf6 ... d5",
        "opp": ["b6", "Bb7", "e6", "Nf6", "d5", "Nfd7", "c5"],
        "max_user_moves": 8,
    },
    # --- ESLAVA / OTRAS_B (negras) ---
    {
        "id": "E1a_3qb3",
        "pattern": "E1 · Su dama en b3 ataca b7 y d5",
        "color": "b",
        "desc": "1.d4 d5 2.c4 c6 3.Qb3 Nf6 4.Nc3",
        "opp": ["d4", "c4", "Qb3", "Nc3", "Qxc4", "Qd3", "Nf3", "e4", "Na4", "Be2"],
        "max_user_moves": 10,
    },
    {
        "id": "E1b_nc3_4qb3",
        "pattern": "E1 · Su dama en b3 ataca b7 y d5",
        "color": "b",
        "desc": "1.d4 d5 2.c4 c6 3.Nc3 Nf6 4.Qb3",
        "opp": ["d4", "c4", "Nc3", "Qb3", "Qxc4", "Qd3", "Nf3", "e4", "Na4", "Be2"],
        "max_user_moves": 10,
    },
    {
        "id": "E1c_london_c4_nf3",
        "pattern": "E1 · Su dama en b3 ataca b7 y d5",
        "color": "b",
        "desc": "1.d4 d5 2.Bf4 ... 3.e3 ... 4.c4 ... 5.Nf3 (transpone a esl_london2)",
        "opp": ["d4", "Bf4", "e3", "c4", "Nf3", "Rxb1", "Ke2", "g3"],
        "max_user_moves": 8,
    },
    {
        "id": "E1c_london_5qb3",
        "pattern": "E1 · Su dama en b3 ataca b7 y d5",
        "color": "b",
        "desc": "1.d4 d5 2.Bf4 ... 3.e3 ... 4.c4 ... 5.Qb3",
        "opp": ["d4", "Bf4", "e3", "c4", "Qb3", "Nc3", "Nf3"],
        "max_user_moves": 7,
    },
    {
        "id": "E1d_g3_qb3",
        "pattern": "E1 · Su dama en b3 ataca b7 y d5",
        "color": "b",
        "desc": "1.g3 c6 2.Bg2 d5 3.Nf3 Nf6 4.c4 Bf5 5.Qb3 Qb6",
        "opp": ["g3", "Bg2", "Nf3", "c4", "Qb3", "O-O", "d3", "Nc3"],
        "max_user_moves": 8,
    },
    {
        "id": "E1e_catalan_qb3",
        "pattern": "E1 · Su dama en b3 ataca b7 y d5",
        "color": "b",
        "desc": "Catalán: 1.d4 d5 2.Nf3 ... 3.g3 ... 4.Bg2 ... 5.c4 ... 6.Qb3",
        "opp": ["d4", "Nf3", "g3", "Bg2", "c4", "Qb3", "c5", "axb3", "O-O"],
        "max_user_moves": 9,
    },
    {
        "id": "E1e_catalan_nh4",
        "pattern": "E1 · Su dama en b3 ataca b7 y d5",
        "color": "b",
        "desc": "Catalán: 1.d4 d5 2.Nf3 ... 3.g3 ... 4.Bg2 ... 5.Nh4",
        "opp": ["d4", "Nf3", "g3", "Bg2", "Nh4", "c4", "O-O", "Nc3"],
        "max_user_moves": 8,
    },
    {
        "id": "E2a_colle_nf3_bd3",
        "pattern": "E2 · Bf5 cuando su alfil YA está en d3",
        "color": "b",
        "desc": "1.d4 d5 2.Nf3 ... 3.e3 ... 4.Bd3 (esl_colle)",
        "opp": ["d4", "Nf3", "e3", "Bd3", "Qxd3", "O-O", "c4", "Nc3"],
        "max_user_moves": 8,
    },
    {
        "id": "E2b_2e3_bd3_first",
        "pattern": "E2 · Bf5 cuando su alfil YA está en d3",
        "color": "b",
        "desc": "1.d4 d5 2.e3 c6 3.Nf3 Nf6 4.Bd3 (esl_bd3_first)",
        "opp": ["d4", "e3", "Nf3", "Bd3", "h3", "O-O", "Nbd2", "c4", "Qc2"],
        "max_user_moves": 9,
    },
    {
        "id": "E3_veresov_qf3",
        "pattern": "E3 · Veresov / Qf3 contra f5 y b7",
        "color": "b",
        "desc": "1.d4 d5 2.Nc3 Nf6 3.Bg5 c6 4.e3 Bf5 5.Bd3 e6 6.Bxf5 exf5 7.Qf3",
        "opp": ["d4", "Nc3", "Bg5", "e3", "Bd3", "Bxf5", "Qf3", "Bh4", "Nge2", "O-O"],
        "max_user_moves": 10,
    },
]


def build_rep_map(data):
    rep = {"w": {}, "b": {}}
    for op in data["REP"]:
        col = "w" if op["color"] == "white" else "b"
        for br in op["branches"]:
            b = chess.Board()
            for m in br["moves"]:
                k4 = v.key4(b)
                mv = b.parse_san(m["n"])
                if m.get("isUser") and k4 not in rep[col]:
                    rep[col][k4] = (b.san(mv), f"{op['key']}/{br['id']}")
                b.push(mv)
    return rep


def eval_cached(eng, cache_data, depth, board, mv_uci=None, timeout_s=35):
    k4 = v.key4(board)
    ck = v._cache_key(depth, k4, mv_uci)
    if ck in cache_data:
        e = cache_data[ck]
        return e["cp"], e["pv"], False
    cp, pv, rd, to = eng.eval_move(board.fen(), depth, mv_uci, timeout_s=timeout_s)
    cache_data[ck] = {"cp": cp, "pv": pv, "rdepth": rd, "timed_out": to}
    return cp, pv, True


def pick_autopilot_move(board, col, last_capture_sq, eng, cache_data, depth):
    # 1. Si el rival acaba de capturar, recapturar con la mejor captura del motor
    if last_capture_sq is not None:
        recaps = [m for m in board.legal_moves if m.to_square == last_capture_sq]
        if recaps:
            best_m = None
            best_cp = -999999
            for rm in recaps:
                cp, _, _ = eval_cached(eng, cache_data, depth, board, rm.uci())
                if cp > best_cp:
                    best_cp = cp
                    best_m = rm
            return best_m, "auto-recap"

    # 2. Primera jugada legal del esquema automático
    for san in AUTO_PLAN[col]:
        try:
            mv = board.parse_san(san)
            return mv, "auto-plan"
        except Exception:
            continue

    # 3. Si el esquema terminó, mejor jugada del motor
    _, pv, _ = eval_cached(eng, cache_data, depth, board, None)
    return chess.Move.from_uci(pv[0]), "auto-engine"


def simulate_setup(setup, rep_map, eng, cache_data, depth, use_rep=True):
    col = setup["color"]
    user_turn = chess.WHITE if col == "w" else chess.BLACK
    b = chess.Board()
    opp_queue = list(setup["opp"])
    opp_idx = 0
    user_moves_played = 0
    last_opp_capture_sq = None
    rows = []

    while user_moves_played < setup["max_user_moves"] and not b.is_game_over():
        if b.turn == user_turn:
            k4 = v.key4(b)
            mn = b.fullmove_number
            in_rep = use_rep and (k4 in rep_map[col])
            if in_rep:
                rep_san, rep_src = rep_map[col][k4]
                mv = b.parse_san(rep_san)
                source = f"REP ({rep_src})"
                covered = True
            else:
                mv, mode = pick_autopilot_move(b, col, last_opp_capture_sq, eng, cache_data, depth)
                source = mode
                covered = False

            san = b.san(mv)
            bcp, bpv, _ = eval_cached(eng, cache_data, depth, b, None)
            bsan = b.san(chess.Move.from_uci(bpv[0])) if bpv else "?"
            if bpv and bpv[0] == mv.uci():
                ucp = bcp
            else:
                ucp, _, _ = eval_cached(eng, cache_data, depth, b, mv.uci())
            delta = (bcp - ucp) / 100.0
            rows.append({
                "mn": mn,
                "color": col,
                "san": san,
                "best": bsan,
                "eval": ucp / 100.0,
                "best_eval": bcp / 100.0,
                "delta": delta,
                "covered": covered,
                "source": source,
            })
            b.push(mv)
            user_moves_played += 1
            last_opp_capture_sq = None
        else:
            # Jugada del rival: busca la siguiente jugada legal del setup; si ninguna aplica, mejor del motor
            chosen = None
            for j in range(opp_idx, len(opp_queue)):
                try:
                    cand = b.parse_san(opp_queue[j])
                    chosen = cand
                    opp_idx = j + 1
                    break
                except Exception:
                    continue
            if chosen is None:
                _, pv, _ = eval_cached(eng, cache_data, depth, b, None)
                chosen = chess.Move.from_uci(pv[0])
            last_opp_capture_sq = chosen.to_square if b.is_capture(chosen) else None
            b.push(chosen)

    return rows


def main():
    parser = argparse.ArgumentParser(description="Simulador de piloto automático v2.5.1.")
    parser.add_argument("--depth", type=int, default=18, help="Profundidad Stockfish (defecto: 18)")
    parser.add_argument("--html", type=str, default=DEFAULT_HTML, help="Ruta a index.html")
    parser.add_argument("--report", type=str, default=DEFAULT_REPORT, help="Archivo markdown de salida")
    parser.add_argument("--cache", type=str, default=DEFAULT_CACHE, help="Archivo JSON de caché compartido")
    parser.add_argument("--threads", type=int, default=4, help="Hilos de Stockfish (defecto: 4)")
    args = parser.parse_args()

    t0 = time.time()
    sf_path = v.find_stockfish()
    data = v.load_data(args.html)
    rep_map = build_rep_map(data)
    cache_data = v._load_cache(args.cache) if args.cache else {}

    v._check_writable(args.report, "el reporte")
    if args.cache:
        v._check_writable(args.cache, "el caché")

    eng = v.FastUCI(sf_path, threads=args.threads, hash_mb=256)
    uncovered_fails = []
    covered_fails = []
    total_user_moves = 0
    total_covered = 0
    sections = []

    try:
        for setup in SETUPS:
            rows = simulate_setup(setup, rep_map, eng, cache_data, args.depth, use_rep=True)
            sec = [
                f"## `{setup['id']}` · {setup['pattern']}",
                f"*{setup['desc']}*",
                "",
                "| Jugada | Origen | Eval | Mejor | Delta | Estado |",
                "|---|---|---:|---|---:|---|",
            ]
            for r in rows:
                total_user_moves += 1
                if r["covered"]:
                    total_covered += 1
                lbl = f"{r['mn']}.{r['san']}" if r["color"] == "w" else f"{r['mn']}...{r['san']}"
                if r["delta"] > 0.30 and not r["covered"]:
                    status = "FALLA (no cubierta)"
                    uncovered_fails.append(f"{setup['id']} {lbl}: delta={r['delta']:+.2f} (mejor {r['best']}, origen {r['source']})")
                elif r["delta"] > 0.30 and r["covered"]:
                    status = "AVISO (cubierta >0,30)"
                    covered_fails.append(f"{setup['id']} {lbl}: delta={r['delta']:+.2f} (mejor {r['best']}, origen {r['source']})")
                else:
                    status = "OK"
                sec.append(
                    f"| `{lbl}` | {r['source']} | {r['eval']:+.2f} | `{r['best']}` ({r['best_eval']:+.2f}) | {r['delta']:+.2f} | **{status}** |"
                )
            sec.append("")
            sections.extend(sec)
            print(f"  [{setup['id']}] {len(rows)} jugadas, fallas no cubiertas acumuladas={len(uncovered_fails)}", flush=True)
    finally:
        try:
            eng.p.kill()
            eng.p.wait(timeout=2)
        except Exception:
            pass
        if args.cache:
            v._save_cache(args.cache, cache_data)

    header = [
        f"# Reporte autopilot v2.5.1 (profundidad {args.depth})",
        "",
        "## Resumen",
        "",
        f"- **Setups evaluados**: {len(SETUPS)} (Londres + Eslava + Otras negras)",
        f"- **Jugadas del usuario simuladas**: {total_user_moves}",
        f"- **Jugadas cubiertas por `DATA.REP`**: {total_covered}/{total_user_moves}",
        f"- **Jugadas con delta > 0,30 NO cubiertas por el repertorio**: **{len(uncovered_fails)}** (meta: 0)",
        f"- **Jugadas cubiertas con delta > 0,30 a prof. {args.depth}**: {len(covered_fails)}",
        f"- **Tiempo total**: {time.time()-t0:.1f} s",
        "",
    ]
    if uncovered_fails:
        header.append("## Fallas no cubiertas")
        header.append("")
        for item in uncovered_fails:
            header.append(f"- {item}")
        header.append("")

    with open(args.report, "w", encoding="utf-8") as f:
        f.write("\n".join(header + sections))

    print(f"\n=== RESUMEN AUTOPILOT v2.5.1 (prof. {args.depth}) ===", flush=True)
    print(f"Setups: {len(SETUPS)} | Jugadas: {total_user_moves} | Cubiertas: {total_covered}", flush=True)
    print(f"Fallas NO cubiertas (>0.30): {len(uncovered_fails)} | Avisos cubiertos (>0.30): {len(covered_fails)}", flush=True)
    for x in uncovered_fails:
        print("  FALLA:", x, flush=True)
    print(f"Reporte guardado en: {args.report}", flush=True)
    return 1 if uncovered_fails else 0


if __name__ == "__main__":
    sys.exit(main())
