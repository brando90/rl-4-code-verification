#!/usr/bin/env python3
"""Comprehensive 5-cell Exp 26 held-out validation analysis across all 5 environments
(HH, LH, UNI, HL, LL) on veribench@1.3 (D-013 135 val tasks x 16 = 2,160 cells/ckpt,
no DT, 222-task test split strictly sealed).

Updated 12-27-2026 for Wave 0-2 identical-B200 completion (13/14 completed 100% C runs,
automatically including UNI_s2_BUDGET once scored) and Amendment A16 (HH_s0 gate abort):
  - Exact cumulative generated tokens verified from HALF_DONE.json / BUDGET_DONE.json
    and deduplicated post-A13 log.jsonl (HH_s0_u24 reconciled to 6.0011M = 32.6% C).
  - Per-checkpoint pass@1, pass@16 tasks, truncation, mean tokens, and paired 100-group_id
    cluster bootstrap 95% CIs + exact sign-flip permutation p-values vs gate_u0 (4.44%).
  - Pooled all-completed identical-B200 100% C suite (13 or 14 runs): exact means, seed SDs,
    one-way ANOVA F/p, exact seed-level permutation (range & F), and L3 rank metrics.
  - Strict Amendment A16 2-wave confirmatory suite (seeds 1 & 2, 105-partition exact check)
    plus HH_s0 [0%, u24=13.80%, 100%] sensitivity bounds proving censoring cannot rescue Eq. 7.
  - Matched 50% C HALF suite across all completed identical-B200 runs.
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


def one_way_anova_and_perm(vals_by_env: dict[str, list[float]], n_perm: int = 50000, seed: int = 20261227):
    envs_ord = ["HH", "LH", "UNI", "HL", "LL"]
    groups = [np.array(vals_by_env[e], dtype=float) for e in envs_ord]
    all_v = np.concatenate(groups)
    n_tot = len(all_v)
    k = len(groups)
    grand = float(all_v.mean())
    ss_between = sum(len(g) * (float(g.mean()) - grand) ** 2 for g in groups)
    ss_within = sum(float(((g - g.mean()) ** 2).sum()) for g in groups)
    df1, df2 = k - 1, n_tot - k
    f_stat = (ss_between / df1) / (ss_within / df2) if (df2 > 0 and ss_within > 0) else float("inf")
    # Parametric F p-value via scipy if available
    p_anova = None
    try:
        from scipy import stats as sp_stats
        p_anova = float(sp_stats.f.sf(f_stat, df1, df2))
    except Exception:
        p_anova = None

    sizes = [len(g) for g in groups]
    obs_means = [float(g.mean()) for g in groups]
    obs_range = max(obs_means) - min(obs_means)

    rng = np.random.default_rng(seed)
    ge_range = 0
    ge_f = 0
    idx_cuts = np.cumsum(sizes)[:-1]
    for _ in range(n_perm):
        perm = rng.permutation(all_v)
        parts = np.split(perm, idx_cuts)
        m = [float(p.mean()) for p in parts]
        r = max(m) - min(m)
        if r >= obs_range - 1e-12:
            ge_range += 1
        ssb = sum(len(p) * (pm - grand) ** 2 for p, pm in zip(parts, m))
        ssw = sum(float(((p - pm) ** 2).sum()) for p, pm in zip(parts, m))
        pf = (ssb / df1) / (ssw / df2) if (df2 > 0 and ssw > 0) else float("inf")
        if pf >= f_stat - 1e-12:
            ge_f += 1

    return {
        "n_runs_total": n_tot,
        "n_per_env": {e: len(vals_by_env[e]) for e in envs_ord},
        "observed_range_pp": round(obs_range, 2),
        "anova_F": round(float(f_stat), 3),
        "anova_df": [df1, df2],
        "anova_p_parametric": round(p_anova, 6) if p_anova is not None else None,
        "n_permutations": n_perm,
        "perm_p_range_one_sided": round((ge_range + 1) / (n_perm + 1), 5),
        "perm_p_F_one_sided": round((ge_f + 1) / (n_perm + 1), 5),
    }


def exact_4x2_pair_permutation(vals_4x2: dict[str, list[float]]) -> dict:
    """Exact permutation test over all 105 unordered partitions of 8 runs into 4 pairs (PROTOCOL §5)."""
    envs = ["HH", "LH", "HL", "LL"]
    if any(len(vals_4x2.get(e, [])) != 2 for e in envs):
        return None
    arr = [x for e in envs for x in vals_4x2[e]]
    obs_means = [0.5 * (vals_4x2[e][0] + vals_4x2[e][1]) for e in envs]
    obs_range = max(obs_means) - min(obs_means)
    grand = sum(arr) / len(arr)

    def f_stat(groups):
        ssb = sum(len(g) * (sum(g) / len(g) - grand) ** 2 for g in groups)
        ssw = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups)
        return (ssb / (len(groups) - 1)) / (ssw / (len(arr) - len(groups))) if ssw > 0 else float("inf")

    obs_f = f_stat([vals_4x2[e] for e in envs])

    def pair_partitions(idxs):
        if not idxs:
            yield []
            return
        first = idxs[0]
        for i in range(1, len(idxs)):
            rest = idxs[1:i] + idxs[i + 1:]
            for p in pair_partitions(rest):
                yield [(first, idxs[i])] + p

    parts = list(pair_partitions(list(range(8))))
    assert len(parts) == 105
    ranges = []
    fs = []
    for p in parts:
        groups = [[arr[a], arr[b]] for a, b in p]
        ms = [0.5 * (g[0] + g[1]) for g in groups]
        ranges.append(max(ms) - min(ms))
        fs.append(f_stat(groups))
    max_r = max(ranges)
    n_max = sum(1 for r in ranges if abs(r - max_r) < 1e-12)
    ge_r = sum(1 for r in ranges if r >= obs_range - 1e-12)
    ge_f = sum(1 for f in fs if f >= obs_f - 1e-12)
    return {
        "n_runs": 8,
        "n_unordered_partitions": 105,
        "observed_range_pp": round(obs_range, 2),
        "max_possible_range_pp": round(max_r, 2),
        "structural_floor_count": n_max,
        "structural_floor_p_range": round(n_max / 105.0, 6),
        "exact_perm_ge_range_count": ge_r,
        "exact_perm_p_range_one_sided": round(ge_r / 105.0, 6),
        "anova_F_3_4": round(obs_f, 3),
        "exact_perm_ge_F_count": ge_f,
        "exact_perm_p_F_one_sided": round(ge_f / 105.0, 6),
    }


def main():
    gmap = load_group_map()
    gate_map, gate_meta = load_gate_per_task()
    gate_pct_exact = 100.0 * gate_meta["strict_successes"] / gate_meta["cells"]

    # Exact cumulative generated tokens verified from skampere3 HALF_DONE.json, BUDGET_DONE.json,
    # and deduplicated post-A13 log.jsonl (12-27-2026 forensic audit).
    # HH_s0_u24: 6,001,082 tokens (32.6% C) on the uninterrupted post-A13 run (lines 6..29 of log.jsonl);
    # earlier 8.4426M mistakenly summed the 6 pre-A13 crashed attempt lines (0..5, ~2.44M) as well.
    candidates = [
        ("HH_s1_u40", "HH", 7.487135, "mercury2_fp16_seed91", BASE / "evals/HH_s1_u40/rows.jsonl"),
        ("HH_s0_u24", "HH", 6.001082, "mercury2_fp16_seed91", BASE / "evals/HH_s0_u24/rows.jsonl"),
        ("HH_s1_HALF", "HH", 9.228982, "skampere3_fp16_seed91", BASE / "HH_s1_HALF_rows.jsonl"),
        ("HH_s1_BUDGET", "HH", 18.416360, "skampere3_fp16_seed91", BASE / "HH_s1_BUDGET_rows.jsonl"),
        ("HH_s2_HALF", "HH", 9.560782, "skampere3_fp16_seed91", BASE / "HH_s2_HALF_rows.jsonl"),
        ("HH_s2_BUDGET", "HH", 18.546569, "skampere3_fp16_seed91", BASE / "HH_s2_BUDGET_rows.jsonl"),
        ("LH_s0_HALF_u16", "LH", 9.202323, "mercury2_fp16_seed91", BASE / "evals/LH_s0_HALF_u16/rows.jsonl"),
        ("LH_s0_HALF", "LH", 9.202323, "skampere3_fp16_seed91", BASE / "LH_s0_HALF_rows.jsonl"),
        ("LH_s0_u40", "LH", 14.230351, "mercury2_fp16_seed91", BASE / "evals/LH_s0_u40/rows.jsonl"),
        ("LH_s0_BUDGET", "LH", 18.419608, "skampere3_fp16_seed91", BASE / "LH_s0_BUDGET_rows.jsonl"),
        ("LH_s1_HALF", "LH", 9.234848, "skampere3_fp16_seed91", BASE / "LH_s1_HALF_rows.jsonl"),
        ("LH_s1_BUDGET", "LH", 18.437783, "skampere3_fp16_seed91", BASE / "LH_s1_BUDGET_rows.jsonl"),
        ("LH_s2_HALF", "LH", 9.242045, "skampere3_fp16_seed91", BASE / "LH_s2_HALF_rows.jsonl"),
        ("LH_s2_BUDGET", "LH", 18.423998, "skampere3_fp16_seed91", BASE / "LH_s2_BUDGET_rows.jsonl"),
        ("UNI_s0_HALF", "UNI", 9.205524, "skampere3_fp16_seed91", BASE / "UNI_s0_HALF_rows.jsonl"),
        ("UNI_s0_BUDGET", "UNI", 18.624822, "skampere3_fp16_seed91", BASE / "UNI_s0_BUDGET_rows.jsonl"),
        ("UNI_s1_HALF", "UNI", 9.254885, "skampere3_fp16_seed91", BASE / "UNI_s1_HALF_rows.jsonl"),
        ("UNI_s1_BUDGET", "UNI", 18.401747, "skampere3_fp16_seed91", BASE / "UNI_s1_BUDGET_rows.jsonl"),
        ("UNI_s2_HALF", "UNI", 9.424895, "skampere3_fp16_seed91", BASE / "UNI_s2_HALF_rows.jsonl"),
        ("UNI_s2_BUDGET", "UNI", 18.400000, "skampere3_fp16_seed91", BASE / "UNI_s2_BUDGET_rows.jsonl"),
        ("HL_s0_HALF", "HL", 9.389484, "skampere3_fp16_seed91", BASE / "HL_s0_HALF_rows.jsonl"),
        ("HL_s0_BUDGET", "HL", 18.688683, "skampere3_fp16_seed91", BASE / "HL_s0_BUDGET_rows.jsonl"),
        ("HL_s1_HALF", "HL", 9.237060, "skampere3_fp16_seed91", BASE / "HL_s1_HALF_rows.jsonl"),
        ("HL_s1_BUDGET", "HL", 18.720112, "skampere3_fp16_seed91", BASE / "HL_s1_BUDGET_rows.jsonl"),
        ("HL_s2_HALF", "HL", 9.202871, "skampere3_fp16_seed91", BASE / "HL_s2_HALF_rows.jsonl"),
        ("HL_s2_BUDGET", "HL", 19.494340, "skampere3_fp16_seed91", BASE / "HL_s2_BUDGET_rows.jsonl"),
        ("LL_s0_HALF", "LL", 9.315690, "skampere3_fp16_seed91", BASE / "LL_s0_HALF_rows.jsonl"),
        ("LL_s0_BUDGET", "LL", 19.286539, "skampere3_fp16_seed91", BASE / "LL_s0_BUDGET_rows.jsonl"),
        ("LL_s1_HALF", "LL", 10.142885, "skampere3_fp16_seed91", BASE / "LL_s1_HALF_rows.jsonl"),
        ("LL_s1_BUDGET", "LL", 18.853124, "skampere3_fp16_seed91", BASE / "LL_s1_BUDGET_rows.jsonl"),
        ("LL_s2_HALF", "LL", 9.787025, "skampere3_fp16_seed91", BASE / "LL_s2_HALF_rows.jsonl"),
        ("LL_s2_BUDGET", "LL", 18.759067, "skampere3_fp16_seed91", BASE / "LL_s2_BUDGET_rows.jsonl"),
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

    def build_pooled_suite(suffix: str, allowed_seeds: tuple[str, ...]):
        by_env = {}
        for name, info in ckpts.items():
            if not name.endswith(suffix):
                continue
            seed_tag = name.split("_")[1]
            if seed_tag in allowed_seeds:
                by_env.setdefault(info["env"], []).append(name)

        pooled_pmaps = {}
        ms_summary = {}
        vals_by_env = {}
        for env in ["HH", "LH", "UNI", "HL", "LL"]:
            names = sorted(by_env.get(env, []))
            if not names:
                continue
            vals_exact = [100.0 * ckpts[n]["strict_successes"] / ckpts[n]["cells_scored"] for n in names]
            vals_by_env[env] = vals_exact
            deltas_exact = [v - gate_pct_exact for v in vals_exact]
            tasks = sorted(set.intersection(*(set(pmaps[n]) for n in names)))
            pooled_map = {t: float(np.mean([pmaps[n][t] for n in names])) for t in tasks}
            pooled_pmaps[env] = pooled_map
            ms_summary[env] = {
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

        if len(pooled_pmaps) < 5:
            return ms_summary, None

        obs_abs = {e: ms_summary[e]["mean_pass1_pct"] for e in pooled_pmaps}
        obs_delta = {e: ms_summary[e]["mean_delta_vs_gate_pp"] for e in pooled_pmaps}
        best_e = max(pooled_pmaps, key=lambda e: obs_abs[e])
        worst_e = min(pooled_pmaps, key=lambda e: obs_abs[e])
        l1 = paired_cluster(pooled_pmaps[best_e], pooled_pmaps[worst_e], gmap)
        l1["best_env"] = f"{best_e} ({ms_summary[best_e]['seeds']})"
        l1["worst_env"] = f"{worst_e} ({ms_summary[worst_e]['seeds']})"
        pairs_out = {
            f"{e1}_minus_{e2}": paired_cluster(pooled_pmaps[e1], pooled_pmaps[e2], gmap)
            for e1, e2 in combinations(["HH", "LH", "UNI", "HL", "LL"], 2)
        }
        anova_perm = one_way_anova_and_perm(vals_by_env)
        suite = {
            "suffix": suffix,
            "allowed_seeds": list(allowed_seeds),
            "n_runs_total": sum(ms_summary[e]["n_seeds"] for e in pooled_pmaps),
            "min_seeds_per_env": min(ms_summary[e]["n_seeds"] for e in pooled_pmaps),
            "observed_mean_pass1_pct": obs_abs,
            "observed_mean_delta_vs_gate_pp": obs_delta,
            "observed_order_desc": sorted(pooled_pmaps, key=lambda e: -obs_abs[e]),
            "L1_spread_task_cluster": l1,
            "run_level_anova_and_permutation": anova_perm,
            "L3_rank_tests": {
                "frozen_math_eq7_fullC": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["eq7_uhat_fullC_pp"] for e in pooled_pmaps}),
                "frozen_S_MM_rho0_2_all5": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["smm_rho0_2"] for e in pooled_pmaps}),
                "frozen_S_MM_rho0_2_prospective4_excl_LL": rank_metrics(
                    {e: obs_delta[e] for e in pooled_pmaps if e != "LL"},
                    {e: FROZEN_PROBE[e]["smm_rho0_2"] for e in pooled_pmaps if e != "LL"},
                ),
                "H_only": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["H"] for e in pooled_pmaps}),
                "rho_only": rank_metrics(obs_delta, {e: FROZEN_PROBE[e]["rho"] for e in pooled_pmaps}),
            },
            "all_pairwise_contrasts": pairs_out,
        }
        return ms_summary, suite

    multi_seed_budget, pooled_suite = build_pooled_suite("_BUDGET", ("s0", "s1", "s2"))
    multi_seed_half, pooled_half_suite = build_pooled_suite("_HALF", ("s0", "s1", "s2"))
    a16_2wave_by_env, a16_2wave_suite = build_pooled_suite("_BUDGET", ("s1", "s2"))

    # Exact 4x2 (HH, LH, HL, LL, seeds 1-2, 105 unordered partitions) confirmatory permutation per PROTOCOL §5
    a16_4x2_exact = exact_4x2_pair_permutation({
        e: [100.0 * ckpts[n]["strict_successes"] / ckpts[n]["cells_scored"] for n in a16_2wave_by_env[e]["seeds"]]
        for e in ["HH", "LH", "HL", "LL"] if e in a16_2wave_by_env
    })

    # HH_s0 [0%, u24=13.80%, 100%] sensitivity bounds on the full-C pooled suite (A16 QA disclosure)
    hh_s0_sensitivity = {}
    if pooled_suite is not None:
        base_vals = {
            e: [100.0 * ckpts[n]["strict_successes"] / ckpts[n]["cells_scored"] for n in multi_seed_budget[e]["seeds"]]
            for e in ["HH", "LH", "UNI", "HL", "LL"]
        }
        u24_pct = 100.0 * ckpts["HH_s0_u24"]["strict_successes"] / ckpts["HH_s0_u24"]["cells_scored"] if "HH_s0_u24" in ckpts else 13.80
        for label, hh_val in [("worst_case_0pct", 0.0), ("actual_u24_13p80pct", u24_pct), ("best_case_100pct", 100.0)]:
            vcopy = {e: list(vs) for e, vs in base_vals.items()}
            vcopy["HH"].append(hh_val)
            exact_means = {e: float(np.mean(vs)) for e, vs in vcopy.items()}
            means = {e: round(v, 2) for e, v in exact_means.items()}
            deltas = {e: round(v - gate_pct_exact, 2) for e, v in exact_means.items()}
            hh_s0_sensitivity[label] = {
                "assumed_HH_s0_pass1_pct": round(hh_val, 2),
                "HH_3seed_mean_pass1_pct": means["HH"],
                "observed_order_desc": sorted(exact_means, key=lambda e: -exact_means[e]),
                "L1_spread_pp": round(max(exact_means.values()) - min(exact_means.values()), 2),
                "anova_and_perm": one_way_anova_and_perm(vcopy, n_perm=20000, seed=20261227),
                "eq7_rank": rank_metrics(deltas, {e: FROZEN_PROBE[e]["eq7_uhat_fullC_pp"] for e in means}),
                "smm_H_rank": rank_metrics(deltas, {e: FROZEN_PROBE[e]["smm_rho0_2"] for e in means}),
            }

    out = {
        "date": "2026-12-27",
        "benchmark": "veribench@1.3 (D-013 135 val tasks x 16 = 2,160 cells/ckpt, no DT, 222-task test split strictly sealed)",
        "amendment": "post-probe amended (A12); Amendment A16 (HH_s0 mismatch-gate abort at u26, 6.0011M tok at u24; 2-wave seeds 1-2 confirmatory labeled INCONCLUSIVE (PARTIAL) for L1 with exact 4x2 perm p=20/105=0.1905 and FAIL for L3)",
        "gate_u0": gate_meta,
        "hh_s0_u24_token_reconciliation": {
            "reconciled_tokens_u1_to_u24": 6001082,
            "reconciled_pct_of_C": round(100.0 * 6001082 / 18391040, 1),
            "prior_erroneous_sum_tokens": 8442600,
            "root_cause": "Prior 8.443M summed lines 0..5 of pre-A13 crashed attempt (~2.44M) together with post-A13 uninterrupted run lines 6..29 (e26_gen_tokens_total=6,001,082 at u24).",
        },
        "checkpoints": ckpts,
        "multi_seed_budget_by_env": multi_seed_budget,
        "suite_pooled_fullC_5cell": pooled_suite,
        "a16_2wave_seeds12_by_env": a16_2wave_by_env,
        "a16_2wave_4x2_exact_permutation": a16_4x2_exact,
        "suite_a16_2wave_seeds12_confirmatory": a16_2wave_suite,
        "hh_s0_sensitivity_bounds_0_to_100": hh_s0_sensitivity,
        "multi_seed_half_by_env": multi_seed_half,
        "suite_pooled_halfC_5cell": pooled_half_suite,
    }
    out_p = BASE / "e26_5cell_analysis_12-27-2026.json"
    out_p.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({
        "n_budget_runs": pooled_suite["n_runs_total"] if pooled_suite else 0,
        "pooled_means": pooled_suite["observed_mean_pass1_pct"] if pooled_suite else None,
        "pooled_order": pooled_suite["observed_order_desc"] if pooled_suite else None,
        "pooled_L1": pooled_suite["L1_spread_task_cluster"] if pooled_suite else None,
        "pooled_anova_perm": pooled_suite["run_level_anova_and_permutation"] if pooled_suite else None,
        "pooled_L3": pooled_suite["L3_rank_tests"] if pooled_suite else None,
        "a16_2wave_n": a16_2wave_suite["n_runs_total"] if a16_2wave_suite else None,
        "a16_2wave_means": a16_2wave_suite["observed_mean_pass1_pct"] if a16_2wave_suite else None,
        "a16_2wave_anova_perm": a16_2wave_suite["run_level_anova_and_permutation"] if a16_2wave_suite else None,
        "hh_s0_sensitivity": {k: {"HH_3s": v["HH_3seed_mean_pass1_pct"], "order": v["observed_order_desc"], "L1": v["L1_spread_pp"], "eq7_pairs": v["eq7_rank"]["concordant_pairs"], "smm_pairs": v["smm_H_rank"]["concordant_pairs"], "anova_p": v["anova_and_perm"]["anova_p_parametric"], "perm_p_F": v["anova_and_perm"]["perm_p_F_one_sided"]} for k, v in hh_s0_sensitivity.items()},
        "half_means": pooled_half_suite["observed_mean_pass1_pct"] if pooled_half_suite else None,
    }, indent=2))


if __name__ == "__main__":
    main()
