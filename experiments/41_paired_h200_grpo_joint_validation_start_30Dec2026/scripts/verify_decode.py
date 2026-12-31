"""Bind all raw validation samples to the frozen sampler and identify compiler timeouts by slot."""

import json
from pathlib import Path

from score_control import NAMES, ROOT, panel, raw_grid, require, save, sha


def check():
    ids = set(panel())
    inputs = json.loads((ROOT / "inputs.json").read_text())
    expected = dict(temperature=0.6, top_p=0.95, top_k=20, max_tokens=12288, thinking="on",
                    stop_tokens=["<|im_end|>"])
    runs = {}
    for arm, run in (("gate", "B_strict_gated_s2_h200"), ("dr", "B_drgrpo_s2")):
        path = ROOT / arm / "raw.jsonl"
        require(sha(path) == inputs["raw"][arm], "File hash changed")
        grid = raw_grid(path, ids, 16)
        for (_, k), row in grid.items():
            require(row["label"] == NAMES[arm] and row["backend"] == "vllm", "Unexpected generator")
            require(row["model"].endswith(f"/{run}/B_s2/ckpt_u048/model"), "Different checkpoint")
            require(row["sampling"] == dict(expected, seed=91 * 100003 + k), "Different sampler")
        runs[arm] = dict(n=len(grid), run=run, sha256=sha(path))
    timeouts = []
    for shard, receipt in json.loads((ROOT / "gate/strict.json").read_text()).items():
        for event in receipt["timeouts"]:
            log = ROOT / shard / "compiler_diagnostics" / event["call"] / "execution.json"
            call = json.loads(log.read_text())
            src = Path(call["command"][3])
            require(call["state"] == "TIMEOUT" and call["timed_out"], "Missing timeout")
            require(src.parents[1].name in ids and src.parents[4] == log.parents[3], "Wrong task")
            k = int(src.parents[2].name.removeprefix("gate_s"))
            timeouts.append(dict(**event, task_id=src.parents[1].name, k=k, shard=shard))
    return dict(sampling=expected, seed=91, stride=100003, runs=runs, gate_timeouts=timeouts)


if __name__ == "__main__":
    save(ROOT / "decode.json", json.dumps(check(), indent=2, sort_keys=True) + "\n")
