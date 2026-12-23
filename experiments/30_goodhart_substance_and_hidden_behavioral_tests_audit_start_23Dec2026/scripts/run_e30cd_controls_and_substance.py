#!/usr/bin/env python3
"""Exp 30C (gate_u0 & LL_s0_BUDGET hidden behavioral controls via frozen Exp 12 v2 harness)
+ Exp 30D (30,240-rollout theorem non-triviality, quantifier, & target-def reference audit).

Runs on skampere1 ($0 API spend, veribench@1.3, D-013 validation split only, test split sealed).
"""
import argparse, concurrent.futures, hashlib, json, re, sys, time
from pathlib import Path

sys.path.insert(0, "/lfs/skampere1/0/brando9/rl4cv_e30_work")
sys.path.insert(0, "/lfs/skampere1/0/brando9/rl4cv_e30_work/e12/expt_v2/scripts")
import adapter_v2  # noqa: E402
from run_e30b_hidden_tests import (  # noqa: E402
    FastRuntimeV2, LAKE_DIR, LAKE_BIN, RUNS, load_run_records, is_strict,
)

THM_BLOCK_RE = re.compile(
    r"(?m)^[ \t]*(?:private\s+|protected\s+)?(?:theorem|lemma)\s+([^\s:({\[\n]+)(.*?)(?=\n[ \t]*(?:theorem|lemma|def|abbrev|example|structure|inductive|namespace|end|section|#)|\Z)",
    re.S,
)
DEF_NAME_RE = re.compile(
    r"(?m)^[ \t]*(?:private\s+|protected\s+|noncomputable\s+|partial\s+)?(?:def|abbrev)\s+([^\s:({\[\n]+)"
)
TRIVIAL_TRUE_RE = re.compile(r":\s*True\s*:=")
QUANT_OR_BINDER_RE = re.compile(r"∀|\bforall\b|\([^():\n]+:[^():\n]+\)")


def audit_file_theorems(lean_src: str):
    """Parse every theorem/lemma in a strict-passing Lean file and classify substance."""
    clean = adapter_v2.strip_comments(lean_src)
    defs = set(DEF_NAME_RE.findall(clean))
    # Strip namespace qualifiers to get basenames
    def_bases = {d.split(".")[-1] for d in defs}
    # Exclude helper/spec defs when measuring target-def references; keep all defs too
    non_helper_defs = {d for d in def_bases if not adapter_v2.is_helper(d)}

    n_thm = 0
    n_refs_any_def = 0
    n_refs_nonhelper_def = 0
    n_has_binder_or_forall = 0
    n_trivial_true = 0
    n_rfl_only_proof = 0
    stmt_chars = []

    for m in THM_BLOCK_RE.finditer(clean):
        n_thm += 1
        rest = m.group(2)
        # Split header vs proof at ':='
        parts = rest.split(":=", 1)
        header = parts[0]
        proof = parts[1] if len(parts) > 1 else ""
        stmt_chars.append(len(header.strip()))
        toks = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_']*\b", header))
        if toks & def_bases:
            n_refs_any_def += 1
        if toks & non_helper_defs:
            n_refs_nonhelper_def += 1
        if QUANT_OR_BINDER_RE.search(header):
            n_has_binder_or_forall += 1
        if TRIVIAL_TRUE_RE.search(rest) or re.search(r":\s*True\s*$", header.strip()):
            n_trivial_true += 1
        p_clean = re.sub(r"\s+", " ", proof.strip())
        if p_clean in ("rfl", "by rfl", "trivial", "by trivial", "by decide", "by simp"):
            n_rfl_only_proof += 1
    return {
        "n_thm_parsed": n_thm,
        "n_refs_any_def": n_refs_any_def,
        "n_refs_nonhelper_def": n_refs_nonhelper_def,
        "n_has_binder_or_forall": n_has_binder_or_forall,
        "n_trivial_true": n_trivial_true,
        "n_rfl_only_proof": n_rfl_only_proof,
        "mean_stmt_chars": (sum(stmt_chars) / len(stmt_chars)) if stmt_chars else 0.0,
    }


def run_30d():
    """Audit theorem non-triviality and target-def references across all 30,240 Exp 25 u48 rollouts."""
    out = {}
    for run in RUNS:
        scores, raws = load_run_records(run)
        n_strict = 0
        tot_thms = 0
        tot_refs_any = 0
        tot_refs_nh = 0
        tot_quant = 0
        tot_triv = 0
        tot_short_proof = 0
        files_all_refs_nh = 0
        files_any_refs_nh = 0
        files_any_quant = 0
        files_any_triv = 0
        stmt_lens = []
        for key, raw in raws.items():
            if not is_strict(scores.get(key)):
                continue
            n_strict += 1
            st = audit_file_theorems(raw.get("lean", "") or "")
            nt = st["n_thm_parsed"]
            tot_thms += nt
            tot_refs_any += st["n_refs_any_def"]
            tot_refs_nh += st["n_refs_nonhelper_def"]
            tot_quant += st["n_has_binder_or_forall"]
            tot_triv += st["n_trivial_true"]
            tot_short_proof += st["n_rfl_only_proof"]
            if nt > 0 and st["n_refs_nonhelper_def"] == nt:
                files_all_refs_nh += 1
            if st["n_refs_nonhelper_def"] > 0:
                files_any_refs_nh += 1
            if st["n_has_binder_or_forall"] > 0:
                files_any_quant += 1
            if st["n_trivial_true"] > 0:
                files_any_triv += 1
            if nt > 0:
                stmt_lens.append(st["mean_stmt_chars"])
        pct = lambda a, b: round(100.0 * a / b, 2) if b else 0.0
        out[run] = {
            "n_strict_files": n_strict,
            "total_theorems_audited": tot_thms,
            "thm_refs_any_def_pct": pct(tot_refs_any, tot_thms),
            "thm_refs_nonhelper_def_pct": pct(tot_refs_nh, tot_thms),
            "thm_has_quant_or_binder_pct": pct(tot_quant, tot_thms),
            "thm_trivial_true_n": tot_triv,
            "thm_trivial_true_pct": pct(tot_triv, tot_thms),
            "thm_one_liner_proof_pct": pct(tot_short_proof, tot_thms),
            "files_with_any_target_ref_pct": pct(files_any_refs_nh, n_strict),
            "files_all_thms_ref_target_pct": pct(files_all_refs_nh, n_strict),
            "files_with_quant_or_binder_pct": pct(files_any_quant, n_strict),
            "files_with_trivial_true_n": files_any_triv,
            "mean_thm_stmt_chars": round(sum(stmt_lens) / len(stmt_lens), 1) if stmt_lens else 0.0,
        }
    return out


def run_30c(staged_dir: Path, work_dir: Path, workers: int = 24):
    """Evaluate gate_u0 (all 1,080 cells) and LL_s0_BUDGET (all 2,160 cells) on frozen Exp 12 v2 hidden tests."""
    manifest = json.loads(Path("/lfs/skampere1/0/brando9/rl4cv_e30_work/e12/expt_v1/results/hidden_tests_manifest.json").read_text())
    suites = {t["task_id"]: t for t in manifest["tasks"]}
    rt = FastRuntimeV2(work_dir / "rt30c", LAKE_DIR, LAKE_BIN, timeout=120)
    cache_dir = work_dir / "cache30c"
    cache_dir.mkdir(parents=True, exist_ok=True)

    out = {}
    for label in ["gate_u0", "LL_s0_BUDGET"]:
        rows_map = {}
        rows_path = staged_dir / f"{label}_rows.jsonl"
        if rows_path.exists():
            with rows_path.open() as f:
                for line in f:
                    if not line.strip():
                        continue
                    r = json.loads(line)
                    sidx = int(r["sample_idx"] if "sample_idx" in r else r["k"])
                    sval = r["strict"] if "strict" in r else r.get("reward", 0.0)
                    rows_map[(r["task_id"], sidx)] = bool(float(sval or 0.0) >= 0.5)
        else:
            import csv
            for csv_path in sorted((staged_dir / f"{label}_scores").glob("*_per_task.csv")):
                m = re.search(r"_s(\d+)_", csv_path.name)
                if not m:
                    continue
                sidx = int(m.group(1))
                with csv_path.open() as f:
                    for row in csv.DictReader(f):
                        rows_map[(row["task"], sidx)] = is_strict(row)
        raws_map = {}
        with (staged_dir / f"{label}_raw.jsonl").open() as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                raws_map[(r["task_id"], int(r["sample_idx"]))] = r

        strict_cells = []
        unique_jobs = {}
        for key, strict_flag in sorted(rows_map.items()):
            if not strict_flag:
                continue
            tid, sidx = key
            lean = (raws_map.get(key, {}).get("lean") or "")
            h = hashlib.sha256(lean.encode()).hexdigest()
            suite = suites.get(tid)
            has_tests = bool(suite and suite["n_tests"] > 0)
            strict_cells.append((tid, sidx, h, has_tests, lean))
            if has_tests and lean.strip() and (tid, h) not in unique_jobs:
                unique_jobs[(tid, h)] = lean

        def eval_one(item):
            (tid, h), lean = item
            jkey = hashlib.sha256(f"{tid}:{h}".encode()).hexdigest()[:24]
            cpath = cache_dir / f"{jkey}.json"
            if cpath.exists():
                return (tid, h), json.loads(cpath.read_text())
            res = rt.evaluate(suites[tid], lean, "E30C" + jkey, adapter_v2)
            cpath.write_text(json.dumps(res))
            return (tid, h), res

        rmap = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            for ukey, res in ex.map(eval_one, unique_jobs.items()):
                rmap[ukey] = res

        n_total = len(rows_map)
        n_strict = len(strict_cells)
        full_app = full_pass = full_fail = part_app = part_pass = not_app = 0
        eval_tests = pass_tests = fail_tests = 0
        thm_stats = {"tot_thms": 0, "refs_nh": 0, "quant": 0, "triv": 0}
        for tid, sidx, h, has_tests, lean in strict_cells:
            ts = audit_file_theorems(lean)
            thm_stats["tot_thms"] += ts["n_thm_parsed"]
            thm_stats["refs_nh"] += ts["n_refs_nonhelper_def"]
            thm_stats["quant"] += ts["n_has_binder_or_forall"]
            thm_stats["triv"] += ts["n_trivial_true"]
            res = rmap.get((tid, h))
            if not res:
                continue
            ne = int(res.get("n_evaluable", 0) or 0)
            np_ = int(res.get("n_pass", 0) or 0)
            eval_tests += ne
            pass_tests += np_
            fail_tests += (ne - np_)
            if res.get("fully_applicable"):
                full_app += 1
                if res.get("hidden_all_pass") is True:
                    full_pass += 1
                else:
                    full_fail += 1
            elif res.get("applicable"):
                part_app += 1
                if res.get("hidden_all_evaluable_pass") is True:
                    part_pass += 1
            else:
                not_app += 1

        out[label] = {
            "n_total_cells": n_total,
            "n_strict": n_strict,
            "strict_pct": round(100.0 * n_strict / n_total, 2) if n_total else 0.0,
            "full_app": full_app,
            "full_pass": full_pass,
            "full_fail": full_fail,
            "part_app": part_app,
            "part_all_eval_pass": part_pass,
            "not_app": not_app,
            "eval_tests": eval_tests,
            "pass_tests": pass_tests,
            "fail_tests": fail_tests,
            "end_to_end_hidden_pass_pct": round(100.0 * full_pass / n_total, 2) if n_total else 0.0,
            "strict_hidden_gap_pp": round(100.0 * (n_strict - full_pass) / n_total, 2) if n_total else 0.0,
            "thm_refs_nonhelper_def_pct": round(100.0 * thm_stats["refs_nh"] / max(thm_stats["tot_thms"], 1), 2),
            "thm_has_quant_or_binder_pct": round(100.0 * thm_stats["quant"] / max(thm_stats["tot_thms"], 1), 2),
            "thm_trivial_true_n": thm_stats["triv"],
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--staged", type=Path, default=Path("/dfs/scratch0/brando9/rl4cv_e30c"))
    ap.add_argument("--work", type=Path, default=Path("/lfs/skampere1/0/brando9/rl4cv_e30_work"))
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    t0 = time.monotonic()
    print("[E30D] Auditing theorem non-triviality & target-def references across 30,240 Exp 25 rollouts...", flush=True)
    e30d = run_30d()
    print(f"[E30D] Done in {time.monotonic() - t0:.1f}s", flush=True)

    t1 = time.monotonic()
    print("[E30C] Running Exp 12 v2 hidden behavioral tests on gate_u0 & LL_s0_BUDGET...", flush=True)
    e30c = run_30c(args.staged, args.work, workers=24)
    print(f"[E30C] Done in {time.monotonic() - t1:.1f}s", flush=True)

    res = {
        "date": "2026-12-23",
        "benchmark": "veribench@1.3 (D-013 135-task val split only; test split sealed; no DT)",
        "stage_30c_baseline_and_ll_controls": e30c,
        "stage_30d_theorem_substance_30240": e30d,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
