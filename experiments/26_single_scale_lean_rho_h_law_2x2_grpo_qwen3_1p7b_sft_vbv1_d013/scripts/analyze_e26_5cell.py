#!/usr/bin/env python3
"""Comprehensive 5-cell Exp 26 held-out validation analysis across all 5 environments
(HH, LH, UNI, HL, LL) on veribench@1.3 (D-013 135 val tasks x 16 = 2,160 cells/ckpt,
no DT, 222-task test split strictly sealed).

Computes:
  - Per-checkpoint pass@1, pass@16 tasks, truncation, mean tokens, and paired 100-group_id
    cluster bootstrap 95% CIs + exact sign-flip permutation p-values vs gate_u0 (4.44%).
  - All C(5, 2) = 10 pairwise environment contrasts (paired 100-group_id cluster bootstrap).
  - L1 spread (max - min) with paired 100-group_id cluster bootstrap CI and p-value.
  - L3 10-pair rank accuracy, Kendall's tau, and Spearman's rho for:
      (1) Frozen Math Eq. 7 (U_hat from e26_forecast.json: LL > HL > UNI > LH > HH)
      (2) Prospectively Frozen S_MM(rho, H; rho0=2) (HH > LH > UNI > HL > LL)
      (3) H_only and rho_only ablations
    evaluated BOTH at latest available checkpoints AND at matched ~41-50% C HALF checkpoints!
"""
from __future__ import annotations
import csv, glob, json, math, sys
from itertools import combinations
from pathlib import Path
import numpy as np

BASE = Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval")
MANIFEST = BASE / "vbv1_split_manifest.csv"
GATE_SCORES = Path("/dfs/scratch0/brando9/rl4cv_e30c/gate_u0_scores")
GATE_RAW = Path("/dfs/scratch0/brando9/rl4cv_e30c/gate_u0_raw.jsonl")

# Frozen probe measurements from forecasts/e26_forecast.json (12-14-2026) and exact Eq. 7 14B math coefficients
# (paper_frozen_14b_model: N=1.7B -> x_N=0.0, C0=14.36651M, beta=[-0.006221,-0.008124,0.023489,-0.076673,0.093314])
EQ7_B0, EQ7_BC, EQ7_BRHO, EQ7_BH = -0.006221, 0.023489, -0.076673, 0.093314
EQ7_C0_M = 14.36651
EQ7_LOGRHO_MEAN, EQ7_LOGRHO_SD = 2.280467, 0.975934
EQ7_H_MEAN, EQ7_H_SD = 0.429913, 0.290342
C_BUDGET_M = 18.391040


def eq7_uhat_at_budget_pp(rho: float, H: float, C_m: float) -> float:
    s_c = C_m / (C_m + EQ7_C0_M)
    z_rho = (math.log(rho) - EQ7_LOGRHO_MEAN) / EQ7_LOGRHO_SD
    z_H = (H - EQ7_H_MEAN) / EQ7_H_SD
    u = EQ7_B0 + s_c * (EQ7_BC + EQ7_BRHO * z_rho + EQ7_BH * z_H)
    return round(100.0 * u, 4)


FROZEN_PROBE = {
    "HH":  {"H": 0.40106177330707227, "rho": 55.91383638946733},
    "LH":  {"H": 0.22208549448672876, "rho": 20.444317669219142},
    "UNI": {"H": 0.13513900448128535, "rho":  9.987378324355234},
    "HL":  {"H": 0.015991441869776288, "rho": 0.7420552881519304},
    "LL":  {"H": 0.006400016384041943, "rho": 0.1789767482643855},
}
for k, v in FROZEN_PROBE.items():
    v["eq7_uhat_fullC_pp"] = eq7_uhat_at_budget_pp(v["rho"], v["H"], C_BUDGET_M)
    v["smm_rho0_2"] = v["H"] * (v["rho"] / (v["rho"] + 2.0))


def load_group_map() -> dict[str, str]:
    with MANIFEST.open() as f:
        return {r["task_id"]: r["group_id"] for r in csv.DictReader(f)}


def load_gate_per_task() -> tuple[dict[str, float], dict]:
    sys.path.insert(0, str(BASE / "rl4cv_src"))
    from rl4cv.veribench.jobs import read_scorer_per_task, scored_response
    from rl4cv.rewards import reward_kernel_binary

    raw_by = {}
    for line in GATE_RAW.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        raw_by[(r["task_id"], int(r["sample_idx"]))] = r
    per_task = {}
    tot = strict = 0
    for k in range(8):
        csvs = glob.glob(str(GATE_SCORES / f"eval_gate_u0_s{k}" / "*_per_task.csv"))
        if not csvs:
            csvs = glob.glob(str(GATE_SCORES / f"*_s{k}_*_per_task.csv"))
        per = read_scorer_per_task(csvs[0])
        for tid, row in per.items():
            sr = scored_response(row, raw_by[(tid, k)])
            st = float(reward_kernel_binary(sr))
            per_task.setdefault(tid, []).append(st)
            tot += 1
            strict += int(round(st))
    pmap = {t: float(np.mean(v)) for t, v in per_task.items()}
    meta = {
        "cells": tot,
        "strict_successes": strict,
        "strict_pass1_pct": round(100.0 * strict / tot, 2),
        "pass_at_8_tasks": sum(1 for v in per_task.values() if any(x > 0 for x in v)),
    }
    return pmap, meta


def load_rows_summary(rows_path: Path):
    rows = [json.loads(l) for l in rows_path.read_text().splitlines() if l.strip()]
    by_t = {}
    n = len(rows)
    n_strict = 0
    n_ge3 = 0
    has_thm = False
    n_trunc = 0
    has_trunc = False
    toks = []
    for r in rows:
        st = int(round(float(r["reward"])))
        n_strict += st
        by_t.setdefault(r["task_id"], []).append(float(st))
        if "n_thm" in r:
            has_thm = True
            if st == 1 and int(r["n_thm"]) >= 3:
                n_ge3 += 1
        if "truncated" in r:
            has_trunc = True
            if r["truncated"]:
                n_trunc += 1
        if "generated_tokens" in r:
            toks.append(int(r["generated_tokens"]))
    pmap = {t: float(np.mean(v)) for t, v in by_t.items()}
    info = {
        "cells_scored": n,
        "strict_successes": n_strict,
        "strict_pass1_pct": round(100.0 * n_strict / n, 2),
        "pass_at_16_tasks": sum(1 for v in by_t.values() if any(x > 0 for x in v)),
        "mean_gen_tokens": round(float(np.mean(toks)), 1) if toks else None,
        "strict_ge3_thm_pct": round(100.0 * n_ge3 / n, 2) if has_thm else None,
        "truncation_pct": round(100.0 * n_trunc / n, 2) if has_trunc else None,
    }
    return pmap, info


def paired_cluster(map_a: dict[str, float], map_b: dict[str, float], gmap: dict[str, str],
                   n_boot=10000, n_perm=10000, seed=20261225):
    tasks = sorted(set(map_a) & set(map_b))
    by_g = {}
    for t in tasks:
        by_g.setdefault(gmap[t], []).append(t)
    groups = sorted(by_g)
    g_n = np.array([len(by_g[g]) for g in groups], dtype=float)
    g_diff = np.array([sum(map_a[t] - map_b[t] for t in by_g[g]) for g in groups], dtype=float)
    obs_pp = 100.0 * float(g_diff.sum() / g_n.sum())
    rng = np.random.default_rng(seed)
    G = len(groups)
    idx = rng.integers(0, G, size=(n_boot, G))
    b_delta = 100.0 * (g_diff[idx].sum(axis=1) / g_n[idx].sum(axis=1))
    ci = [round(float(np.percentile(b_delta, 2.5)), 2), round(float(np.percentile(b_delta, 97.5)), 2)]
    signs = rng.choice([-1.0, 1.0], size=(n_perm, G))
    p_delta = 100.0 * ((signs * g_diff[None, :]).sum(axis=1) / g_n.sum())
    pval = float(((np.abs(p_delta) >= abs(obs_pp) - 1e-12).sum() + 1) / (n_perm + 1))
    return {
        "n_tasks": len(tasks),
        "n_groups": G,
        "delta_pp": round(obs_pp, 2),
        "ci95_pp": ci,
        "perm_p_two_sided": round(pval, 5),
    }


def rank_metrics(obs_by_env: dict[str, float], pred_by_env: dict[str, float]):
    envs = sorted(obs_by_env)
    pairs = list(combinations(envs, 2))
    concordant = discordant = ties = 0
    for a, b in pairs:
        do = obs_by_env[a] - obs_by_env[b]
        dp = pred_by_env[a] - pred_by_env[b]
        if abs(do) < 1e-12 or abs(dp) < 1e-12:
            ties += 1
        elif do * dp > 0:
            concordant += 1
        else:
            discordant += 1
    n_pairs = len(pairs)
    tau = (concordant - discordant) / max(n_pairs, 1)
    # Spearman on ranks
    o_vals = np.array([obs_by_env[e] for e in envs])
    p_vals = np.array([pred_by_env[e] for e in envs])
    o_rk = np.argsort(np.argsort(o_vals)).astype(float)
    p_rk = np.argsort(np.argsort(p_vals)).astype(float)
    rho_s = float(np.corrcoef(o_rk, p_rk)[0, 1])
    pearson_r = float(np.corrcoef(o_vals, p_vals)[0, 1])
    return {
        "n_envs": len(envs),
        "n_pairs": n_pairs,
        "concordant_pairs": concordant,
        "discordant_pairs": discordant,
        "pair_accuracy_pct": round(100.0 * concordant / max(n_pairs, 1), 1),
        "kendall_tau": round(tau, 4),
        "spearman_rho": round(rho_s, 4),
        "pearson_r": round(pearson_r, 4),
    }


def main():
    gmap = load_group_map()
    gate_map, gate_meta = load_gate_per_task()

    candidates = [
        ("HH_s1_u40", "HH", 7.487135, "mercury2_fp16_seed91", BASE / "evals/HH_s1_u40/rows.jsonl"),
        ("HH_s0_u24", "HH", 8.442600, "mercury2_fp16_seed91", BASE / "evals/HH_s0_u24/rows.jsonl"),
        ("HH_s1_HALF", "HH", 9.228661, "skampere3_fp16_seed91", BASE / "HH_s1_HALF_rows.jsonl"),
        ("HH_s1_BUDGET", "HH", 18.416360, "skampere3_fp16_seed91", BASE / "HH_s1_BUDGET_rows.jsonl"),
        ("HH_s2_HALF", "HH", 9.195520, "skampere3_fp16_seed91", BASE / "HH_s2_HALF_rows.jsonl"),
        ("HH_s2_BUDGET", "HH", 18.400000, "skampere3_fp16_seed91", BASE / "HH_s2_BUDGET_rows.jsonl"),
        ("LH_s0_HALF_u16", "LH", 9.202323, "mercury2_fp16_seed91", BASE / "evals/LH_s0_HALF_u16/rows.jsonl"),
        ("LH_s0_HALF", "LH", 9.202323, "skampere3_fp16_seed91", BASE / "LH_s0_HALF_rows.jsonl"),
        ("LH_s0_u40", "LH", 14.230351, "mercury2_fp16_seed91", BASE / "evals/LH_s0_u40/rows.jsonl"),
        ("LH_s0_BUDGET", "LH", 18.419608, "skampere3_fp16_seed91", BASE / "LH_s0_BUDGET_rows.jsonl"),
        ("LH_s1_HALF", "LH", 9.200000, "skampere3_fp16_seed91", BASE / "LH_s1_HALF_rows.jsonl"),
        ("LH_s1_BUDGET", "LH", 18.437783, "skampere3_fp16_seed91", BASE / "LH_s1_BUDGET_rows.jsonl"),
        ("UNI_s0_HALF", "UNI", 9.195520, "skampere3_fp16_seed91", BASE / "UNI_s0_HALF_rows.jsonl"),
        ("UNI_s0_BUDGET", "UNI", 18.620000, "skampere3_fp16_seed91", BASE / "UNI_s0_BUDGET_rows.jsonl"),
        ("UNI_s1_HALF", "UNI", 9.195520, "skampere3_fp16_seed91", BASE / "UNI_s1_HALF_rows.jsonl"),
        ("UNI_s1_BUDGET", "UNI", 18.500000, "skampere3_fp16_seed91", BASE / "UNI_s1_BUDGET_rows.jsonl"),
        ("HL_s0_HALF", "HL", 9.195520, "skampere3_fp16_seed91", BASE / "HL_s0_HALF_rows.jsonl"),
        ("HL_s0_BUDGET", "HL", 18.690000, "skampere3_fp16_seed91", BASE / "HL_s0_BUDGET_rows.jsonl"),
        ("HL_s1_HALF", "HL", 9.195520, "skampere3_fp16_seed91", BASE / "HL_s1_HALF_rows.jsonl"),
        ("HL_s1_BUDGET", "HL", 18.690000, "skampere3_fp16_seed91", BASE / "HL_s1_BUDGET_rows.jsonl"),
        ("LL_s0_HALF", "LL", 9.195520, "skampere3_fp16_seed91", BASE / "LL_s0_HALF_rows.jsonl"),
        ("LL_s0_BUDGET", "LL", 19.290000, "skampere3_fp16_seed91", BASE / "LL_s0_BUDGET_rows.jsonl"),
        ("LL_s1_HALF", "LL", 9.200000, "skampere3_fp16_seed91", BASE / "LL_s1_HALF_rows.jsonl"),
        ("LL_s1_BUDGET", "LL", 18.853124, "skampere3_fp16_seed91", BASE / "LL_s1_BUDGET_rows.jsonl"),
    ]

    ckpts = {}
    pmaps = {}
    for name, env, c_actual_m, host_tag, path in candidates:
        if not path.exists():
            continue
        pmap, info = load_rows_summary(path)
        pmaps[name] = pmap
        uhat_matched = eq7_uhat_at_budget_pp(FROZEN_PROBE[env]["rho"], FROZEN_PROBE[env]["H"], c_actual_m)
        info.update({
            "env": env,
            "actual_C_M": round(c_actual_m, 4),
            "pct_of_C": round(100.0 * c_actual_m / C_BUDGET_M, 1),
            "eval_host": host_tag,
            "eq7_uhat_fullC_pp": FROZEN_PROBE[env]["eq7_uhat_fullC_pp"],
            "eq7_uhat_matchedC_pp": uhat_matched,
            "smm_rho0_2": round(FROZEN_PROBE[env]["smm_rho0_2"], 5),
            "vs_gate_u0": paired_cluster(pmap, gate_map, gmap),
        })
        info["eq7_error_matchedC_pp"] = round(info["vs_gate_u0"]["delta_pp"] - uhat_matched, 2)
        info["eq7_error_fullC_pp"] = round(info["vs_gate_u0"]["delta_pp"] - FROZEN_PROBE[env]["eq7_uhat_fullC_pp"], 2)
        ckpts[name] = info

    # Multi-seed pooled summary per environment at FULL 100% C BUDGET
    full_budget_by_env = {}
    for name, info in ckpts.items():
        if name.endswith("_BUDGET"):
            full_budget_by_env.setdefault(info["env"], []).append(name)

    pooled_budget_pmaps = {}
    multi_seed_budget = {}
    for env in ["HH", "LH", "UNI", "HL", "LL"]:
        names = sorted(full_budget_by_env.get(env, []))
        if not names:
            continue
        vals_exact = [100.0 * ckpts[n]["strict_successes"] / ckpts[n]["cells_scored"] for n in names]
        gate_cells = gate_meta.get("cells_scored", gate_meta.get("cells"))
        deltas_exact = [v - (100.0 * gate_meta["strict_successes"] / gate_cells) for v in vals_exact]
        # Average per-task scores across available seeds for paired cluster bootstrap vs gate
        tasks = sorted(set.intersection(*(set(pmaps[n]) for n in names)))
        pooled_map = {t: float(np.mean([pmaps[n][t] for n in names])) for t in tasks}
        pooled_budget_pmaps[env] = pooled_map
        multi_seed_budget[env] = {
            "seeds": names,
            "n_seeds": len(names),
            "per_seed_pass1_pct": {n: ckpts[n]["strict_pass1_pct"] for n in names},
            "mean_pass1_pct": round(float(np.mean(vals_exact)), 2),
            "sd_pass1_pp": round(float(np.std(vals_exact, ddof=1)), 2) if len(vals_exact) > 1 else None,
            "mean_delta_vs_gate_pp": round(float(np.mean(deltas_exact)), 2),
            "pooled_vs_gate_u0": paired_cluster(pooled_map, gate_map, gmap),
            "eq7_uhat_fullC_pp": FROZEN_PROBE[env]["eq7_uhat_fullC_pp"],
            "smm_rho0_2": round(FROZEN_PROBE[env]["smm_rho0_2"], 5),
        }

    # Primary 5-cell comparison: prefer HH_s1_BUDGET if scored, else HH_s1_u40
    latest_pick = {
        "HH": "HH_s1_BUDGET" if "HH_s1_BUDGET" in pmaps else "HH_s1_u40",
        "LH": "LH_s0_BUDGET",
        "UNI": "UNI_s0_BUDGET",
        "HL": "HL_s0_BUDGET",
        "LL": "LL_s0_BUDGET",
    }
    half_pick = {
        "HH": "HH_s1_HALF" if "HH_s1_HALF" in pmaps else "HH_s1_u40",
        "LH": "LH_s0_HALF" if "LH_s0_HALF" in pmaps else "LH_s0_HALF_u16",
        "UNI": "UNI_s0_HALF",
        "HL": "HL_s0_HALF",
        "LL": "LL_s0_HALF",
    }

    def summarize_suite(pick: dict[str, str]):
        avail = {e: c for e, c in pick.items() if c in pmaps}
        obs_delta = {e: ckpts[c]["vs_gate_u0"]["delta_pp"] for e, c in avail.items()}
        obs_abs = {e: ckpts[c]["strict_pass1_pct"] for e, c in avail.items()}
        pairs_out = {}
        for e1, e2 in combinations(["HH", "LH", "UNI", "HL", "LL"], 2):
            if e1 in avail and e2 in avail:
                pairs_out[f"{e1}_minus_{e2}"] = paired_cluster(pmaps[avail[e1]], pmaps[avail[e2]], gmap)
        best_e = max(avail, key=lambda e: obs_abs[e])
        worst_e = min(avail, key=lambda e: obs_abs[e])
        l1 = paired_cluster(pmaps[avail[best_e]], pmaps[avail[worst_e]], gmap)
        l1["best_env"] = f"{best_e} ({avail[best_e]})"
        l1["worst_env"] = f"{worst_e} ({avail[worst_e]})"
        return {
            "picked_checkpoints": avail,
            "observed_pass1_pct": obs_abs,
            "observed_delta_vs_gate_pp": obs_delta,
            "observed_order_desc": sorted(avail, key=lambda e: -obs_abs[e]),
            "L1_spread": l1,
            "L3_rank_tests": {
                "frozen_math_eq7_matchedC": rank_metrics(obs_delta, {e: ckpts[avail[e]]["eq7_uhat_matchedC_pp"] for e in avail}),
                "frozen_math_eq7_fullC": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["eq7_uhat_fullC_pp"] for e in avail}),
                "frozen_S_MM_rho0_2_all5": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["smm_rho0_2"] for e in avail}),
                "frozen_S_MM_rho0_2_prospective4_excl_LL": rank_metrics(
                    {e: obs_delta[e] for e in avail if e != "LL"},
                    {e: FROZEN_PROBE[e]["smm_rho0_2"] for e in avail if e != "LL"},
                ),
                "H_only": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["H"] for e in avail}),
                "rho_only": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["rho"] for e in avail}),
            },
            "all_pairwise_contrasts": pairs_out,
        }

    # Multi-seed pooled 100% C suite (all 5 envs if all have >=1 _BUDGET seed)
    pooled_suite = None
    if len(pooled_budget_pmaps) == 5:
        obs_abs = {e: multi_seed_budget[e]["mean_pass1_pct"] for e in pooled_budget_pmaps}
        obs_delta = {e: multi_seed_budget[e]["mean_delta_vs_gate_pp"] for e in pooled_budget_pmaps}
        best_e = max(pooled_budget_pmaps, key=lambda e: obs_abs[e])
        worst_e = min(pooled_budget_pmaps, key=lambda e: obs_abs[e])
        l1 = paired_cluster(pooled_budget_pmaps[best_e], pooled_budget_pmaps[worst_e], gmap)
        l1["best_env"] = f"{best_e} ({multi_seed_budget[best_e]['seeds']})"
        l1["worst_env"] = f"{worst_e} ({multi_seed_budget[worst_e]['seeds']})"
        pairs_out = {
            f"{e1}_minus_{e2}": paired_cluster(pooled_budget_pmaps[e1], pooled_budget_pmaps[e2], gmap)
            for e1, e2 in combinations(["HH", "LH", "UNI", "HL", "LL"], 2)
        }
        # Exact PROTOCOL.md section 5 seed-level permutation F-stat / range test when min_seeds >= 2
        min_seeds = min(multi_seed_budget[e]["n_seeds"] for e in pooled_budget_pmaps)
        seed_perm = None
        if min_seeds >= 2:
            rng = np.random.default_rng(20261226)
            envs_ord = ["HH", "LH", "UNI", "HL", "LL"]
            labels = []
            vals_all = []
            for e in envs_ord:
                for n in multi_seed_budget[e]["seeds"]:
                    labels.append(e)
                    vals_all.append(ckpts[n]["strict_pass1_pct"])
            vals_arr = np.array(vals_all)
            def range_stat(lbls):
                means = [vals_arr[[i for i, l in enumerate(lbls) if l == e]].mean() for e in envs_ord]
                return float(max(means) - min(means))
            obs_range = range_stat(labels)
            n_perm = 20000
            ge = 0
            lbl_arr = np.array(labels)
            for _ in range(n_perm):
                perm = rng.permutation(lbl_arr)
                if range_stat(perm) >= obs_range - 1e-12:
                    ge += 1
            seed_perm = {
                "min_seeds_per_env": min_seeds,
                "total_budget_runs": len(vals_all),
                "observed_range_pp": round(obs_range, 2),
                "n_permutations": n_perm,
                "seed_perm_p_one_sided": round((ge + 1) / (n_perm + 1), 5),
                "protocol_sec5_status": "CONFIRMED" if (ge + 1) / (n_perm + 1) < 0.05 else "NOT_SIGNIFICANT",
            }
        pooled_suite = {
            "n_budget_runs_total": sum(multi_seed_budget[e]["n_seeds"] for e in pooled_budget_pmaps),
            "min_seeds_per_env": min_seeds,
            "observed_mean_pass1_pct": obs_abs,
            "observed_mean_delta_vs_gate_pp": obs_delta,
            "observed_order_desc": sorted(pooled_budget_pmaps, key=lambda e: -obs_abs[e]),
            "L1_spread": l1,
            "seed_level_permutation_test": seed_perm,
            "L3_rank_tests": {
                "frozen_math_eq7_fullC": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["eq7_uhat_fullC_pp"] for e in pooled_budget_pmaps}),
                "frozen_S_MM_rho0_2_all5": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["smm_rho0_2"] for e in pooled_budget_pmaps}),
                "frozen_S_MM_rho0_2_prospective4_excl_LL": rank_metrics(
                    {e: obs_delta[e] for e in pooled_budget_pmaps if e != "LL"},
                    {e: FROZEN_PROBE[e]["smm_rho0_2"] for e in pooled_budget_pmaps if e != "LL"},
                ),
                "H_only": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["H"] for e in pooled_budget_pmaps}),
                "rho_only": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["rho"] for e in pooled_budget_pmaps}),
            },
            "all_pairwise_contrasts": pairs_out,
        }

    out = {
        "date": "2026-12-26",
        "benchmark": "veribench@1.3 (D-013 135 val tasks x 16 = 2,160 cells/ckpt, no DT, 222-task test split strictly sealed)",
        "amendment": "post-probe amended (A12)",
        "gate_u0": gate_meta,
        "checkpoints": ckpts,
        "multi_seed_budget_by_env": multi_seed_budget,
        "suite_pooled_fullC_5cell": pooled_suite,
        "suite_latest_5cell": summarize_suite(latest_pick),
        "suite_matched_half_5cell": summarize_suite(half_pick),
    }
    out_p = BASE / "e26_5cell_analysis_12-25-2026.json"
    out_p.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
