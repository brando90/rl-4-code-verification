"""TLDR: Exp 26 PROTOCOL v2 sections 2-3: build HH/HL/LH/LL (+UNI) cells from three G=8 probes, measure rho/H per stage at G=8, and freeze the forecast before training.
usage: python cells_forecast.py <probe_dir_1> <probe_dir_2> <probe_dir_3> <ids_train.txt> <exp_dir> <gate_summary.json>
"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from rl4cv.cells import CELLS, ProbeStage, pooled_stats, select_balanced_cells, stable_hash, stage_a_bands
from rl4cv.experience import Response, measure_environment
from rl4cv.forecast import freeze_forecast
from rl4cv.utility_model import paper_frozen_14b_model

G, MIN_CELL, GROUPS_PER_UPDATE, BUDGET_UPDATES = 8, 24, 16, 32
pdirs, ids_path, X, gate_path = [Path(p) for p in sys.argv[1:4]], sys.argv[4], Path(sys.argv[5]), Path(sys.argv[6])
train_ids = [l.strip() for l in open(ids_path) if l.strip()]
stage_rows = []  # per stage: task -> list of rows
for d in pdirs:
    by = defaultdict(list)
    for l in open(d / "rows.jsonl"):
        r = json.loads(l); by[r["task_id"]].append(r)
    stage_rows.append(by)
tasks = [t for t in train_ids if all(len(s.get(t, [])) == G for s in stage_rows)]
probe = {t: [ProbeStage(tuple(r["reward"] for r in s[t]), tuple(not r["admitted"] for r in s[t])) for s in stage_rows] for t in tasks}
stats = {t: pooled_stats(probe[t]) for t in tasks}
rule, sel_info, cells = None, {}, None
pools = stage_a_bands({t: probe[t][0] for t in tasks})
for n in range(64, MIN_CELL - 1, -4):  # primary rule, largest n that works
    try:
        sel = select_balanced_cells(pools, stats, n_per_cell=n)
        cells, rule = {c: list(sel.cells[c]) for c in CELLS}, "primary_select_balanced_cells"
        sel_info = {"n_per_cell": n, "success_spread": sel.success_spread, "admission_contrast": sel.admission_contrast, "target_success": sel.target_success}
        break
    except Exception as e:  # noqa: BLE001
        sel_info.setdefault("primary_errors", []).append(f"n={n}: {e}")
if cells is None:  # PROTOCOL v2 section 2.3 fallback: median splits, mixedness (ties: pooled success) x admission (ties: shorter mean length)
    mean_len = {t: float(np.mean([r["generated_tokens"] for s in stage_rows for r in s[t]])) for t in tasks}
    sig_order = sorted(tasks, key=lambda t: (-stats[t].mixedness, -stats[t].success, stable_hash(t, "sig")))
    adm_order = sorted(tasks, key=lambda t: (-stats[t].admission, mean_len[t], stable_hash(t, "adm")))
    hi_sig, hi_adm = set(sig_order[: len(tasks) // 2]), set(adm_order[: len(tasks) // 2])
    quad = {c: [] for c in CELLS}
    for t in tasks:
        quad[("H" if t in hi_sig else "L") + ("H" if t in hi_adm else "L")].append(t)
    n = min(len(v) for v in quad.values())
    if n < MIN_CELL:
        raise SystemExit(f"fallback cells too small: { {c: len(v) for c, v in quad.items()} }")
    cells = {c: sorted(v, key=lambda t: stable_hash(t, "cap"))[:n] for c, v in quad.items()}
    rule, sel_info["fallback_quadrant_sizes"], sel_info["n_per_cell"] = "fallback_median_split", {c: len(v) for c, v in quad.items()}, n
# A12 (post-probe amendment, owner-approved 12-20-2026): padded mixed-support cells, used only when the fallback ran and a fallback cell has rho = 0.
def _measure_stage(env_tasks, s):
    return measure_environment([[Response(r["reward"], r["generated_tokens"], r["admitted"]) for r in stage_rows[s][t]] for t in env_tasks])
a12 = None
if rule == "fallback_median_split":
    fb_rho = {e: float(np.mean([_measure_stage(cells[e], s).rho for s in range(3)])) for e in CELLS}
    if min(fb_rho.values()) <= 0:
        mixed = [t for t in tasks if stats[t].mixedness > 0]
        new = {}
        split_info = {}
        for side in "HL":
            ms = [t for t in mixed if (t in hi_adm) == (side == "H")]
            order = sorted(ms, key=lambda t: (-stats[t].mixedness, -stats[t].success, stable_hash(t, "sig")))
            k = len(order) // 2
            new["H" + side], new["L" + side] = order[:k], order[k:]
            split_info[side] = {"mixed_on_side": len(order), "high_signal": k, "low_signal": len(order) - k}
        used = set()
        pad_info = {}
        for c in ["HH", "LH", "HL", "LL"]:
            side = c[1]
            pool = sorted([t for t in tasks if stats[t].mixedness == 0 and ((t in hi_adm) == (side == "H")) and t not in used], key=lambda t: stable_hash(t, "a12pad"))
            need = n - len(new[c])
            if need < 0 or len(pool) < need:
                raise SystemExit(f"A12 cannot pad cell {c}: need {need}, pool {len(pool)}")
            pad_info[c] = {"mixed_kept": len(new[c]), "padded_zero_signal": need}
            new[c] = list(new[c]) + pool[:need]
            used.update(pool[:need])
        a12 = {"amendment": "A12 post-probe padded mixed-support cells (option f)", "replaced_rule": rule,
               "fallback_cells_mean_rho": fb_rho, "fallback_cells": {c: list(cells[c]) for c in CELLS},
               "n_mixed_tasks": len(mixed), "split": split_info, "padding": pad_info, "n_cell": n,
               "note": "cells built from probe data only, before any training; results are post-probe amended"}
        cells, rule = new, "A12_padded_mixed_support_post_probe"
        sel_info["a12"] = {k: v for k, v in a12.items() if k != "fallback_cells"}
n_cell = len(cells["HH"])
cells["UNI"] = sorted(tasks, key=lambda t: stable_hash(t, "uni"))[:n_cell]
envs = ["HH", "HL", "LH", "LL", "UNI"]

def measure(env_tasks, stages):
    groups = [[Response(r["reward"], r["generated_tokens"], r["admitted"]) for r in stage_rows[s][t]] for s in stages for t in env_tasks]
    return measure_environment(groups)

meas, per_stage = {}, {}
for e in envs:
    ms = [measure(cells[e], [s]) for s in range(3)]  # per stage at G=8, never merged to G=24
    per_stage[e] = [m.to_dict() for m in ms]
    meas[e] = {"rho": float(np.mean([m.rho for m in ms])), "H": float(np.mean([m.H for m in ms])),
               "mean_reward": float(np.mean([m.mean_reward for m in ms])), "q_mixed": float(np.mean([m.q_mixed_empirical for m in ms])),
               "admission": float(np.mean([m.admission_rate for m in ms]))}
    if meas[e]["rho"] <= 0:
        raise SystemExit(f"rho = 0 for {e}; PROTOCOL 2.6 replacement needed (manual)")
all_len = [r["generated_tokens"] for s in stage_rows for t in tasks for r in s[t]]
med_len = float(np.median(all_len))
C_tokens = int(BUDGET_UPDATES * GROUPS_PER_UPDATE * G * med_len)
model = paper_frozen_14b_model()
C_m = C_tokens / 1e6  # paper model budget unit: million generated action tokens
U_hat = {e: model.predict(1.7, C_m, meas[e]["rho"], meas[e]["H"]) for e in envs}
rank = sorted(envs, key=lambda e: -U_hat[e])
gate = json.loads(gate_path.read_text())
# probe 3 alone as Stage-D confirmation check (reported only)
conf = {e: {"q_mixed_probe3": measure(cells[e], [2]).q_mixed_empirical, "admission_probe3": measure(cells[e], [2]).admission_rate} for e in envs}
forecast = {
    "experiment": "rl4cv Exp 26", "protocol": "PROTOCOL.md v2 (12-13-2026)", "cell_rule": rule, "selection": sel_info, "n_cell": n_cell,
    "cells": cells, "a12_amendment": a12, "measurements": meas, "per_stage": per_stage, "stage_d_confirmation_probe3": conf,
    "median_probe_response_tokens": med_len, "budget_C_tokens": C_tokens, "budget_C_million": C_m, "half_budget_tokens": C_tokens // 2,
    "gate": {"strict_successes": gate.get("strict_successes"), "cells": gate.get("cells"), "pass_at_1": gate.get("pass_at_1")},
    "paper_frozen_14b_U_hat": U_hat, "eq7_ranking": rank,
    "rule_picks": {"highest_H": max(envs, key=lambda e: meas[e]["H"]), "highest_rho": max(envs, key=lambda e: meas[e]["rho"]),
                   "fixed_HL": "HL", "highest_mixedness": max(envs, key=lambda e: meas[e]["q_mixed"])},
}
(X / "cells").mkdir(exist_ok=True)
for e in envs:
    (X / "cells" / f"{e}.txt").write_text("\n".join(cells[e]) + "\n")
rec = freeze_forecast(forecast, X / "forecasts", "e26_forecast")
print(json.dumps({"rule": rule, "n_cell": n_cell, "C_tokens": C_tokens, "U_hat": U_hat, "rank": rank, "frozen": str(rec)[:200]}))
