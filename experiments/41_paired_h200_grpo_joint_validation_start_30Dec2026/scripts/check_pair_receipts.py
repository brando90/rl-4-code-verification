"""Verify the eight H41A training and decode receipts offline, without scoring outputs."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess


SOURCE = "6411b70970a5db3509e65facbbe77701d4b80c60"
EXPERIMENT = Path(__file__).resolve().parents[1]
REPO = EXPERIMENT.parents[1]
SPLIT = "experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split"
HOST = "skampere2.stanford.edu"
HOME_PATH = "/lfs/skampere2/0/brando9/rl4cv_h200"
REMOTE_RUNS = "/lfs/skampere2/0/brando9/rl4cv_41_pairs"
START = "8c15ea5d7ad75642a3159f2a883d0e7453b4b466604c6b7cfead0efed48cfff7"
TRAINER = "87598e19f2944455077aeabd572af8f52456e16d0354d7102e39dbd663bfaa88"
TRAIN_IDS = "03c4167cb086f37a86369e79115ff17035ac85bf6e3533e91a1a6c5c0e4b81c6"
VAL_IDS = "666d6d6b31cb3f736d8ca0eee625ff5ad5ea31efa7e0ce3a10c350091848c84d"
PLAN = "67fc0fe8d03b6cf64d569f9d0efc2c3c39628f09522f809ef8b7608807b79be1"
LAUNCHER = "47367f7d990d4154ca33cfeb07a199bbc390afacf73766b99060aa8209d515ee"
V4_CAPACITY = "783c01a4b0c2b24683a5c42980b41b4528d4eceb88c13b875fac3755f29c60e4"
V4_TRAINING = "0ec7bd4732c71dd4a9226c4aaf980d604bf80c8ed43573cc1164e14a3e891411"

SEEDS = (41, 42, 43, 44)
MODES = {"std": "std_grpo", "ctr": "drgrpo"}
SLOTS = [(seed, arm) for seed in SEEDS for arm in (("std", "ctr") if seed % 2 else ("ctr", "std"))]
UPDATES, GROUPS, DRAWS, VAL_DRAWS, CAP, CONTEXT = 48, 16, 8, 16, 12288, 20480
PER_UPDATE = GROUPS * DRAWS
TRAIN_DRAWS = UPDATES * PER_UPDATE
FILES = {"log.jsonl", "rollouts.jsonl", "raw.jsonl", "ckpt_u048/model/model.safetensors"}
VERSIONS = {"torch": "2.13.0+cu130", "transformers": "5.17.0", "trl": "1.16.0", "vllm": "0.30.0"}
SAMPLER = dict(temperature=0.6, top_p=0.95, top_k=20, max_new_tokens=CAP,
               max_model_len=CONTEXT, stop="<|im_end|>", thinking="on")
DECODE = dict(temperature=0.6, top_p=0.95, top_k=20, max_tokens=CAP, thinking="on",
              stop_tokens=["<|im_end|>"])
MEASURED_FINISH = {"stop", "end_turn", "completed", "finished", "eos"}
RECIPE = dict(lr=5e-6, dtype="float16", loss_scale=16384, gate_share=0.01,
              G=DRAWS, groups_per_update=GROUPS, updates=UPDATES, rollout_budget=TRAIN_DRAWS)
DIGEST = re.compile(r"[0-9a-f]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git_blob(path, expected):
    data = subprocess.check_output(["git", "show", f"{SOURCE}:{path}"], cwd=REPO)
    require(hashlib.sha256(data).hexdigest() == expected, f"Changed source blob: {path}")
    return data


def experiment_blob(path, expected):
    return git_blob(EXPERIMENT.relative_to(REPO) / path, expected)


def archived_status():
    """Describe the last dated receipt and explicitly leave live preflight unknown."""
    experiment_blob("PREREG.md", PLAN)
    experiment_blob("scripts/run_pairs.sh", LAUNCHER)
    inventory = json.loads(experiment_blob("expt_v1/results/capacity_final.json", V4_CAPACITY))
    history = json.loads(experiment_blob("expt_v1/results/training.json", V4_TRAINING))
    gpus = inventory["gpus"]
    indices = {g["index"] for g in gpus}
    require(inventory["host"] == HOST and len(gpus) == 8 and indices == set(range(8)), "Bad archived inventory")
    require(all(g["model"] == "NVIDIA H200" for g in gpus), "Bad archived hardware")
    require(history["start"] == START and history["trainer"] == TRAINER, "Archived inputs differ")
    return {
        "source": SOURCE,
        "launcher_sha256": LAUNCHER,
        "archived_inventory_utc": inventory["time_utc"],
        "archived_occupied_indices": [g["index"] for g in gpus if g["compute_processes"] > 0],
        "archived_start_sha256": history["start"],
        "archived_trainer_sha256": history["trainer"],
        "seed_2_prompt_digest_only": history["training_prompt_digest"],
        "live_capacity": "unverified",
        "live_ownership": "unverified",
        "live_inputs": "unverified",
        "registered_slots": [{"seed": seed, "arm": MODES[arm]} for seed, arm in SLOTS],
        "training_draws_per_slot": TRAIN_DRAWS,
        "training_token_cap_per_slot": TRAIN_DRAWS * CAP,
        "validation_draws_per_slot": 135 * VAL_DRAWS,
        "joint_slots_per_slot": 135 * 2,
    }


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path):
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def sha256(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_files(run):
    """Require the complete launcher checksum list, even if sha256sum accepts a shorter one."""
    checks = {}
    for line in (run / "verified.sha256").read_text(encoding="utf-8").splitlines():
        digest, sep, name = line.partition("  ")
        require(sep and DIGEST.fullmatch(digest) and name in FILES and name not in checks,
                "Malformed checksum list")
        checks[name] = digest
    require(checks.keys() == FILES, "Incomplete checksum list")
    for name, digest in checks.items():
        path = run / name
        require(path.is_file() and path.resolve().is_relative_to(run.resolve())
                and sha256(path) == digest, f"Missing or changed {name}")


def matches(obj, fields, message):
    require(all(key in obj and obj[key] == value for key, value in fields.items()), message)


def training_manifest(run, seed, arm, train_ids):
    manifests = sorted(run.glob("run_manifest_*.json"))
    require(len(manifests) == 1, "Missing or multiple manifests; reconcile attempts")
    manifest = read_json(manifests[0])
    matches(manifest, dict(
        arm="B", adv_mode=MODES[arm], seed=seed, model=f"{HOME_PATH}/ckpt/step_658",
        pack=f"{HOME_PATH}/e25/data/rl4cv_e08/pack_train539", debug_fake_advantage=False,
        reward_proxy=False, gpu="NVIDIA H200",
    ), "Training identity mismatch")
    require(manifest["host"] in (HOST, HOST.split(".")[0]), "Different training host")
    matches(manifest["recipe"], RECIPE, "Training recipe mismatch")
    matches(manifest["sampler"], SAMPLER, "Training sampler mismatch")
    matches(manifest["versions"], VERSIONS, "Software mismatch")
    prompts = manifest["prompt_sha256"]
    require(prompts.keys() == train_ids and all(DIGEST.fullmatch(h) for h in prompts.values()),
            "Training prompt inventory mismatch")
    return prompts


def token_count(value):
    require(type(value) is int and 0 <= value <= CAP, "Per-draw token cap exceeded or invalid")
    return value


def verify_training(run, seed, train_ids):
    done = read_json(run / "RUN_DONE")
    matches(done, dict(update=UPDATES, generated_rollouts=TRAIN_DRAWS, arm="B", seed=seed),
            "Training completion mismatch")
    order, cells = {}, set()
    tokens, unresolved, truncated = Counter(), Counter(), Counter()
    for row in rows(run / "rollouts.jsonl"):
        u, slot, k = (row[name] for name in ("update", "slot", "sample_idx"))
        key = (u, slot, k)
        require(all(type(x) is int for x in key) and 1 <= u <= UPDATES and 0 <= slot < GROUPS
                and 0 <= k < DRAWS and row["batch"] == 0 and key not in cells, "Wrong rollout grid")
        cells.add(key)
        task = row["task_id"]
        require(task in train_ids and order.setdefault((u, slot), task) == task, "Wrong prompt order within group")
        expected = ((seed * 10007 + u) * 10007) * 1000 + slot * DRAWS + k
        require(row["seed"] == expected and row["used_in_update"] is True, "Wrong draw seed or dropped draw")
        require(row["truncated"] is (row["finish_reason"] == "length"), "Training finish flags disagree")
        tokens[u] += token_count(row["generated_tokens"])
        unresolved[u] += row["status"] != "measured"
        truncated[u] += row["truncated"] is True
    require(len(cells) == TRAIN_DRAWS, "Missing training draws")

    updates = set()
    for row in rows(run / "log.jsonl"):
        u = row["update"]
        require(type(u) is int and 1 <= u <= UPDATES and u not in updates, "Missing or duplicate update")
        updates.add(u)
        matches(row, dict(
            arm="B", seed=seed, groups=GROUPS, dropped_groups=0, generated_rollouts_this_update=PER_UPDATE,
            generated_rollouts_total=u * PER_UPDATE, generated_tokens=tokens[u], unresolved=unresolved[u],
            truncated=truncated[u], train_nonfinite_sequences=0, train_nonfinite_microbatches=0,
            train_nonfinite_logp_tokens=0,
        ), "Update log mismatch or training abort")
        require(not row.get("train_abort"), "Training abort")
        if row["train_trained_sequences"] or "train_nonfinite_params_after_step" in row:
            require(row["train_nonfinite_params_after_step"] == 0, "Nonfinite parameters")
        require(0 <= row["train_gate_share"] <= RECIPE["gate_share"], "Mismatch gate exceeded")
    require(len(updates) == UPDATES, "Missing updates")
    return order, dict(training_draws=len(cells), training_tokens=sum(tokens.values()),
                       training_unresolved=sum(unresolved.values()), training_truncated=sum(truncated.values()))


def verify_validation(run, seed, arm, val_ids):
    prompts, cells = {}, set()
    tokens = truncated = unmeasured = 0
    model = f"{REMOTE_RUNS}/{arm}/B_s{seed}/ckpt_u048/model"
    for row in rows(run / "raw.jsonl"):
        task, k = row["task_id"], row["sample_idx"]
        require(task in val_ids and type(k) is int and 0 <= k < VAL_DRAWS and (task, k) not in cells,
                "Wrong validation grid")
        cells.add((task, k))
        matches(row, dict(label=f"E41_{arm}_s{seed}_u48", backend="vllm", model=model), "Decode identity mismatch")
        require(row["sampling"] == dict(DECODE, seed=91 * 100003 + k), "Decode sampling mismatch")
        fingerprint = tuple(row[name] for name in ("system_prompt_sha256", "prompt_sha256"))
        require(all(DIGEST.fullmatch(h) for h in fingerprint) and prompts.setdefault(task, fingerprint) == fingerprint,
                "Validation prompts differ within task")
        n = token_count(row["generated_tokens"])
        p = row["prompt_tokens"]
        require(type(p) is int and p > 0 and p + n <= CONTEXT, "Validation context exceeded or invalid")
        finish = row["finish_reason"]
        require(row["measured"] is (finish in MEASURED_FINISH) and row["truncated"] is (finish == "length"),
                "Validation finish flags disagree")
        tokens += n
        truncated += row["truncated"] is True
        unmeasured += row["measured"] is not True
    require(len(cells) == len(val_ids) * VAL_DRAWS, "Missing validation draws")
    return prompts, dict(validation_draws=len(cells), validation_tokens=tokens,
                         validation_truncated=truncated, validation_unmeasured=unmeasured)


def inspect(root, train_ids, val_ids):
    """Inventory every registered slot without writing, retrying, or aggregating outcomes."""
    results, evidence = [], {}
    unexpected = sorted(
        f"{arm}/{p.name}" for arm in MODES for p in (root / arm).glob("B_s*")
        if p.name not in {f"B_s{seed}" for seed in SEEDS}
    )
    for seed, arm in SLOTS:
        run = root / arm / f"B_s{seed}"
        result = dict(seed=seed, arm=MODES[arm], state="missing")
        results.append(result)
        if not run.exists() and not run.is_symlink():
            continue
        if not run.is_dir() or not run.resolve().is_relative_to(root.resolve()):
            result.update(state="invalid", reason="Unexpected run path")
            continue
        result["state"] = "partial"
        if (run / "ABORT.json").exists():
            result.update(state="failed", reason="Saved ABORT.json; retain attempt")
            continue
        if not (run / "verified.sha256").is_file():
            result["reason"] = "No launcher completion receipt; retain attempt"
            continue
        try:
            verify_files(run)
            prompts = training_manifest(run, seed, arm, train_ids)
            order, train_counts = verify_training(run, seed, train_ids)
            validation, val_counts = verify_validation(run, seed, arm, val_ids)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            result.update(state="invalid", reason=str(exc))
            continue
        result.update(state="verified", **train_counts, **val_counts)
        evidence[seed, arm] = (prompts, order, validation)

    pair_checks = {}
    for seed in SEEDS:
        if (seed, "std") in evidence and (seed, "ctr") in evidence:
            pair_checks[seed] = all(
                left == right for left, right in zip(evidence[seed, "std"], evidence[seed, "ctr"])
            )
    verified = len(evidence)
    pairs = sum(pair_checks.values())
    prompt_maps = [(training, validation) for training, _, validation in evidence.values()]
    prompts_match = all(p == prompt_maps[0] for p in prompt_maps)
    states = [r["state"] for r in results]
    out_of_order = "missing" in states and any(
        state != "missing" for state in states[states.index("missing") + 1:]
    )
    reconcile = bool(unexpected or out_of_order or not prompts_match or False in pair_checks.values() or
                     any(r["state"] in ("failed", "invalid", "partial") for r in results))
    return dict(slots=results, verified_slots=verified, matched_pairs=pairs, pair_checks=pair_checks,
                unexpected_slots=unexpected, out_of_order=out_of_order,
                prompts_match_across_slots=prompts_match if len(prompt_maps) > 1 else None, reconcile=reconcile,
                live_eligibility="unverified", H41A="pending")


def frozen_ids(split, expected, count):
    ids = git_blob(f"{SPLIT}/vbv1_{split}_task_ids.txt", expected).decode("utf-8").splitlines()
    require(len(ids) == len(set(ids)) == count, f"Wrong {split} allowlist")
    return set(ids)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, help="Local copy of the authorized H41A run tree")
    args = parser.parse_args()
    if args.runs is None:
        print(json.dumps(archived_status(), indent=2))
        return 0
    if not args.runs.is_dir():
        parser.error("--runs must be an existing directory")
    result = inspect(args.runs, frozen_ids("train", TRAIN_IDS, 539), frozen_ids("validation", VAL_IDS, 135))
    print(json.dumps(result, indent=2))
    return 2 if result["reconcile"] else int(result["matched_pairs"] != len(SEEDS))


if __name__ == "__main__":
    raise SystemExit(main())
