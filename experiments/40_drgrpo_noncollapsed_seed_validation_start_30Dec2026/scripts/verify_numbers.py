"""Reproduce the locked experiment 40 analysis from cell receipts and verify the saved numbers."""
import argparse
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

E = Path(__file__).resolve().parents[1]
D = E / "expt_v1/results"
sys.path.insert(0, str(E.parents[1] / "src"))
from rl4cv.forecast import verify_forecast
from score_seed0 import IDS_HASH, SCORER_HASH, require, sha


def check_plan():
    path = E / "forecasts/seed0.json"
    require(verify_forecast(path), "Forecast digest mismatch")
    require(json.loads(path.read_text())["plan_sha256"] == sha(E / "PREREG.md"), "Plan changed")
    ids = next(E.parent.glob("08_*/expt_v1/results/split/vbv1_validation_task_ids.txt"))
    require(sha(ids) == IDS_HASH, "Validation list changed")
    return set(ids.read_text().splitlines())


def grid(rows, ids, n):
    seen = {}
    for r in rows:
        key = r["task_id"], int(r["k"])
        require(key[0] in ids and key[1] in range(n) and key not in seen, "Unexpected or duplicate cell")
        require(r["strict"] in ("0", "1"), "Unknown strict score")
        seen[key] = r
    require(len(seen) == n * len(ids), "Incomplete grid")
    return seen


def paired(dr, std, ids):
    totals = defaultdict(lambda: [0, 0, 0])
    for tid in sorted(ids):
        groups = {arm[tid, k]["group_id"] for arm, n in ((dr, 16), (std, 32)) for k in range(n)}
        require(len(groups) == 1 and "" not in groups, "Inconsistent task group")
        g = totals[groups.pop()]
        g[0] += sum(int(dr[tid, k]["strict"]) for k in range(16))
        g[1] += sum(int(std[tid, k]["strict"]) for k in range(32))
        g[2] += 1
    require(len(ids) == 135 and len(totals) == 100, "Incorrect grouping")
    a = np.array([totals[g] for g in sorted(totals)], dtype=np.int64)
    require(a[:, 1].sum() == 2154, "Historical rate not reproduced")
    diff = 2 * a[:, 0] - a[:, 1]
    rng = np.random.default_rng(20261230)
    extreme = 0
    for _ in range(100):
        signs = 2 * rng.integers(0, 2, size=(1000, len(a))) - 1
        extreme += int((np.abs(signs @ diff) >= abs(diff.sum())).sum())
    p = (extreme + 1) / 100001
    draws = np.random.default_rng(20261231).integers(0, len(a), size=(20000, len(a)))
    b = a[draws].sum(axis=1)
    # All three intervals use identical group draws and task weighting.
    def rates(x):
        return np.array([2*x[:, 0], x[:, 1], 2*x[:, 0]-x[:, 1]]) * 100 / (32 * x[:, 2])
    point = rates(a.sum(axis=0, keepdims=True))[:, 0]
    ci = np.percentile(rates(b), [2.5, 97.5], axis=1).T
    out = {key: {"estimate": float(val), "ci95": bounds.tolist()}
           for key, val, bounds in zip(("dr_pct", "standard_pct", "delta_pp"), point, ci)}
    return {**out, "dr_success": int(a[:, 0].sum()), "standard_success": int(a[:, 1].sum()),
            "groups": len(a), "tasks": len(ids), "extreme": extreme, "p_two_sided": p,
            "strict_improvement": bool(point[2] > 0 and ci[2, 0] > 0 and p < .05)}


def diagnostic(audit, dr):
    stats = Counter()
    files = {}
    for key, r in audit.items():
        require(dr[key]["strict"] == r["strict"], "Audit mismatch")
        if r["strict"] == "0":
            require(r["status"] == "not_strict", "Unexpected audit score")
            continue
        stats["strict"] += 1
        n, passed = int(r["n_eval"]), int(r["n_pass"])
        full, hp = int(r["full"]), int(r["hidden_pass"])
        require(0 <= passed <= n and hp in (0, 1) and full in (0, 1), "Invalid hidden result")
        require(hp == int(full and n > 0 and passed == n), "Hidden result inconsistent")
        stats.update(tests=n, tests_passed=passed, full=full, hidden_pass=hp)
        rc = tuple(r[k] for k in ("b0_rc", "m1_nothm_rc", "m1_target_rc"))
        sensitive = rc == ("0", "0", "1")
        evaluable = sensitive or rc == ("0", "0", "0")
        require(sensitive == (r["status"] == "TARGET_COUPLED"), "Inconsistent erasure result")
        stats.update(sensitive=int(sensitive), evaluable=int(evaluable))
        fid = r["source_id"]
        record = (key[0], n, passed, full, hp, rc)
        require(len(fid) == 64 and files.setdefault(fid, record) == record, "Duplicate disagrees")
        if sensitive and hp:
            stats["joint"] += 1
        elif n == passed and (not evaluable or sensitive) and (not full or hp):
            stats["unknown"] += 1
    return {**stats, "slots": len(audit), "unique_sources": len(files),
            "joint_bounds": [stats["joint"], stats["joint"] + stats["unknown"]],
            "robust_joint_gain": stats["joint"] > 132}


def analyze():
    ids = check_plan()
    def read(name, n):
        with (D / f"{name}.csv").open() as f:
            return grid(csv.DictReader(f), ids, n)
    prov = json.loads((D / "provenance.json").read_text())
    require(len(prov["shards"]) == 48 and prov["scorer"] == SCORER_HASH
            and prov["validation_ids"] == IDS_HASH, "Source mismatch")
    cutoff = json.loads((D / "cutoff.json").read_text())
    compiler = json.loads((D / "compiler.json").read_text())
    require(compiler["cells"] == 2160 and not compiler["remaining_k"], "Unfinished scoring")
    require(set(compiler["compiler"]) == set(compiler["shards"]) == {str(i) for i in range(16)},
            "Compiler evidence missing")
    for receipt in (cutoff, compiler):
        require(receipt["cells"] == 135 * len(receipt["shards"]), "Shard count mismatch")
        for k, digest in receipt["shards"].items():
            require(prov["shards"]["dr-" + k] == digest, "Archived shard changed")
    require(all(f"standard-{k}" in prov["shards"] for k in range(32)),
            "Missing comparator shard")
    dr = read("dr", 16)
    result = paired(dr, read("standard", 32), ids)
    receipts = compiler["compiler"].values()
    result["compiler_calls"] = sum(sum(row["calls"].values()) for row in receipts)
    result["compile_timeouts"] = sum(len(row["timeouts"]) for row in receipts)
    successes = [r for r in dr.values() if int(r["strict"])]
    result["truncated"] = sum(int(r["truncated"]) for r in dr.values())
    result["strict_ge3"] = sum(int(r["theorems"]) >= 3 for r in successes)
    train = json.loads((D / "training.json").read_text())
    require(train["updates"] == 48 and train["total_rollouts"] == 6144, "Incomplete training")
    result["late_strict"] = sum(b["strict_successes"] for b in train["blocks"][-2:])
    result["late_n"] = sum(b["rollouts"] for b in train["blocks"][-2:])
    old = next(E.parent.glob("29_*/results"))
    counts = [result["dr_success"]]
    for seed in (2, 3):
        name = f"B_drgrpo_s{seed}_u48"
        prev = json.loads((old / f"e26_m2_partial_{name}.json").read_text())["checkpoints"][name]
        require(prev["unscored"] == 0 and prev["cells_scored"] == len(dr), "Incompatible replicate")
        counts.append(prev["strict_successes"])
    rates = [100 * x / len(dr) for x in counts]
    result.update(counts_s0_s2_s3=counts, mean_pct=statistics.mean(rates), sample_sd_pp=statistics.stdev(rates))
    result["audit"] = diagnostic(read("audit", 2), dr)
    require(result["audit"]["unique_sources"] == json.loads((D / "audit_provenance.json").read_text())["unique"],
            "Audit source mismatch")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outcome = analyze()
    path = D / "summary.json"
    if args.write:
        with path.open("x") as f:
            json.dump(outcome, f, sort_keys=True, indent=2)
            f.write("\n")
    require(json.loads(path.read_text()) == outcome, "Saved numbers differ from raw counts")
    print(json.dumps(outcome, indent=2))
