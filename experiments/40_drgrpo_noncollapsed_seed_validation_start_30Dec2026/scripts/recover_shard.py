"""Repeat only the interrupted validation shard, using the same scorer on disjoint task sets."""
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from score_seed0 import BASE, NAME, NEW, ROOT, SCORER_HASH, require, sha, validation

K = 14
SAMPLE = f"eval_{NAME}_s{K}"
ORIGINAL = NEW / "jobs" / SAMPLE
OUT = NEW / "scores" / SAMPLE
RECOVERY = ROOT / "retry14"


def partition(i, ids):
    import analyze_m2_heldout as scoring

    names = sorted(ids)[i::15]
    directory = RECOVERY / str(i)
    job, pack, scores = [directory / key for key in ("jobs", "pack", "scores")]
    for sub, origin in ((job, ORIGINAL), (pack, BASE / "pack_val")):
        sub.mkdir(parents=True, exist_ok=True)
        for tid in names:
            require((origin / tid).is_dir(), "Missing task")
            if not (sub / tid).exists():
                (sub / tid).symlink_to(origin / tid)
            require((sub / tid).resolve() == (origin / tid).resolve(), "Unexpected source")
        require({p.name for p in sub.iterdir()} == set(names), "Bad partition")
    status = scoring.run_one_score_job(job, scores, scoring.E25_ROOT, pack)
    require(status[1] == 0, f"Part {i} failed")
    return scores, names


def main():
    ids = validation()
    require(not list(OUT.glob("*_per_task.csv")), "Never repeat a completed shard")
    require({p.name for p in ORIGINAL.iterdir()} == ids, "Bad validation panel")
    source = OUT / "compiler_diagnostics/launcher.json"
    original = json.loads(source.read_text())
    require(original["state"] != "COMPLETE", "Refusing completed job")
    require(set(original["evaluated_sources"]) == ids, "Bad original inputs")
    with ThreadPoolExecutor(max_workers=15) as pool:
        groups = list(pool.map(lambda i: partition(i, ids), range(15)))
    target = RECOVERY / "joined"
    logs = target / "compiler_diagnostics"
    logs.mkdir(parents=True, exist_ok=True)
    records = {}
    parts = []
    for scores, names in groups:
        part = scores / "compiler_diagnostics"
        receipt = json.loads((part / "launcher.json").read_text())
        require(receipt["state"] == "COMPLETE", "Missing launch exit")
        require(receipt["frozen_sha256"] == original["frozen_sha256"], "Changed scorer")
        require(set(receipt["evaluated_sources"]) == set(names), "Changed mapping")
        for tid in names:
            require(receipt["evaluated_sources"][tid]["sha256"] ==
                    original["evaluated_sources"][tid]["sha256"], "Changed source")
        path, = scores.glob("*_per_task.csv")
        with path.open() as f:
            rows = list(csv.DictReader(f))
        require(len(rows) == len(names) and {r["task"] for r in rows} == set(names), "Bad score grid")
        parts.append({"part": int(scores.parent.name), "rows": len(rows), "digest": sha(path),
                      "launcher": sha(part / "launcher.json")})
        for row in rows:
            require(row["task"] not in records and row["scoring_status"] == "scored", "Incomplete retry")
            records[row["task"]] = row
        for d in part.glob("call_*"):
            if not (logs / d.name).exists():
                (logs / d.name).symlink_to(d)
    require(set(records) == ids, "Missing task")
    fields = sorted({key for row in records.values() for key in row})
    with (target / "joined_per_task.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records[k] for k in sorted(records))
    summary = dict(state="COMPLETE", kind="disjoint validation sets", sample=K, parts=parts,
                   scorer=SCORER_HASH, interrupted_launcher=sha(source))
    for path in (logs / "launcher.json", ROOT / "retry.json"):
        path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    OUT.rename(RECOVERY / "interrupted")
    target.rename(OUT)
    print("All 135 retry scores reconciled. The interrupted logs were preserved.")


if __name__ == "__main__":
    main()
