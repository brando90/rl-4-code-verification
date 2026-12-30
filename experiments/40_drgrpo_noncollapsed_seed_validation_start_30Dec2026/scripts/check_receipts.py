"""Inventory validation shards without computing outcomes and verify the final Lean evidence."""
import argparse
import csv
import datetime
import hashlib
import json
import tarfile
from collections import Counter

from score_seed0 import NAME, NEW, ROOT, SCORER_HASH, require, sha, validation


def compiler_receipt(root):
    stages = Counter()
    failures = []
    digest = hashlib.sha256()
    for path in sorted(root.glob("call_*/execution.json")):
        entry = json.loads(path.read_text())
        require(entry["state"] in ("COMPLETE", "TIMEOUT"), "Incomplete compiler receipt")
        require("4.22.0" in entry["compiler"]["version"], "Unrecognized Lean")
        require(entry["context"]["cli_sha256"] == SCORER_HASH, "Scorer version mismatch")
        for stream in ("stdout", "stderr"):
            log = path.parent / (stream + ".log")
            require(sha(log) == entry[stream + "_sha256"], "Compiler log hash changed")
        for file in entry["sources"] + entry["setups"]:
            require(sha(path.parent / file["snapshot"]) == file["sha256"], "Changed source snapshot")
        stages[entry["stage"]] += 1
        digest.update(bytes.fromhex(sha(path)))
        if entry["timed_out"]:
            failures.append({"stage": entry["stage"], "seconds": entry["timeout_seconds"],
                             "call": path.parent.name})
    require(sum(stages.values()) > 0, "Empty compiler log")
    return {"calls": dict(stages), "timeouts": failures, "receipt_digest": digest.hexdigest()}


def collect(snapshot=False):
    ids = validation()
    complete = {}
    evidence = {}
    files = []
    for k in range(16):
        folder = NEW / "scores" / f"eval_{NAME}_s{k}"
        paths = list(folder.glob("*_per_task.csv"))
        require(len(paths) <= 1, "Duplicate shard")
        if not paths:
            continue
        root = folder / "compiler_diagnostics"
        if json.loads((root / "launcher.json").read_text())["state"] != "COMPLETE":
            continue
        with paths[0].open() as f:
            rows = list(csv.DictReader(f))
        require(len(rows) == 135 and {r["task"] for r in rows} == ids, "Invalid task panel")
        require(all(r["scoring_status"] == "scored" for r in rows), "Unscored cell")
        files.append(paths[0])
        complete[k] = sha(paths[0])
        if not snapshot:
            evidence[k] = compiler_receipt(root)
    info = {"shards": complete, "cells": len(complete) * len(ids),
            "remaining_k": sorted(set(range(16)) - set(complete))}
    if snapshot:
        now = datetime.datetime.now(datetime.timezone.utc)
        info["as_of_utc"] = now.isoformat(timespec="seconds")
        archive = ROOT / now.strftime("cutoff_%Y%m%dT%H%M%SZ.tar.gz")
        with tarfile.open(archive, "x:gz") as tar:
            for f in files:
                tar.add(f, arcname=f.relative_to(NEW))
        info.update(archive=archive.name, archive_sha256=sha(archive))
    else:
        require(len(complete) == 16, "Final scoring incomplete")
        info["compiler"] = evidence
    print(json.dumps(info, sort_keys=True, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", action="store_true", help="Archive finished shards, no outcomes")
    collect(parser.parse_args().snapshot)
