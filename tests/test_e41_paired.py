"""Check the Wave 4 frozen panel, pairing, missing outcomes and independent unit of analysis."""

import csv
import importlib.util
from pathlib import Path

import pytest

SCRIPT = next((Path(__file__).resolve().parents[1] / "experiments").glob("41_*/scripts/verify_numbers.py"))
spec = importlib.util.spec_from_file_location("e41", SCRIPT)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def audit(**kw):
    return dict(
        {
            "strict": "1",
            "n_eval": "3",
            "n_pass": "3",
            "full": "1",
            "hidden_pass": "1",
            "b0_rc": "0",
            "m1_nothm_rc": "0",
            "m1_target_rc": "1",
            "status": "TARGET_COUPLED",
        },
        **kw,
    )


def test_plan_and_panel():
    assert len(set(v.plan().values())) == 100


def test_no_credit_for_incomplete_or_surviving_proofs():
    assert v.joint(audit()) == (1, 1)
    assert v.joint(audit(full="0", hidden_pass="0")) == (0, 1)
    assert v.joint(audit(m1_target_rc="0", status="survived")) == (0, 0)
    assert v.joint(audit(b0_rc="124", status="timeout")) == (0, 1)
    assert v.joint(audit(n_pass="2", hidden_pass="0", full="0", b0_rc="124", status="timeout")) == (0, 0)
    assert v.joint({"strict": "0", "status": "not_strict"}) == (0, 0)
    with pytest.raises(ValueError):
        v.joint(audit(m1_target_rc="0"))


def test_grid_cannot_drop_or_replace_draws():
    r = {"task_id": "t", "k": "0", "strict": "1"}
    for rows in ([r, r], [r], [r, dict(r, task_id="u", k="1")], [r, dict(r, k="2")]):
        with pytest.raises(ValueError):
            v.grid(rows, {"t": "group"}, 2)


def test_paired_resampling_matches_constant_difference():
    panel = v.plan()
    dr = {t: (8, 1, 2) for t in panel}
    gate = {t: (4, 0, 1) for t in panel}
    result = v.bootstrap(panel, dr, gate)
    assert result["strict_delta_pp"] == {"point": 25, "ci95": [25, 25]}
    assert result["lower_delta_pp"]["ci95"] == [0, 0]
    assert result["upper_delta_pp"]["ci95"] == [100, 100]


def test_weight_by_resampled_task_count_not_groups():
    panel = v.plan()
    multi = max(set(panel.values()), key=list(panel.values()).count)
    dr = {t: (16, 2, 2) if g == multi else (0, 0, 0) for t, g in panel.items()}
    gate = {t: (0, 0, 0) for t in panel}
    result = v.bootstrap(panel, dr, gate)
    assert result["lower_delta_pp"]["point"] == pytest.approx(100 * list(panel.values()).count(multi) / 135)
    assert result["lower_delta_pp"]["ci95"][0] == 0


def test_pending_ambiguous_and_threshold_equality():
    p = {41: (18, 18, 0, 0), 42: (18, 18, 0, 0), 43: (18, 18, 0, 0)}
    assert v.fresh(p) == {"pairs": 3, "decision": "pending"}
    p[44] = (0, 0, 0, 0)
    assert v.fresh(p)["decision"] == "met"
    assert v.fresh(p)["lower_mean_pp"] == 5
    p[41] = (17, 18, 0, 0)
    assert v.fresh(p)["decision"] == "ambiguous"
    p[41] = (0, 0, 0, 0)
    p[42] = (200, 200, 0, 0)
    assert v.fresh(p)["decision"] == "missed"
    with pytest.raises(ValueError):
        v.fresh({2: (200, 200, 0, 0)})


def test_reproduce_frozen_summary():
    result = v.verify()
    assert result == v.read("summary.json")
    assert result["H41A"] == {"pairs": 0, "decision": "pending"}
    assert result["dr"]["lower"] - result["gate"]["upper"] == 88
    assert result["gate"]["timeouts_first"] == 2


def test_probe_failure_cannot_disappear_or_become_a_pass():
    with (v.D / "dr/audit.csv").open() as f:
        records = v.grid(csv.DictReader(f), v.plan(), 2)
    probes = v.read("dr/probes.json")
    details = v.read("probe_failures.json")["dr"]
    with pytest.raises(ValueError, match="Unexplained probe exit"):
        v.check_probe_failures("dr", records, probes, {})
    (entry,) = details.values()
    entry["fully_applicable"] = True
    with pytest.raises(ValueError, match="Incomplete check"):
        v.check_probe_failures("dr", records, probes, details)
