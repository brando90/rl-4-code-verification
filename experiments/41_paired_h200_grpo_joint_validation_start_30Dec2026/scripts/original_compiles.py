"""Verify archived Dr.GRPO scorer receipts on the 135 validation tasks without rescoring."""

import csv
import json

from score_control import NAMES, ROOT, SCORER_HASH, compiler_receipt, panel, require, save


def check():
    tasks = set(panel())
    with (ROOT / "dr/strict.csv").open() as f:
        sources = {(x["task_id"], int(x["k"])): x["sha256"] for x in csv.DictReader(f)}
    scores = (ROOT / "dr/raw.jsonl").resolve().parent / "scores"
    records = {}
    for k in range(16):
        name = f"eval_{NAMES['dr']}_s{k}"
        log = scores / name / "compiler_diagnostics"
        data = json.loads((log / "launcher.json").read_text())
        require(data["state"] == "COMPLETE", "Incomplete scoring")
        require(data["frozen_sha256"]["score_scsc.py"] == SCORER_HASH, "Scorer version")
        require(set(data["evaluated_sources"]) == tasks, "Wrong tasks")
        for tid in tasks:
            require(data["evaluated_sources"][tid]["sha256"] == sources[tid, k], "Changed source")
        records[name] = compiler_receipt(log)
    return records


if __name__ == "__main__":
    save(ROOT / "dr/compiles.json", json.dumps(check(), indent=2, sort_keys=True) + "\n")
