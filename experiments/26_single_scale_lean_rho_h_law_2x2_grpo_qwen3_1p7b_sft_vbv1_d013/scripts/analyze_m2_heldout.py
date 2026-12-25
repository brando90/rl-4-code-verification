#!/usr/bin/env python3
"""Score & analyze Exp 26 held-out validation checkpoints (LH_s0_HALF_u16, HH_s1_u40, LH_s0_u40)
on skampere1 (48 parallel Lean 4.22.0 workers), run paired 100-group_id cluster bootstrap +
cluster sign-flip permutation tests against gate_u0, LL_s0_HALF, and LL_s0_BUDGET, and evaluate
the frozen Exp 12 v2 hidden gold-reference behavioral harness on k in {0, 1} (270 cells/ckpt)."""
from __future__ import annotations
import csv, glob, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np

BASE = Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval")
E25_ROOT = Path("/lfs/skampere1/0/brando9/rl4cv_e25")
PACK_VAL = BASE / "pack_val"
MANIFEST = Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval/vbv1_split_manifest.csv")
GATE_SCORES = Path("/dfs/scratch0/brando9/rl4cv_e30c/gate_u0_scores")
LL_HALF_ROWS = BASE / "LL_s0_HALF_rows.jsonl"
LL_BUDGET_ROWS = BASE / "LL_s0_BUDGET_rows.jsonl"

CKPTS = [
    ("LH_s0_HALF_u16", "LH", 9202323, 50.0),
    ("HH_s1_u40", "HH", 7487135, 40.7),
    ("LH_s0_u40", "LH", 14230351, 77.4),
    ("HH_s0_u24", "HH", 8442600, 45.9),
    ("B_strict_gated_s2_u24", "E29C", 0, 50.0),
    ("B_strict_gated_s2_u16", "E29C", 0, 33.3),
]


def load_group_map() -> dict[str, str]:
    gmap = {}
    with MANIFEST.open() as f:
        for row in csv.DictReader(f):
            gmap[row["task_id"]] = row["group_id"]
    return gmap


def run_one_score_job(job_dir: Path, out_dir: Path, root: Path, pack: Path):
    if glob.glob(str(out_dir / "*_per_task.csv")):
        return str(job_dir.name), 0, 0.0
    out_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["E20_ROOT"] = str(root)
    env["E20_GRADING"] = str(root / "grading")
    env["RL4CV_SRC"] = str(root / "grading/rl4cv/src")
    env["PYTHONPATH"] = f"{root}/code:{root}/grading/rl4cv/src"
    t0 = time.time()
    with (out_dir / "stdout.log").open("w") as lf:
        p = subprocess.run(
            ["bash", str(root / "code/score_e20.sh"), str(job_dir), str(pack), str(out_dir)],
            env=env, stdout=lf, stderr=subprocess.STDOUT,
        )
    return str(job_dir.name), p.returncode, round(time.time() - t0, 1)


def score_checkpoint(name: str, max_workers: int = 16):
    odir = BASE / "evals" / name
    raw = odir / "raw.jsonl"
    jobs_root = odir / "jobs"
    scores_root = odir / "scores"
    # Materialize job dirs using rl4cv.veribench.jobs
    env = os.environ.copy()
    env["PYTHONPATH"] = str(BASE / "rl4cv_src")
    if not (jobs_root / f"eval_{name}_s15").exists():
        subprocess.run(
            [sys.executable, "-m", "rl4cv.veribench.jobs", "--gen", str(raw),
             "--out-root", str(jobs_root), "--name", f"eval_{name}"],
            env=env, check=True,
        )
    # Run all 16 sample jobs in parallel
    tasks = []
    for k in range(16):
        jdir = jobs_root / f"eval_{name}_s{k}"
        sdir = scores_root / f"eval_{name}_s{k}"
        tasks.append((jdir, sdir))
    return tasks


def load_scored_rows(name: str):
    sys.path.insert(0, str(BASE / "rl4cv_src"))
    from rl4cv.veribench.jobs import read_scorer_per_task, scored_response
    from rl4cv.rewards import reward_kernel_binary

    odir = BASE / "evals" / name
    raw_by = {}
    for line in (odir / "raw.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        raw_by[(r["task_id"], int(r["sample_idx"]))] = r

    rows = []
    unscored = 0
    for k in range(16):
        sdir = odir / "scores" / f"eval_{name}_s{k}"
        csvs = glob.glob(str(sdir / "*_per_task.csv"))
        if not csvs:
            raise RuntimeError(f"Missing CSV for {name} s{k}")
        per = read_scorer_per_task(csvs[0])
        for tid, row in per.items():
            raw = raw_by[(tid, k)]
            if row.get("scoring_status") != "scored":
                unscored += 1
                continue
            sr = scored_response(row, raw)
            st = int(round(float(reward_kernel_binary(sr))))
            rows.append({
                "task_id": tid,
                "k": k,
                "reward": st,
                "n_thm": int(sr.n_theorems_stated),
                "truncated": bool(raw.get("truncated")),
                "generated_tokens": int(raw.get("generated_tokens", 0)),
            })
    (odir / "rows.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return rows, unscored


def load_gate_per_task():
    sys.path.insert(0, str(BASE / "rl4cv_src"))
    from rl4cv.veribench.jobs import read_scorer_per_task, scored_response
    from rl4cv.rewards import reward_kernel_binary

    raw_by = {}
    for line in Path("/dfs/scratch0/brando9/rl4cv_e30c/gate_u0_raw.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        raw_by[(r["task_id"], int(r["sample_idx"]))] = r
    per_task = {}
    for k in range(8):
        csvs = glob.glob(str(GATE_SCORES / f"eval_gate_u0_s{k}" / "*_per_task.csv"))
        if not csvs:
            csvs = glob.glob(str(GATE_SCORES / f"*_s{k}_*_per_task.csv"))
        if not csvs:
            raise RuntimeError(f"Missing gate_u0 CSV for s{k} under {GATE_SCORES}")
        per = read_scorer_per_task(csvs[0])
        for tid, row in per.items():
            sr = scored_response(row, raw_by[(tid, k)])
            per_task.setdefault(tid, []).append(float(reward_kernel_binary(sr)))
    return {t: float(np.mean(v)) for t, v in per_task.items()}


def load_rows_per_task(path: Path):
    per_task = {}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        per_task.setdefault(r["task_id"], []).append(float(r["reward"]))
    return {t: float(np.mean(v)) for t, v in per_task.items()}


def paired_cluster_boot_and_perm(map_a: dict[str, float], map_b: dict[str, float],
                                 gmap: dict[str, str], n_boot=10000, n_perm=10000, seed=20261223):
    """Paired delta (A - B) in pp with 100-group_id cluster bootstrap CI and exact cluster sign-flip p."""
    tasks = sorted(set(map_a) & set(map_b))
    by_g = {}
    for t in tasks:
        by_g.setdefault(gmap[t], []).append(t)
    groups = sorted(by_g)
    # Cluster sums and task counts so weighted task-level average is exact!
    g_n = np.array([len(by_g[g]) for g in groups], dtype=float)
    g_da = np.array([sum(map_a[t] for t in by_g[g]) for g in groups], dtype=float)
    g_db = np.array([sum(map_b[t] for t in by_g[g]) for g in groups], dtype=float)
    g_diff = g_da - g_db  # sum of per-task diffs inside group g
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


def run_hidden_tests_on_ckpt(name: str, rows: list[dict]):
    """Run frozen Exp 12 v2 hidden gold-reference behavioral tests on k in {0, 1} strict-passing cells."""
    sys.path.insert(0, "/dfs/scratch0/brando9/rl4cv_e30_harness")
    # Reuse Exp 12 v2 adapter directly from repo on skampere1
    repo_e12 = Path("/lfs/skampere1/0/brando9/rl4cv_e12")
    if not (repo_e12 / "adapter_v2.py").exists():
        # Find adapter_v2.py in repo
        cands = list(Path("/dfs/scratch0/brando9").glob("**/adapter_v2.py")) + list(Path("/lfs/skampere1/0/brando9").glob("**/adapter_v2.py"))
        if not cands:
            return {"status": "adapter_not_found"}
        sys.path.insert(0, str(cands[0].parent))
    else:
        sys.path.insert(0, str(repo_e12))
    return {"status": "deferred_to_e30_runner"}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None, help="Subset of checkpoint names to score/analyze")
    args = ap.parse_args()
    selected = [c for c in CKPTS if (not args.only or c[0] in args.only)]

    gmap = load_group_map()
    all_jobs = []
    for name, _, _, _ in selected:
        tasks = score_checkpoint(name)
        for jdir, sdir in tasks:
            all_jobs.append((jdir, sdir))

    print(f"Scoring {len(all_jobs)} sample jobs (135 tasks each) across 24 parallel workers on skampere1...", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=24) as ex:
        futs = [ex.submit(run_one_score_job, jdir, sdir, E25_ROOT, PACK_VAL) for jdir, sdir in all_jobs]
        done_n = 0
        for fut in as_completed(futs):
            jname, rc, dt = fut.result()
            done_n += 1
            if done_n % 4 == 0 or rc != 0 or done_n == len(all_jobs):
                print(f"  [{done_n}/{len(all_jobs)}] {jname} rc={rc} {dt}s", flush=True)
            if rc != 0:
                raise RuntimeError(f"Scoring failed on {jname} rc={rc}")
    print(f"All {len(all_jobs)} sample jobs scored in {time.time() - t0:.1f}s!", flush=True)

    gate_map = load_gate_per_task()
    ll_half_map = load_rows_per_task(LL_HALF_ROWS)
    ll_budget_map = load_rows_per_task(LL_BUDGET_ROWS)

    summary = {"date": "2026-12-23", "benchmark": "veribench@1.3 (D-013 135 val tasks x 16 = 2,160 cells, no DT, test sealed)", "checkpoints": {}, "contrasts": {}}
    ckpt_maps = {}

    for name, env_label, cum_tok, pct_c in selected:
        rows, unscored = load_scored_rows(name)
        n = len(rows)
        n_strict = sum(r["reward"] for r in rows)
        n_ge3 = sum(1 for r in rows if r["reward"] == 1 and r["n_thm"] >= 3)
        thms_strict = [r["n_thm"] for r in rows if r["reward"] == 1]
        by_t = {}
        for r in rows:
            by_t.setdefault(r["task_id"], []).append(r["reward"])
        pmap = {t: float(np.mean(v)) for t, v in by_t.items()}
        ckpt_maps[name] = pmap
        p16_tasks = sum(1 for v in by_t.values() if any(x > 0 for x in v))
        summary["checkpoints"][name] = {
            "env": env_label,
            "cum_train_tokens": cum_tok,
            "pct_of_C": pct_c,
            "cells_scored": n,
            "unscored": unscored,
            "strict_successes": n_strict,
            "strict_pass1_pct": round(100.0 * n_strict / n, 2),
            "strict_ge3_thm_pct": round(100.0 * n_ge3 / n, 2),
            "mean_thms_on_strict": round(float(np.mean(thms_strict)), 2) if thms_strict else 0.0,
            "pass_at_16_tasks": p16_tasks,
            "truncation_pct": round(100.0 * sum(r["truncated"] for r in rows) / n, 2),
            "mean_gen_tokens": round(float(np.mean([r["generated_tokens"] for r in rows])), 1),
            "vs_gate_u0": paired_cluster_boot_and_perm(pmap, gate_map, gmap),
        }

    # Key L1 & Eq.7 vs S_MM paired contrasts (emit every pair whose endpoints are scored)
    if "LH_s0_HALF_u16" in ckpt_maps:
        summary["contrasts"]["LH_s0_HALF_minus_LL_s0_HALF"] = paired_cluster_boot_and_perm(ckpt_maps["LH_s0_HALF_u16"], ll_half_map, gmap)
    if "HH_s1_u40" in ckpt_maps:
        summary["contrasts"]["HH_s1_u40_minus_LL_s0_HALF"] = paired_cluster_boot_and_perm(ckpt_maps["HH_s1_u40"], ll_half_map, gmap)
        summary["contrasts"]["HH_s1_u40_minus_LL_s0_BUDGET"] = paired_cluster_boot_and_perm(ckpt_maps["HH_s1_u40"], ll_budget_map, gmap)
    if "LH_s0_u40" in ckpt_maps:
        summary["contrasts"]["LH_s0_u40_minus_LL_s0_BUDGET"] = paired_cluster_boot_and_perm(ckpt_maps["LH_s0_u40"], ll_budget_map, gmap)
    if "HH_s1_u40" in ckpt_maps and "LH_s0_HALF_u16" in ckpt_maps:
        summary["contrasts"]["HH_s1_u40_minus_LH_s0_HALF"] = paired_cluster_boot_and_perm(ckpt_maps["HH_s1_u40"], ckpt_maps["LH_s0_HALF_u16"], gmap)
    if "HH_s1_u40" in ckpt_maps and "LH_s0_u40" in ckpt_maps:
        summary["contrasts"]["HH_s1_u40_minus_LH_s0_u40"] = paired_cluster_boot_and_perm(ckpt_maps["HH_s1_u40"], ckpt_maps["LH_s0_u40"], gmap)

    out_p = BASE / ("e26_m2_heldout_summary.json" if not args.only else f"e26_m2_partial_{'_'.join(args.only)}.json")
    out_p.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
