# Experiment 36: 8-Estimator GRPO (`ε`-Stabilized & Batch-Std/REINFORCE++) Ablation + Lean 4 Theorem 5A/5B

- **Experiment ID:** `36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Answers Reviewer 2's #1 algorithmic objection to Experiment 29 — *"Why not keep standard GRPO and simply add a denominator stabilizer $\varepsilon$ (like `trl`/`verl`'s default `1e-4`) or switch to batch-level std normalization (`REINFORCE++`)?"*
- **API Spend:** `$0.00` (exact replay across all `43,008` deduplicated Exp 25 rollouts + machine-checked Lean `4.18.0` formal proofs; D-013 `222`-task test split sealed).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [scripts/replay_e36_estimators.py](scripts/replay_e36_estimators.py)
  - [results/e36_summary.json](results/e36_summary.json)
  - Lean 4.18 Theorems 5A & 5B (`0 sorry`, `[propext, Quot.sound]`): [../29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/lean/GRPOHijackingAndUtilityLaws.lean](../29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/lean/GRPOHijackingAndUtilityLaws.lean)
  - [results.md](results.md)
