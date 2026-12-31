"""Score only the H200 gated control, isolating the validation reference index and preserving compiler evidence."""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from score_seed0 import BASE, IDS_HASH, SCORER_HASH, raw_grid, require, sha, validation
from check_receipts import compiler_receipt
from rl4cv.veribench.jobs import materialize_jobs, scored_response
from rl4cv.rewards import reward_kernel_binary

ROOT = Path(__file__).resolve().parent
HOST = ROOT.parent / "rl4cv_e25"
G = HOST / "grading"
GOLD = ROOT / "validation_gold"
CLI = next((G / "veribench_scorer/experiments").glob("71_*/scripts/score_scsc.py"))
NAMES = {"dr": "B_drgrpo_s2_u48", "gate": "B_strict_gated_s2_h200_u48"}
PARTS = 9


def save(path, contents):
    if path.exists():
        require(path.read_text() == contents, f"Existing evidence changed: {path}")
    else:
        path.write_text(contents)


def panel():
    ids = validation()
    with (BASE / "vbv1_split_manifest.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["task_id"] in ids]
    require(len(rows) == len(ids) and {r["task_id"] for r in rows} == ids, "Manifest mismatch")
    require({r["split"] for r in rows} == {"validation"}, "Unexpected split")
    require(len({r["group_id"] for r in rows}) == 100, "Incorrect grouping")
    return {r["task_id"]: r for r in rows}


def prepare():
    from extract_hidden_tests import extract

    require(sha(CLI) == SCORER_HASH and shutil.disk_usage(ROOT).free > 10 * 1024**3, "Preflight")
    by_id = panel()
    suites = []
    for tid, r in sorted(by_id.items()):
        rel = Path(r["gold_relpath"])
        require(rel.suffix == ".lean" and not rel.is_absolute() and ".." not in rel.parts, "Invalid path")
        src = G / "veribench_scorer/veribench_dataset/lean_src/veribench" / rel
        require(sha(src) == r["gold_sha256"], f"Reference hash mismatch: {tid}")
        dest = GOLD / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        save(dest, src.read_text())
        require(sha(dest) == r["gold_sha256"], "Copy mismatch")
        suites.append({"task_id": tid, **extract(dest.read_text())})
    require(len(list(GOLD.rglob("*.lean"))) == 135, "Index size")
    save(ROOT / "suites.json", json.dumps({"tasks": suites}, sort_keys=True))
    inputs = {a: BASE / "evals" / label / "raw.jsonl" for a, label in NAMES.items()}
    grids = {a: raw_grid(src, set(by_id), 16) for a, src in inputs.items()}
    for tid in by_id:
        for field in ("prompt_sha256", "system_prompt_sha256"):
            hashes = {g[tid, k][field] for g in grids.values() for k in range(16)}
            require(len(hashes) == 1 and len(hashes.pop()) == 64, "Unmatched prompts")
    for arm, path in inputs.items():
        work = ROOT / arm
        work.mkdir(exist_ok=True)
        local = work / "raw.jsonl"
        if not local.exists():
            local.symlink_to(path)
        require(local.resolve() == path.resolve(), "Wrong source")
    record = {"scorer": sha(CLI), "ids": IDS_HASH, "refs": len(suites),
              "suites": sha(ROOT / "suites.json"), "raw": {a: sha(p) for a, p in inputs.items()},
              "labels": NAMES, "prompt_checks": 135 * 16 * 2}
    save(ROOT / "inputs.json", json.dumps(record, indent=2) + "\n")
    print("Verified validation inputs and 135 references.", flush=True)


def partitions():
    ids = sorted(panel())
    for k in range(16):
        for i in range(PARTS):
            yield k, i, ids[i::PARTS]


def location(k, i):
    return ROOT / "parts" / f"k{k:02}_p{i}"


def score_one(item):
    k, i, names = item
    part = location(k, i)
    job, pack, out = part / "jobs" / f"gate_s{k}", part / "pack", part / "scores"
    if (out / "compiler_diagnostics/launcher.json").exists():
        state = json.loads((out / "compiler_diagnostics/launcher.json").read_text())["state"]
        require(state == "COMPLETE", f"Preserve interrupted attempt {part} before retry")
        return
    if not job.exists():
        materialize_jobs([GRID[t, k] for t in names], part / "jobs", "gate")
    pack.mkdir(exist_ok=True)
    for t in names:
        if not (pack / t).exists():
            (pack / t).symlink_to(BASE / "pack_val" / t)
        require((pack / t / "task.toml").is_file(), "Missing task pack")
    require({p.name for p in pack.iterdir()} == {p.name for p in job.iterdir()} == set(names), "Bad part")
    out.mkdir(exist_ok=True)
    cmd = [sys.executable, str(HOST / "code/logged_scorer_e20.py"), "--scorer", str(CLI),
           "--evidence-root", str(out / "compiler_diagnostics"), "--lean-executable",
           str(G / "elan/toolchains/leanprover--lean4---v4.22.0/bin/lean"), "--",
           "--job-dir", str(job), "--pack", str(pack), "--name", job.name, "--gold-dir", str(GOLD),
           "--lake-dir", str(G / "lean_src"), "--skip-tc", "--out-dir", str(out)]
    env = dict(os.environ, PATH=f"{G}/bin:" + os.environ["PATH"], ELAN_HOME=str(G / "elan"))
    with (out / "stdout.log").open("w") as log:
        subprocess.run(cmd, check=True, env=env, stdout=log, stderr=subprocess.STDOUT)
    print("finished", part.name, flush=True)


def score():
    global GRID
    GRID = raw_grid(ROOT / "gate/raw.jsonl", validation(), 16)
    require(sha(ROOT / "gate/raw.jsonl") == json.loads((ROOT / "inputs.json").read_text())["raw"]["gate"],
            "Raw input changed")
    with ThreadPoolExecutor(max_workers=42) as pool:
        list(pool.map(score_one, partitions()))


def collect(arm, early=False):
    by_id = panel()
    grid = raw_grid(ROOT / arm / "raw.jsonl", set(by_id), 16)
    inputs = json.loads((ROOT / "inputs.json").read_text())
    require(sha(ROOT / arm / "raw.jsonl") == inputs["raw"][arm], "Raw input changed")
    if arm == "dr":
        base = BASE / "evals" / NAMES[arm] / "scores"
        jobs = [(k, sorted(by_id), base / f"eval_{NAMES[arm]}_s{k}") for k in range(16)]
    else:
        jobs = [(k, ids, location(k, i) / "scores") for k, i, ids in partitions() if not early or k < 2]
    rows, proofs = [], {}
    for k, ids, out in jobs:
        path, = out.glob("*_per_task.csv")
        with path.open() as f:
            data = list(csv.DictReader(f))
        require(len(data) == len(ids) and {r["task"] for r in data} == set(ids), "Wrong task grid")
        rec = {"sha256": sha(path), "count": len(ids)}
        if arm == "gate":
            log = out / "compiler_diagnostics"
            receipt = json.loads((log / "launcher.json").read_text())
            argv = receipt["argv"]
            require(receipt["state"] == "COMPLETE" and receipt["frozen_sha256"]["score_scsc.py"] == SCORER_HASH
                    and argv[argv.index("--gold-dir")+1] == str(GOLD), "Unverified job")
            require(set(receipt["evaluated_sources"]) == set(ids), "Unmatched sources")
            rec.update(compiler_receipt(log))
        proofs[str(out.relative_to(ROOT) if arm == "gate" else out.name)] = rec
        for r in data:
            t = r["task"]
            g = grid[t, k]
            require(r["scoring_status"] == "scored", "Missing score")
            digest = hashlib.sha256((g.get("lean") or "").encode()).hexdigest()
            if arm == "gate":
                require(receipt["evaluated_sources"][t]["sha256"] == digest, "Changed response")
            else:
                source = out.parent.parent / "jobs" / out.name / t / "verifier/solution.lean"
                require(sha(source) == digest, "Historical response mismatch")
            sr = scored_response(r, g)
            rows.append([t, by_id[t]["group_id"], k, int(reward_kernel_binary(sr)), int(sr.truncated),
                         sr.n_theorems_stated, sr.n_theorems_proved, int(sr.compiles), sr.n_examples, digest])
    require(arm != "dr" or sum(r[3] for r in rows) == 1295, "Historical total mismatch")
    stem = ROOT / arm / ("first" if early else "strict")
    with stem.with_suffix(".csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("task_id group_id k strict truncated stated proved compiles examples sha256".split())
        w.writerows(sorted(rows))
    save(stem.with_suffix(".json"), json.dumps(proofs, sort_keys=True, indent=2) + "\n")
    print(arm, "verified", len(rows), flush=True)


if __name__ == "__main__":
    {"prepare": prepare, "score": score, "dr": lambda: collect("dr"),
     "first": lambda: collect("gate", True), "gate": lambda: collect("gate")}[sys.argv[1]]()
