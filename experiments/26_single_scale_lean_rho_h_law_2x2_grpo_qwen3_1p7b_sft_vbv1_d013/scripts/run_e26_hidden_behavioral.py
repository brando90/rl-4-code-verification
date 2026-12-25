#!/usr/bin/env python3
"""Run frozen Exp 12 v2 hidden gold-reference behavioral tests + theorem substance audit
on Exp 26 multi-cell held-out validation checkpoints (LH_s0_HALF_u16, HH_s1_u40, LH_s0_u40)
for k in {0, 1} (270 cells per checkpoint, matching Exp 30B protocol) on skampere1.
"""
from __future__ import annotations
import concurrent.futures, hashlib, json, re, sys, time
from pathlib import Path

sys.path.insert(0, "/lfs/skampere1/0/brando9/rl4cv_e30_work")
sys.path.insert(0, "/lfs/skampere1/0/brando9/rl4cv_e30_work/e12/expt_v2/scripts")
import adapter_v2  # noqa: E402
from run_e30b_hidden_tests import FastRuntimeV2, LAKE_DIR, LAKE_BIN  # noqa: E402

BASE = Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval")
WORK = Path("/lfs/skampere1/0/brando9/rl4cv_e30_work")
DEFAULT_CKPTS = [
    "HH_s1_u40", "LH_s0_u40", "UNI_s0_BUDGET", "HL_s0_BUDGET", "LL_s0_BUDGET",
    "LH_s0_HALF_u16", "HH_s0_u24",
]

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
    clean = adapter_v2.strip_comments(lean_src)
    defs = {d.split(".")[-1] for d in DEF_NAME_RE.findall(clean)}
    nh_defs = {d for d in defs if not adapter_v2.is_helper(d)}
    n_thm = refs_nh = quant = triv = 0
    for m in THM_BLOCK_RE.finditer(clean):
        n_thm += 1
        rest = m.group(2)
        header = rest.split(":=", 1)[0]
        toks = set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_']*\b", header))
        if toks & nh_defs:
            refs_nh += 1
        if QUANT_OR_BINDER_RE.search(header):
            quant += 1
        if TRIVIAL_TRUE_RE.search(rest) or re.search(r":\s*True\s*$", header.strip()):
            triv += 1
    return n_thm, refs_nh, quant, triv


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpts", nargs="*", default=None)
    args = ap.parse_args()
    ckpts = args.ckpts or DEFAULT_CKPTS

    manifest = json.loads((WORK / "e12/expt_v1/results/hidden_tests_manifest.json").read_text())
    suites = {t["task_id"]: t for t in manifest["tasks"]}
    rt = FastRuntimeV2(WORK / "rt_e26_m2", LAKE_DIR, LAKE_BIN, timeout=120)
    cache_dir = WORK / "cache_e26_m2"
    cache_dir.mkdir(parents=True, exist_ok=True)

    out = {"date": "2026-12-25", "subset": "k in {0, 1} (270 cells/ckpt)", "checkpoints": {}}
    for name in ckpts:
        t0 = time.monotonic()
        odir = BASE / "evals" / name
        raw_p = odir / "raw.jsonl"
        rows_p = odir / "rows.jsonl"
        if not raw_p.exists() and name == "LL_s0_BUDGET":
            raw_p = Path("/dfs/scratch0/brando9/rl4cv_e30c/LL_s0_BUDGET_raw.jsonl")
            rows_p = Path("/dfs/scratch0/brando9/rl4cv_e30c/LL_s0_BUDGET_rows.jsonl")
        if not raw_p.exists() or not rows_p.exists():
            print(f"[E26-HIDDEN] SKIP {name} (missing raw/rows)", flush=True)
            continue
        raws = {}
        for line in raw_p.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            raws[(r["task_id"], int(r["sample_idx"]))] = r

        rows = [json.loads(l) for l in rows_p.read_text().splitlines() if l.strip()]
        # Full-split theorem substance audit across ALL 2,160 cells
        full_strict = 0
        tot_thms = tot_refs_nh = tot_quant = tot_triv = 0
        for r in rows:
            if int(round(float(r["reward"]))) == 1:
                full_strict += 1
                lean = raws[(r["task_id"], int(r["k"]))].get("lean", "") or ""
                nt, rn, q, tr = audit_file_theorems(lean)
                tot_thms += nt
                tot_refs_nh += rn
                tot_quant += q
                tot_triv += tr

        # Hidden behavioral tests on k in {0, 1} (270 cells, matching Exp 30B)
        sub_rows = [r for r in rows if int(r["k"]) in (0, 1)]
        strict_cells = []
        unique_jobs = {}
        for r in sub_rows:
            if int(round(float(r["reward"]))) != 1:
                continue
            tid, k = r["task_id"], int(r["k"])
            lean = raws[(tid, k)].get("lean", "") or ""
            h = hashlib.sha256(lean.encode()).hexdigest()
            suite = suites.get(tid)
            has_tests = bool(suite and suite["n_tests"] > 0)
            strict_cells.append((tid, k, h, has_tests))
            if has_tests and lean.strip() and (tid, h) not in unique_jobs:
                unique_jobs[(tid, h)] = lean

        def eval_one(item):
            (tid, h), lean = item
            jkey = hashlib.sha256(f"{tid}:{h}".encode()).hexdigest()[:24]
            cpath = cache_dir / f"{jkey}.json"
            if cpath.exists():
                return (tid, h), json.loads(cpath.read_text())
            res = rt.evaluate(suites[tid], lean, "E26H" + jkey, adapter_v2)
            cpath.write_text(json.dumps(res))
            return (tid, h), res

        rmap = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=24) as ex:
            for ukey, res in ex.map(eval_one, unique_jobs.items()):
                rmap[ukey] = res

        full_app = full_pass = full_fail = part_app = part_pass = not_app = 0
        eval_tests = pass_tests = fail_tests = 0
        for tid, k, h, has_tests in strict_cells:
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

        n_sub = len(sub_rows)
        n_sub_strict = len(strict_cells)
        out["checkpoints"][name] = {
            "full_2160_strict_files": full_strict,
            "full_2160_theorems_audited": tot_thms,
            "thm_refs_target_def_pct": round(100.0 * tot_refs_nh / max(tot_thms, 1), 2),
            "thm_has_quant_or_binder_pct": round(100.0 * tot_quant / max(tot_thms, 1), 2),
            "thm_trivial_true_n": tot_triv,
            "sub_cells": n_sub,
            "sub_strict": n_sub_strict,
            "sub_strict_pct": round(100.0 * n_sub_strict / max(n_sub, 1), 2),
            "full_app": full_app,
            "full_pass": full_pass,
            "full_fail": full_fail,
            "part_app": part_app,
            "part_all_eval_pass": part_pass,
            "not_app": not_app,
            "eval_tests": eval_tests,
            "pass_tests": pass_tests,
            "fail_tests": fail_tests,
            "end_to_end_hidden_pass_pct": round(100.0 * full_pass / max(n_sub, 1), 2),
            "elapsed_s": round(time.monotonic() - t0, 1),
        }
        print(f"[E26-HIDDEN] {name}: {out['checkpoints'][name]}", flush=True)

    out_p = BASE / "e26_m2_hidden_behavioral.json"
    out_p.write_text(json.dumps(out, indent=2) + "\n")
    print("E26_HIDDEN_ALL_DONE")


if __name__ == "__main__":
    main()
