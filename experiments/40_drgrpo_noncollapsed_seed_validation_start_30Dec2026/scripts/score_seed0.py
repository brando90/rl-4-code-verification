"""Score only the missing seed-0 validation grid using the logged experiment 25 scorer on skampere1."""
import csv
import hashlib
import json
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NAME = "B_drgrpo_s0_u48"
BASE = Path("/dfs/scratch0/brando9/rl4cv_e26_m2eval")
ROOT = Path("/lfs/skampere1/0/brando9/rl4cv_e40_471ce33b")
OLD = ROOT.parent / "at3558/combined/evals/B_s0_u048"
NEW = ROOT / "evals" / NAME
IDS_HASH = "666d6d6b31cb3f736d8ca0eee625ff5ad5ea31efa7e0ce3a10c350091848c84d"
SCORER_HASH = "b3713c48e0fdb24adec93b77be8785d20e48897ee8d1fd8ce31fdf37101e81d6"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validation():
    path = BASE / "ids_val.txt"
    require(sha(path) == IDS_HASH, "Validation allowlist mismatch")
    ids = set(path.read_text().splitlines())
    require(len(ids) == 135, "Wrong panel size")
    return ids


def raw_grid(path, ids, n):
    rows = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        key = row["task_id"], row["sample_idx"]
        require(key[0] in ids and key[1] in range(n) and key not in rows, "Invalid generation grid")
        rows[key] = row
    require(len(rows) == len(ids) * n, "Incomplete generation grid")
    return rows


def main():
    import analyze_m2_heldout as scoring
    from rl4cv.rewards import reward_kernel_binary
    from rl4cv.veribench.jobs import scored_response

    ids = validation()
    source = BASE / "evals" / NAME / "raw.jsonl"
    raw = raw_grid(source, ids, 16)
    ref = raw_grid(OLD / "raw.jsonl", ids, 32)
    for tid in ids:
        for field in ("prompt_sha256", "system_prompt_sha256"):
            hashes = {r[tid, k][field] for r, n in ((raw, 16), (ref, 32)) for k in range(n)}
            require(len(hashes) == 1 and len(hashes.pop()) == 64, "Prompt mismatch")
    scorer = next((scoring.E25_ROOT / "grading/veribench_scorer/experiments").glob("71_*/scripts/score_scsc.py"))
    require(sha(scorer) == SCORER_HASH, "Unexpected scorer")
    require(shutil.disk_usage(ROOT).free > 10 * 1024**3, "Insufficient space")
    NEW.mkdir(parents=True, exist_ok=True)
    local = NEW / "raw.jsonl"
    if not local.exists():
        local.symlink_to(source)
    require(local.resolve() == source, "Wrong input")
    for d in ("rl4cv_src", "pack_val"):
        if not (ROOT / d).exists():
            (ROOT / d).symlink_to(BASE / d)
    scoring.BASE = ROOT  # Never overwrite the shared queue or its summary.
    tasks = scoring.score_checkpoint(NAME)
    require(len(tasks) == 16, "Incorrect shard count")
    print("Verified both grids, prompts and scorer. Starting logged validation.", flush=True)

    def score(pair):
        job, out = pair
        if out.exists() and not list(out.glob("*_per_task.csv")):
            out.rename(out.with_name(out.name + ".attempt-" + str(os.getpid())))
        receipt = scoring.run_one_score_job(job, out, scoring.E25_ROOT, scoring.PACK_VAL)
        print(receipt, flush=True)
        return receipt

    with ThreadPoolExecutor(max_workers=16) as pool:
        receipts = list(pool.map(score, tasks))
    require(all(r[1] == 0 for r in receipts), "A scoring process failed")
    require(all((out / "compiler_diagnostics").is_dir() for _, out in tasks), "Missing logs")
    groups = {}
    with (BASE / "vbv1_split_manifest.csv").open() as f:
        for r in csv.DictReader(f):
            if r["task_id"] in ids and r["split"] in ("validation", "val"):
                groups[r["task_id"]] = r["group_id"]
    require(set(groups) == ids and len(set(groups.values())) == 100, "Grouping mismatch")
    provenance = {"scorer": sha(scorer), "raw": sha(source), "standard": sha(OLD / "raw.jsonl"),
                  "validation_ids": IDS_HASH, "shards": {}}
    for label, path, grid, n in (("standard", OLD, ref, 32), ("dr", NEW, raw, 16)):
        data = []
        for k in range(n):
            files = list((path / "scores").glob(f"*_s{k}/*_per_task.csv"))
            require(len(files) == 1, f"Missing or duplicate {label} shard {k}")
            provenance["shards"][f"{label}-{k}"] = sha(files[0])
            with files[0].open() as f:
                rows = list(csv.DictReader(f))
            require(len(rows) == len(ids) and {r["task"] for r in rows} == ids, "Invalid CSV grid")
            for r in sorted(rows, key=lambda row: row["task"]):
                tid = r["task"]
                require(r["scoring_status"] == "scored", "Unscored cell")
                g = grid[tid, k]
                sr = scored_response(r, g)
                data.append((tid, groups[tid], k, int(reward_kernel_binary(sr)),
                             sr.n_theorems_stated, int(sr.truncated)))
        if label == "standard":
            require(sum(r[3] for r in data) == 2154, "Historical comparator mismatch")
        with (ROOT / f"{label}.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["task_id", "group_id", "k", "strict", "theorems", "truncated"])
            w.writerows(data)
    (ROOT / "provenance.json").write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    print("All shards reconciled", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, str(BASE / "rl4cv_src"))
    main()
