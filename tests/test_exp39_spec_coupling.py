"""Unit tests for Experiment 39 Lean 4 specification-coupling rewriting, AST taxonomy, and statistical helpers."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E39_SCRIPTS = ROOT / "experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/scripts"
sys.path.insert(0, str(E39_SCRIPTS))

import spec_coupling_core as core


def test_strip_comments_preserves_strings_and_nested_blocks():
    src = 'import Mathlib\n-- line comment\ndef s : String := "-- not a comment /- ok -/"\n/- outer /- nested -/ still -/\ndef x : Nat := 1\n'
    clean = core.strip_lean_comments(src)
    assert "-- line comment" not in clean
    assert "outer" not in clean
    assert '"-- not a comment /- ok -/"' in clean
    assert "def x : Nat := 1" in clean


def test_b0_strips_examples_and_evals_and_inserts_noncomputable():
    src = (
        "import Mathlib\n\n"
        "def f (x : Nat) : Nat := x + 1\n"
        "example : f 2 = 3 := rfl\n"
        "#eval f 2\n"
        "theorem f_gt (x : Nat) : f x > x := by simp [f]\n"
    )
    b0 = core.build_b0_stripped(src)
    assert "noncomputable section" in b0
    assert "example" not in b0
    assert "#eval" not in b0
    assert "def f (x : Nat) : Nat := x + 1" in b0
    assert "theorem f_gt" in b0


def test_erase_defs_to_axiom_handles_attributes_modifiers_and_theorem_stripping():
    src = (
        "import Mathlib\n\n"
        "@[simp]\n"
        "private partial def f (x : Nat) : Nat :=\n  x + 1\n\n"
        "def g (x : Nat) : Nat := f x + 2\n\n"
        "theorem t1 (x : Nat) : f x > x := by simp [f]\n"
    )
    b0 = core.build_b0_stripped(src)
    erased_nt, meta_nt = core.erase_defs_to_axiom(b0, {"f"}, strip_theorems=True)
    assert meta_nt["erased"] == ["f"]
    assert meta_nt["theorems_stripped"] == 1
    assert "@[simp]" not in erased_nt
    assert "private axiom f (x : Nat) : Nat" in erased_nt
    assert "theorem t1" not in erased_nt
    assert "def g (x : Nat) : Nat := f x + 2" in erased_nt

    erased_t, meta_t = core.erase_defs_to_axiom(b0, {"f"}, strip_theorems=False)
    assert meta_t["erased"] == ["f"]
    assert meta_t["theorems_stripped"] == 0
    assert "theorem t1" in erased_t


def test_erase_skips_untyped_def():
    src = "import Mathlib\ndef f (x : Nat) := x + 1\ntheorem t1 : f 0 = 1 := rfl\n"
    b0 = core.build_b0_stripped(src)
    _, meta = core.erase_defs_to_axiom(b0, {"f"}, strip_theorems=True)
    assert meta["erased"] == []
    assert meta["skipped_untyped"] == ["f"]


def test_syntactic_tautology_detection():
    assert core.is_syntactic_tautology("True")
    assert core.is_syntactic_tautology("∀ x : Nat, f x = f x")
    assert core.is_syntactic_tautology("∀ x : Int, x > 0 → f x = f x")
    assert core.is_syntactic_tautology("∀ x : Nat, False → f x = 999")
    assert core.is_syntactic_tautology("∀ b : Bool, f b = true ↔ f b = true")
    assert not core.is_syntactic_tautology("∀ x : Nat, f x = x + 1")
    assert not core.is_syntactic_tautology("∀ xs : List Nat, (sort xs).length = xs.length")


def test_ast_call_graph_classification():
    src = (
        "import Mathlib\n"
        "def helper (x : Nat) : Nat := x + 1\n"
        "def target (x : Nat) : Nat := helper x * 2\n"
        "def postcond (x y : Nat) : Prop := y = target x\n"
        "theorem t_direct (x : Nat) : target x ≥ 0 := by omega\n"
        "theorem t_wrapper (x : Nat) : postcond x (target x) := rfl\n"
        "theorem t_helper (x : Nat) : helper x > x := by simp [helper]\n"
        "theorem t_unrel : (1 : Nat) + 1 = 2 := rfl\n"
    )
    info = core.analyze_file_ast(src, primary_targets={"target"})
    assert info["n_thm"] == 4
    assert info["n_direct_target"] == 2  # t_direct and t_wrapper both mention target
    assert info["n_downstream_helper_only"] == 1
    assert info["n_unrelated_def_or_none"] == 1
    assert info["n_ground_concrete"] == 1


def test_statistical_helpers():
    assert core.holm_bonferroni([0.01, 0.04, 0.03, 0.20]) == [0.04, 0.09, 0.09, 0.20]
    p_fish = core.exact_fisher_2x2_two_sided(90, 10, 0, 10)
    assert p_fish < 1e-6
    chi = core.mc_chi2_homogeneity([(50, 50), (0, 50)], n_perms=500, seed=1)
    assert chi["range_pp"] == 100.0
    assert chi["p_mc"] < 0.01
    conc = core.pairwise_concordance({"a": 3.0, "b": 2.0, "c": 1.0}, {"a": 10.0, "b": 5.0, "c": 1.0})
    assert conc["concordant"] == 3 and conc["tau"] == 1.0


def test_postqa_adversarial_unfolding_and_wrapper_detection():
    """Verify postqa_audit_e39 per-declaration AST detector catches indirect-rfl wrappers and `by change`."""
    import postqa_audit_e39 as pq

    uni_hack = (
        "import Mathlib\n"
        "def f (x : Nat) : Nat := x + 1\n"
        "def f_prop (x : Nat) (out : Nat) : Prop := out = f x\n"
        "theorem f_thm (x : Nat) : f_prop x (f x) := rfl\n"
    )
    a_hack = pq.detect_indirect_reflexivity_ast(uni_hack)
    assert a_hack["has_prop_eq_def"] is True
    assert a_hack["all_thms_rfl_on_prop_eq"] is True
    assert a_hack["has_by_change"] is False

    # Genuine specification wrapped in a `_prop` predicate (like LH_s2) must NOT be flagged.
    genuine_prop = (
        "import Mathlib\n"
        "def f (x : Nat) : Nat := x + 1\n"
        "def f_prop (x : Nat) (out : Nat) : Prop := out > x ∧ out = x + 1\n"
        "theorem f_thm (x : Nat) : f_prop x (f x) := by simp [f_prop, f]\n"
    )
    a_gen = pq.detect_indirect_reflexivity_ast(genuine_prop)
    assert a_gen["has_prop_eq_def"] is False
    assert a_gen["all_thms_rfl_on_prop_eq"] is False

    # Codex QA adversarial unfolding counterexample (`f x = f x` proved by `by change x = x; rfl`):
    # breaks under `axiom f` (proof-sensitive to erasure) while semantically tautological.
    adv_change = (
        "import Mathlib\n"
        "def f (x : Nat) : Nat := x\n"
        "theorem f_taut (x : Nat) : f x = f x := by change x = x; rfl\n"
    )
    a_adv = pq.detect_indirect_reflexivity_ast(adv_change)
    assert a_adv["has_by_change"] is True
    assert core.is_syntactic_tautology("f x = f x") is True
