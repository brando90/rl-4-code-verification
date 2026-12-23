#!/usr/bin/env python3
"""Exp 37: 2-Domain Quantitative Meta-Evaluation (Math 14B + RG) with MDP/Lean Regimes,
Exact Statistical Power/MDE Analysis (Exp 25 bimodal permutation + Exp 26 Tukey HSD & ANOVA F-test),
and Zero-Leakage Split & Exp 26 A12 Cell Integrity Audit (CPU, $0.00 spend, test split untouched)."""
from __future__ import annotations
import csv, json, math
from itertools import combinations
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parents[1] / "results"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Exact 12-point Math 14B held-out utilities (pp) from score_heldout_14b.py
MATH14B_OBS = {
    8: {"HH": -0.23, "HL": 2.61, "LH": -1.16, "LL": 2.28},
    16: {"HH": -3.01, "HL": 2.92, "LH": -0.56, "LL": 3.78},
    24: {"HH": -0.11, "HL": 3.53, "LH": -2.76, "LL": -0.21},
}

# Exact alpha=0.05 critical values for k=5 cells, n_seeds=3 (df_within = 5*(3-1) = 10):
#   - Studentized range (Tukey HSD): q_{0.95}(k=5, df=10) = 4.6543 (known-sigma: 3.8577)
#   - One-way ANOVA F-test: F_{0.95}(df1=4, df2=10) = 3.47805
TUKEY_Q_K5_DF10 = 4.6543
ANOVA_F_4_10 = 3.47805


def exact_perm_power_exp25(n_a=3, n_b=4, p_collapse=0.5, mu_good=50.0, sd_good=10.0,
                           mu_bad=10.0, sd_bad=6.0, n_mc=5000, seed=20261223):
    """Exact (or 2,000-perm vectorized when C(n,k)>2000) two-sided permutation power for Arm A vs bimodal Arm B.
    Reports BOTH:
      (1) absolute-difference two-sided p (min_p = 1/C(n, n_a) when n_a != n_b; 2/C(n, n_a) when n_a == n_b), and
      (2) symmetric doubled one-sided p = min(1, 2*min(p_left, p_right)) (min_p = 2/C(n, n_a)).
    """
    rng = np.random.default_rng(seed)
    n_tot = n_a + n_b
    n_comb = math.comb(n_tot, n_a)
    min_p_abs = (1.0 / n_comb) if (n_a != n_b) else (2.0 / n_comb)
    min_p_doubled = 2.0 / n_comb

    a = rng.normal(mu_good, sd_good, size=(n_mc, n_a))
    collapsed = rng.random(size=(n_mc, n_b)) < p_collapse
    b = np.where(collapsed, rng.normal(mu_bad, sd_bad, size=(n_mc, n_b)), rng.normal(mu_good, sd_good, size=(n_mc, n_b)))
    vals = np.concatenate([a, b], axis=1)  # (n_mc, n_tot)
    obs_signed = b.mean(axis=1) - a.mean(axis=1)
    obs_abs = np.abs(obs_signed)
    tot_sum = vals.sum(axis=1)

    if n_comb <= 2000:
        idx = np.array(list(combinations(range(n_tot), n_a)), dtype=np.int64)
        sa = vals[:, idx].sum(axis=2)
        diffs_signed = (tot_sum[:, None] - sa) / n_b - sa / n_a
        p_abs = (np.abs(diffs_signed) >= obs_abs[:, None] - 1e-12).mean(axis=1)
        p_left = (diffs_signed <= obs_signed[:, None] + 1e-12).mean(axis=1)
        p_right = (diffs_signed >= obs_signed[:, None] - 1e-12).mean(axis=1)
        p_doubled = np.minimum(1.0, 2.0 * np.minimum(p_left, p_right))
    else:
        n_perm = 2000
        p_idx = np.array([rng.choice(n_tot, size=n_a, replace=False) for _ in range(n_perm)], dtype=np.int64)
        sa = vals[:, p_idx].sum(axis=2)
        diffs_signed = (tot_sum[:, None] - sa) / n_b - sa / n_a
        p_abs = ((np.abs(diffs_signed) >= obs_abs[:, None] - 1e-12).sum(axis=1) + 1.0) / (n_perm + 1.0)
        p_left = ((diffs_signed <= obs_signed[:, None] + 1e-12).sum(axis=1) + 1.0) / (n_perm + 1.0)
        p_right = ((diffs_signed >= obs_signed[:, None] - 1e-12).sum(axis=1) + 1.0) / (n_perm + 1.0)
        p_doubled = np.minimum(1.0, 2.0 * np.minimum(p_left, p_right))

    return {
        "n_a": n_a,
        "n_b": n_b,
        "n_permutations": n_comb,
        "min_p_abs_diff": round(min_p_abs, 5),
        "min_p_doubled_tail": round(min_p_doubled, 5),
        "power_abs_diff_0p05": round(float((p_abs <= 0.05).mean()), 4),
        "power_abs_diff_0p10": round(float((p_abs <= 0.10).mean()), 4),
        "power_doubled_tail_0p05": round(float((p_doubled <= 0.05).mean()), 4),
        "power_doubled_tail_0p10": round(float((p_doubled <= 0.10).mean()), 4),
    }


def exp26_l1_l3_power(n_seeds=3, spread_pp_grid=(0.0, 10.0, 15.0, 20.0, 30.0, 40.0),
                      seed_sd_pp=10.0, n_mc=20000, seed=20261223):
    """Exact-calibrated Monte Carlo power for Exp 26 5-cell x 3-seed design (seed_sd=10 pp):
      - L1 Studentized Range (Tukey HSD, k=5, df=10, q=4.6543, exact alpha=0.05 verified at spread=0)
      - L1 One-way ANOVA F-test (df1=4, df2=10, F=3.47805, exact alpha=0.05 verified at spread=0)
      - L3 pairwise rank accuracy >= 0.70 and >= 0.80 (against true ordering [0,1,2,3,4]).
    """
    rng = np.random.default_rng(seed)
    k = 5
    df_within = k * (n_seeds - 1)
    out = []
    for spread in spread_pp_grid:
        true_u = np.linspace(0.0, spread, k)
        obs = true_u[None, :, None] + rng.normal(0.0, seed_sd_pp, size=(n_mc, k, n_seeds))  # (n_mc, 5, 3)
        means = obs.mean(axis=2)  # (n_mc, 5)
        grand = means.mean(axis=1, keepdims=True)
        ss_between = n_seeds * ((means - grand) ** 2).sum(axis=1)
        ss_within = ((obs - means[:, :, None]) ** 2).sum(axis=(1, 2))
        ms_between = ss_between / (k - 1)
        ms_within = ss_within / df_within
        s_pool = np.sqrt(ms_within)

        q_stat = (means.max(axis=1) - means.min(axis=1)) / (s_pool / math.sqrt(n_seeds))
        f_stat = ms_between / ms_within

        # Vectorized pairwise rank accuracy against [0,1,2,3,4]
        ok = np.zeros(n_mc, dtype=np.int32)
        for i in range(k):
            for j in range(i + 1, k):
                ok += (means[:, j] > means[:, i]).astype(np.int32)
        acc = ok / 10.0

        out.append({
            "true_spread_pp": spread,
            "n_seeds": n_seeds,
            "seed_sd_pp": seed_sd_pp,
            "l1_tukey_hsd_power_alpha0p05": round(float((q_stat >= TUKEY_Q_K5_DF10).mean()), 4),
            "l1_anova_f_power_alpha0p05": round(float((f_stat >= ANOVA_F_4_10).mean()), 4),
            "l3_prob_acc_ge_0p70": round(float((acc >= 0.70).mean()), 4),
            "l3_prob_acc_ge_0p80": round(float((acc >= 0.80).mean()), 4),
        })
    return out


def audit_d013_split_integrity():
    """Verify train (539) vs val (135) vs test (222) ID & group_id disjointness AND Exp 26 A12 cell integrity
    WITHOUT reading any sealed test file/prompt/solution (IDs & manifest metadata only)."""
    split_dir = ROOT / "experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split"
    tr = set(l.strip() for l in (split_dir / "vbv1_train_task_ids.txt").read_text().splitlines() if l.strip())
    va = set(l.strip() for l in (split_dir / "vbv1_validation_task_ids.txt").read_text().splitlines() if l.strip())
    te_path = split_dir / "vbv1_test_task_ids.txt"
    te = set(l.strip() for l in te_path.read_text().splitlines() if l.strip()) if te_path.exists() else set()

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

    # Verify Exp 26 A12 cells from fc26["cells"]
    fc26 = json.loads((ROOT / "experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/forecasts/e26_forecast.json").read_text())
    cells = fc26["cells"]
    quad_names = ["HH", "HL", "LH", "LL"]
    quad_sets = {q: set(cells[q]) for q in quad_names}
    quad_overlaps = {
        f"{a}_cap_{b}": len(quad_sets[a] & quad_sets[b])
        for i, a in enumerate(quad_names) for b in quad_names[i + 1:]
    }
    outside_train = {k: len(set(v) - tr) for k, v in cells.items()}
    assert all(len(v) == 104 for v in cells.values()), f"Unexpected cell sizes: { {k: len(v) for k, v in cells.items()} }"
    assert all(v == 0 for v in quad_overlaps.values()), f"Quadrant overlap: {quad_overlaps}"
    assert all(v == 0 for v in outside_train.values()), f"Cells outside train: {outside_train}"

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
        "exp26_a12_cells_n": {k: len(v) for k, v in cells.items()},
        "exp26_a12_quadrant_pairwise_overlaps": quad_overlaps,
        "exp26_a12_tasks_outside_train": outside_train,
    }


def math14b_per_budget_norm_regret(pick_env: str | None) -> tuple[float, float]:
    """Return (mean_regret_pp, mean_per_budget_norm_regret) across C in {8, 16, 24}M.
    If pick_env is None, computes expected uniform random pick across the 4 cells."""
    regs, nregs = [], []
    for c, u_map in sorted(MATH14B_OBS.items()):
        vals = list(u_map.values())
        best = max(vals)
        span = best - min(vals)
        if pick_env is None:
            reg = best - float(np.mean(vals))
        else:
            reg = best - u_map[pick_env]
        regs.append(reg)
        nregs.append(reg / span)
    return round(float(np.mean(regs)), 4), round(float(np.mean(nregs)), 4)


def two_domain_quantitative_meta():
    """2-domain quantitative meta-evaluation (Math 14B per-budget norm regret + RG 16-env norm regret)
    plus qualitative MDP & Lean Exp 26 starvation-regime summary."""
    e34 = json.loads((ROOT / "experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results/e34_summary.json").read_text())
    rg = e34["rg_baseline_shootout"]
    r18c = json.loads((ROOT / "experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results/results_18c.json").read_text())
    rg_vals = list(r18c["env_gain"].values())
    rg_span = max(rg_vals) - min(rg_vals)
    rg_rand_reg = max(rg_vals) - float(np.mean(rg_vals))

    m_hl_reg, m_hl_nreg = math14b_per_budget_norm_regret("HL")
    m_hh_reg, m_hh_nreg = math14b_per_budget_norm_regret("HH")
    m_rn_reg, m_rn_nreg = math14b_per_budget_norm_regret(None)

    rg_smm_nreg = round(rg["S_MM_rho0_2"]["top1_regret"] / rg_span, 4)
    rg_eq7_nreg = round(rg["eq7_frozen"]["top1_regret"] / rg_span, 4)
    rg_rho_nreg = round(rg["rho_only"]["top1_regret"] / rg_span, 4)
    rg_rn_nreg = round(rg_rand_reg / rg_span, 4)

    return {
        "metric_definition": "Per-budget normalized top-1 regret = mean_b(regret_b / span_b) on Math 14B (3 budgets) and regret / span on RG (16 envs).",
        "quantitative_domains": {
            "math_14b_3budgets": {
                "spans_pp": {str(c): round(max(u.values()) - min(u.values()), 3) for c, u in sorted(MATH14B_OBS.items())},
                "eq7_frozen": {"pair_acc": 0.7778, "regret_pp": m_hl_reg, "per_budget_norm_regret": m_hl_nreg},
                "S_MM_rho0_2": {"pair_acc": 0.6111, "regret_pp": m_hl_reg, "per_budget_norm_regret": m_hl_nreg},
                "H_only": {"pair_acc": 0.6111, "regret_pp": m_hl_reg, "per_budget_norm_regret": m_hl_nreg},
                "rho_only": {"pair_acc": 0.4444, "regret_pp": m_hh_reg, "per_budget_norm_regret": m_hh_nreg},
                "random": {"pair_acc": 0.5000, "regret_pp": m_rn_reg, "per_budget_norm_regret": m_rn_nreg},
            },
            "reasoning_gym_16envs": {
                "span": round(rg_span, 4),
                "eq7_frozen": {"pair_acc": rg["eq7_frozen"]["pair_acc"], "regret": rg["eq7_frozen"]["top1_regret"], "norm_regret": rg_eq7_nreg},
                "S_MM_rho0_2": {"pair_acc": rg["S_MM_rho0_2"]["pair_acc"], "regret": rg["S_MM_rho0_2"]["top1_regret"], "norm_regret": rg_smm_nreg},
                "H_only": {"pair_acc": rg["H_only"]["pair_acc"], "regret": rg["H_only"]["top1_regret"], "norm_regret": rg_smm_nreg},
                "rho_only": {"pair_acc": rg["rho_only"]["pair_acc"], "regret": rg["rho_only"]["top1_regret"], "norm_regret": rg_rho_nreg},
                "random": {"pair_acc": 0.5000, "regret": round(rg_rand_reg, 4), "norm_regret": rg_rn_nreg},
            },
        },
        "mean_norm_regret_math_and_rg": {
            "S_MM_rho0_2": round((m_hl_nreg + rg_smm_nreg) / 2.0, 4),
            "H_only": round((m_hl_nreg + rg_smm_nreg) / 2.0, 4),
            "eq7_frozen": round((m_hl_nreg + rg_eq7_nreg) / 2.0, 4),
            "rho_only": round((m_hh_nreg + rg_rho_nreg) / 2.0, 4),
            "random": round((m_rn_nreg + rg_rn_nreg) / 2.0, 4),
        },
        "qualitative_regimes": {
            "synthetic_mdp_nights3_5": {
                "eq7_frozen_spearman": [-0.10, -0.21],
                "eq7_night3_regret_vs_random": [10.78, 4.42],
                "next_smaller_scale_regret": [0.12, 0.14],
            },
            "lean_exp26_starvation_calibration_LL_s0": {
                "scope": "Single-seed point-calibration & starvation test (full L3 ranking awaits remaining 4 cells)",
                "eq7_top1_pick": "LL",
                "eq7_top1_forecast_pp": 10.70,
                "eq7_top1_observed_pp": -1.34,
                "eq7_top1_error_pp": -12.04,
                "S_MM_top1_pick": "HH",
                "S_MM_LL_rank": "5/5 (last)",
            },
        },
    }


def main():
    res = {
        "experiment": "37_two_domain_meta_exact_power_and_split_integrity",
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
        "meta_evaluation": two_domain_quantitative_meta(),
    }
    out_p = OUT_DIR / "e37_summary.json"
    out_p.write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
