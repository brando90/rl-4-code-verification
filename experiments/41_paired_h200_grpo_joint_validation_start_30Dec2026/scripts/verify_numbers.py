"""Verify the frozen Wave 4 inputs, rederive joint bounds and reproduce the paired group bootstrap."""

import argparse
import csv
import hashlib
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

E = Path(__file__).resolve().parents[1]
D = E / "expt_v1/results"
sys.path.insert(0, str(E.parents[1] / "src"))
from rl4cv.forecast import verify_forecast

PLAN = "67fc0fe8d03b6cf64d569f9d0efc2c3c39628f09522f809ef8b7608807b79be1"
IDS = "666d6d6b31cb3f736d8ca0eee625ff5ad5ea31efa7e0ce3a10c350091848c84d"
SCORER = "b3713c48e0fdb24adec93b77be8785d20e48897ee8d1fd8ce31fdf37101e81d6"
START = "8c15ea5d7ad75642a3159f2a883d0e7453b4b466604c6b7cfead0efed48cfff7"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((D / name).read_text())


def plan():
    forecast = E / "forecasts/paired.json"
    require(verify_forecast(forecast), "Forecast changed")
    require(sha(E / "PREREG.md") == json.loads(forecast.read_text())["plan_sha256"] == PLAN, "Plan changed")
    split = next(E.parent.glob("08_*/expt_v1/results/split"))
    path = split / "vbv1_validation_task_ids.txt"
    require(sha(path) == IDS, "Validation list changed")
    ids = set(path.read_text().splitlines())
    with (split / "vbv1_split_manifest.csv").open() as f:
        groups = {
            r["task_id"]: r["group_id"]
            for r in csv.DictReader(f)
            if r["task_id"] in ids and r["split"] == "validation"
        }
    require(set(groups) == ids and len(ids) == 135 and len(set(groups.values())) == 100, "Invalid groups")
    return groups


def grid(rows, groups, n):
    cells = {}
    for r in rows:
        key = (r["task_id"], int(r["k"]))
        require(key[0] in groups and 0 <= key[1] < n and key not in cells, "Wrong grid")
        require(r["strict"] in ("0", "1"), "Missing strict outcome")
        cells[key] = r
    require(len(cells) == len(groups) * n, "Incomplete grid")
    return cells


def joint(r):
    """Return lower and upper binary success endpoints for one scheduled draw."""
    if r["strict"] == "0":
        require(r["status"] == "not_strict", "Unexpected audit")
        return 0, 0
    n, passed = int(r["n_eval"]), int(r["n_pass"])
    full, hp = int(r["full"]), int(r["hidden_pass"])
    require(full in (0, 1) and 0 <= passed <= n, "Bad hidden counts")
    require(hp == int(full and n > 0 and passed == n), "Hidden result inconsistent")
    rc = tuple(r[k] for k in ("b0_rc", "m1_nothm_rc", "m1_target_rc"))
    sensitive = rc == ("0", "0", "1")
    survived = rc == ("0", "0", "0")
    require(sensitive == (r["status"] == "TARGET_COUPLED"), "Erasure status disagrees")
    if survived or passed < n:
        return 0, 0
    return int(sensitive and hp), 1


def load_arm(arm, groups):
    with (D / arm / "strict.csv").open() as f:
        strict = grid(csv.DictReader(f), groups, 16)
    with (D / arm / "audit.csv").open() as f:
        audit = grid(csv.DictReader(f), groups, 2)
    a = Counter()
    task = defaultdict(lambda: np.zeros(3, dtype=np.int64))
    sources = {}
    for key, r in strict.items():
        t, k = key
        require(groups[t] == r["group_id"] and len(r["sha256"]) == 64, "Bad source or group")
        s = int(r["strict"])
        require(
            s
            == int(
                r["compiles"] == "1" and int(r["examples"]) > 0 and int(r["stated"]) == int(r["proved"]) > 0
            ),
            "Strict score disagrees",
        )
        task[t][0] += s
        a.update(strict=s, truncated=int(r["truncated"]))
        if k >= 2:
            continue
        u = audit[key]
        require(r["strict"] == u["strict"], "Grid disagreement")
        lo, hi = joint(u)
        task[t][1:] += (lo, hi)
        a.update(strict_first=s, lower=lo, upper=hi)
        if s:
            fid = u["source_id"]
            signature = (t, r["sha256"], lo, hi, u["status"], u["n_eval"], u["n_pass"])
            require(len(fid) == 64 and sources.setdefault(fid, signature) == signature, "Inconsistent repeat")
            a.update(
                hidden_full=int(u["full"]),
                hidden_pass=int(u["hidden_pass"]),
                sensitive=int(u["status"] == "TARGET_COUPLED"),
                tests=int(u["n_eval"]),
                tests_passed=int(u["n_pass"]),
            )
    files = read(f"{arm}/strict.json")
    require(
        len(files) == (144 if arm == "gate" else 16) and sum(v["count"] for v in files.values()) == 2160,
        "Shard evidence incomplete",
    )
    if arm == "gate":
        a["compiler_calls"] = sum(sum(p["calls"].values()) for p in files.values())
        a["timeouts"] = sum(len(p["timeouts"]) for p in files.values())
        timeouts = read("decode.json")["gate_timeouts"]
        require(len({r["call"] for r in timeouts}) == len(timeouts) == a["timeouts"], "Lost timeout")
        for r in timeouts:
            key = (r["task_id"], r["k"])
            require(strict[key]["strict"] == "0", "Timeout counted as a pass")
            require(r["stage"] == "initial_compile" and r["seconds"] == 600, "Unexpected timeout")
            rec = {k: r[k] for k in ("stage", "seconds", "call")}
            require(rec in files[r["shard"]]["timeouts"], "Wrong timeout shard")
        a["timeouts_first"] = sum(r["k"] < 2 for r in timeouts)
        with (D / arm / "first.csv").open() as f:
            first = grid(csv.DictReader(f), groups, 2)
        require(all(r == strict[key] for key, r in first.items()), "Early and final rows disagree")
    else:
        require(a["strict"] == 1295, "Comparator changed")
        archive = read("dr/compiles.json")
        require(set(archive) == set(files), "Wrong archived scorer evidence")
        a["compiler_calls"] = sum(sum(r["calls"].values()) for r in archive.values())
        a["timeouts"] = sum(len(r["timeouts"]) for r in archive.values())
        a["timeouts_first"] = sum(len(r["timeouts"]) for k, r in archive.items() if k.endswith(("_s0", "_s1")))
    meta = read(f"{arm}/audit_provenance.json")
    probes = read(f"{arm}/probes.json")
    require(meta["unique"] == len(sources) and meta["invocations"] == len(probes), "Probe accounting")
    check_probe_failures(arm, audit, probes, read("probe_failures.json")[arm])
    require(
        "4.22.0" in meta["lean"] and meta["hidden_manifest"] == read("inputs.json")["suites"], "Audit inputs"
    )
    return task, {
        **a,
        "tasks_with_pass": sum(int(v[0] > 0) for v in task.values()),
        "unique": len(sources),
        "unknown": a["upper"] - a["lower"],
        "probes": len(probes),
        "probe_status": dict(Counter(r[0] for r in probes.values())),
    }


def check_probe_failures(arm, audit, probes, details):
    """Reconcile expected failures after erasure and every other failing probe by source."""
    by_id = {r["source_id"]: r for r in audit.values() if r["strict"] == "1"}
    target = {s + "_m1t" for s, r in by_id.items() if r["status"] == "TARGET_COUPLED"}
    require(all(v[:2] in (["ok", 0], ["error", 1]) for v in probes.values()), "Probe timeout or bad exit")
    errors = {name for name, v in probes.items() if v[0] == "error"}
    require(errors == target | set(details) and not target.intersection(details), "Unexplained probe exit")
    for name, record in details.items():
        source = record["source"]
        row = by_id[source]
        if arm == "dr":
            require(name == "E40H" + source + "_Bridge" and source + "_m1t" in target, "Adapter failure")
        else:
            require(name == source + "_m1nt" and row["m1_nothm_rc"] == "1", "Erasure control failure")
        require(
            int(row["n_eval"]) == int(row["n_pass"]) == record["n_pass"] == record["n_evaluable"]
            < record["n_tests"] and not record["fully_applicable"] and joint(row) == (0, 1),
            "Incomplete check must stay unresolved",
        )


def bootstrap(groups, dr, gate):
    totals = defaultdict(lambda: np.zeros(6, dtype=np.int64))
    for t, g in groups.items():
        d, dl, du = dr[t]
        s, sl, su = gate[t]
        totals[g] += (d, s, d - s, dl - su, du - sl, 1)
    a = np.array([totals[g] for g in sorted(totals)])
    require(a.shape == (100, 6) and a[:, -1].sum() == 135, "Resampling units changed")
    draws = np.random.default_rng(4101).integers(0, 100, size=(20000, 100))

    def percentages(rows):
        return 100 * rows[..., :5] / (rows[..., 5:] * np.array([16, 16, 16, 2, 2]))

    point = percentages(a.sum(axis=0))
    ci = np.percentile(percentages(a[draws].sum(axis=1)), [2.5, 97.5], axis=0)
    names = ["dr_strict_pct", "gate_strict_pct", "strict_delta_pp", "lower_delta_pp", "upper_delta_pp"]
    return {name: {"point": float(point[j]), "ci95": ci[:, j].tolist()} for j, name in enumerate(names)}


def fresh(pairs):
    """Aggregate only complete fresh seed pairs. Each tuple is (Dr L, Dr U, standard L, standard U)."""
    require(set(pairs) <= {41, 42, 43, 44}, "Unregistered seed")
    if len(pairs) != 4:
        return {"pairs": len(pairs), "decision": "pending"}
    limits = []
    for seed in range(41, 45):
        dl, du, sl, su = pairs[seed]
        require(0 <= dl <= du <= 270 and 0 <= sl <= su <= 270, "Invalid joint bounds")
        limits.append((dl - su, du - sl))

    def passes(ds):
        return sum(ds) * 100 >= 5 * 4 * 270 and sum(d > 0 for d in ds) >= 3

    lo, hi = zip(*limits)
    return {
        "pairs": 4,
        "decision": "met" if passes(lo) else "ambiguous" if passes(hi) else "missed",
        "bounds_pp": [[v * 100 / 270 for v in pair] for pair in limits],
        "lower_mean_pp": statistics.mean(lo) * 100 / 270,
        "lower_sd_pp": statistics.stdev(lo) * 100 / 270,
    }


def verify():
    groups = plan()
    for line in (D / "receipts.sha256").read_text().splitlines():
        digest, path = line.split("  ", 1)
        require((D / path).resolve().is_relative_to(D), "Unexpected receipt location")
        require(sha(D / path) == digest, f"Changed receipt {path}")
    inputs = read("inputs.json")
    require((inputs["ids"], inputs["refs"], inputs["scorer"]) == (IDS, 135, SCORER), "Wrong material")
    training = read("training.json")
    require(training["start"] == START, "Wrong initial weights")
    decode = read("decode.json")
    require(decode["seed"] == 91 and decode["stride"] == 100003, "Wrong validation seed")
    require(decode["sampling"] == dict(
        temperature=0.6, top_p=0.95, top_k=20, max_tokens=12288, thinking="on", stop_tokens=["<|im_end|>"]
    ), "Wrong validation sampler")
    require(inputs["prompt_checks"] == 4320, "Missing prompt checks")
    for arm, mode in (("dr", "drgrpo"), ("gate", "strict_gated")):
        run = decode["runs"][arm]
        require(run["n"] == 2160 and run["sha256"] == inputs["raw"][arm], "Wrong generation file")
        require(run["run"] + "_u48" == inputs["labels"][arm], "Wrong evaluated checkpoint")
        require(len(training[arm]["attempts"]) == (2 if arm == "gate" else 1), "Attempt mismatch")
        for cfg in training[arm]["attempts"]:
            require(
                cfg["adv_mode"] == mode
                and cfg["arm"] == "B"
                and cfg["seed"] == 2
                and cfg["gpu"] == "NVIDIA H200"
                and cfg["model"] == training["dr"]["attempts"][0]["model"]
                and cfg["versions"] == training["dr"]["attempts"][0]["versions"]
                and not (cfg["debug_fake_advantage"] or cfg["reward_proxy"])
                and cfg["n_prompts"] == 539,
                "Training mismatch",
            )
            require(cfg["recipe"] == training["dr"]["attempts"][0]["recipe"], "Different recipe")
            require(cfg["sampler"] == training["dr"]["attempts"][0]["sampler"], "Different sampler")
        train = training[arm]["training"]
        require(train["updates"] == 48 and train["total_rollouts"] == 6144, "Incomplete training")
        require(train["updates_gate_gt_1pct"] == train["nonfinite_params_total"] == 0, "Training gate")
    for evidence in ("capacity.json", "capacity_final.json"):
        devices = read(evidence)["gpus"]
        require(
            len(devices) == 8 and {r["index"] for r in devices} == set(range(8))
            and all(r["model"] == "NVIDIA H200" and r["compute_processes"] > 0 for r in devices),
            "Check reported H200 occupancy",
        )
    dr, ds = load_arm("dr", groups)
    gate, gs = load_arm("gate", groups)
    paired = bootstrap(groups, dr, gate)
    return {
        "tasks": len(groups),
        "groups": len(set(groups.values())),
        "draws_per_arm": 2160,
        "joint_slots_per_arm": 270,
        "dr": ds,
        "gate": gs,
        "paired": paired,
        "H41B": bool(paired["lower_delta_pp"]["ci95"][0] > 0),
        "H41A": fresh({}),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = verify()
    if args.write:
        with (D / "summary.json").open("x") as f:
            json.dump(result, f, indent=2, sort_keys=True)
            f.write("\n")
    require(result == read("summary.json"), "Recomputed summary differs")
    print(json.dumps(result, indent=2))
