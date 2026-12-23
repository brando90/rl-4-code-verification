# Experiment 30 Protocol: Proof-Substance Compression & Hidden Gold-Reference Behavioral Test Audit (Goodhart Check)

- **Experiment ID:** `30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Directly tests Reviewer 2's #1 objection against RL for formal verification — whether strict-compile/proof-only GRPO (`Exp 25`, `veribench@1.3`, `no DT`, Qwen3-1.7B SFT) achieves its `49.9%–61.1%` headline validation pass@1 through specification hacking / trivial-proof compression rather than functionally faithful verified implementations.
- **Benchmark Release & Hygiene:** `veribench@1.3`, `no DT`, **D-013 135-task validation split ONLY** (222-task D-013 test split strictly untouched and unreferenced). Zero paid API spend (`$0.00`; local Lean 4.22.0 CPU execution on SNAP).

## Two-Stage Design

### Stage 30A — Full 30,240-Rollout Structural & Specification-Compression Audit
- **Scope:** All `7` Exp 25 u48 validation runs (`A_s0`, `A_s1`, `A_s2`, `B_s0`, `B_s1`, `B_s2`, `B_s3`; `135` tasks × `32` samples = `4,320` cells/run; `30,240` cells total) plus Exp 26 `gate_u0` (`1,080` cells) and `LL_s0` (`2,160` cells at `C/2` and `C`).
- **Metrics:** Strict pass@1 (`agent_compiles ∧ agent_n_sorry==0 ∧ IC_pp==1 ∧ agent_n_thm>=1`), strict pass with theorem-count floors (`>= 1`, `>= 2`, `>= 3` kernel-honest theorems), `strict_0thm_pct`, mean theorems/examples/defs/lines/tactics on strict-passing files, and empty-`<think>` collapse rate (`think_chars <= 5`).

### Stage 30B — Frozen Hidden Gold-Reference Behavioral Test Evaluation (`adapter_v2` + `runtime_v2`)
- **Harness:** Exact frozen Experiment 12 v2 hidden behavioral test harness (`experiments/12_scsc_vs_hidden_gold_tests_vbv1_across_systems/expt_v2/scripts/{adapter_v2,runtime_v2}.py`) against the frozen `hidden_tests_manifest.json` (`10,534` hidden gold-reference input-output unit tests extracted from VeriBench gold implementations, never visible during SFT or RL training).
- **Panel:** All `135` D-013 validation tasks × `k ∈ {0, 1}` (`270` cells/run × `7` Exp 25 u48 runs = `1,890` cells), evaluating every compiling candidate (strict-passing and compiling non-strict) via `Runtime.evaluate()` in Lean 4.22.0 (`nice -n 10 lake env lean -j 1`, 120 s timeout per call).
- **Primary Metrics:**
  1. `strict_pass_rate` on the `270`-cell slice (`k ∈ {0, 1}`).
  2. `applicable_rate` (fraction of strict-passing cells where the frozen v2 adapter unambiguously maps the gold entry point and executes hidden tests).
  3. `hidden_all_pass_given_strict_and_app` (functional faithfulness of strict-passing RL proofs on unseen gold-reference behavioral tests).
  4. `hidden_all_pass_overall` (`hidden_all_pass / 270`, end-to-end verified + functionally correct rate).
  5. `goodhart_gap_pp = (strict_pass_rate - hidden_all_pass_overall) * 100`.
  6. **Key Causal Test (`A_s2` Theorem-Compression Audit):** Compare `A_s2` (`61.06%` headline, `0.28%` at `>= 3` thms) against `A_s0`, `A_s1`, `B_s0`, `B_s1` (`37.3%–50.6%` at `>= 3` thms) on conditional hidden behavioral pass rate `P(hidden_all_pass | strict & applicable)`.

## Pre-Registered Forecast
Frozen BEFORE running any Stage 30B Lean evaluation in `forecasts/e30_goodhart_forecast_12-23-2026.json` (+ `.sha256`).
