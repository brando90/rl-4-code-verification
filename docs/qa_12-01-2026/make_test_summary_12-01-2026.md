# CPU `make test` (`python -m pytest -q`) summary on a fresh clone of `main` — 12-01-2026 (1 Dec 2026)

**Doc link:** https://github.com/brando90/rl-4-code-verification/blob/main/docs/qa_12-01-2026/make_test_summary_12-01-2026.md

**As of:** 12-01-2026 (1 Dec 2026). **Harness and model:** Antigravity CLI (`agy`), Gemini 4 Carbon (high effort), running deterministic CPU `pytest` (`CUDA_VISIBLE_DEVICES=''`, API keys unset, zero model calls, no differential testing (`no DT`)) on `skampere2.stanford.edu` (CPython `3.12.3`, `uv 0.12.9`) from a fresh `main` clone at `a27c62cd92a4c02f42d08ca49d5da34665589cda`.

**TLDR:** Completed in **135.33 s (2 min 15 s)** against the 25-minute cap: **1,415 passed, 3 failed, 67 skipped, 0 errors** (`6 subtests passed`; full log: [`make_test_12-01-2026.log`](make_test_12-01-2026.log)). All 3 failures are **environment-only** (missing git-ignored `external/veribench`, `external/veribench_scorer`, and sibling `ultimate-utils` in a fresh clone without `make external`). Note: a strict `pip install -e ".[dev]"` venv without undeclared CPU test imports `scipy` and `psutil` halts during collection with **0 passed, 0 failed, 12 skipped, 78 errors** in `5.35 s` (`69` `scipy`, `9` `psutil`; log: [`make_test_strict_dev_12-01-2026.log`](make_test_strict_dev_12-01-2026.log)).

---

## 1. Counts summary (`python -m pytest -q`, CPU-only, RPS / CE / TVD `n/a`)

| Venv setup on fresh `main` clone (`a27c62cd`) | Passed | Failed | Skipped | Errors | Subtests passed | Wall time (25-min cap) | Exit code | Full log |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`-e ".[dev]"` + `scipy==1.18.1` + `psutil==7.2.2`** (`numpy==2.5.5`, `pytest==9.2.0`, `pyyaml==6.0.4`) | **1,415** | **3** | **67** | **0** | **6** | **135.33 s (complete)** | `1` | [`make_test_12-01-2026.log`](make_test_12-01-2026.log) |
| Strict `-e ".[dev]"` only (`pyproject.toml` at `a27c62cd` omitted `scipy`, `psutil`; commit `903658ba` adds them to the dev extras and a plain `.[dev]` run at HEAD has not been repeated) | `0` | `0` | `12` | `78` | `0` | `5.35 s` (collection abort) | `2` | [`make_test_strict_dev_12-01-2026.log`](make_test_strict_dev_12-01-2026.log) |

---

## 2. Failing tests in the full run (`3 failed, 0 errors`)

| Failing test | First error line in [`make_test_12-01-2026.log`](make_test_12-01-2026.log) | Environment-only? | Reason |
|---|---|---|---|
| `tests/test_e08_v3_native_continuation.py::test_locked_dependency_paths_exist` (`experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v3`) | `E       assert False` (`tests/test_e08_v3_native_continuation.py:316: AssertionError`) | **Yes (environment-only)** | Checks `native.REQUIRED_HASHES`, which includes git-ignored `external/veribench_scorer/scripts/scsc/*.py` and sibling repo `../../../../../../ultimate-utils/py_src/uutils/emailing.py` absent in a standalone fresh clone. |
| `tests/test_e13_evaluation_contract.py::test_real_frozen_prompt_builder_keeps_thinking_template_and_hashes` (`experiments/13_irt_scsc_factor_guided_vs_direct_pass1_rl_sft_qwen3_vbv1_d013`) | `E       FileNotFoundError: VeriBench checkout not found; run scripts/setup_external.sh or set VERIBENCH_ROOT to a checkout containing experiments/103_single_call_baselines_all_models_vbv1_vbv2_valkyrie_validated_fsc_judge/scripts/valkyrie_single_call_agent/single_call.py` | **Yes (environment-only)** | Requires git-ignored `external/veribench` (`make external`) or `$VERIBENCH_ROOT`. |
| `tests/test_e13_selected_publication.py::test_hosted_pack_uses_same_fixed_samples_and_never_needs_hidden_outcomes` (`experiments/13_irt_scsc_factor_guided_vs_direct_pass1_rl_sft_qwen3_vbv1_d013` / `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v2`) | `E   ModuleNotFoundError: No module named 'common'` (`judge_rl4cv_e08v2.py:49: ModuleNotFoundError`) | **Yes (environment-only)** | Imports `common` from `external/veribench/experiments/{100_...,103_...}/scripts`, absent without `external/veribench`. |

*(In the strict `-e ".[dev]"` collection log [`make_test_strict_dev_12-01-2026.log`](make_test_strict_dev_12-01-2026.log), all 78 collection errors have first error line either `E   ModuleNotFoundError: No module named 'scipy'` (69 modules) or `E   ModuleNotFoundError: No module named 'psutil'` (9 modules) — a `pyproject.toml` `[project.optional-dependencies].dev` omission at `a27c62cd` rather than a test-logic failure.)*

**TLDR-end:** [rl4cv: make test 12-01-2026] Fresh-clone CPU `pytest -q` finished in 135.33 s with 1,415 passed, 3 failed, 67 skipped, and 0 errors once undeclared `scipy` and `psutil` were installed (78 collection errors without them); all 3 failures are environment-only missing `external/` or sibling `ultimate-utils` checkouts.
