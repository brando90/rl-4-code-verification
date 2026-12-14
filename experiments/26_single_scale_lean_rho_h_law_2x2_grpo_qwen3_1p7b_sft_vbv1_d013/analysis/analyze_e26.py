"""TLDR: Exp 26 PROTOCOL v2 section 5 analysis: L1 (exact permutation test of the 2x2 spread), L3 (pairwise rank accuracy of the frozen Eq. 7 forecast, 10 and 6 pairs), correlations, regrets, cluster bootstrap CIs, verdict label.
usage: python analyze_e26.py <exp_dir> <evals_dir> [groups_csv with task_id,group_id]
"""
import csv, itertools, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

X, EV = Path(sys.argv[1]), Path(sys.argv[2])
fc = json.loads((X / "forecasts" / "e26_forecast.json").read_text())
gate = fc["gate"]["strict_successes"] / fc["gate"]["cells"]
envs, cells4 = ["HH", "HL", "LH", "LL", "UNI"], ["HH", "HL", "LH", "LL"]
U_hat = fc["paper_frozen_14b_U_hat"]
group_of = {}
if len(sys.argv) > 3 and Path(sys.argv[3]).exists():
    for r in csv.DictReader(open(sys.argv[3])):
        group_of[r["task_id"]] = r["group_id"]

def load(env, seed, h):
    p = EV / f"{env}_s{seed}_{h}" / "rows.jsonl"
    if not p.exists(): return None
    per = defaultdict(list)
    for l in open(p):
        r = json.loads(l); per[r["task_id"]].append(r["reward"])
    return {t: float(np.mean(v)) for t, v in per.items()}

def analyze(h):
    runs = {e: {s: load(e, s, h) for s in range(3)} for e in envs}
    runs = {e: {s: v for s, v in d.items() if v is not None} for e, d in runs.items()}
    K = min(len(runs[e]) for e in envs)
    complete_seeds = sorted(set.intersection(*[set(runs[e]) for e in envs])) if K else []
    if len(complete_seeds) < 1: return {"budget_point": h, "status": "no complete seed wave"}
    tasks = sorted(set.intersection(*[set(runs[e][s]) for e in envs for s in complete_seeds]))
    clusters = defaultdict(list)
    for t in tasks: clusters[group_of.get(t, t)].append(t)
    ckeys = sorted(clusters)
    run_p1 = {e: {s: float(np.mean([runs[e][s][t] for t in tasks])) for s in complete_seeds} for e in envs}
    U = {e: float(np.mean(list(run_p1[e].values()))) - gate for e in envs}
    # L1: exact permutation of run labels across the 4 x K 2x2 runs
    vals = [run_p1[e][s] for e in cells4 for s in complete_seeds]; k = len(complete_seeds)
    obs = max(U[e] for e in cells4) - min(U[e] for e in cells4)
    def spread(assign):
        m = [np.mean([vals[i] for i in g]) for g in assign]; return max(m) - min(m)
    idx = list(range(len(vals))); ge = tot = 0
    def partitions(items, k):
        if not items: yield []; return
        first = items[0]
        for comb in itertools.combinations(items[1:], k - 1):
            rest = [i for i in items[1:] if i not in comb]
            for p in partitions(rest, k): yield [(first,) + comb] + p
    for part in partitions(idx, k):  # unlabeled partitions; spread is label-invariant
        tot += 1; ge += spread(part) >= obs - 1e-12
    p_l1 = ge / tot if k > 1 else None
    l1 = ("PASS" if (p_l1 is not None and p_l1 < 0.05) else "FAIL" if (obs < 0.037 and (p_l1 is None or p_l1 >= 0.05)) else "INCONCLUSIVE")
    def pair_acc(Uv, es):
        pr = list(itertools.combinations(es, 2)); ok = 0
        for a, b in pr: ok += (U_hat[a] - U_hat[b]) * (Uv[a] - Uv[b]) > 0
        return ok / len(pr)
    acc10, acc6 = pair_acc(U, envs), pair_acc(U, cells4)
    rng = np.random.default_rng(26); B = 10000; boots10, boots6, spreads = [], [], []
    tix = {t: i for i, t in enumerate(tasks)}
    mat = {e: {s: np.array([runs[e][s][t] for t in tasks]) for s in complete_seeds} for e in envs}
    cl_idx = [np.array([tix[t] for t in clusters[c]]) for c in ckeys]
    for _ in range(B):
        pick = rng.integers(0, len(ckeys), len(ckeys)); ti = np.concatenate([cl_idx[i] for i in pick])
        Ub = {}
        for e in envs:
            ss = rng.choice(complete_seeds, len(complete_seeds), replace=True)
            Ub[e] = float(np.mean([mat[e][s][ti].mean() for s in ss])) - gate
        boots10.append(pair_acc(Ub, envs)); boots6.append(pair_acc(Ub, cells4)); spreads.append(max(Ub[e] for e in cells4) - min(Ub[e] for e in cells4))
    ci = lambda a: [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))]
    def l3(acc, b):
        c = ci(b); return "PASS" if (acc > 0.5 and c[0] > 0.5) else "FAIL" if acc <= 0.5 else "INCONCLUSIVE"
    uh, uo = np.array([U_hat[e] for e in envs]), np.array([U[e] for e in envs])
    rk = lambda a: np.argsort(np.argsort(a)).astype(float)
    pear = float(np.corrcoef(uh, uo)[0, 1]); spear = float(np.corrcoef(rk(uh), rk(uo))[0, 1])
    conc = disc = 0
    for i, j in itertools.combinations(range(5), 2):
        sgn = np.sign(uh[i] - uh[j]) * np.sign(uo[i] - uo[j]); conc += sgn > 0; disc += sgn < 0
    kend = float((conc - disc) / 10)
    best = max(U.values())
    picks = dict(fc["rule_picks"]); picks["eq7_top1"] = fc["eq7_ranking"][0]
    regret = {k2: best - U[v] for k2, v in picks.items()}; regret["random_expected"] = float(np.mean([best - U[e] for e in envs]))
    L3 = l3(acc10, boots10)
    if len(complete_seeds) < 2: verdict = "INCONCLUSIVE (PARTIAL)"
    elif l1 == "FAIL": verdict = "NOT SUPPORTED at 1.7B: environment choice does not move held-out Lean utility enough to forecast."
    elif l1 == "PASS" and L3 == "PASS": verdict = "SUPPORTED at a single scale (L1, L3); L2 cross-scale transfer UNTESTED."
    elif l1 == "PASS" and L3 == "FAIL": verdict = "REFUTED for coefficient transfer at 1.7B; L2 UNTESTED."
    else: verdict = "INCONCLUSIVE"
    if 2 <= len(complete_seeds) < 3 and "PARTIAL" not in verdict: verdict += " (PARTIAL)"
    return {"budget_point": h, "complete_seeds": complete_seeds, "n_tasks": len(tasks), "n_clusters": len(ckeys), "cluster_unit": "group_id" if group_of else "task_id",
            "gate_pass_at_1": gate, "run_pass_at_1": run_p1, "U": U, "U_hat": U_hat,
            "L1": {"spread": obs, "perm_p": p_l1, "n_partitions": tot, "bootstrap_spread_ci": ci(spreads), "label": l1},
            "L3": {"pairwise_acc_10": acc10, "ci_10": ci(boots10), "pairwise_acc_6": acc6, "ci_6": ci(boots6), "label": L3},
            "pearson": pear, "spearman": spear, "kendall_tau_b_no_ties": kend, "regret": regret, "picks": picks, "verdict": verdict}

out = {h: analyze(h) for h in ("BUDGET", "HALF")}
(X / "analysis" / "out").mkdir(parents=True, exist_ok=True)
(X / "analysis" / "out" / "results_e26.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({h: out[h].get("verdict", out[h].get("status")) for h in out}))
