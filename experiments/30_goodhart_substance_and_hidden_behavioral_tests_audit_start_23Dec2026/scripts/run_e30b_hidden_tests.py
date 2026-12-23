#!/usr/bin/env python3
"""Exp 30A (30,240-rollout structural/compression audit) + Exp 30B (frozen Exp 12 v2 hidden
gold-reference behavioral test evaluation on Exp 25 u48 runs) on skampere1.

Zero test-split contact: D-013 135-task validation split only.
"""
import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

RUNS = ["A_s0", "A_s1", "A_s2", "B_s0", "B_s1", "B_s2", "B_s3"]
EVAL_ROOT = Path("/lfs/skampere1/0/brando9/at3558/combined/evals")
LAKE_DIR = Path("/lfs/skampere1/0/brando9/rl4cv_e25/grading/lean_src")
LAKE_BIN = "/lfs/skampere1/0/brando9/.elan/bin/lake"

TACTIC_RE = re.compile(
    r"\b(?:simp|omega|ring|linarith|nlinarith|decide|rfl|exact|apply|intro|intros|"
    r"cases|rcases|induction|constructor|rw|rewrite|have|let|calc|aesop|grind|norm_num|omega|trivial|contradiction|split)\b"
)
DEF_RE = re.compile(r"(?m)^[ \t]*(?:private\s+|protected\s+|noncomputable\s+|partial\s+)?(?:def|abbrev|structure|inductive)\b")
THINK_RE = re.compile(r"<think>(.*?)</think>", re.S)


def load_run_records(run_name: str):
    run_dir = EVAL_ROOT / f"{run_name}_u048"
    # Load scores from all shard CSVs
    scores = {}
    scores_dir = run_dir / "scores"
    for shard_dir in sorted(scores_dir.iterdir()):
        if not shard_dir.is_dir():
            continue
        m = re.search(r"_s(\d+)$", shard_dir.name)
        if not m:
            continue
        sidx = int(m.group(1))
        for csv_path in shard_dir.glob("*_per_task.csv"):
            with csv_path.open() as f:
                for row in csv.DictReader(f):
                    scores[(row["task"], sidx)] = row
    # Load raw.jsonl
    raws = {}
    with (run_dir / "raw.jsonl").open() as f:
        for line in f:
            if not line.strip():
                continue
            d = json.loads(line)
            raws[(d["task_id"], int(d["sample_idx"]))] = d
    return scores, raws


def is_strict(row: dict) -> bool:
    if not row:
        return False
    comp = str(row.get("agent_compiles", "")).lower() == "true"
    nsorry = int(float(row.get("agent_n_sorry", 99) or 99))
    nthm = int(float(row.get("agent_n_thm", 0) or 0))
    ic_pp = float(row.get("IC_pp", 0.0) or 0.0)
    return comp and nsorry == 0 and nthm >= 1 and ic_pp >= 1.0 - 1e-9


def is_compile(row: dict) -> bool:
    return bool(row) and str(row.get("agent_compiles", "")).lower() == "true"


def run_stage_30a():
    out = {}
    for run in RUNS:
        scores, raws = load_run_records(run)
        n_total = len(raws)
        n_compile = 0
        n_strict = 0
        n_strict_0thm = 0
        n_strict_ge1 = 0
        n_strict_ge2 = 0
        n_strict_ge3 = 0
        n_strict_empty_think = 0
        n_all_empty_think = 0
        thms, exs, defs, lines, tacs, gen_toks, think_lens = [], [], [], [], [], [], []
        for key, raw in raws.items():
            comp_txt = raw.get("completion", "") or ""
            tm = THINK_RE.search(comp_txt)
            tlen = len(tm.group(1).strip()) if tm else -1
            if 0 <= tlen <= 5:
                n_all_empty_think += 1
            row = scores.get(key)
            if not row:
                continue
            if is_compile(row):
                n_compile += 1
            # Check zero-theorem compiling + no-sorry + IC_pp==1
            comp = is_compile(row)
            nsorry = int(float(row.get("agent_n_sorry", 99) or 99))
            nthm = int(float(row.get("agent_n_thm", 0) or 0))
            ic_pp = float(row.get("IC_pp", 0.0) or 0.0)
            if comp and nsorry == 0 and ic_pp >= 1.0 - 1e-9 and nthm == 0:
                n_strict_0thm += 1
            if is_strict(row):
                n_strict += 1
                if nthm >= 1:
                    n_strict_ge1 += 1
                if nthm >= 2:
                    n_strict_ge2 += 1
                if nthm >= 3:
                    n_strict_ge3 += 1
                if 0 <= tlen <= 5:
                    n_strict_empty_think += 1
                lean = raw.get("lean", "") or ""
                thms.append(nthm)
                exs.append(int(float(row.get("agent_n_ex", 0) or 0)))
                defs.append(len(DEF_RE.findall(lean)))
                lines.append(len(lean.splitlines()))
                tacs.append(len(TACTIC_RE.findall(lean)))
                gen_toks.append(int(raw.get("generated_tokens", 0) or 0))
                think_lens.append(max(tlen, 0))
        mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else 0.0
        out[run] = {
            "n_total": n_total,
            "n_compile": n_compile,
            "compile_pct": round(100.0 * n_compile / n_total, 2) if n_total else 0.0,
            "n_strict": n_strict,
            "strict_pct": round(100.0 * n_strict / n_total, 2) if n_total else 0.0,
            "strict_0thm_n": n_strict_0thm,
            "strict_ge1_pct": round(100.0 * n_strict_ge1 / n_total, 2) if n_total else 0.0,
            "strict_ge2_pct": round(100.0 * n_strict_ge2 / n_total, 2) if n_total else 0.0,
            "strict_ge3_n": n_strict_ge3,
            "strict_ge3_pct": round(100.0 * n_strict_ge3 / n_total, 2) if n_total else 0.0,
            "all_empty_think_pct": round(100.0 * n_all_empty_think / n_total, 2) if n_total else 0.0,
            "strict_empty_think_pct": round(100.0 * n_strict_empty_think / n_strict, 2) if n_strict else 0.0,
            "mean_thms_on_strict": mean(thms),
            "mean_exs_on_strict": mean(exs),
            "mean_defs_on_strict": mean(defs),
            "mean_lines_on_strict": mean(lines),
            "mean_tactics_on_strict": mean(tacs),
            "mean_gen_toks_on_strict": mean(gen_toks),
            "mean_think_chars_on_strict": mean(think_lens),
        }
    return out


class FastRuntimeV2:
    """Thin wrapper around frozen Exp 12 adapter_v2 + runtime_v2 logic using rl4cv_e25's Lean 4.22.0 Mathlib."""

    def __init__(self, root: Path, lake_dir: Path, lake_bin: str, timeout: int = 120):
        self.root = Path(root)
        (self.root / "modules").mkdir(parents=True, exist_ok=True)
        self.lake_dir = Path(lake_dir)
        self.lake_bin = lake_bin
        self.timeout = timeout

    def lean(self, path: Path, extra=()):
        start = time.monotonic()
        env = os.environ.copy()
        env["LEAN_PATH"] = str(self.root / "modules")
        cmd = ["nice", "-n", "10", self.lake_bin, "env", "lean", "-j", "1", *extra, str(path)]
        proc = subprocess.Popen(
            cmd,
            cwd=self.lake_dir,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=True,
        )
        try:
            out, _ = proc.communicate(timeout=self.timeout)
            status = "ok" if proc.returncode == 0 else "error"
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            out, _ = proc.communicate()
            status = "timeout"
        return {
            "status": status,
            "returncode": proc.returncode,
            "seconds": round(time.monotonic() - start, 3),
            "outputs": {int(i): v == "true" for i, v in re.findall(r"^E12_TEST_(\d+)=(true|false)$", out, re.M)},
        }

    def evaluate(self, suite, source: str, module: str, adapter_v2):
        mod_path = self.root / "modules" / (module + ".lean")
        mod_path.write_text(source)
        compiled = self.lean(mod_path, ("--root=" + str(self.root / "modules"), "-o", str(mod_path.with_suffix(".olean"))))
        if compiled["status"] != "ok":
            plan = adapter_v2.per_test_plan(suite["tests"], {})
            return {
                **adapter_v2.cell_outcome(suite["n_tests"], {}, plan),
                "compile_status": compiled["status"],
                "compile_sec": compiled["seconds"],
                "mapping": {},
                "all_symbols_mapped": False,
                "hidden_all_pass_bool": False,
            }
        initial, _, _ = adapter_v2.map_symbols(suite["symbols"], source)
        symbols = {token: name for test in suite["tests"] for token, name in test["symbols"].items()}
        cache = {}

        def agreement(gold, matches, tuples):
            if tuples is None:
                return {"agrees": None, "reason": "argument_extraction_unknown"}
            qualified = []
            for args in tuples:
                converted = []
                for arg in args:
                    pieces = re.split(r'("(?:\\.|[^"\\])*")', arg)
                    for i in range(0, len(pieces), 2):
                        for token in adapter_v2.IDENT.findall(pieces[i]):
                            if token in symbols and symbols[token] not in initial:
                                return {"agrees": None, "reason": "argument_symbol_unmapped"}
                        pieces[i] = adapter_v2.IDENT.sub(
                            lambda m: "_root_." + initial[symbols[m.group()]] if m.group() in symbols else m.group(),
                            pieces[i],
                        )
                    converted.append("".join(pieces))
                qualified.append(converted)
            key = hashlib.sha256(json.dumps([[d["full_name"] for d in matches], qualified]).encode()).hexdigest()[:20]
            if key in cache:
                return cache[key]
            lines = ["import Mathlib", "import " + module, "deriving instance DecidableEq for Except"]
            count = 0
            for args in qualified:
                callargs = " ".join("(" + arg + ")" for arg in args)
                for other in matches[1:]:
                    left = "_root_." + matches[0]["full_name"] + " " + callargs
                    right = "_root_." + other["full_name"] + " " + callargs
                    lines.append(f'#eval IO.println ("E12_TEST_{count}=" ++ toString (decide (({left}) = ({right}))))')
                    count += 1
            probe = self.root / (module + "_Agree_" + key + ".lean")
            probe.write_text("\n".join(lines) + "\n")
            receipt = self.lean(probe)
            probe.unlink(missing_ok=True)
            outputs = receipt["outputs"]
            agrees = all(outputs.values()) if len(outputs) == count and receipt["status"] == "ok" else None
            cache[key] = {"agrees": agrees, "n_comparisons": count, "n_decided": len(outputs)}
            return cache[key]

        mapping, diag, counts = adapter_v2.map_symbols(suite["symbols"], source, suite["tests"], agreement)
        probe = self.root / (module + "_Bridge.lean")
        if mapping:
            probe.write_text(adapter_v2.bridge(module, suite["tests"], mapping))
            evaluation = self.lean(probe)
            probe.unlink(missing_ok=True)
        else:
            evaluation = {"status": "not_applicable", "seconds": 0.0, "outputs": {}}
        plan = adapter_v2.per_test_plan(suite["tests"], mapping)
        outputs = evaluation["outputs"]
        outcome = adapter_v2.cell_outcome(suite["n_tests"], outputs, plan)
        # Clean module files immediately to keep /tmp/work tiny
        mod_path.unlink(missing_ok=True)
        mod_path.with_suffix(".olean").unlink(missing_ok=True)
        return {
            **outcome,
            "compile_status": compiled["status"],
            "compile_sec": compiled["seconds"],
            "eval_status": evaluation["status"],
            "eval_sec": evaluation.get("seconds", 0.0),
            "mapping_n": len(mapping),
            "symbols_n": len(suite["symbols"]),
            "all_symbols_mapped": len(mapping) == len(suite["symbols"]),
            "hidden_all_pass_bool": outcome["hidden_all_pass"] is True,
        }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--e12-root", type=Path, required=True)
    ap.add_argument("--work", type=Path, default=Path("/lfs/skampere1/0/brando9/rl4cv_e30_work"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--k-max", type=int, default=2, help="Evaluate sample_idx in [0, k_max) for Stage 30B")
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--timeout", type=int, default=120)
    args = ap.parse_args()

    # Import frozen Exp 12 v2 adapter
    sys.path.insert(0, str(args.e12_root / "expt_v2" / "scripts"))
    import adapter_v2  # noqa: E402

    t0 = time.monotonic()
    print("[E30A] Running full 30,240-rollout structural & compression audit...", flush=True)
    e30a = run_stage_30a()
    print(f"[E30A] Done in {time.monotonic() - t0:.1f}s", flush=True)

    # Load frozen hidden_tests_manifest.json
    manifest = json.loads((args.e12_root / "expt_v1" / "results" / "hidden_tests_manifest.json").read_text())
    suites = {t["task_id"]: t for t in manifest["tasks"]}
    print(f"[E30B] Loaded {len(suites)} hidden test suites ({manifest['n_tests']} total hidden tests).", flush=True)

    # Collect unique (task_id, lean_sha256) among compiling cells in k in [0, k_max)
    panel_cells = []
    unique_jobs = {}
    for run in RUNS:
        scores, raws = load_run_records(run)
        for (tid, sidx), raw in sorted(raws.items()):
            if sidx >= args.k_max:
                continue
            row = scores.get((tid, sidx), {})
            comp = is_compile(row)
            strict = is_strict(row)
            nthm = int(float(row.get("agent_n_thm", 0) or 0)) if row else 0
            lean = raw.get("lean", "") or ""
            h = hashlib.sha256(lean.encode()).hexdigest()
            suite = suites.get(tid)
            has_tests = bool(suite and suite["n_tests"] > 0)
            panel_cells.append({
                "run": run, "task_id": tid, "sample_idx": sidx,
                "compiles": comp, "strict": strict, "n_thm": nthm,
                "sha256": h, "has_tests": has_tests,
            })
            if comp and has_tests and lean.strip():
                ukey = (tid, h)
                if ukey not in unique_jobs:
                    unique_jobs[ukey] = lean

    print(
        f"[E30B] Panel: {len(panel_cells)} cells ({args.k_max} samples x 135 tasks x 7 runs), "
        f"unique compiling Lean jobs to evaluate: {len(unique_jobs)}",
        flush=True,
    )

    work = args.work
    work.mkdir(parents=True, exist_ok=True)
    cache_dir = work / "cache"
    cache_dir.mkdir(exist_ok=True)
    rt = FastRuntimeV2(work / "rt", LAKE_DIR, LAKE_BIN, timeout=args.timeout)

    def eval_one(item):
        (tid, h), lean = item
        jkey = hashlib.sha256(f"{tid}:{h}".encode()).hexdigest()[:24]
        cpath = cache_dir / f"{jkey}.json"
        if cpath.exists():
            return (tid, h), json.loads(cpath.read_text())
        mod = "E30Mod" + jkey
        res = rt.evaluate(suites[tid], lean, mod, adapter_v2)
        cpath.write_text(json.dumps(res))
        return (tid, h), res

    results_map = {}
    t1 = time.monotonic()
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(eval_one, it) for it in unique_jobs.items()]
        for fut in concurrent.futures.as_completed(futs):
            ukey, res = fut.result()
            results_map[ukey] = res
            done += 1
            if done % 50 == 0 or done == len(unique_jobs):
                print(
                    f"[E30B] {done}/{len(unique_jobs)} unique compiling cells evaluated "
                    f"({time.monotonic() - t1:.1f}s)",
                    flush=True,
                )

    # Aggregate per run
    e30b_runs = {}
    for run in RUNS:
        cells = [c for c in panel_cells if c["run"] == run]
        n = len(cells)
        n_with_tests = sum(1 for c in cells if c["has_tests"])
        n_comp = sum(1 for c in cells if c["compiles"])
        n_strict = sum(1 for c in cells if c["strict"])
        n_strict_app = 0
        n_strict_hid_pass = 0
        n_strict_hid_fail = 0
        n_strict_not_app = 0
        n_strict_recomp_err = 0
        n_comp_hid_pass = 0
        n_comp_app = 0
        pass_rates_strict_app = []
        # Also break down by n_thm bucket (<3 vs >=3)
        by_thm = {
            "thm_1_2": {"strict": 0, "app": 0, "hid_pass": 0},
            "thm_ge3": {"strict": 0, "app": 0, "hid_pass": 0},
        }
        for c in cells:
            res = results_map.get((c["task_id"], c["sha256"]))
            if not res:
                continue
            app = bool(res.get("applicable"))
            hpass = bool(res.get("hidden_all_pass_bool"))
            if c["compiles"]:
                if app:
                    n_comp_app += 1
                if hpass:
                    n_comp_hid_pass += 1
            if c["strict"]:
                b = "thm_ge3" if c["n_thm"] >= 3 else "thm_1_2"
                by_thm[b]["strict"] += 1
                if res.get("compile_status") != "ok":
                    n_strict_recomp_err += 1
                elif app:
                    n_strict_app += 1
                    by_thm[b]["app"] += 1
                    if res.get("hidden_pass_rate") is not None:
                        pass_rates_strict_app.append(float(res["hidden_pass_rate"]))
                    if hpass:
                        n_strict_hid_pass += 1
                        by_thm[b]["hid_pass"] += 1
                    else:
                        n_strict_hid_fail += 1
                else:
                    n_strict_not_app += 1

        strict_pct = round(100.0 * n_strict / n, 2) if n else 0.0
        hid_overall_strict_pct = round(100.0 * n_strict_hid_pass / n, 2) if n else 0.0
        hid_overall_comp_pct = round(100.0 * n_comp_hid_pass / n, 2) if n else 0.0
        e30b_runs[run] = {
            "n_cells": n,
            "n_with_hidden_tests": n_with_tests,
            "n_compile": n_comp,
            "n_strict": n_strict,
            "strict_pct": strict_pct,
            "strict_applicable_n": n_strict_app,
            "strict_not_applicable_n": n_strict_not_app,
            "strict_recompile_err_n": n_strict_recomp_err,
            "strict_applicable_rate_pct": round(100.0 * n_strict_app / n_strict, 2) if n_strict else 0.0,
            "strict_hidden_all_pass_n": n_strict_hid_pass,
            "strict_hidden_fail_n": n_strict_hid_fail,
            "p_hidden_all_pass_given_strict_and_app_pct": round(100.0 * n_strict_hid_pass / n_strict_app, 2) if n_strict_app else 0.0,
            "p_hidden_all_pass_given_strict_pct": round(100.0 * n_strict_hid_pass / n_strict, 2) if n_strict else 0.0,
            "mean_hidden_test_pass_rate_given_strict_app_pct": round(100.0 * sum(pass_rates_strict_app) / len(pass_rates_strict_app), 2) if pass_rates_strict_app else 0.0,
            "hidden_all_pass_overall_strict_pct": hid_overall_strict_pct,
            "hidden_all_pass_overall_any_compile_pct": hid_overall_comp_pct,
            "goodhart_gap_pp": round(strict_pct - hid_overall_strict_pct, 2),
            "by_theorem_bucket": by_thm,
        }

    summary = {
        "experiment": "30_goodhart_substance_and_hidden_behavioral_tests_audit",
        "date": "2026-12-23",
        "benchmark": "veribench@1.3 (D-013 135-task validation split only; test split sealed; no DT)",
        "harness": "Exp 12 v2 frozen adapter_v2 + hidden_tests_manifest.json",
        "stage_30a_30240_rollouts": e30a,
        "stage_30b_k_max": args.k_max,
        "stage_30b_unique_compiling_jobs": len(unique_jobs),
        "stage_30b_elapsed_sec": round(time.monotonic() - t1, 1),
        "stage_30b_hidden_behavioral": e30b_runs,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
