"""Exercise Wave 6 coverage and guarded H41A launcher with local receipts and synthetic fixtures."""

import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import subprocess
from itertools import combinations
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
E42 = ROOT / "experiments/42_h41b_strict_draw_budget_start_01Jan2027"


def load_script(name):
    spec = importlib.util.spec_from_file_location(f"e42_{name}", E42 / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def scripts():
    # Match normal script execution without permanently changing import paths.
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(E42))
        yield load_script("coverage"), load_script("guard_launcher")


@pytest.fixture
def matrix_fixture():
    labels = ("task_id", "group_id", "k", "strict", "truncated", "stated", "proved", "compiles", "examples")
    rows = []
    for k in range(16):
        strict = int(k in (0, 15))
        values = ("synthetic_a", "group_1", k, strict, int(k == 1), strict, strict, strict, strict)
        rows.append(dict(zip(labels, values)))
    totals = {"strict": 2, "strict_first": 1, "truncated": 1, "timeouts": 1,
              "timeouts_first": 0, "tasks_with_pass": 1}
    return labels, rows, totals


def csv_text(labels, rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, labels)
    writer.writeheader()
    writer.writerows(reversed(rows))
    return stream.getvalue()


def test_matrix_uses_indices_and_retains_failed_slots(scripts, matrix_fixture):
    coverage, _ = scripts
    labels, rows, totals = matrix_fixture
    matrix, groups, counts = coverage.strict_matrix(
        csv_text(labels, rows), {"synthetic_a"}, {("synthetic_a", 5)}, totals,
    )
    assert matrix == {"synthetic_a": (1, *([0] * 14), 1)}
    assert groups == {"synthetic_a": "group_1"}
    assert counts["truncated"] == counts["timeouts"] == 1


def test_truncation_overrides_an_archived_pass(scripts, matrix_fixture):
    coverage, _ = scripts
    labels, rows, totals = matrix_fixture
    rows[0]["truncated"] = rows[15]["truncated"] = "1"
    totals["truncated"] = 3
    matrix, _, counts = coverage.strict_matrix(
        csv_text(labels, rows), {"synthetic_a"}, {("synthetic_a", 5)}, totals,
    )
    assert not any(matrix["synthetic_a"])
    assert counts["strict"] == counts["truncated_archived_passes"] == 2
    assert counts["archived_tasks_with_pass"] == 1
    assert counts["actual_strict_passes"] == 0


@pytest.mark.parametrize(("change", "message"), [
    ("duplicate", "duplicate"), ("missing", "Incomplete"), ("foreign", "Foreign"),
    ("group", "task group"), ("score", "nonbinary"), ("compiler", "disagrees"),
    ("timeout_pass", "timeout was scored as a pass"), ("timeout_foreign", "Foreign timeout"),
])
def test_rejects_inconsistent_receipts(scripts, matrix_fixture, change, message):
    coverage, _ = scripts
    labels, rows, totals = matrix_fixture
    timeouts = {("synthetic_a", 5)}
    if change == "duplicate":
        rows[0]["k"] = 1
    elif change == "missing":
        rows.pop()
    elif change == "foreign":
        rows[0]["task_id"] = "foreign"
    elif change == "group":
        rows[0]["group_id"] = "group_2"
    elif change == "score":
        rows[0]["strict"] = ""
    elif change == "compiler":
        rows[0]["compiles"] = "0"
    elif change == "timeout_pass":
        timeouts.add(("synthetic_a", 0))
    elif change == "timeout_foreign":
        timeouts.add(("foreign", 5))
    with pytest.raises(ValueError, match=message):
        coverage.strict_matrix(csv_text(labels, rows), {"synthetic_a"}, timeouts, totals)


@pytest.mark.parametrize("k", [1, 2, 4, 8, 16])
def test_exact_coverage_agrees_with_subset_enumeration(scripts, k):
    coverage, _ = scripts
    for successes in (0, 1, 8, 15, 16):
        row = (0,) * (16 - successes) + (1,) * successes
        brute_force = sum(any(row[i] for i in subset) for subset in combinations(range(16), k))
        assert coverage.favorable_subsets(successes, k) == brute_force
    dr = (0,) * 15 + (1,)
    gate = (1,) + (0,) * 15
    values = dict(zip(coverage.BUDGETS, coverage.paired_numerators(dr, gate)))[k]
    assert values[5] == 0
    assert (values[4] < 0) == (k < 16)


def test_group_bootstrap_keeps_pairing_and_task_weights(scripts, monkeypatch):
    coverage, _ = scripts
    draws = iter([0, 0, 0, 1, 1, 1])

    class FixedRandom:
        def __init__(self, seed):
            assert seed == 4101

        def randrange(self, size):
            assert size == 2
            return next(draws)

    monkeypatch.setattr(coverage.random, "Random", FixedRandom)
    groups = {"a": "group_1", "b": "group_1", "c": "group_2"}
    dr = {"a": (1,) * 16, "b": (0,) * 16, "c": (0,) * 16}
    gate = {"a": (0,) * 16, "b": (0,) * 16, "c": (1,) * 16}
    result = coverage.bootstrap(dr, gate, groups, replicates=3)
    # Group resamples have gaps +50, 0 and −100 points, with 4, 3 and 2 tasks.
    for k in coverage.BUDGETS:
        assert result[k]["prefix_delta"]["exact_share"] == "0"
        assert result[k]["prefix_delta"]["ci95_pct_or_pp"] == pytest.approx([-95, 47.5])
        assert result[k]["prefix_delta"] == result[k]["uniform_delta"]
        assert result[k]["prefix_minus_uniform_delta"]["ci95_pct_or_pp"] == [0, 0]


def test_production_aggregate_matches_frozen_output(scripts):
    coverage, _ = scripts
    result = json.loads(json.dumps(coverage.analyze()))
    assert result == json.loads((E42 / "coverage.json").read_text())
    assert result["full_budget_paired_counts"] == {
        "both": 83, "centered_only": 23, "standardized_gated_only": 3, "neither": 26,
    }
    table = result["strict_task_coverage"]
    assert table["16"]["prefix_dr"]["covered_tasks"] == 106
    assert table["16"]["prefix_gate"]["covered_tasks"] == 86
    assert table["16"]["prefix_delta"] == table["16"]["uniform_delta"]
    assert table["1"]["uniform_delta"]["exact_share"] == "403/1080"
    assert result["archived_joint"]["pass_bounds"] == {"dr": [143, 159], "gate": [48, 55]}


ARTIFACTS = ("log.jsonl", "rollouts.jsonl", "raw.jsonl", "ckpt_u048/model/model.safetensors")
SLOTS = [(seed, arm) for seed in (41, 42, 43, 44)
         for arm in (("std", "ctr") if seed % 2 else ("ctr", "std"))]


def write_slot(run):
    manifest = []
    for name in ARTIFACTS:
        path = run / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"fixture {name}\n")
        manifest.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {name}\n")
    done = {"arm": "B", "seed": int(run.name.removeprefix("B_s")), "update": 48,
            "generated_rollouts": 6144}
    (run / "RUN_DONE").write_text(json.dumps(done))
    (run / "verified.sha256").write_text("".join(manifest))
    return manifest


@pytest.fixture
def launcher(scripts, tmp_path):
    _, guard = scripts
    shell = guard.render()
    home, output, local_bin = (tmp_path / name for name in ("home", "runs", "bin"))
    (home / "venv/bin").mkdir(parents=True)
    local_bin.mkdir()
    calls = tmp_path / "calls"
    counter = tmp_path / "process_queries"

    def executable(path, body):
        path.write_text(body)
        path.chmod(0o755)

    executable(local_bin / "hostname", "#!/bin/sh\nprintf 'skampere2\\n'\n")
    executable(local_bin / "squeue", "#!/bin/sh\nexit 0\n")
    executable(local_bin / "flock", '#!/bin/sh\nexit "${LOCK_STATUS:-0}"\n')
    executable(local_bin / "sha256sum", """#!/bin/sh
if [ "$*" = "-c -" ]; then cat >/dev/null; exit 0; fi
exec "$REAL_SHA256SUM" "$@"
""")
    executable(local_bin / "nvidia-smi", """#!/bin/sh
case " $* " in
  *' --query-gpu=uuid '*) printf 'GPU-1234\n'; exit "${UUID_STATUS:-0}" ;;
  *' --query-gpu=name '*) printf '%s\n' "${GPU_NAME:-NVIDIA H200}"; exit "${NAME_STATUS:-0}" ;;
  *' --query-compute-apps=gpu_uuid,pid '*)
    printf '%s\n' "${PROCESS_INVENTORY:-}"; exit "${INVENTORY_STATUS:-0}" ;;
  *' --query-compute-apps=pid '*)
    n=0
    if [ -f "$COUNTER" ]; then read -r n < "$COUNTER"; fi
    n=$((n+1))
    printf '%s\n' "$n" > "$COUNTER"
    if [ "${GPU_STATE:-}" = busy ]; then printf '123\n'; fi
    if [ "${GPU_STATE:-}" = error ] || [ "$n" = "${FAIL_QUERY:-0}" ]; then exit 9; fi ;;
  *' --query-gpu=memory.free '*)
    printf '%s\n' "${GPU_MEMORY:-140001}"; exit "${MEMORY_STATUS:-0}" ;;
esac
""")
    executable(home / "venv/bin/python", """#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys
args = sys.argv[1:]
if args[:2] == ["-I", "-"]:
    # Run the embedded receipt check with the local interpreter.
    os.execv(sys.executable, [sys.executable, *args])
if args == ["-"]:
    sys.stdin.read()
    sys.exit(0)
with open(os.environ["CALLS"], "a") as stream:
    stream.write(json.dumps(args) + "\\n")
if "--run-root" in args:
    run = Path(args[args.index("--run-root") + 1]) / ("B_s" + args[args.index("--seed") + 1])
    done = dict(arm="B", seed=int(args[args.index("--seed") + 1]), update=48, generated_rollouts=6144)
    (run / "RUN_DONE").write_text(json.dumps(done))
    for name in ("log.jsonl", "rollouts.jsonl", "ckpt_u048/model/model.safetensors"):
        file = run / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text("synthetic\\n")
else:
    Path(args[args.index("--out") + 1]).write_text("x\\n" * 2160)
""")
    # Keep the launch wiring, but run fake children synchronously with no process groups.
    original = guard.blob(guard.LAUNCHER).decode()
    child = '    setsid "$@" &\n    owner=$!\n    wait "$owner"\n'
    assert shell.count(child) == original.count(child) == 1

    def run(arg, frozen=False, **settings):
        payload = original if frozen else shell
        for variable, path in (("H", home), ("OUT", output), ("export CUDA_HOME", tmp_path / "cuda")):
            assignment = f"{variable}={shlex.quote(str(path))}"
            payload, count = re.subn(
                rf"^{variable}=/[^\n]+$", lambda _, value=assignment: value,
                payload, flags=re.MULTILINE,
            )
            assert count == 1
        payload = payload.replace(child, '    "$@"\n')
        env = dict(os.environ, PATH=f"{local_bin}:{os.environ['PATH']}", CALLS=str(calls),
                   COUNTER=str(counter), REAL_SHA256SUM=shutil.which("sha256sum"), **settings)
        return subprocess.run(
            ["bash", "-s", "--", arg], cwd=tmp_path, input=payload, text=True,
            capture_output=True, env=env, timeout=15, check=False,
        )

    return run, output, calls


def test_wrapper_rejects_changed_source(scripts, monkeypatch):
    _, guard = scripts
    monkeypatch.setattr(guard, "blob", lambda _: b"#!/usr/bin/env bash\n")
    with pytest.raises(ValueError, match="digest mismatch"):
        guard.render()


def test_wrapper_preserves_recipe_and_child_control(scripts):
    _, guard = scripts
    frozen = guard.blob(guard.LAUNCHER).decode()
    shell = guard.render()
    for start, end in (
        ("set -euo pipefail", "nvidia-smi --query-gpu=index"),
        ('gpu=${1:', "uuid=$(nvidia-smi"),
        ('mkdir -p "$OUT"', "run_batch()"),
        ('    setsid "$@"', '        if [[ -f "$run/verified'),
        ("        # Never replace failed", "\n    done\ndone"),
    ):
        original = frozen[frozen.index(start):frozen.index(end, frozen.index(start))]
        assert original in shell


def test_check_requires_successful_inventory_and_writes_no_run_files(launcher):
    run, output, calls = launcher
    inventory = run("--check", PROCESS_INVENTORY="GPU-1234, 42\nGPU-1234, 456")
    assert inventory.returncode == 0
    assert inventory.stdout.splitlines().count("GPU-1234") == 1
    assert "GPU-1234, 42" not in inventory.stdout
    failed = run("--check", INVENTORY_STATUS="9")
    assert failed.returncode == 2
    assert "Compute-process inventory failed" in failed.stderr
    assert not output.exists() and not calls.exists()


@pytest.mark.parametrize("settings", [
    {"GPU_STATE": "error"}, {"GPU_STATE": "busy"}, {"GPU_NAME": "NVIDIA A100"},
    {"GPU_MEMORY": "140000"}, {"GPU_MEMORY": "invalid"}, {"UUID_STATUS": "9"},
    {"NAME_STATUS": "9"}, {"MEMORY_STATUS": "9"},
])
def test_ineligible_device_stops_before_owner_lock_or_child(launcher, settings):
    run, output, calls = launcher
    result = run("0", **settings)
    assert result.returncode == 2, result.stderr
    assert not output.exists() and not calls.exists()


def test_failed_process_query_between_train_and_decode_stops(launcher):
    run, output, calls = launcher
    result = run("0", FAIL_QUERY="3")
    assert result.returncode == 2
    assert "Compute-process query failed" in (output / "std/B_s41/generate.log").read_text()
    commands = [json.loads(line) for line in calls.read_text().splitlines()]
    assert len(commands) == 1 and "--adv-mode" in commands[0]
    assert not (output / "std/B_s41/verified.sha256").exists()
    assert not (output / "ctr").exists()


def test_owner_lock_blocks_children(launcher):
    run, _, calls = launcher
    assert run("0", LOCK_STATUS="1").returncode == 1
    assert not calls.exists()


@pytest.mark.parametrize("fault", [
    "short", "duplicate", "extra", "foreign", "malformed", "corrupt", "missing",
    "nul_digest", "nul_name", "blank_line", "aborted", "missing_done", "malformed_done",
    "wrong_seed", "wrong_arm", "wrong_update", "wrong_generated_rollouts", "external_artifact",
    "external_manifest", "external_done",
])
def test_bad_completion_stops_without_overwriting_or_advancing(launcher, fault):
    run, output, calls = launcher
    slot = output / "std/B_s41"
    manifest = write_slot(slot)
    if fault == "short":
        manifest.pop()
    elif fault == "duplicate":
        manifest[-1] = manifest[0]
    elif fault == "extra":
        manifest.append(manifest[0])
    elif fault == "foreign":
        manifest[-1] = "0" * 64 + "  ../../foreign\n"
    elif fault == "malformed":
        manifest[-1] = manifest[-1][1:]
    elif fault == "corrupt":
        (slot / "raw.jsonl").write_text("corruption fixture\n")
    elif fault == "missing":
        (slot / "raw.jsonl").unlink()
    elif fault == "nul_digest":
        manifest[0] = manifest[0][:8] + "\0" + manifest[0][8:]
    elif fault == "nul_name":
        manifest[2] = manifest[2].replace("raw.jsonl", "ra\0w.jsonl")
    elif fault == "blank_line":
        manifest.append("\n")
    elif fault == "aborted":
        (slot / "ABORT.json").write_text("{}")
    elif fault == "missing_done":
        (slot / "RUN_DONE").unlink()
    elif fault == "malformed_done":
        (slot / "RUN_DONE").write_text("{")
    elif fault.startswith("wrong_"):
        done = slot / "RUN_DONE"
        marker = json.loads(done.read_text())
        marker[fault.removeprefix("wrong_")] = 0
        done.write_text(json.dumps(marker))
    (slot / "verified.sha256").write_text("".join(manifest))
    if fault.startswith("external_"):
        target = {"external_artifact": "raw.jsonl", "external_manifest": "verified.sha256",
                  "external_done": "RUN_DONE"}[fault]
        source = slot / target
        sibling = output / "std/B_s42" / target
        sibling.parent.mkdir()
        source.rename(sibling)
        source.symlink_to(sibling)
    before = {path.relative_to(slot): path.read_bytes() for path in slot.rglob("*") if path.is_file()}
    result = run("0")
    assert result.returncode == 3, result.stderr
    assert "Retain and reconcile" in result.stderr
    assert not calls.exists() and not (output / "ctr").exists()
    assert before == {path.relative_to(slot): path.read_bytes() for path in slot.rglob("*") if path.is_file()}


def test_valid_complete_slots_skip_without_children(launcher):
    run, output, calls = launcher
    for seed, arm in SLOTS:
        slot = output / arm / f"B_s{seed}"
        manifest = write_slot(slot)
        (slot / "verified.sha256").write_text("".join(reversed(manifest)))
    result = run("0")
    assert result.returncode == 0, result.stderr
    assert not calls.exists()


def test_historical_defects_reproduce_only_in_frozen_control(launcher):
    run, output, calls = launcher
    for seed, arm in SLOTS:
        slot = output / arm / f"B_s{seed}"
        manifest = write_slot(slot)
        (slot / "verified.sha256").write_text(manifest[0])
    assert run("0", frozen=True, GPU_STATE="error").returncode == 0
    assert run("0", GPU_STATE="error").returncode == 2
    assert run("0").returncode == 3
    assert not calls.exists()


def test_valid_idle_device_runs_frozen_pair_order_and_rechecks_completed_slots(launcher):
    run, output, calls = launcher
    result = run("0")
    assert result.returncode == 0, result.stderr
    commands = [json.loads(line) for line in calls.read_text().splitlines()]
    assert len(commands) == 16
    for i, (seed, arm) in enumerate(SLOTS):
        train, decode = commands[2*i:2*i + 2]
        assert train[train.index("--seed") + 1] == str(seed)
        assert train[train.index("--adv-mode") + 1] == {"ctr": "drgrpo", "std": "std_grpo"}[arm]
        assert decode[decode.index("--label") + 1] == f"E41_{arm}_s{seed}_u48"
        assert (output / arm / f"B_s{seed}/verified.sha256").is_file()
    assert run("0").returncode == 0
    assert [json.loads(line) for line in calls.read_text().splitlines()] == commands
