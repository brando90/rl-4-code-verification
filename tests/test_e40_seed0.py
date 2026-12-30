"""Exercise experiment 40's validation allowlist, paired test, and incomplete outcomes."""
import importlib.util
from pathlib import Path
import sys

import pytest

SCRIPTS = next((Path(__file__).resolve().parents[1] / "experiments").glob("40_drgrpo_*/scripts"))
spec = importlib.util.spec_from_file_location("e40_results", SCRIPTS / "verify_numbers.py")
v = importlib.util.module_from_spec(spec)
sys.path.insert(0, str(SCRIPTS))
spec.loader.exec_module(v)
sys.path.remove(str(SCRIPTS))


def test_plan_and_grid():
    assert len(v.check_plan()) == 135
    one = {"task_id": "x", "k": "0", "strict": "0"}
    assert v.grid([one], {"x"}, 1)[("x", 0)] == one
    for rows in ([], [one, one], [dict(one, k="1")], [dict(one, strict="")], [dict(one, task_id="y")]):
        with pytest.raises(ValueError):
            v.grid(rows, {"x"}, 1)


def test_group_weight_and_sign_flip_ties():
    # The known baseline has 2154 successes. Duplicated samples in the comparator
    # should yield zero paired difference, even with unequal cluster sizes.
    def cells(n):
        return {(t, k): {"strict": str(int(t * 16 + k % 16 < 1077)), "group_id": str(t % 100)}
                for t in range(135) for k in range(n)}
    dr, std = cells(16), cells(32)
    result = v.paired(dr, std, set(range(135)))
    assert result["p_two_sided"] == 1 and not result["strict_improvement"]
    assert result["delta_pp"]["ci95"] == [0, 0]
    dr[0, 0]["group_id"] = "wrong"
    with pytest.raises(ValueError):
        v.paired(dr, std, set(range(135)))


def test_unknowns_and_observed_failure():
    base = dict(strict="1", n_eval="2", n_pass="2", full="1", hidden_pass="1",
                b0_rc="0", m1_nothm_rc="0", m1_target_rc="1", status="TARGET_COUPLED")
    a = {("t", 0): dict(base, source_id="a"*64), ("u", 0): dict(base, source_id="b"*64,
         m1_target_rc="124", status="m1_target_timeout")}
    assert v.diagnostic(a, a)["joint_bounds"] == [1, 2]
    a["u", 0].update(n_pass="1", hidden_pass="0")
    assert v.diagnostic(a, a)["joint_bounds"] == [1, 1]
    a["t", 0]["b0_rc"] = "1"
    with pytest.raises(ValueError):
        v.diagnostic(a, a)


def test_compiler_receipt_integrity(tmp_path):
    import json
    spec = importlib.util.spec_from_file_location("e40_receipts", SCRIPTS / "check_receipts.py")
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    folder = tmp_path / "call_bound"
    folder.mkdir()
    for name in ("stdout.log", "stderr.log", "source_0.lean"):
        (folder / name).write_text("")
    digest = c.sha(folder / "stdout.log")
    entry = {"state": "TIMEOUT", "compiler": {"version": "Lean 4.22.0"},
             "context": {"cli_sha256": c.SCORER_HASH}, "stdout_sha256": digest,
             "stderr_sha256": digest, "sources": [{"sha256": digest, "snapshot": "source_0.lean"}],
             "setups": [], "stage": "initial_compile", "timed_out": True, "timeout_seconds": 600}
    (folder / "execution.json").write_text(json.dumps(entry))
    result = c.compiler_receipt(tmp_path)
    assert result["calls"] == {"initial_compile": 1}
    assert len(result["timeouts"]) == 1
    (folder / "stderr.log").write_text("changed")
    with pytest.raises(ValueError, match="Compiler log hash changed"):
        c.compiler_receipt(tmp_path)
