#!/usr/bin/env python3
"""Experiment 39 runner: Lean 4.22.0 kernel specification-coupling & implementation-erasure audit across 29 checkpoints + 135 gold controls + 10 synthetic negative controls.

Runs on skampere1 ($0.00 API spend, D-013 135-task validation split only, 222-task test split strictly sealed).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import spec_coupling_core as core  # noqa: E402

WORK_E30 = Path("/lfs/skampere1/0/brando9/rl4cv_e30_work")
DFS_BASE = Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval")
DFS_E30C = Path("/dfs/scratch0/brando9/rl4cv_e30c")
LAKE_DIR = Path("/lfs/skampere1/0/brando9/rl4cv_e25/grading/lean_src")
LAKE_BIN = Path("/lfs/skampere1/0/brando9/.elan/bin/lake")

sys.path.insert(0, str(WORK_E30))
sys.path.insert(0, str(WORK_E30 / "e12/expt_v2/scripts"))
import adapter_v2  # noqa: E402
from run_e30b_hidden_tests import RUNS as E25_RUNS, load_run_records, is_strict  # noqa: E402


DFS_CKPTS = [
    # Exp 26: 14 completed identical-B200 100% C runs + 2 ref runs
    "HH_s1_BUDGET", "HH_s2_BUDGET",
    "LH_s0_BUDGET", "LH_s1_BUDGET", "LH_s2_BUDGET",
    "UNI_s0_BUDGET", "UNI_s1_BUDGET", "UNI_s2_BUDGET",
    "HL_s0_BUDGET", "HL_s1_BUDGET", "HL_s2_BUDGET",
    "LL_s0_BUDGET", "LL_s1_BUDGET", "LL_s2_BUDGET",
    "HH_s1_u40", "LH_s0_u40",
    # Exp 29C: 3 u48 runs + 1 token-matched u24 run
    "B_drgrpo_s2_u48", "B_drgrpo_s3_u48", "B_strict_gated_s2_u48", "B_strict_gated_s2_u24",
    # Exp 38: 1 non-halting bf16 run
    "A_bf16_s2_u48",
]

E26_ENV_MAP = {
    "HH_s1_BUDGET": "HH", "HH_s2_BUDGET": "HH",
    "LH_s0_BUDGET": "LH", "LH_s1_BUDGET": "LH", "LH_s2_BUDGET": "LH",
    "UNI_s0_BUDGET": "UNI", "UNI_s1_BUDGET": "UNI", "UNI_s2_BUDGET": "UNI",
    "HL_s0_BUDGET": "HL", "HL_s1_BUDGET": "HL", "HL_s2_BUDGET": "HL",
    "LL_s0_BUDGET": "LL", "LL_s1_BUDGET": "LL", "LL_s2_BUDGET": "LL",
}

# Frozen Exp 26 pre-RL scores (same as PROTOCOL / RESULTS_5CELL_HELDOUT_12-28-2026.md)
E26_SCORES = {
    "eq7": {"HH": -7.51, "LH": -6.31, "UNI": -4.71, "HL": 4.60, "LL": 10.70},
    "H_only": {"HH": 0.401, "LH": 0.222, "UNI": 0.135, "HL": 0.016, "LL": 0.006},
    "S_MM": {"HH": 0.3872, "LH": 0.2023, "UNI": 0.1126, "HL": 0.0043, "LL": 0.0005},
}

SYNTHETIC_NEG_CONTROLS: List[Tuple[str, str, Set[str]]] = [
    ("neg_01_rfl_same", "import Mathlib\ndef target (x : Nat) : Nat := x + 1\ntheorem t1 (x : Nat) : target x = target x := rfl\n", {"target"}),
    ("neg_02_trivial_true", "import Mathlib\ndef target (x : Nat) : Nat := x * 2\ntheorem t1 (x : Nat) : True := trivial\n", {"target"}),
    ("neg_03_imp_true", "import Mathlib\ndef target (x : Int) : Int := x - 3\ntheorem t1 (x : Int) : target x = target x → True := fun _ => trivial\n", {"target"}),
    ("neg_04_const_arith", "import Mathlib\ndef target (x : Nat) : Nat := x + 5\ntheorem t1 (n : Nat) : n + 0 = n := Nat.add_zero n\n", {"target"}),
    ("neg_05_ground_arith", "import Mathlib\ndef target (xs : List Nat) : Nat := xs.length\ntheorem t1 : (1 : Nat) + 1 = 2 := rfl\n", {"target"}),
    ("neg_06_vacuous_false", "import Mathlib\ndef target (x : Nat) : Nat := x + 1\ntheorem t1 (x : Nat) (h : False) : target x = 999 := False.elim h\n", {"target"}),
    ("neg_07_dead_helper_only", "import Mathlib\ndef helper (x : Nat) : Nat := x + 1\ndef target (x : Nat) : Nat := helper x + 10\ntheorem t1 (x : Nat) : helper x > x := by simp [helper]\n", {"target"}),
    ("neg_08_poly_id_eq", "import Mathlib\ndef target (b : Bool) : Bool := !b\ntheorem t1 (b : Bool) : (target b == target b) = true := by simp\n", {"target"}),
    ("neg_09_iff_self", "import Mathlib\ndef target (x : Int) : Bool := x > 0\ntheorem t1 (x : Int) : target x = true ↔ target x = true := Iff.rfl\n", {"target"}),
    ("neg_10_empty_list_taut", "import Mathlib\ndef target (xs : List Int) : List Int := xs.reverse\ntheorem t1 (xs : List Int) : (target xs).length = (target xs).length := rfl\n", {"target"}),
]


def compile_lean_snippet(code: str, tmp_dir: Path, tag: str, timeout: int = 60) -> Tuple[int, str]:
    """Compile a single Lean 4.22.0 snippet inside LAKE_DIR context and return (returncode, stderr_tail)."""
    fpath = tmp_dir / f"{tag}.lean"
    fpath.write_text(code, encoding="utf-8")
    try:
        proc = subprocess.run(
            [str(LAKE_BIN), "env", "lean", str(fpath)],
            cwd=str(LAKE_DIR),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        err = (proc.stderr or proc.stdout or "")[-400:]
        return proc.returncode, err
    except subprocess.TimeoutExpired:
        return 124, "TIMEOUT"
    finally:
        try:
            fpath.unlink()
        except OSError:
            pass


def resolve_target_defs(lean_src: str, suite: Optional[Dict[str, Any]]) -> Tuple[Set[str], str]:
    """Use frozen Exp 12 v2 adapter_v2 static mapping to locate gold-matched target def(s)."""
    if suite and suite.get("symbols"):
        mapping, diags, _ = adapter_v2.map_symbols(suite["symbols"], lean_src, tests=suite.get("tests", ()), agreement=None)
        if mapping:
            return set(mapping.values()), "static_adapter_v2"
        # Handle `needs_probe` deterministically via candidate reference count (matching adapter_v2 step 4)
        clean = core.strip_lean_comments(lean_src)
        defs, _, _ = adapter_v2.declarations(lean_src)
        counts = adapter_v2.reference_counts(lean_src, defs)
        chosen: Set[str] = set()
        for dg in diags:
            if dg.get("status") == "needs_probe" and dg.get("candidates"):
                cands = dg["candidates"]
                best = max(cands, key=lambda fn: tuple(counts.get(fn, [0, 0])))
                chosen.add(best)
        if chosen:
            return chosen, "adapter_v2_needs_probe_tiebreak"
    return set(), "unmapped"


def evaluate_single_file(
    lean_src: str,
    target_defs: Set[str],
    mapping_source: str,
    cache_dir: Path,
    tmp_dir: Path,
    file_key: str,
    timeout: int = 60,
) -> Dict[str, Any]:
    """Run B0 -> M1_notheorems -> M1_target -> (if decoupled) M1_all_notheorems -> M1_all with disk caching."""
    cpath = cache_dir / f"{file_key}.json"
    if cpath.exists():
        return json.loads(cpath.read_text(encoding="utf-8"))

    ast_info = core.analyze_file_ast(lean_src, primary_targets=target_defs)
    res: Dict[str, Any] = {
        "mapping_source": mapping_source,
        "target_defs": sorted(target_defs),
        "ast": ast_info,
        "status": None,
        "b0_rc": None,
        "m1_nothm_rc": None,
        "m1_target_rc": None,
        "m1_all_nothm_rc": None,
        "m1_all_rc": None,
        "erased_targets": [],
        "skipped_untyped": [],
        "skipped_mutual": [],
    }

    if not target_defs:
        res["status"] = "unmapped_or_untyped"
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    b0_src = core.build_b0_stripped(lean_src)
    m1_nothm_src, m1_nothm_meta = core.erase_defs_to_axiom(b0_src, target_defs, strip_theorems=True)
    res["erased_targets"] = m1_nothm_meta["erased"]
    res["skipped_untyped"] = m1_nothm_meta["skipped_untyped"]
    res["skipped_mutual"] = m1_nothm_meta["skipped_mutual"]

    if not m1_nothm_meta["erased"]:
        res["status"] = "unmapped_or_untyped"
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    b0_rc, b0_err = compile_lean_snippet(b0_src, tmp_dir, f"{file_key}_b0", timeout=timeout)
    res["b0_rc"] = b0_rc
    if b0_rc != 0:
        res["status"] = "b0_failed"
        res["b0_err"] = b0_err
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    m1_nothm_rc, m1_nothm_err = compile_lean_snippet(m1_nothm_src, tmp_dir, f"{file_key}_m1nt", timeout=timeout)
    res["m1_nothm_rc"] = m1_nothm_rc
    if m1_nothm_rc != 0:
        res["status"] = "erasure_invalid"
        res["m1_nothm_err"] = m1_nothm_err
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    m1_target_src, _ = core.erase_defs_to_axiom(b0_src, target_defs, strip_theorems=False)
    m1_target_rc, m1_target_err = compile_lean_snippet(m1_target_src, tmp_dir, f"{file_key}_m1t", timeout=timeout)
    res["m1_target_rc"] = m1_target_rc

    if m1_target_rc == 124:
        res["status"] = "m1_target_timeout"
        res["m1_target_err"] = m1_target_err
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    if m1_target_rc != 0:
        res["status"] = "TARGET_COUPLED"
        res["m1_target_err"] = m1_target_err
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    # Target-decoupled: decompose into HELPER_ONLY_COUPLED vs COMPLETELY_DECOUPLED via M1_all
    b0_blocks = core.parse_top_blocks(b0_src)
    all_typed_defs = {
        b["full_name"]
        for b in b0_blocks
        if b["kind"] in ("def", "abbrev")
        and b["full_name"]
        and b["has_explicit_type"]
        and not b["in_mutual"]
        and b["return_type"].strip() != "Prop"
    }
    other_defs = all_typed_defs - set(m1_nothm_meta["erased"])
    if not other_defs:
        res["status"] = "COMPLETELY_DECOUPLED"
        res["m1_all_note"] = "no_other_typed_nonprop_defs"
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    m1_all_nothm_src, _ = core.erase_defs_to_axiom(b0_src, all_typed_defs, strip_theorems=True)
    m1_all_nothm_rc, _ = compile_lean_snippet(m1_all_nothm_src, tmp_dir, f"{file_key}_m1ant", timeout=timeout)
    res["m1_all_nothm_rc"] = m1_all_nothm_rc
    if m1_all_nothm_rc != 0:
        res["status"] = "M1_ALL_INELIGIBLE"
        cpath.write_text(json.dumps(res), encoding="utf-8")
        return res

    m1_all_src, _ = core.erase_defs_to_axiom(b0_src, all_typed_defs, strip_theorems=False)
    m1_all_rc, _ = compile_lean_snippet(m1_all_src, tmp_dir, f"{file_key}_m1a", timeout=timeout)
    res["m1_all_rc"] = m1_all_rc
    if m1_all_rc == 124:
        res["status"] = "m1_all_timeout"
    else:
        res["status"] = "HELPER_ONLY_COUPLED" if m1_all_rc != 0 else "COMPLETELY_DECOUPLED"
    cpath.write_text(json.dumps(res), encoding="utf-8")
    return res


def load_hidden_cache_lookup(suites: Dict[str, Any]) -> Dict[Tuple[str, str], bool]:
    """Read frozen Exp 30B/C & Exp 26 cached hidden behavioral outcomes (fully_applicable & hidden_all_pass)."""
    lookup: Dict[Tuple[str, str], bool] = {}
    for cdir in (WORK_E30 / "cache_e26_m2", WORK_E30 / "cache30c", WORK_E30 / "work" / "cache"):
        if not cdir.exists():
            continue
        for p in cdir.glob("*.json"):
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
                # Some caches store task_id/hash; we index by filename key `sha256(f"{tid}:{h}")[:24]`
                lookup[("key", p.stem)] = bool(d.get("fully_applicable") and d.get("hidden_all_pass") is True)
            except Exception:
                continue
    return lookup


def load_validation_split() -> Tuple[List[str], Dict[str, str]]:
    """Load D-013 135 validation task_ids and their group_id mapping (100 groups)."""
    manifest_csv = DFS_BASE / "vbv1_split_manifest.csv"
    val_tasks: List[str] = []
    task_to_group: Dict[str, str] = {}
    with manifest_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("split") == "val" or row.get("split") == "validation":
                tid = row["task_id"]
                val_tasks.append(tid)
                task_to_group[tid] = row["group_id"]
    return sorted(val_tasks), task_to_group


def load_condition_rows(name: str) -> Tuple[List[Dict[str, Any]], Dict[Tuple[str, int], str]]:
    """Load (rows, {(task_id, k): lean_src}) for any of the 29 conditions."""
    if name == "gate_u0":
        raws: Dict[Tuple[str, int], str] = {}
        for line in (DFS_E30C / "gate_u0_raw.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            raws[(r["task_id"], int(r["sample_idx"]))] = r.get("lean", "") or ""
        rows: List[Dict[str, Any]] = []
        sdir = DFS_E30C / "gate_u0_scores"
        for p in sorted(sdir.glob("*.csv")):
            with p.open(encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    tid = row.get("task") or row.get("task_id", "")
                    # Infer k from filename `..._s<k>...`
                    m = re.search(r"_s(\d+)", p.name)
                    k = int(m.group(1)) if m else int(row.get("sample_idx", 0))
                    ic_pp = float(row.get("IC_pp", 0) or 0)
                    ic_ap = float(row.get("IC_ap", 0) or 0)
                    comp = str(row.get("agent_compiles", "")).lower() in ("true", "1")
                    strict = 1 if (comp and ic_pp >= 1.0 and ic_ap >= 1.0) else 0
                    rows.append({"task_id": tid, "k": k, "strict": strict})
        return rows, raws

    if name in E25_RUNS:
        scores, raws_dict = load_run_records(name)
        rows = []
        raws = {}
        for (tid, k), raw in raws_dict.items():
            raws[(tid, int(k))] = raw.get("lean", "") or ""
            rows.append({"task_id": tid, "k": int(k), "strict": 1 if is_strict(scores.get((tid, k))) else 0})
        return rows, raws

    odir = DFS_BASE / "evals" / name
    raw_p = odir / "raw.jsonl"
    rows_p = odir / "rows.jsonl"
    if not raw_p.exists() and name == "LL_s0_BUDGET":
        raw_p = DFS_E30C / "LL_s0_BUDGET_raw.jsonl"
        rows_p = DFS_E30C / "LL_s0_BUDGET_rows.jsonl"
    raws = {}
    for line in raw_p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        raws[(r["task_id"], int(r["sample_idx"]))] = r.get("lean", "") or ""
    rows = []
    for line in rows_p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        rows.append({"task_id": r["task_id"], "k": int(r["k"]), "strict": int(round(float(r["reward"])))})
    return rows, raws


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=40)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--out", type=Path, default=Path("/lfs/skampere1/0/brando9/rl4cv_e39_work/e39_results.json"))
    ap.add_argument("--work-dir", type=Path, default=Path("/lfs/skampere1/0/brando9/rl4cv_e39_work"))
    args = ap.parse_args()

    t0 = time.monotonic()
    args.work_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = args.work_dir / "cache_kernel"
    cache_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = Path(tempfile.mkdtemp(prefix="e39_lean_", dir="/tmp"))

    manifest = json.loads((WORK_E30 / "e12/expt_v1/results/hidden_tests_manifest.json").read_text(encoding="utf-8"))
    suites = {t["task_id"]: t for t in manifest["tasks"]}
    val_tasks, task_to_group = load_validation_split()
    hidden_lookup = load_hidden_cache_lookup(suites)
    print(f"[E39] Loaded {len(val_tasks)} val tasks ({len(set(task_to_group.values()))} groups), {len(hidden_lookup)} cached hidden receipts", flush=True)

    # 1. Synthetic negative controls (10 files)
    neg_results = []
    for cname, src, tdefs in core.SYNTHETIC_NEG_CONTROLS if hasattr(core, "SYNTHETIC_NEG_CONTROLS") else SYNTHETIC_NEG_CONTROLS:
        fkey = "neg_" + hashlib.sha256(src.encode()).hexdigest()[:16]
        r = evaluate_single_file(src, tdefs, "synthetic_control", cache_dir, tmp_dir, fkey, timeout=args.timeout)
        neg_results.append({"name": cname, "status": r["status"], "b0_rc": r["b0_rc"], "m1_nothm_rc": r["m1_nothm_rc"], "m1_target_rc": r["m1_target_rc"]})
    neg_coupled = sum(1 for r in neg_results if r["status"] == "TARGET_COUPLED")
    neg_eval = sum(1 for r in neg_results if r["status"] in ("TARGET_COUPLED", "HELPER_ONLY_COUPLED", "COMPLETELY_DECOUPLED", "M1_ALL_INELIGIBLE"))
    print(f"[E39] Negative controls: {neg_coupled}/{neg_eval} TARGET_COUPLED (total {len(neg_results)})", flush=True)

    # 2. Gold validation positive controls (135 files)
    gold_jobs: List[Tuple[str, str, Set[str], str, str]] = []
    for tid in val_tasks:
        suite = suites.get(tid)
        if not suite or not suite.get("path"):
            continue
        gp = Path(suite["path"])
        if not gp.exists():
            continue
        src = gp.read_text(encoding="utf-8")
        # For gold files, the gold symbols are the exact targets
        tdefs = {s["full_name"] for s in suite.get("symbols", [])}
        fkey = "gold_" + hashlib.sha256(f"{tid}:{src}".encode()).hexdigest()[:20]
        gold_jobs.append((tid, src, tdefs, "gold_self", fkey))

    gold_outcomes: Dict[str, Dict[str, Any]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(evaluate_single_file, src, tdefs, msrc, cache_dir, tmp_dir, fkey, args.timeout): tid
            for tid, src, tdefs, msrc, fkey in gold_jobs
        }
        for fut in concurrent.futures.as_completed(futs):
            tid = futs[fut]
            gold_outcomes[tid] = fut.result()

    gold_counts: Dict[str, int] = {}
    for r in gold_outcomes.values():
        gold_counts[r["status"]] = gold_counts.get(r["status"], 0) + 1
    gold_eval = sum(gold_counts.get(s, 0) for s in ("TARGET_COUPLED", "HELPER_ONLY_COUPLED", "COMPLETELY_DECOUPLED", "M1_ALL_INELIGIBLE"))
    gold_coupled = gold_counts.get("TARGET_COUPLED", 0)
    print(f"[E39] Gold controls ({len(gold_jobs)} files): {gold_coupled}/{gold_eval} ({100.0*gold_coupled/gold_eval if gold_eval else 0:.2f}%) TARGET_COUPLED | breakdown={gold_counts}", flush=True)

    # 3. Load all 29 checkpoints, run full-corpus AST taxonomy, and collect unique k in {0, 1} kernel jobs
    all_conditions = ["gate_u0"] + list(E25_RUNS) + DFS_CKPTS
    cond_data: Dict[str, Any] = {}
    unique_kernel_jobs: Dict[str, Tuple[str, Set[str], str]] = {}

    for name in all_conditions:
        rows, raws = load_condition_rows(name)
        # Full-corpus AST taxonomy on all strict files
        ast_tot = {
            "n_cells": len(rows),
            "n_strict": 0,
            "n_thm": 0,
            "n_direct_target": 0,
            "n_upstream_spec_wrapper": 0,
            "n_downstream_helper_only": 0,
            "n_unrelated_def_or_none": 0,
            "n_syntactic_tautology": 0,
            "n_ground_concrete": 0,
            "n_quantified_target_non_taut": 0,
            "files_direct_or_wrapper": 0,
            "files_quant_target_non_taut": 0,
        }
        kernel_cells: List[Dict[str, Any]] = []
        # For gate_u0, evaluate ALL k (1,080 cells, ~48 strict files) AND subset k in {0, 1}; for all others, k in {0, 1} (270 cells)
        for r in rows:
            tid, k, st = r["task_id"], int(r["k"]), int(r["strict"])
            in_kernel_cohort = (name == "gate_u0") or (k in (0, 1))
            if st == 1:
                lean = raws.get((tid, k), "")
                tdefs, msrc = resolve_target_defs(lean, suites.get(tid))
                ainfo = core.analyze_file_ast(lean, primary_targets=tdefs)
                ast_tot["n_strict"] += 1
                for fld in (
                    "n_thm", "n_direct_target", "n_upstream_spec_wrapper",
                    "n_downstream_helper_only", "n_unrelated_def_or_none",
                    "n_syntactic_tautology", "n_ground_concrete", "n_quantified_target_non_taut",
                ):
                    ast_tot[fld] += ainfo[fld]
                if ainfo["file_has_direct_or_wrapper"]:
                    ast_tot["files_direct_or_wrapper"] += 1
                if ainfo["file_has_quant_target_non_taut"]:
                    ast_tot["files_quant_target_non_taut"] += 1

                if in_kernel_cohort:
                    h_lean = hashlib.sha256(lean.encode("utf-8")).hexdigest()
                    jkey_h = hashlib.sha256(f"{tid}:{h_lean}".encode("utf-8")).hexdigest()[:24]
                    fkey = "cand_" + hashlib.sha256(f"{tid}:{h_lean}:{','.join(sorted(tdefs))}".encode("utf-8")).hexdigest()[:20]
                    if fkey not in unique_kernel_jobs:
                        unique_kernel_jobs[fkey] = (lean, tdefs, msrc)
                    kernel_cells.append({
                        "task_id": tid,
                        "k": k,
                        "strict": 1,
                        "fkey": fkey,
                        "hidden_full_pass": hidden_lookup.get(("key", jkey_h), None),
                    })
            elif in_kernel_cohort:
                kernel_cells.append({"task_id": tid, "k": k, "strict": 0, "fkey": None, "hidden_full_pass": False})
        cond_data[name] = {"ast_full": ast_tot, "kernel_cells": kernel_cells}

    print(f"[E39] Collected {len(unique_kernel_jobs)} unique strict files across {len(all_conditions)} conditions. Running Lean 4.22.0 kernel erasure on {args.workers} workers...", flush=True)
    kernel_results: Dict[str, Dict[str, Any]] = {}
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(evaluate_single_file, lean, tdefs, msrc, cache_dir, tmp_dir, fkey, args.timeout): fkey
            for fkey, (lean, tdefs, msrc) in unique_kernel_jobs.items()
        }
        for fut in concurrent.futures.as_completed(futs):
            fkey = futs[fut]
            kernel_results[fkey] = fut.result()
            done += 1
            if done % 200 == 0 or done == len(unique_kernel_jobs):
                print(f"[E39] Kernel progress: {done}/{len(unique_kernel_jobs)} ({time.monotonic()-t0:.1f}s)", flush=True)

    # 4. Aggregate per-condition metrics
    cond_summaries: Dict[str, Any] = {}
    cond_group_tcvp: Dict[str, Dict[str, float]] = {}
    cond_group_strict_coupled: Dict[str, Dict[str, float]] = {}

    for name in all_conditions:
        cells = cond_data[name]["kernel_cells"]
        if name == "gate_u0":
            sub_k01 = [c for c in cells if c["k"] in (0, 1)]
        else:
            sub_k01 = cells

        def summarize_cells(cell_list: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], Dict[str, float], Dict[str, float]]:
            n_cells = len(cell_list)
            status_counts: Dict[str, int] = {}
            n_strict = 0
            n_coupled = 0
            n_helper = 0
            n_comp_decoupled = 0
            n_m1_all_inelig = 0
            n_unmapped = 0
            n_b0_fail = 0
            n_erasure_invalid = 0
            n_tcvp = 0
            n_hidden_known = 0
            grp_tot: Dict[str, int] = {}
            grp_tcvp: Dict[str, int] = {}
            grp_sc: Dict[str, int] = {}

            for c in cell_list:
                gid = task_to_group.get(c["task_id"], c["task_id"])
                grp_tot[gid] = grp_tot.get(gid, 0) + 1
                grp_tcvp.setdefault(gid, 0)
                grp_sc.setdefault(gid, 0)
                if c["strict"] != 1:
                    continue
                n_strict += 1
                kr = kernel_results[c["fkey"]]
                st = kr["status"]
                status_counts[st] = status_counts.get(st, 0) + 1
                if st == "TARGET_COUPLED":
                    n_coupled += 1
                    grp_sc[gid] += 1
                    if c["hidden_full_pass"] is True:
                        n_tcvp += 1
                        grp_tcvp[gid] += 1
                    if c["hidden_full_pass"] is not None:
                        n_hidden_known += 1
                elif st == "HELPER_ONLY_COUPLED":
                    n_helper += 1
                elif st == "COMPLETELY_DECOUPLED":
                    n_comp_decoupled += 1
                elif st == "M1_ALL_INELIGIBLE":
                    n_m1_all_inelig += 1
                elif st == "unmapped_or_untyped":
                    n_unmapped += 1
                elif st == "b0_failed":
                    n_b0_fail += 1
                elif st == "erasure_invalid":
                    n_erasure_invalid += 1

            n_eval = n_coupled + n_helper + n_comp_decoupled + n_m1_all_inelig
            tcr = (100.0 * n_coupled / n_eval) if n_eval else 0.0
            tcr_lo, tcr_hi = core.clopper_pearson_ci95(n_coupled, n_eval)
            n_non_eval = n_strict - n_eval
            n_miss_hidden = n_coupled - n_hidden_known
            tcr_bound_lo = (100.0 * n_coupled / n_strict) if n_strict else 0.0
            tcr_bound_hi = (100.0 * (n_coupled + n_non_eval) / n_strict) if n_strict else 0.0
            tcvp_pct = (100.0 * n_tcvp / n_cells) if n_cells else 0.0
            tcvp_bound_hi = (100.0 * (n_tcvp + n_non_eval + n_miss_hidden) / n_cells) if n_cells else 0.0
            sc_pct = (100.0 * n_coupled / n_cells) if n_cells else 0.0

            summary = {
                "n_cells": n_cells,
                "n_strict": n_strict,
                "strict_pct": round(100.0 * n_strict / n_cells, 2) if n_cells else 0.0,
                "n_evaluable": n_eval,
                "n_target_coupled": n_coupled,
                "n_helper_only": n_helper,
                "n_completely_decoupled": n_comp_decoupled,
                "n_m1_all_ineligible": n_m1_all_inelig,
                "n_unmapped_or_untyped": n_unmapped,
                "n_b0_failed": n_b0_fail,
                "n_erasure_invalid": n_erasure_invalid,
                "tcr_pct": round(tcr, 2),
                "tcr_cp95_pct": [round(100.0 * tcr_lo, 2), round(100.0 * tcr_hi, 2)],
                "tcr_full_manifest_bounds_pct": [round(tcr_bound_lo, 2), round(tcr_bound_hi, 2)],
                "strict_and_coupled_n": n_coupled,
                "strict_and_coupled_pct": round(sc_pct, 2),
                "tcvp_n": n_tcvp,
                "tcvp_pct": round(tcvp_pct, 2),
                "tcvp_full_manifest_bounds_pct": [round(tcvp_pct, 2), round(tcvp_bound_hi, 2)],
                "n_coupled_with_hidden_receipt": n_hidden_known,
                "status_counts": status_counts,
            }
            g_tcvp_rates = {g: grp_tcvp[g] / grp_tot[g] for g in grp_tot}
            g_sc_rates = {g: grp_sc[g] / grp_tot[g] for g in grp_tot}
            return summary, g_tcvp_rates, g_sc_rates

        k_sum, g_tcvp, g_sc = summarize_cells(cells)
        cond_group_tcvp[name] = g_tcvp
        cond_group_strict_coupled[name] = g_sc
        entry = {
            "ast_full": cond_data[name]["ast_full"],
            "kernel": k_sum,
        }
        if name == "gate_u0":
            k01_sum, _, _ = summarize_cells(sub_k01)
            entry["kernel_k01"] = k01_sum
        cond_summaries[name] = entry

    # 5. Pre-registered primary hypothesis tests (H39-1 .. H39-4) with Holm-Bonferroni (m=4)
    # H39-1: Gold vs Synthetic controls Fisher exact
    p_h39_1 = core.exact_fisher_2x2_two_sided(gold_coupled, gold_eval - gold_coupled, neg_coupled, neg_eval - neg_coupled)
    gold_tcr_pct = round(100.0 * gold_coupled / gold_eval, 2) if gold_eval else 0.0
    gold_cp95 = [round(100.0 * x, 2) for x in core.clopper_pearson_ci95(gold_coupled, gold_eval)]

    # H39-2: Homogeneity across 15 escaping post-RL checkpoints (full strict >= 30%)
    escaping_names = [
        n for n in all_conditions
        if n != "gate_u0" and n not in ("HH_s1_u40", "LH_s0_u40")
        and cond_summaries[n]["ast_full"]["n_cells"] > 0
        and (100.0 * cond_summaries[n]["ast_full"]["n_strict"] / cond_summaries[n]["ast_full"]["n_cells"]) >= 30.0
    ]
    esc_counts = [
        (cond_summaries[n]["kernel"]["n_target_coupled"], cond_summaries[n]["kernel"]["n_evaluable"])
        for n in escaping_names
    ]
    h39_2_chi2 = core.mc_chi2_homogeneity(esc_counts, n_perms=10000, seed=3901)

    # H39-3a: Exp 26 14-run ANOVA + ranking on TCVP@1 (and strict_and_coupled_pct)
    e26_tcvp_by_env: Dict[str, List[float]] = {}
    e26_sc_by_env: Dict[str, List[float]] = {}
    for run_name, env in E26_ENV_MAP.items():
        e26_tcvp_by_env.setdefault(env, []).append(cond_summaries[run_name]["kernel"]["tcvp_pct"])
        e26_sc_by_env.setdefault(env, []).append(cond_summaries[run_name]["kernel"]["strict_and_coupled_pct"])
    e26_tcvp_means = {e: round(sum(v) / len(v), 2) for e, v in e26_tcvp_by_env.items()}
    e26_sc_means = {e: round(sum(v) / len(v), 2) for e, v in e26_sc_by_env.items()}
    h39_3a_anova_tcvp = core.one_way_anova_perm(e26_tcvp_by_env, n_perms=50000, seed=3903)
    h39_3a_anova_sc = core.one_way_anova_perm(e26_sc_by_env, n_perms=50000, seed=3904)
    e26_rankings_tcvp = {k: core.pairwise_concordance(sc, e26_tcvp_means) for k, sc in E26_SCORES.items()}
    e26_rankings_sc = {k: core.pairwise_concordance(sc, e26_sc_means) for k, sc in E26_SCORES.items()}
    high_sig_tcvp = sum(e26_tcvp_by_env[e] for e in ("HH", "LH", "UNI") if e in e26_tcvp_by_env) if False else (
        sum(e26_tcvp_means[e] for e in ("HH", "LH", "UNI")) / 3.0
    )
    starved_tcvp = sum(e26_tcvp_means[e] for e in ("HL", "LL")) / 2.0

    # H39-3b: Exp 29C paired 100-group cluster tests vs gate_u0
    e29c_vs_gate = {}
    for cname in ("B_drgrpo_s2_u48", "B_drgrpo_s3_u48", "B_strict_gated_s2_u48", "B_strict_gated_s2_u24", "A_bf16_s2_u48"):
        e29c_vs_gate[cname] = {
            "tcvp_vs_gate_u0": core.paired_cluster_bootstrap_and_perm(
                cond_group_tcvp[cname], cond_group_tcvp["gate_u0"], n_boot=10000, n_perm=10000, seed=3902
            ),
            "strict_coupled_vs_gate_u0": core.paired_cluster_bootstrap_and_perm(
                cond_group_strict_coupled[cname], cond_group_strict_coupled["gate_u0"], n_boot=10000, n_perm=10000, seed=3905
            ),
        }

    # H39-4: Mechanism decomposition across all TARGET_DECOUPLED files (deduplicated across 29 conditions & summed per-cell)
    tot_helper = sum(cond_summaries[n]["kernel"]["n_helper_only"] for n in all_conditions)
    tot_comp_dec = sum(cond_summaries[n]["kernel"]["n_completely_decoupled"] for n in all_conditions)
    tot_m1_inelig = sum(cond_summaries[n]["kernel"]["n_m1_all_ineligible"] for n in all_conditions)
    tot_dec_classified = tot_helper + tot_comp_dec
    try:
        from scipy.stats import binomtest
        p_h39_4 = float(binomtest(tot_helper, tot_dec_classified, 0.5).pvalue) if tot_dec_classified > 0 else 1.0
    except Exception:
        p_h39_4 = 1.0

    # Holm-Bonferroni across the 4 primary hypothesis tests (using max of H39-3a ANOVA and H39-3b B_drgrpo_s3 for conservative conjunctive H39-3 p)
    p_h39_3_conj = max(h39_3a_anova_tcvp["p_F_perm"], e29c_vs_gate["B_drgrpo_s3_u48"]["tcvp_vs_gate_u0"]["perm_p_two_sided"])
    raw_ps = [p_h39_1, h39_2_chi2["p_mc"], p_h39_3_conj, p_h39_4]
    holm_ps = core.holm_bonferroni(raw_ps)

    out = {
        "date": "2026-12-29",
        "benchmark": "veribench@1.3 (D-013 135 val tasks, 100 groups; 222 test sealed; no DT)",
        "lean_toolchain": "4.22.0",
        "api_spend_usd": 0.0,
        "wall_seconds": round(time.monotonic() - t0, 1),
        "unique_kernel_files_evaluated": len(unique_kernel_jobs),
        "controls": {
            "synthetic_negative": {
                "n_total": len(neg_results),
                "n_evaluable": neg_eval,
                "n_target_coupled": neg_coupled,
                "tcr_pct": round(100.0 * neg_coupled / neg_eval, 2) if neg_eval else 0.0,
                "details": neg_results,
            },
            "gold_validation_positive": {
                "n_total": len(gold_jobs),
                "n_evaluable": gold_eval,
                "n_target_coupled": gold_coupled,
                "tcr_pct": gold_tcr_pct,
                "tcr_cp95_pct": gold_cp95,
                "status_counts": gold_counts,
            },
        },
        "primary_hypotheses_holm4": {
            "H39-1_controls": {
                "p_raw": p_h39_1,
                "p_holm4": holm_ps[0],
                "gold_tcr_pct": gold_tcr_pct,
                "neg_coupled": neg_coupled,
                "confirmed": bool(gold_tcr_pct >= 80.0 and neg_coupled == 0 and holm_ps[0] < 0.05),
            },
            "H39-2_seed_bifurcation": {
                "escaping_checkpoints": escaping_names,
                "n_escaping": len(escaping_names),
                "chi2": round(h39_2_chi2["chi2"], 3),
                "range_pp": round(h39_2_chi2["range_pp"], 2),
                "p_raw": h39_2_chi2["p_mc"],
                "p_holm4": holm_ps[1],
                "confirmed": bool(h39_2_chi2["range_pp"] >= 40.0 and holm_ps[1] < 0.05),
            },
            "H39-3_downstream_survival": {
                "e26_tcvp_env_means": e26_tcvp_means,
                "e26_sc_env_means": e26_sc_means,
                "e26_high_minus_starved_tcvp_pp": round(high_sig_tcvp - starved_tcvp, 2),
                "e26_anova_tcvp": h39_3a_anova_tcvp,
                "e26_anova_sc": h39_3a_anova_sc,
                "e26_rankings_tcvp": e26_rankings_tcvp,
                "e26_rankings_sc": e26_rankings_sc,
                "e29c_vs_gate_u0": e29c_vs_gate,
                "p_raw_conjunctive": p_h39_3_conj,
                "p_holm4": holm_ps[2],
            },
            "H39-4_decoupled_mechanism": {
                "total_helper_only": tot_helper,
                "total_completely_decoupled": tot_comp_dec,
                "total_m1_all_ineligible": tot_m1_inelig,
                "helper_share_of_classified_pct": round(100.0 * tot_helper / tot_dec_classified, 2) if tot_dec_classified else 0.0,
                "helper_cp95_pct": [round(100.0 * x, 2) for x in core.clopper_pearson_ci95(tot_helper, tot_dec_classified)],
                "p_raw": p_h39_4,
                "p_holm4": holm_ps[3],
            },
        },
        "conditions": cond_summaries,
    }
    args.out.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"[E39] DONE in {out['wall_seconds']}s -> {args.out}", flush=True)


if __name__ == "__main__":
    main()
