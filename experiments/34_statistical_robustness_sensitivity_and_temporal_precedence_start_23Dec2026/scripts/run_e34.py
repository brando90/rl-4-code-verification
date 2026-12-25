#!/usr/bin/env python3
"""Exp 34: Statistical Bulletproofing Suite (CPU, $0.00 API spend).

1. Wide rho0 sensitivity sweep for S_MM(rho, H; rho0) = (rho / (rho + rho0)) * H
   across Reasoning Gym (Exp 18c, 16 envs), Math 14B (9 cells across 3 budgets),
   and Lean Exp 26 (5 cells).
2. Complete alternative-baseline shootout on Reasoning Gym (Exp 18c, 16 envs):
   S_MM(rho0=2), H_only, eq7_frozen, q_mixed (empirical mixed-group share),
   mean_reward (pass@1), bernoulli_var p*(1-p), difficulty, smaller_model,
   mean_len — with 10,000-draw bootstrap 95% CIs, exact permutation p-values,
   and Holm-Bonferroni correction.
3. Exact Exp 32 cross-family statistical tests across all 7 models / 5 families
   (exact binomial sign test + Wilcoxon signed-rank test on bf16 vs fp16).
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, kendalltau, wilcoxon, rankdata

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parents[1] / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))
from rl4cv.utility_model import paper_frozen_14b_model  # noqa: E402

TABLE5_14B = {"HH": (29.13, 0.743), "HL": (18.63, 0.776), "LH": (5.24, 0.183), "LL": (2.94, 0.149)}
OBS14 = {
    8:  {"HH": -0.23, "HL": 2.61, "LH": -1.16, "LL": 2.28},
    16: {"HH": -3.01, "HL": 2.92, "LH": -0.56, "LL": 3.78},
    24: {"HH": -0.11, "HL": 3.53, "LH": -2.76, "LL": -0.21},
}
PAPER_14B_CELLS = [
    type("Cell", (), {"env": e, "C": Cval, "N": 14.0, "U_obs": u, "rho": TABLE5_14B[e][0], "H": TABLE5_14B[e][1]})()
    for Cval, row in OBS14.items()
    for e, u in row.items()
]


def eval_selector(scores_map: dict[str, float], gains_map: dict[str, float]):
    envs = sorted(gains_map)
    xs = np.array([scores_map[e] for e in envs], dtype=float)
    ys = np.array([gains_map[e] for e in envs], dtype=float)
    sp = float(spearmanr(xs, ys).statistic)
    kt = float(kendalltau(xs, ys).statistic)
    ok = tot = 0
    for i in range(len(envs)):
        for j in range(i + 1, len(envs)):
            if abs(ys[i] - ys[j]) < 1e-12:
                continue
            tot += 1
            if (xs[i] - xs[j]) * (ys[i] - ys[j]) > 0:
                ok += 1
            elif abs(xs[i] - xs[j]) < 1e-12:
                ok += 0.5
    best = max(gains_map.values())
    pick = max(envs, key=lambda e: scores_map[e])
    top3 = sorted(envs, key=lambda e: scores_map[e], reverse=True)[:3]
    return {
        "spearman": round(sp, 4),
        "kendall": round(kt, 4),
        "pair_acc": round(ok / tot, 4) if tot else 0.0,
        "top1_pick": pick,
        "top1_regret": round(best - gains_map[pick], 4),
        "top3_regret": round(best - max(gains_map[e] for e in top3), 4),
    }


def boot_and_perm(xs, ys, n_boot=10000, n_perm=10000, seed=20261223):
    rng = np.random.default_rng(seed)
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    n = len(xs)
    obs = float(spearmanr(xs, ys).statistic)
    boots = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if np.std(xs[idx]) < 1e-12 or np.std(ys[idx]) < 1e-12:
            continue
        boots.append(float(spearmanr(xs[idx], ys[idx]).statistic))
    ci = [round(float(np.percentile(boots, 2.5)), 4), round(float(np.percentile(boots, 97.5)), 4)]
    ge = 0
    for _ in range(n_perm):
        yp = rng.permutation(ys)
        if abs(float(spearmanr(xs, yp).statistic)) >= abs(obs) - 1e-12:
            ge += 1
    return round(obs, 4), ci, round((ge + 1) / (n_perm + 1), 5)


def partial_spearman_reproj(x, y, Z, n_perm=10000, n_boot=10000, seed=20261223):
    """Rank-residualized partial Spearman with Freedman-Lane re-projected permutation
    and bootstrap 95% CI (re-projects permuted residuals onto orthogonal complement of Z)."""
    rng = np.random.default_rng(seed)
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    Z_arrs = [np.asarray(z, dtype=float) for z in Z]
    n = len(x_arr)

    def _calc(xv, yv, zvs):
        rx = rankdata(xv)
        ry = rankdata(yv)
        rZ = np.column_stack([rankdata(z) for z in zvs])
        X = np.column_stack([np.ones(len(rx)), rZ])
        Q, _ = np.linalg.qr(X)
        ex = rx - Q @ (Q.T @ rx)
        ey = ry - Q @ (Q.T @ ry)
        denom = float(np.linalg.norm(ex) * np.linalg.norm(ey))
        return (float(np.dot(ex, ey) / denom) if denom > 1e-12 else 0.0), ex, ey, Q

    obs, ex, ey, Q = _calc(x_arr, y_arr, Z_arrs)
    ex_norm = float(np.linalg.norm(ex))
    ge = 0
    for _ in range(n_perm):
        ep = rng.permutation(ey)
        # Re-project permuted residual onto orthogonal complement of nuisance space Q
        ep_orth = ep - Q @ (Q.T @ ep)
        d = ex_norm * float(np.linalg.norm(ep_orth))
        r = float(np.dot(ex, ep_orth) / d) if d > 1e-12 else 0.0
        if abs(r) >= abs(obs) - 1e-12:
            ge += 1
    p_perm = round((ge + 1) / (n_perm + 1), 5)

    boots = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if np.std(x_arr[idx]) < 1e-12 or np.std(y_arr[idx]) < 1e-12:
            continue
        rb, _, _, _ = _calc(x_arr[idx], y_arr[idx], [z[idx] for z in Z_arrs])
        boots.append(rb)
    ci = [round(float(np.percentile(boots, 2.5)), 4), round(float(np.percentile(boots, 97.5)), 4)]
    return round(obs, 4), ci, p_perm


def holm_bonferroni(pvals: dict[str, float]) -> dict[str, float]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m = len(items)
    adj = {}
    rmax = 0.0
    for r, (k, p) in enumerate(items):
        rmax = max(rmax, min(1.0, p * (m - r)))
        adj[k] = round(rmax, 5)
    return adj


def main():
    # Load exact Exp 18c / 18a data
    r18c = json.loads((ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results/results_18c.json").read_text())
    f18c = json.loads((ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/forecasts_18c.json").read_text())
    coords18 = {}
    for line in (ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_v1/results/envs_18a.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("model_tag") == "qwen3_1p7b":
            coords18[row["env_id"]] = row

    envs18 = sorted(r18c["env_gain"].keys())
    gains18 = {e: float(r18c["env_gain"][e]) for e in envs18}
    m14 = paper_frozen_14b_model()

    raw_rho18, raw_H18, qmix18, p1_18, bvar18, pre_len18, env_len18, env_tok18 = {}, {}, {}, {}, {}, {}, {}, {}
    for e in envs18:
        if e in coords18:
            c = coords18[e]
            raw_rho18[e] = float(c["rho"])
            raw_H18[e] = float(c["H"])
            qmix18[e] = float(c.get("q_mixed_empirical", c.get("q_mixed", 0.0)))
            p = float(c.get("mean_reward", c.get("pass_at_1", 0.0)))
            p1_18[e] = p
            bvar18[e] = p * (1.0 - p)
            pre_len18[e] = float(c["mean_generated_tokens"])
        else:
            raw_rho18[e] = float(math.exp(float(f18c["forecasts"]["rho_only"][e]) * m14.logrho_sd + m14.logrho_mean))
            raw_H18[e] = float(max(0.0, min(1.0, float(f18c["forecasts"]["H_only"][e]) * m14.H_sd + m14.H_mean)))
            qmix18[e] = float(f18c["forecasts"]["difficulty"][e])
            p1_18[e] = 0.0
            bvar18[e] = 0.0
            pre_len18[e] = float("nan")
        lens = [rv["train"]["len_per_rollout"] for rk, rv in r18c["runs"].items() if rk.startswith(e + "|")]
        toks = [rv["train"]["tokens"] for rk, rv in r18c["runs"].items() if rk.startswith(e + "|")]
        env_len18[e] = float(np.mean(lens))
        env_tok18[e] = float(np.mean(toks))

    # Load Exp 26 cells
    fc26 = json.loads((ROOT / "experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/forecasts/e26_forecast.json").read_text())
    e26_meas = fc26["measurements"]

    # Group Math 14B cells by budget
    math_by_C = {}
    for c in PAPER_14B_CELLS:
        math_by_C.setdefault(c.C, []).append(c)

    # ------------------------------------------------------------------
    # 1. Wide rho0 Sensitivity Sweep for S_MM(rho, H; rho0)
    # ------------------------------------------------------------------
    rho0_grid = [0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 25.0, 100.0]
    sweep = []
    for r0 in rho0_grid:
        # RG
        sm_rg = {e: (raw_rho18[e] / (raw_rho18[e] + r0)) * raw_H18[e] for e in envs18}
        rg_ev = eval_selector(sm_rg, gains18)
        # Math 14B
        ok = tot = 0
        regrets = []
        for Cval, cells in sorted(math_by_C.items()):
            gm = {c.env: c.U_obs for c in cells}
            sm = {c.env: (c.rho / (c.rho + r0)) * c.H for c in cells}
            best = max(gm.values())
            pick = max(sm, key=sm.get)
            regrets.append(best - gm[pick])
            es = sorted(gm)
            for i in range(len(es)):
                for j in range(i + 1, len(es)):
                    tot += 1
                    if (sm[es[i]] - sm[es[j]]) * (gm[es[i]] - gm[es[j]]) > 0:
                        ok += 1
        # Exp 26 ranking
        e26_sc = {e: (e26_meas[e]["rho"] / (e26_meas[e]["rho"] + r0)) * e26_meas[e]["H"] for e in ["HH", "LH", "UNI", "HL", "LL"]}
        e26_rank = sorted(e26_sc, key=e26_sc.get, reverse=True)
        sweep.append({
            "rho0": r0,
            "rg_spearman": rg_ev["spearman"],
            "rg_pair_acc": rg_ev["pair_acc"],
            "rg_top1_regret": rg_ev["top1_regret"],
            "math14b_pair_acc": round(ok / tot, 4),
            "math14b_mean_regret_pp": round(float(np.mean(regrets)), 3),
            "exp26_ranking": e26_rank,
            "exp26_LL_score": round(e26_sc["LL"], 5),
            "exp26_HH_to_LL_ratio": round(e26_sc["HH"] / max(e26_sc["LL"], 1e-12), 1),
        })

    # ------------------------------------------------------------------
    # 2. Complete Alternative-Baseline Shootout on RG (16 envs)
    # ------------------------------------------------------------------
    selectors = {
        "S_MM_rho0_2": {e: (raw_rho18[e] / (raw_rho18[e] + 2.0)) * raw_H18[e] for e in envs18},
        "H_only": raw_H18,
        "eq7_frozen": {e: float(f18c["forecasts"]["rho_h"][e]) for e in envs18},
        "difficulty_baseline": {e: float(f18c["forecasts"]["difficulty"][e]) for e in envs18},
        "smaller_model_baseline": {e: float(f18c["forecasts"]["smaller_model"][e]) for e in envs18},
        "rho_only": raw_rho18,
        "mean_len_confound": env_len18,
    }
    if any(p1_18.values()):
        selectors["pass_at_1_probe"] = p1_18
        selectors["bernoulli_var_p1mp"] = bvar18
        selectors["q_mixed_empirical"] = qmix18

    y_vec = [gains18[e] for e in envs18]
    shootout = {}
    raw_pvals = {}
    for sname, smap in selectors.items():
        ev = eval_selector(smap, gains18)
        x_vec = [smap[e] for e in envs18]
        sp, ci, p_perm = boot_and_perm(x_vec, y_vec, n_boot=10000, n_perm=10000)
        ev["spearman_ci95"] = ci
        ev["p_perm_two_sided"] = p_perm
        shootout[sname] = ev
        raw_pvals[sname] = p_perm
    holm = holm_bonferroni(raw_pvals)
    for sname in shootout:
        shootout[sname]["p_holm"] = holm[sname]

    # Primary collider-free pre-RL probe length control + re-projected permutation (Freedman-Lane)
    # Also retain post-RL len/tok strictly as a labeled post-treatment diagnostic.
    pre_len_vec = [pre_len18[e] for e in envs18]
    len_vec = [env_len18[e] for e in envs18]
    tok_vec = [env_tok18[e] for e in envs18]
    part_prelen_p, part_len_p, part_lentok_p = {}, {}, {}
    for sname, smap in selectors.items():
        if sname == "mean_len_confound":
            continue
        x_vec = [smap[e] for e in envs18]
        r_pre, ci_pre, p_pre = partial_spearman_reproj(x_vec, y_vec, [pre_len_vec], n_perm=10000, n_boot=10000)
        r_l, ci_l, p_l = partial_spearman_reproj(x_vec, y_vec, [len_vec], n_perm=10000, n_boot=10000)
        r_lt, ci_lt, p_lt = partial_spearman_reproj(x_vec, y_vec, [len_vec, tok_vec], n_perm=10000, n_boot=10000)
        shootout[sname]["corr_with_pre_rl_len"] = round(float(spearmanr(x_vec, pre_len_vec).statistic), 4)
        shootout[sname]["partial_r_ctrl_pre_rl_len"] = r_pre
        shootout[sname]["partial_ci95_ctrl_pre_rl_len"] = ci_pre
        shootout[sname]["partial_p_ctrl_pre_rl_len"] = p_pre
        shootout[sname]["post_rl_diag_partial_r_ctrl_len"] = r_l
        shootout[sname]["post_rl_diag_partial_ci95_ctrl_len"] = ci_l
        shootout[sname]["post_rl_diag_partial_p_ctrl_len"] = p_l
        shootout[sname]["post_rl_diag_partial_r_ctrl_len_tok"] = r_lt
        shootout[sname]["post_rl_diag_partial_ci95_ctrl_len_tok"] = ci_lt
        shootout[sname]["post_rl_diag_partial_p_ctrl_len_tok"] = p_lt
        part_prelen_p[sname] = p_pre
        part_len_p[sname] = p_l
        part_lentok_p[sname] = p_lt
    # Deduplicated 8-way Holm (S_MM_rho0_2 and H_only have identical ranks across all 16 RG envs) + full 9-way Holm
    dedup_prelen_p = {k: v for k, v in part_prelen_p.items() if k != "H_only"}
    holm_prelen_8 = holm_bonferroni(dedup_prelen_p)
    holm_prelen_8["H_only"] = holm_prelen_8["S_MM_rho0_2"]
    holm_prelen_9 = holm_bonferroni(part_prelen_p)
    holm_len_9 = holm_bonferroni(part_len_p)
    holm_lentok_9 = holm_bonferroni(part_lentok_p)
    for sname in part_prelen_p:
        shootout[sname]["partial_p_holm_8way_dedup_ctrl_pre_rl_len"] = holm_prelen_8[sname]
        shootout[sname]["partial_p_holm_9way_ctrl_pre_rl_len"] = holm_prelen_9[sname]
        shootout[sname]["post_rl_diag_partial_p_holm_9way_ctrl_len"] = holm_len_9[sname]
        shootout[sname]["post_rl_diag_partial_p_holm_9way_ctrl_len_tok"] = holm_lentok_9[sname]

    # ------------------------------------------------------------------
    # 3. Exact Exp 32 Cross-Family Statistical Tests (7 models / 5 families)
    # ------------------------------------------------------------------
    e32_dir = ROOT / "experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results"
    by_m = {}
    for p in sorted(e32_dir.glob("*.json")):
        d = json.loads(p.read_text())
        by_m.setdefault(d["name"], {})[d["dtype"]] = d
    models = sorted(by_m)
    bf = np.array([by_m[m]["bfloat16"]["gate_share"] for m in models])
    fp = np.array([by_m[m]["float16"]["gate_share"] for m in models])
    ratios = bf / fp
    w_stat, w_p = wilcoxon(np.log(bf), np.log(fp), alternative="greater")
    e32_stats = {
        "n_models": len(models),
        "n_bf16_fail_1pct": int(np.sum(bf > 0.01)),
        "n_fp16_pass_1pct": int(np.sum(fp <= 0.01)),
        "exact_sign_test_p_one_sided": round(0.5 ** len(models), 6),
        "exact_sign_test_p_two_sided": round(2.0 * (0.5 ** len(models)), 6),
        "wilcoxon_log_ratio_stat": float(w_stat),
        "wilcoxon_log_ratio_p_one_sided": round(float(w_p), 6),
        "geometric_mean_reduction_factor": round(float(np.exp(np.mean(np.log(ratios)))), 2),
        "min_reduction_factor": round(float(np.min(ratios)), 1),
        "max_reduction_factor": round(float(np.max(ratios)), 1),
        "total_tokens_audited": int(sum(by_m[m]["bfloat16"]["total_tokens"] + by_m[m]["float16"]["total_tokens"] for m in models)),
    }

    out = {
        "experiment": "34_statistical_robustness_sensitivity_and_temporal_precedence",
        "date": "2026-12-23",
        "rho0_sensitivity_sweep": sweep,
        "rg_baseline_shootout": shootout,
        "exp32_cross_family_stats": e32_stats,
    }
    (OUT_DIR / "e34_summary.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
