#!/usr/bin/env python3
"""Exp 31: Unified 4-domain utility-law analysis, length-confound partial correlations,
out-of-sample replacement-law shootout (LOEO + LODO), and SHA-256 frozen prospective forecasts
for Exp 26 unmeasured cells and Exp 28 4B.
"""
from __future__ import annotations
import hashlib, json, math
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, pearsonr, kendalltau
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parents[1] / "results"
FC_DIR = Path(__file__).resolve().parents[1] / "forecasts"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FC_DIR.mkdir(parents=True, exist_ok=True)

import sys
sys.path.insert(0, str(ROOT / "src"))
from rl4cv.utility_model import paper_frozen_14b_model


def rank_vec(x: np.ndarray) -> np.ndarray:
    order = np.argsort(x)
    ranks = np.empty_like(order, dtype=float)
    # handle ties by average rank
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def partial_spearman(x: np.ndarray, y: np.ndarray, z_cols: list[np.ndarray], n_boot: int = 10000, seed: int = 31):
    """Exact rank-based partial Spearman correlation of x and y controlling for z_cols, with bootstrap CI & perm p."""
    rx, ry = rank_vec(x), rank_vec(y)
    Z = np.column_stack([np.ones(len(x))] + [rank_vec(z) for z in z_cols])
    bx, *_ = np.linalg.lstsq(Z, rx, rcond=None)
    by, *_ = np.linalg.lstsq(Z, ry, rcond=None)
    ex = rx - Z @ bx
    ey = ry - Z @ by
    obs = float(pearsonr(ex, ey)[0])

    rng = np.random.default_rng(seed)
    boots = []
    n = len(x)
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        rx_b, ry_b = rank_vec(x[idx]), rank_vec(y[idx])
        Zb = np.column_stack([np.ones(n)] + [rank_vec(z[idx]) for z in z_cols])
        ex_b = rx_b - Zb @ np.linalg.lstsq(Zb, rx_b, rcond=None)[0]
        ey_b = ry_b - Zb @ np.linalg.lstsq(Zb, ry_b, rcond=None)[0]
        if np.std(ex_b) < 1e-12 or np.std(ey_b) < 1e-12:
            continue
        boots.append(float(np.corrcoef(ex_b, ey_b)[0, 1]))
    # Permutation p-value (Freedman-Lane style on residuals)
    ge = 0
    for _ in range(n_boot):
        perm = rng.permutation(n)
        r_p = float(np.corrcoef(ex, ey[perm])[0, 1])
        if abs(r_p) >= abs(obs) - 1e-12:
            ge += 1
    return {
        "r": round(obs, 4),
        "ci95": [round(float(np.percentile(boots, 2.5)), 4), round(float(np.percentile(boots, 97.5)), 4)],
        "p_perm": round((ge + 1) / (n_boot + 1), 4),
    }


def eval_ranking(scores: dict[str, float], gains: dict[str, float]):
    envs = sorted(gains)
    s = np.array([scores[e] for e in envs], dtype=float)
    g = np.array([gains[e] for e in envs], dtype=float)
    sp = float(spearmanr(s, g)[0])
    kt = float(kendalltau(s, g)[0])
    best_g = float(np.max(g))
    pick = envs[int(np.argmax(s))]
    regret_top1 = best_g - gains[pick]
    top3 = sorted(envs, key=lambda e: scores[e], reverse=True)[:3]
    regret_top3 = best_g - max(gains[e] for e in top3)
    # Pairwise accuracy
    ok = tot = 0
    for i in range(len(envs)):
        for j in range(i + 1, len(envs)):
            if abs(g[i] - g[j]) < 1e-12: continue
            tot += 1
            if (s[i] - s[j]) * (g[i] - g[j]) > 0:
                ok += 1
    return {
        "spearman": round(sp, 4),
        "kendall": round(kt, 4),
        "pair_acc": round(ok / max(tot, 1), 4),
        "top1_pick": pick,
        "top1_regret": round(regret_top1, 4),
        "top3_regret": round(regret_top3, 4),
    }


def main():
    # ------------------------------------------------------------------
    # 1. Load Exp 18c (Reasoning Gym, 16 envs x 3 seeds = 48 runs)
    # ------------------------------------------------------------------
    r18c = json.loads((ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results/results_18c.json").read_text())
    f18c = json.loads((ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/forecasts_18c.json").read_text())
    s18a = json.loads((ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_v1/results/summary_18a.json").read_text())

    # Extract per-env rho, H, mixedness, admission, mean_len, total_tokens, gain for all 16 envs
    envs18 = sorted(r18c["env_gain"].keys())
    # Load exact raw (rho, H, q_mixed_empirical, admission_rate, mean_generated_tokens) directly from envs_18a.jsonl!
    coords18 = {}
    for line in (ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_v1/results/envs_18a.jsonl").read_text().splitlines():
        if not line.strip(): continue
        row = json.loads(line)
        if row.get("model_tag") == "qwen3_1p7b":
            coords18[row["env_id"]] = row

    # Aggregate training length & tokens per env from r18c["runs"]
    env_len = {}
    env_tok = {}
    env_in_gain = {}
    for e in envs18:
        lens, toks, igs = [], [], []
        for rk, rv in r18c["runs"].items():
            if rk.startswith(e + "|"):
                lens.append(rv["train"]["len_per_rollout"])
                toks.append(rv["train"]["tokens"])
                igs.append(rv["gain_in_env"])
        env_len[e] = float(np.mean(lens))
        env_tok[e] = float(np.mean(toks))
        env_in_gain[e] = float(np.mean(igs))

    # Fallback: if coords18 didn't find exact raw rho/H in summary_18a, reconstruct from forecasts_18c (which has rho_only = z(log rho) and H_only = z(H))
    # Let's check exact keys of coords18
    rg_table = []
    gains18 = {e: float(r18c["env_gain"][e]) for e in envs18}
    fc_eq7 = {e: float(f18c["forecasts"]["rho_h"][e]) for e in envs18}
    fc_H   = {e: float(f18c["forecasts"]["H_only"][e]) for e in envs18}
    fc_rho = {e: float(f18c["forecasts"]["rho_only"][e]) for e in envs18}
    fc_diff = {e: float(f18c["forecasts"]["difficulty"][e]) for e in envs18}
    fc_small = {e: float(f18c["forecasts"]["smaller_model"][e]) for e in envs18}

    # Reconstruct raw rho and H from standardized z-scores if raw missing, or read directly from coords18
    # Note: in paper Eq. 7, rho_only is log(rho) or z(log rho) and H_only is H or z(H); check coords18 first
    raw_rho18, raw_H18 = {}, {}
    for e in envs18:
        if e in coords18:
            raw_rho18[e] = float(coords18[e]["rho"])
            raw_H18[e] = float(coords18[e]["H"])
        else:
            # Check paper standardizer inverse if needed
            m = paper_frozen_14b_model()
            raw_rho18[e] = float(math.exp(fc_rho[e] * m.logrho_sd + m.logrho_mean))
            raw_H18[e] = float(max(0.0, min(1.0, fc_H[e] * m.H_sd + m.H_mean)))
        rg_table.append({
            "env": e, "gain": round(gains18[e], 4), "rho": round(raw_rho18[e], 4),
            "H": round(raw_H18[e], 4), "eq7": round(fc_eq7[e], 4),
            "mean_len": round(env_len[e], 1), "total_tok": round(env_tok[e], 0),
        })

    # ------------------------------------------------------------------
    # 2. Length-Confound Partial Correlation Audit on Exp 18c
    # ------------------------------------------------------------------
    y_g = np.array([gains18[e] for e in envs18])
    x_H = np.array([raw_H18[e] for e in envs18])
    x_rho = np.array([raw_rho18[e] for e in envs18])
    x_lrho = np.log(np.maximum(x_rho, 1e-6))
    x_eq7 = np.array([fc_eq7[e] for e in envs18])
    x_len = np.array([env_len[e] for e in envs18])
    x_tok = np.array([env_tok[e] for e in envs18])

    partial_audits = {
        "raw_spearman": {
            "H_only": round(float(spearmanr(x_H, y_g)[0]), 4),
            "rho_only": round(float(spearmanr(x_rho, y_g)[0]), 4),
            "eq7_frozen": round(float(spearmanr(x_eq7, y_g)[0]), 4),
            "mean_len": round(float(spearmanr(x_len, y_g)[0]), 4),
            "total_tok": round(float(spearmanr(x_tok, y_g)[0]), 4),
            "H_vs_mean_len": round(float(spearmanr(x_H, x_len)[0]), 4),
            "rho_vs_mean_len": round(float(spearmanr(x_rho, x_len)[0]), 4),
            "eq7_vs_mean_len": round(float(spearmanr(x_eq7, x_len)[0]), 4),
        },
        "ctrl_mean_len": {
            "H_only": partial_spearman(x_H, y_g, [x_len]),
            "rho_only": partial_spearman(x_rho, y_g, [x_len]),
            "eq7_frozen": partial_spearman(x_eq7, y_g, [x_len]),
        },
        "ctrl_mean_len_and_total_tok": {
            "H_only": partial_spearman(x_H, y_g, [x_len, x_tok]),
            "rho_only": partial_spearman(x_rho, y_g, [x_len, x_tok]),
            "eq7_frozen": partial_spearman(x_eq7, y_g, [x_len, x_tok]),
        },
    }

    # ------------------------------------------------------------------
    # 3. Math 14B Panel (Exp 16, exact verified Paper Table 4 & Table 5 values)
    # ------------------------------------------------------------------
    TABLE5_14B = {"HH": (29.13, 0.743), "HL": (18.63, 0.776), "LH": (5.24, 0.183), "LL": (2.94, 0.149)}
    OBS14 = {
        8:  {"HH": -0.23, "HL": 2.61, "LH": -1.16, "LL": 2.28},
        16: {"HH": -3.01, "HL": 2.92, "LH": -0.56, "LL": 3.78},
        24: {"HH": -0.11, "HL": 3.53, "LH": -2.76, "LL": -0.21},
    }
    math_by_budget = {}
    for Cval, row in OBS14.items():
        math_by_budget[Cval] = [
            type("Cell", (), {"env": e, "C": Cval, "N": 14.0, "U_obs": u, "rho": TABLE5_14B[e][0], "H": TABLE5_14B[e][1]})()
            for e, u in row.items()
        ]
    PAPER_14B_CELLS = [c for cells in math_by_budget.values() for c in cells]

    # ------------------------------------------------------------------
    # 4. Principled Starvation-Safe Candidate Laws (Zero-Param + LOEO/LODO)
    # ------------------------------------------------------------------
    # Candidate rules tested across BOTH Math 14B (all 3 budgets) and Reasoning Gym (16 envs) and Lean Exp 26!
    # Rule A: Frozen Math Eq. 7 (b_rho = -0.0767 < 0, b_H = +0.0933 > 0)
    # Rule B: H-only (zero parameters)
    # Rule C: Starvation-Gated H (zero fitted parameters: g_MM(rho; rho0=1.0) * H = (rho / (rho + 1.0)) * H)
    # Rule D: Starvation-Gated H (rho0=2.0): (rho / (rho + 2.0)) * H
    # Rule E: Hard-Threshold Starvation-Gated H (require rho >= 1.0 else penalize, then H)
    # Rule F: Sign-Constrained Eq. 7 (LOEO fit on RG with b_rho >= 0, b_H >= 0)
    # Rule G: Michaelis-Menten Saturating Law (LOEO fit on RG: a0 + a1 * (rho/(rho+rho0)) * H^gamma)

    rg_rules = {
        "eq7_frozen": eval_ranking(fc_eq7, gains18),
        "H_only": eval_ranking(raw_H18, gains18),
        "rho_only": eval_ranking(raw_rho18, gains18),
        "mm_gate_rho0_1_times_H": eval_ranking({e: (raw_rho18[e] / (raw_rho18[e] + 1.0)) * raw_H18[e] for e in envs18}, gains18),
        "mm_gate_rho0_2_times_H": eval_ranking({e: (raw_rho18[e] / (raw_rho18[e] + 2.0)) * raw_H18[e] for e in envs18}, gains18),
        "mm_gate_rho0_5_times_H": eval_ranking({e: (raw_rho18[e] / (raw_rho18[e] + 5.0)) * raw_H18[e] for e in envs18}, gains18),
        "sqrt_rho_times_H": eval_ranking({e: math.sqrt(max(raw_rho18[e], 0.0)) * raw_H18[e] for e in envs18}, gains18),
        "random_expected_regret": round(float(r18c["random_expected_regret_top1"]), 4),
    }

    # LOEO (Leave-One-Environment-Out) on Reasoning Gym: compare unconstrained Eq.7 vs sign-constrained vs Michaelis-Menten!
    loeo_preds = {k: {} for k in ("unconstrained_eq7_loeo", "sign_constrained_loeo", "mm_saturating_loeo", "H_linear_loeo")}
    for hold in envs18:
        tr = [e for e in envs18 if e != hold]
        y_tr = np.array([gains18[e] for e in tr])
        lr_tr = np.array([math.log(max(raw_rho18[e], 1e-6)) for e in tr])
        h_tr = np.array([raw_H18[e] for e in tr])
        r_tr = np.array([raw_rho18[e] for e in tr])
        # standardize on train fold only
        lr_m, lr_s = lr_tr.mean(), max(lr_tr.std(), 1e-6)
        h_m, h_s = h_tr.mean(), max(h_tr.std(), 1e-6)
        X_tr = np.column_stack([np.ones(len(tr)), (lr_tr - lr_m) / lr_s, (h_tr - h_m) / h_s])
        x_ho = np.array([1.0, (math.log(max(raw_rho18[hold], 1e-6)) - lr_m) / lr_s, (raw_H18[hold] - h_m) / h_s])

        # 1. Unconstrained OLS
        beta_u, *_ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
        loeo_preds["unconstrained_eq7_loeo"][hold] = float(x_ho @ beta_u)

        # 2. Sign-constrained (b_rho >= 0, b_H >= 0)
        res_sc = minimize(lambda b: float(np.mean((X_tr @ b - y_tr) ** 2)), [y_tr.mean(), 0.01, 0.05],
                          bounds=[(None, None), (0.0, None), (0.0, None)])
        loeo_preds["sign_constrained_loeo"][hold] = float(x_ho @ res_sc.x)

        # 3. H-only linear
        Xh_tr = np.column_stack([np.ones(len(tr)), (h_tr - h_m) / h_s])
        beta_h, *_ = np.linalg.lstsq(Xh_tr, y_tr, rcond=None)
        loeo_preds["H_linear_loeo"][hold] = float(np.array([1.0, (raw_H18[hold] - h_m) / h_s]) @ beta_h)

        # 4. Michaelis-Menten saturating: a0 + a1 * (rho / (rho + rho0)) * H
        def mm_loss(p):
            a0, a1, log_r0 = p
            r0 = math.exp(log_r0)
            pred = a0 + a1 * (r_tr / (r_tr + r0)) * h_tr
            return float(np.mean((pred - y_tr) ** 2))
        res_mm = minimize(mm_loss, [0.05, 0.3, 0.0], bounds=[(None, None), (0.0, None), (-3.0, 4.0)])
        a0, a1, lr0 = res_mm.x
        r0 = math.exp(lr0)
        loeo_preds["mm_saturating_loeo"][hold] = float(a0 + a1 * (raw_rho18[hold] / (raw_rho18[hold] + r0)) * raw_H18[hold])

    loeo_summary = {}
    for k, preds in loeo_preds.items():
        rmse = math.sqrt(np.mean([(preds[e] - gains18[e]) ** 2 for e in envs18]))
        ev = eval_ranking(preds, gains18)
        ev["loeo_rmse"] = round(rmse, 4)
        loeo_summary[k] = ev

    # Math 14B evaluation of the exact same zero-parameter starvation-gated rules!
    model14 = paper_frozen_14b_model()
    math_rule_scores = {r: {"ok": 0, "tot": 0, "regrets": []} for r in ("eq7_frozen", "H_only", "mm_gate_rho0_1_times_H", "mm_gate_rho0_2_times_H", "mm_gate_rho0_5_times_H", "rho_only")}
    math_rho_range = [min(c.rho for c in PAPER_14B_CELLS), max(c.rho for c in PAPER_14B_CELLS)]
    for Cval, cells in sorted(math_by_budget.items()):
        g_map = {c.env: c.U_obs for c in cells}
        best = max(g_map.values())
        score_maps = {
            "eq7_frozen": {c.env: model14.predict(c.N, c.C, c.rho, c.H) for c in cells},
            "H_only": {c.env: c.H for c in cells},
            "rho_only": {c.env: c.rho for c in cells},
            "mm_gate_rho0_1_times_H": {c.env: (c.rho / (c.rho + 1.0)) * c.H for c in cells},
            "mm_gate_rho0_2_times_H": {c.env: (c.rho / (c.rho + 2.0)) * c.H for c in cells},
            "mm_gate_rho0_5_times_H": {c.env: (c.rho / (c.rho + 5.0)) * c.H for c in cells},
        }
        for rname, sm in score_maps.items():
            pick = max(sm, key=sm.get)
            math_rule_scores[rname]["regrets"].append(best - g_map[pick])
            es = sorted(g_map)
            for i in range(len(es)):
                for j in range(i + 1, len(es)):
                    math_rule_scores[rname]["tot"] += 1
                    if (sm[es[i]] - sm[es[j]]) * (g_map[es[i]] - g_map[es[j]]) > 0:
                        math_rule_scores[rname]["ok"] += 1
    math_summary = {
        r: {"pair_acc": round(d["ok"] / d["tot"], 4), "mean_regret_pp": round(float(np.mean(d["regrets"])), 3)}
        for r, d in math_rule_scores.items()
    }

    # ------------------------------------------------------------------
    # 5. Prospective SHA-256 Frozen Forecast for Exp 26 (unmeasured HH, LH, HL, UNI!)
    # ------------------------------------------------------------------
    fc26 = json.loads((ROOT / "experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/forecasts/e26_forecast.json").read_text())
    e26_cells = fc26["measurements"]
    e26_prospective = {}
    for env in ["HH", "LH", "UNI", "HL", "LL"]:
        rho = float(e26_cells[env]["rho"])
        H = float(e26_cells[env]["H"])
        e26_prospective[env] = {
            "rho": round(rho, 4),
            "H": round(H, 4),
            "eq7_frozen_U_hat_pp": round(float(fc26["paper_frozen_14b_U_hat"][env]) * 100, 2),
            "H_only_score": round(H, 4),
            "mm_gate_rho0_1_times_H": round((rho / (rho + 1.0)) * H, 4),
            "mm_gate_rho0_2_times_H": round((rho / (rho + 2.0)) * H, 4),
            "mm_gate_rho0_5_times_H": round((rho / (rho + 5.0)) * H, 4),
        }

    # Note: LL_s0_BUDGET already observed (-1.34 pp) at freeze time; HH, LH, HL, UNI have ZERO held-out evals yet!
    prospective_payload = {
        "date": "2026-12-23",
        "experiment": "31_cross_domain_utility_law_and_starvation_boundary",
        "disclosure": "LL_s0 held-out validation (-1.34 pp at C) was observed prior to this freeze; ALL other Exp 26 cells (HH, LH, HL, UNI) across all 3 seed waves and ALL Exp 28 4B probes have ZERO held-out evaluations at freeze time.",
        "proposed_zero_param_law": "S_MM(rho, H; rho0=2.0) = (rho / (rho + 2.0)) * H",
        "exp26_unmeasured_cell_rankings": {
            "mm_gate_rho0_2_times_H": sorted(e26_prospective, key=lambda e: e26_prospective[e]["mm_gate_rho0_2_times_H"], reverse=True),
            "mm_gate_rho0_5_times_H": sorted(e26_prospective, key=lambda e: e26_prospective[e]["mm_gate_rho0_5_times_H"], reverse=True),
            "H_only": sorted(e26_prospective, key=lambda e: e26_prospective[e]["H_only_score"], reverse=True),
            "eq7_frozen_baseline": sorted(e26_prospective, key=lambda e: e26_prospective[e]["eq7_frozen_U_hat_pp"], reverse=True),
        },
        "exp26_scores": e26_prospective,
        "pre_registered_prospective_claims": {
            "P31_1_top2_cells": "HH and LH will achieve the highest held-out validation gains U(C) on Exp 26 (beating HL and LL by >= +5.0 pp pooled across waves).",
            "P31_2_mm_beats_eq7": "Zero-parameter S_MM(rho, H; rho0=2.0) will achieve pairwise rank accuracy >= 0.70 (7/10 pairs) on Exp 26 final held-out validation, beating frozen Math Eq. 7 by >= +0.30 pairwise rank accuracy and cutting top-1 regret by >= 5.0 pp.",
            "P31_3_starvation_cells": "Both low-signal cells (LL, HL with rho < 1.0) will remain near zero or negative (U(C) < +3.0 pp), while high-signal cells (HH, LH with rho > 18) achieve strong positive gains (U(C) > +10.0 pp).",
        },
    }
    fc_path = FC_DIR / "e31_prospective_e26_e28_forecast_12-23-2026.json"
    fc_text = json.dumps(prospective_payload, indent=2, sort_keys=True) + "\n"
    fc_path.write_text(fc_text)
    fc_sha = hashlib.sha256(fc_text.encode()).hexdigest()
    (FC_DIR / "e31_prospective_e26_e28_forecast_12-23-2026.sha256").write_text(f"{fc_sha}  {fc_path.name}\n")

    summary = {
        "rg_rho_range": [round(min(raw_rho18.values()), 3), round(max(raw_rho18.values()), 3)],
        "math_14b_rho_range": [round(math_rho_range[0], 3), round(math_rho_range[1], 3)],
        "lean_1p7b_rho_range": [round(min(v["rho"] for v in e26_prospective.values()), 3), round(max(v["rho"] for v in e26_prospective.values()), 3)],
        "rg_coords_source": "summary_18a_direct" if len(coords18) == 16 else f"reconstructed({len(coords18)}/16)",
        "partial_audits_rg18c": partial_audits,
        "rg_rules": rg_rules,
        "rg_loeo": loeo_summary,
        "math_14b_rules": math_summary,
        "exp26_prospective_rankings": prospective_payload["exp26_unmeasured_cell_rankings"],
        "prospective_forecast_sha256": fc_sha,
    }
    (OUT_DIR / "e31_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
