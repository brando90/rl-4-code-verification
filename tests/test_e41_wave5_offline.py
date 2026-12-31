"""Exercise the H41A launcher and receipt checker using only synthetic run files."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess

import pytest


SCRIPT = next((Path(__file__).resolve().parents[1] / "experiments").glob("41_*/scripts/check_pair_receipts.py"))
SPEC = importlib.util.spec_from_file_location("pair_receipts", SCRIPT)
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


@pytest.fixture
def panel(monkeypatch):
    # Keep the full eight-arm test small while keeping the production grid and cap checks intact.
    for name, value in dict(UPDATES=2, GROUPS=2, DRAWS=2, VAL_DRAWS=2, PER_UPDATE=4, TRAIN_DRAWS=8).items():
        monkeypatch.setattr(CHECK, name, value)
    monkeypatch.setattr(CHECK, "RECIPE", dict(CHECK.RECIPE, G=2, groups_per_update=2, updates=2, rollout_budget=8))
    return {"train_a", "train_b"}, {"val_a", "val_b"}


def write_json(path, value):
    path.write_text(json.dumps(value) + "\n", encoding="utf-8")


def write_rows(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def manifest(run, seed, arm, ids):
    write_json(run / "run_manifest_1.json", dict(
        arm="B", adv_mode=CHECK.MODES[arm], seed=seed, model=f"{CHECK.HOME_PATH}/ckpt/step_658",
        pack=f"{CHECK.HOME_PATH}/e25/data/rl4cv_e08/pack_train539", debug_fake_advantage=False,
        reward_proxy=False, gpu="NVIDIA H200", host="skampere2", recipe=CHECK.RECIPE,
        sampler=CHECK.SAMPLER, versions=CHECK.VERSIONS, prompt_sha256={t: "a" * 64 for t in ids},
    ))


def mark_verified(run):
    (run / "verified.sha256").write_text("".join(
        f"{CHECK.sha256(run / name)}  {name}\n" for name in sorted(CHECK.FILES)
    ), encoding="utf-8")


def make_run(root, seed, arm, ids):
    train, val = ids
    run = root / arm / f"B_s{seed}"
    model = run / "ckpt_u048/model"
    model.mkdir(parents=True)
    (model / "model.safetensors").write_bytes(b"synthetic checkpoint")
    manifest(run, seed, arm, train)
    write_json(run / "RUN_DONE", dict(arm="B", seed=seed, update=CHECK.UPDATES,
                                      generated_rollouts=CHECK.TRAIN_DRAWS))
    train_rows, logs = [], []
    for u in range(1, CHECK.UPDATES + 1):
        for slot in range(CHECK.GROUPS):
            for k in range(CHECK.DRAWS):
                train_rows.append(dict(
                    update=u, batch=0, slot=slot, sample_idx=k, task_id=sorted(train)[slot % len(train)],
                    seed=((seed * 10007 + u) * 10007) * 1000 + slot * CHECK.DRAWS + k,
                    used_in_update=True, generated_tokens=CHECK.CAP if (slot, k) == (0, 0) else 3,
                    status="timeout" if (slot, k) == (0, 0) else "measured", truncated=(slot, k) == (0, 0),
                    finish_reason="length" if (slot, k) == (0, 0) else "stop",
                ))
        logs.append(dict(
            update=u, arm="B", seed=seed, groups=CHECK.GROUPS, dropped_groups=0,
            generated_rollouts_this_update=CHECK.PER_UPDATE, generated_rollouts_total=u * CHECK.PER_UPDATE,
            generated_tokens=CHECK.CAP + 3 * (CHECK.PER_UPDATE - 1), unresolved=1, truncated=1,
            train_gate_share=0.01, train_nonfinite_sequences=0, train_nonfinite_microbatches=0,
            train_nonfinite_logp_tokens=0, train_trained_sequences=0,
        ))
    write_rows(run / "rollouts.jsonl", train_rows)
    write_rows(run / "log.jsonl", logs)
    write_rows(run / "raw.jsonl", (dict(
        task_id=task, sample_idx=k, label=f"E41_{arm}_s{seed}_u48", backend="vllm",
        model=f"{CHECK.REMOTE_RUNS}/{arm}/B_s{seed}/ckpt_u048/model", sampling=dict(CHECK.DECODE, seed=91 * 100003 + k),
        system_prompt_sha256="b" * 64, prompt_sha256="c" * 64, prompt_tokens=CHECK.CONTEXT - CHECK.CAP,
        generated_tokens=CHECK.CAP if k == 0 else 12, truncated=k == 0, measured=k != 0,
        finish_reason="length" if k == 0 else "stop",
    ) for task in sorted(val) for k in range(CHECK.VAL_DRAWS)))
    mark_verified(run)
    return run


def test_archived_status_has_no_live_or_fresh_inference():
    report = CHECK.archived_status()
    assert report["archived_inventory_utc"] == "2026-12-31T06:48:17+00:00"
    assert report["archived_occupied_indices"] == list(range(8))
    assert report["live_capacity"] == report["live_ownership"] == report["live_inputs"] == "unverified"
    assert report["training_draws_per_slot"] == 6144
    assert report["training_token_cap_per_slot"] == 75_497_472
    assert report["validation_draws_per_slot"] == 2160
    assert report["joint_slots_per_slot"] == 270


def test_all_eight_receipts_and_failed_draws_retained(tmp_path, panel):
    for seed, arm in CHECK.SLOTS:
        make_run(tmp_path, seed, arm, panel)
    result = CHECK.inspect(tmp_path, *panel)
    assert result["verified_slots"] == 8
    assert result["matched_pairs"] == 4
    assert result["H41A"] == "pending"
    assert not result["reconcile"]
    assert [slot["training_unresolved"] for slot in result["slots"]] == [2] * 8
    assert [slot["validation_unmeasured"] for slot in result["slots"]] == [2] * 8
    assert [slot["validation_draws"] for slot in result["slots"]] == [4] * 8


def test_one_production_size_slot(tmp_path):
    panel = ({f"train_{i:03}" for i in range(539)}, {f"val_{i:03}" for i in range(135)})
    make_run(tmp_path, 41, "std", panel)
    result = CHECK.inspect(tmp_path, *panel)
    assert result["verified_slots"] == 1
    assert result["slots"][0]["training_draws"] == 6144
    assert result["slots"][0]["validation_draws"] == 2160
    assert result["matched_pairs"] == 0
    assert not result["reconcile"]


def test_empty_partial_failed_and_foreign_slots(tmp_path, panel):
    empty = CHECK.inspect(tmp_path, *panel)
    assert [r["state"] for r in empty["slots"]] == ["missing"] * 8
    (tmp_path / "std/B_s41").mkdir(parents=True)
    failed = tmp_path / "ctr/B_s41"
    failed.mkdir(parents=True)
    (failed / "ABORT.json").write_text("{}\n")
    (tmp_path / "ctr/B_s2").mkdir()
    make_run(tmp_path, 43, "std", panel)
    result = CHECK.inspect(tmp_path, *panel)
    assert [r["state"] for r in result["slots"]][:5] == ["partial", "failed", "missing", "missing", "verified"]
    assert result["unexpected_slots"] == ["ctr/B_s2"]
    assert result["out_of_order"] and result["reconcile"]
    assert (failed / "ABORT.json").read_text() == "{}\n"


@pytest.mark.parametrize(("name", "change", "error"), [
    ("verified.sha256", "shorten", "Incomplete checksum list"),
    ("verified.sha256", "traversal", "Malformed checksum list"),
    ("raw.jsonl", "tamper", "Missing or changed raw.jsonl"),
    ("raw.jsonl", "duplicate", "Wrong validation grid"),
    ("raw.jsonl", "drop", "Missing validation draws"),
    ("raw.jsonl", "extra_task", "Wrong validation grid"),
    ("raw.jsonl", "sample_seed", "Decode sampling mismatch"),
    ("raw.jsonl", "too_many_tokens", "Per-draw token cap"),
    ("raw.jsonl", "context", "Validation context"),
    ("raw.jsonl", "finish", "Validation finish flags disagree"),
    ("rollouts.jsonl", "sample_seed", "Wrong draw seed"),
    ("rollouts.jsonl", "too_many_tokens", "Per-draw token cap"),
    ("log.jsonl", "gate", "Mismatch gate exceeded"),
    ("log.jsonl", "nonfinite", "Nonfinite parameters"),
    ("log.jsonl", "tokens", "Update log mismatch"),
    ("run_manifest_1.json", "cap", "Training sampler mismatch"),
    ("run_manifest_1.json", "mode", "Training identity mismatch"),
    ("RUN_DONE", "update", "Training completion mismatch"),
])
def test_slots_fail_closed(tmp_path, panel, name, change, error):
    run = make_run(tmp_path, 41, "std", panel)
    path = run / name
    if change == "shorten":
        path.write_text(path.read_text().splitlines()[0] + "\n")
    elif change == "traversal":
        path.write_text("a" * 64 + "  ../foreign\n")
    elif change == "tamper":
        path.write_text(path.read_text() + "{}\n")
    elif name.endswith(".jsonl"):
        data = list(CHECK.rows(path))
        row = data[0]
        if change == "duplicate":
            data[1] = row
        elif change == "drop":
            data.pop()
        elif change == "sample_seed":
            row.get("sampling", row)["seed"] += 1
        elif change == "extra_task":
            row["task_id"] = "other_panel"
        elif change == "too_many_tokens":
            row["generated_tokens"] = CHECK.CAP + 1
        elif change == "context":
            row["prompt_tokens"] += 1
        elif change == "finish":
            row["measured"] = True
        elif change == "gate":
            row["train_gate_share"] = 0.01001
        elif change == "nonfinite":
            row["train_nonfinite_params_after_step"] = 1
        else:
            row["generated_tokens"] -= 1
        write_rows(path, data)
        mark_verified(run)
    else:
        data = CHECK.read_json(path)
        if change == "cap":
            data["sampler"]["max_new_tokens"] -= 1
        elif change == "mode":
            data["adv_mode"] = "strict_gated"
        else:
            data["update"] -= 1
        write_json(path, data)
    result = CHECK.inspect(tmp_path, *panel)
    assert result["slots"][0]["state"] == "invalid"
    assert error in result["slots"][0]["reason"]
    assert result["reconcile"] and result["matched_pairs"] == 0


@pytest.mark.parametrize("difference", ["training_prompt", "prompt_order", "validation_system", "validation_user"])
def test_individually_valid_slots_must_match_within_pair(tmp_path, panel, difference):
    make_run(tmp_path, 41, "std", panel)
    ctr = make_run(tmp_path, 41, "ctr", panel)
    if difference == "training_prompt":
        path = ctr / "run_manifest_1.json"
        data = CHECK.read_json(path)
        data["prompt_sha256"]["train_a"] = "d" * 64
        write_json(path, data)
    elif difference == "prompt_order":
        path = ctr / "rollouts.jsonl"
        write_rows(path, (dict(r, task_id="train_b" if r["task_id"] == "train_a" else "train_a")
                          for r in list(CHECK.rows(path))))
    else:
        path = ctr / "raw.jsonl"
        key = "system_prompt_sha256" if difference == "validation_system" else "prompt_sha256"
        write_rows(path, (dict(r, **{key: "d" * 64}) for r in list(CHECK.rows(path))))
    mark_verified(ctr)
    result = CHECK.inspect(tmp_path, *panel)
    assert result["verified_slots"] == 2
    assert result["matched_pairs"] == 0
    assert result["pair_checks"] == {41: False}
    assert result["reconcile"]


def test_matching_pairs_can_still_disagree_on_frozen_prompts(tmp_path, panel):
    for seed in (41, 42):
        for arm in CHECK.MODES:
            run = make_run(tmp_path, seed, arm, panel)
            if seed == 42:
                path = run / "run_manifest_1.json"
                data = CHECK.read_json(path)
                data["prompt_sha256"]["train_a"] = "d" * 64
                write_json(path, data)
    result = CHECK.inspect(tmp_path, *panel)
    assert result["matched_pairs"] == 2
    assert result["prompts_match_across_slots"] is False
    assert result["reconcile"]


def test_cli_exit_statuses_on_real_size_allowlist_without_outputs(tmp_path):
    result = subprocess.run(["python3", str(SCRIPT), "--runs", str(tmp_path)], text=True, capture_output=True)
    assert result.returncode == 1, result.stderr
    assert json.loads(result.stdout)["verified_slots"] == 0
    (tmp_path / "std/B_s41").mkdir(parents=True)
    result = subprocess.run(["python3", str(SCRIPT), "--runs", str(tmp_path)], text=True, capture_output=True)
    assert result.returncode == 2, result.stderr
    assert json.loads(result.stdout)["slots"][0]["state"] == "partial"


@pytest.fixture
def launcher(tmp_path):
    original = CHECK.experiment_blob("scripts/run_pairs.sh", CHECK.LAUNCHER).decode()
    assert subprocess.run(["bash", "-n"], input=original, text=True).returncode == 0
    h, out, bin_dir = [tmp_path / p for p in ("h", "pairs", "bin")]
    (h / "venv/bin").mkdir(parents=True)
    bin_dir.mkdir()
    capture = tmp_path / "capture.jsonl"

    def stub(path, script):
        path.write_text(script)
        path.chmod(0o755)

    stub(bin_dir / "hostname", "#!/bin/sh\necho skampere2\n")
    stub(bin_dir / "squeue", "#!/bin/sh\nexit 0\n")
    stub(bin_dir / "flock", '#!/bin/sh\nexit "${LOCK_STATUS:-0}"\n')
    stub(bin_dir / "sha256sum", """#!/bin/sh
case "$*" in
  '-c -') cat >/dev/null; exit "${HASH_STATUS:-0}" ;;
  '-c verified.sha256') exit 0 ;;
  *) for file do printf '%064d  %s\n' 0 "$file"; done ;;
esac
""")
    stub(bin_dir / "nvidia-smi", """#!/bin/sh
case " $* " in
  *' --query-gpu=uuid '*) echo GPU-fake ;;
  *' --query-gpu=name '*) echo "${GPU_NAME:-NVIDIA H200}" ;;
  *' --query-compute-apps=pid '*)
    if [ "${GPU_STATE:-free}" = busy ]; then echo 123; fi
    if [ "${GPU_STATE:-free}" = error ]; then exit 1; fi ;;
  *' --query-gpu=memory.free '*) echo "${GPU_MEMORY:-140001}" ;;
esac
""")
    stub(h / "venv/bin/python", """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
args = sys.argv[1:]
if args == ["-"]:
    sys.stdin.read()
    sys.exit(0)
with open(os.environ["CAPTURE"], "a") as stream:
    stream.write(json.dumps(args) + "\\n")
if "--run-root" in args:
    run = Path(args[args.index("--run-root") + 1]) / ("B_s" + args[args.index("--seed") + 1])
    if os.environ.get("TRAIN_FAIL") == "1":
        (run / "ABORT.json").write_text("{}")
        sys.exit(3)
    (run / "RUN_DONE").touch()
    (run / "ckpt_u048/model").mkdir(parents=True)
else:
    Path(args[args.index("--out") + 1]).write_text("x\\n" * 2160)
""")
    # Only sandbox paths and synchronous execution of the fake child differ from the frozen shell.
    shell = original.replace(CHECK.HOME_PATH, str(h)).replace(CHECK.REMOTE_RUNS, str(out))
    async_block = '    setsid "$@" &\n    owner=$!\n    wait "$owner"\n'
    assert shell.count(async_block) == 1
    shell = shell.replace(async_block, '    "$@"\n')

    def execute(arg, **settings):
        env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", CAPTURE=str(capture), **settings)
        return subprocess.run(["bash", "-s", "--", arg], cwd=tmp_path, input=shell, text=True,
                              capture_output=True, env=env, timeout=10)

    return execute, out, capture


def test_launcher_check_is_read_only(launcher):
    execute, out, capture = launcher
    assert execute("--check").returncode == 0
    assert not out.exists() and not capture.exists()


@pytest.mark.parametrize(("settings", "code"), [
    ({"GPU_STATE": "busy"}, 2),
    ({"GPU_NAME": "NVIDIA A100"}, 2),
    ({"GPU_MEMORY": "140000"}, 2),
    ({"HASH_STATUS": "1"}, 1),
    ({"LOCK_STATUS": "1"}, 1),
])
def test_launcher_guards_stop_before_first_child(launcher, settings, code):
    execute, _, capture = launcher
    assert execute("0", **settings).returncode == code
    assert not capture.exists()


def test_launcher_retains_failure_and_refuses_duplicate(launcher):
    execute, out, capture = launcher
    assert execute("0", TRAIN_FAIL="1").returncode == 3
    failed = out / "std/B_s41/ABORT.json"
    assert failed.read_text() == "{}"
    assert execute("0").returncode == 3
    assert len(list(CHECK.rows(capture))) == 1
    assert failed.read_text() == "{}"


def test_launcher_alternates_every_arm_with_frozen_arguments(launcher):
    execute, out, capture = launcher
    run = execute("0")
    assert run.returncode == 0, run.stderr
    commands = list(CHECK.rows(capture))
    assert len(commands) == 16
    for i, (seed, arm) in enumerate(CHECK.SLOTS):
        train, decode = commands[2*i:2*i+2]
        train_args = dict(zip(train[1::2], train[2::2], strict=True))
        decode_args = dict(zip(decode[2::2], decode[3::2], strict=True))
        CHECK.matches(train_args, {
            "--arm": "B", "--seed": str(seed), "--adv-mode": CHECK.MODES[arm], "--run-root": str(out / arm),
            "--updates": "48", "--groups-per-update": "16", "--dtype": "float16", "--lr": "5e-6",
            "--loss-scale": "16384", "--gate-share": "0.01", "--max-new-tokens": "12288",
        }, "Changed training arguments")
        CHECK.matches(decode_args, {
            "--label": f"E41_{arm}_s{seed}_u48", "--seed": "91", "--samples": "16", "--thinking": "on",
            "--max-tokens": "12288", "--max-model-len": "20480", "--temperature": "0.6", "--top-p": "0.95",
            "--top-k": "20", "--stop-token": "<|im_end|>", "--batch": "128", "--tensor-parallel-size": "1",
        }, "Changed validation arguments")
    assert execute("0").returncode == 0
    assert list(CHECK.rows(capture)) == commands


def test_launcher_compute_query_failure_is_a_live_blocker(launcher):
    execute, _, capture = launcher
    # Synthetic children only. A failed process query with empty output is indistinguishable
    # from an idle device in the frozen shell, so it cannot certify live eligibility.
    assert execute("0", GPU_STATE="error", TRAIN_FAIL="1").returncode == 3
    assert len(list(CHECK.rows(capture))) == 1
