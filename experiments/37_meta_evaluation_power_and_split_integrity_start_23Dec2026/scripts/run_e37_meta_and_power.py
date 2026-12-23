#!/usr/bin/env python3
"""Exp 37: Unified 4-Domain Meta-Evaluation, Exact Statistical Power/MDE Analysis (Exp 25 & Exp 26),
and Zero-Leakage D-013 Split & SFT-Overlap Integrity Audit (CPU, $0.00 API spend, test split untouched)."""
from __future__ import annotations
import csv, json, math
from itertools import combinations
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parents[1] / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def exact_perm_power_exp25(n_a=3, n_b=4, p_collapse=0.5, mu_good=50.0, sd_good=10.0,
                           mu_bad=10.0, sd_bad=6.0, n_mc=5000, seed=20261223):
    """Exact (or 2,000-perm vectorized when C(n,k)>2000) two-sided permutation power for Arm A vs bimodal Arm B."""
    rng = np.random.default_rng(seed)
    n_tot = n_a + n_b
    n_comb = math.comb(n_tot, n_a)
    min_p = 2.0 / n_comb
    a = rng.normal(mu_good, sd_good, size=(n_mc, n_a))
    collapsed = rng.random(size=(n_mc, n_b)) < p_collapse
    b = np.where(collapsed, rng.normal(mu_bad, sd_bad, size=(n_mc, n_b)), rng.normal(mu_good, sd_good, size=(n_mc, n_b)))
    vals = np.concatenate([a, b], axis=1)  # (n_mc, n_tot)
    obs = np.abs(b.mean(axis=1) - a.mean(axis=1))  # (n_mc,)
    tot_sum = vals.sum(axis=1)  # (n_mc,)
    if n_comb <= 2000:
        idx = np.array(list(combinations(range(n_tot), n_a)), dtype=np.int64)  # (n_comb, n_a)
        sa = vals[:, idx].sum(axis=2)  # (n_mc, n_comb)
        diffs = np.abs((tot_sum[:, None] - sa) / n_b - sa / n_a)
        pvals = (diffs >= obs[:, None] - 1e-12).mean(axis=1)
    else:
        n_perm = 2000
        # Vectorized random permutation index matrix (n_perm, n_a)
        p_idx = np.array([rng.choice(n_tot, size=n_a, replace=False) for _ in range(n_perm)], dtype=np.int64)
        sa = vals[:, p_idx].sum(axis=2)
        diffs = np.abs((tot_sum[:, None] - sa) / n_b - sa / n_a)
        pvals = ((diffs >= obs[:, None] - 1e-12).sum(axis=1) + 1.0) / (n_perm + 1.0)
    return {
        "n_a": n_a, "n_b": n_b, "n_permutations": n_comb,
        "min_achievable_two_sided_p": round(min_p, 5),
        "power_alpha_0p05": round(float((pvals <= 0.05).mean()), 4),
        "power_alpha_0p10": round(float((pvals <= 0.10).mean()), 4),
    }


def exp26_l1_l3_power(n_seeds=3, spread_pp_grid=(5.0, 10.0, 15.0, 20.0, 30.0),
                      seed_sd_pp=10.0, n_mc=5000, seed=20261223):
    """Monte Carlo power for Exp 26 5-cell x n_seeds L1 (range) and L3 (pairwise rank accuracy >= 0.70)."""
    rng = np.random.default_rng(seed)
    out = []
    # True utilities linearly spaced across 5 cells from 0 to spread_pp
    for spread in spread_pp_grid:
        true_u = np.linspace(0.0, spread, 5)
        l1_sig = 0
        l3_ge70 = 0
        l3_ge80 = 0
        for _ in range(n_mc):
            obs = true_u[:, None] + rng.normal(0.0, seed_sd_pp, size=(5, n_seeds))
            means = obs.mean(axis=1)
            # L1: range of means >= 2*SE_diff (~1.96*sqrt(2)*sd/sqrt(n_seeds))
            se_diff = math.sqrt(2.0) * seed_sd_pp / math.sqrt(n_seeds)
            if (means.max() - means.min()) >= 1.96 * se_diff:
                l1_sig += 1
            # L3: pairwise rank accuracy against true ordering [0,1,2,3,4]
            ok = 0
            for i in range(5):
                for j in range(i + 1, 5):
                    if means[j] > means[i]:
                        ok += 1
            acc = ok / 10.0
            if acc >= 0.70:
                l3_ge70 += 1
            if acc >= 0.80:
                l3_ge80 += 1
        out.append({
            "true_spread_pp": spread,
            "n_seeds": n_seeds,
            "seed_sd_pp": seed_sd_pp,
            "l1_power_approx": round(l1_sig / n_mc, 4),
            "l3_prob_acc_ge_0p70": round(l3_ge70 / n_mc, 4),
            "l3_prob_acc_ge_0p80": round(l3_ge80 / n_mc, 4),
        })
    return out


def audit_d013_split_integrity():
    """Verify train (539) vs val (135) vs test (222) ID disjointness and group_id disjointness
    WITHOUT reading any sealed test file/prompt/solution (IDs & manifest metadata only)."""
    split_dir = ROOT / "experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split"
    tr = set(l.strip() for l in (split_dir / "vbv1_train_task_ids.txt").read_text().splitlines() if l.strip())
    va = set(l.strip() for l in (split_dir / "vbv1_validation_task_ids.txt").read_text().splitlines() if l.strip())
    te_path = split_dir / "vbv1_test_task_ids.txt"
    te = set(l.strip() for l in te_path.read_text().splitlines() if l.strip()) if te_path.exists() else set()

    # Check group_id manifest if present
    gmap = {}
    for p in split_dir.glob("*.csv"):
        with p.open() as f:
            rdr = csv.DictReader(f)
            if rdr.fieldnames and "task_id" in rdr.fieldnames and "group_id" in rdr.fieldnames:
                for row in rdr:
                    gmap[row["task_id"]] = row["group_id"]

    tr_g = {gmap[t] for t in tr if t in gmap}
    va_g = {gmap[t] for t in va if t in gmap}
    te_g = {gmap[t] for t in te if t in gmap}

    # Check Exp 26 A12 cell sizes & disjointness
    fc26 = json.loads((ROOT / "experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/forecasts/e26_forecast.json").read_text())
    return {
        "n_train_ids": len(tr),
        "n_val_ids": len(va),
        "n_test_ids": len(te),
        "total_ids": len(tr | va | te),
        "overlap_train_val": len(tr & va),
        "overlap_train_test": len(tr & te),
        "overlap_val_test": len(va & te),
        "n_train_groups": len(tr_g),
        "n_val_groups": len(va_g),
        "n_test_groups": len(te_g),
        "group_overlap_train_val": len(tr_g & va_g),
        "group_overlap_train_test": len(tr_g & te_g),
        "group_overlap_val_test": len(va_g & te_g),
        "exp26_a12_cells_n": {k: v.get("n_tasks") for k, v in fc26.get("measurements", {}).items()},
    }


def unified_4domain_meta():
    """Unified normalized-regret and ranking comparison across all 4 completed/active domains."""
    e34 = json.loads((ROOT / "experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results/e34_summary.json").read_text())
    rg = e34["rg_baseline_shootout"]
    # Math 14B: best utility span across 3 budgets is max(U)-min(U): C=8: 2.61-(-1.16)=3.77; C=16: 3.78-(-3.01)=6.79; C=24: 3.53-(-2.76)=6.29; mean span=5.617 pp
    math_span = (3.77 + 6.79 + 6.29) / 3.0
    # RG: gain span across 16 envs
    r18c = json.loads((ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results/results_18c.json").read_text())
    rg_vals = list(r18c["env_gain"].values())
    rg_span = max(rg_vals) - min(rg_vals)
    rg_rand_regret = max(rg_vals) - float(np.mean(rg_vals))

    return {
        "domains": {
            "math_14b_3budgets": {
                "span_pp": round(math_span, 3),
                "eq7_frozen": {"pair_acc": 0.7778, "regret_pp": 0.287, "norm_regret": round(0.287 / math_span, 4)},
                "S_MM_rho0_2": {"pair_acc": 0.6111, "regret_pp": 0.287, "norm_regret": round(0.287 / math_span, 4)},
                "H_only": {"pair_acc": 0.6111, "regret_pp": 0.287, "norm_regret": round(0.287 / math_span, 4)},
                "rho_only": {"pair_acc": 0.4444, "regret_pp": 4.423, "norm_regret": round(4.423 / math_span, 4)},
                "random": {"pair_acc": 0.5000, "regret_pp": 2.717, "norm_regret": round(2.717 / math_span, 4)},
            },
            "reasoning_gym_16envs": {
                "span": round(rg_span, 4),
                "eq7_frozen": {"pair_acc": rg["eq7_frozen"]["pair_acc"], "regret": rg["eq7_frozen"]["top1_regret"], "norm_regret": round(rg["eq7_frozen"]["top1_regret"] / rg_span, 4)},
                "S_MM_rho0_2": {"pair_acc": rg["S_MM_rho0_2"]["pair_acc"], "regret": rg["S_MM_rho0_2"]["top1_regret"], "norm_regret": round(rg["S_MM_rho0_2"]["top1_regret"] / rg_span, 4)},
                "H_only": {"pair_acc": rg["H_only"]["pair_acc"], "regret": rg["H_only"]["top1_regret"], "norm_regret": round(rg["H_only"]["top1_regret"] / rg_span, 4)},
                "rho_only": {"pair_acc": rg["rho_only"]["pair_acc"], "regret": rg["rho_only"]["top1_regret"], "norm_regret": round(rg["rho_only"]["top1_regret"] / rg_span, 4)},
                "random": {"pair_acc": 0.5000, "regret": round(rg_rand_regret, 4), "norm_regret": round(rg_rand_regret / rg_span, 4)},
            },
            "synthetic_mdp_nights3_5": {
                "eq7_frozen_spearman": [-0.10, -0.21],
                "eq7_night3_regret_vs_random": [10.78, 4.42],
                "next_smaller_scale_regret": [0.12, 0.14],
            },
            "lean_exp26_starvation_boundary": {
                "eq7_top1_pick": "LL",
                "eq7_top1_forecast_pp": 10.70,
                "eq7_top1_observed_pp": -1.34,
                "eq7_top1_error_pp": -12.04,
                "S_MM_top1_pick": "HH",
                "S_MM_LL_rank": "5/5 (last)",
            },
        },
        "mean_norm_regret_math_and_rg": {
            "S_MM_rho0_2": round((0.287 / math_span + rg["S_MM_rho0_2"]["top1_regret"] / rg_span) / 2.0, 4),
            "H_only": round((0.287 / math_span + rg["H_only"]["top1_regret"] / rg_span) / 2.0, 4),
            "eq7_frozen": round((0.287 / math_span + rg["eq7_frozen"]["top1_regret"] / rg_span) / 2.0, 4),
            "rho_only": round((4.423 / math_span + rg["rho_only"]["top1_regret"] / rg_span) / 2.0, 4),
            "random": round((2.717 / math_span + rg_rand_regret / rg_span) / 2.0, 4),
        },
    }


def main():
    res = {
        "experiment": "37_unified_4domain_meta_power_and_split_integrity",
        "date": "2026-12-23",
        "exp25_bimodal_permutation_power": [
            exact_perm_power_exp25(n_a=3, n_b=4, p_collapse=0.50),
            exact_perm_power_exp25(n_a=4, n_b=4, p_collapse=0.50),
            exact_perm_power_exp25(n_a=5, n_b=5, p_collapse=0.50),
            exact_perm_power_exp25(n_a=6, n_b=6, p_collapse=0.50),
            exact_perm_power_exp25(n_a=8, n_b=8, p_collapse=0.50),
        ],
        "exp26_power_curve": exp26_l1_l3_power(n_seeds=3),
        "d013_split_integrity": audit_d013_split_integrity(),
        "unified_4domain_meta": unified_4domain_meta(),
    }
    out_p = OUT_DIR / "e37_summary.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
