# Experiment 26: single-scale Lean test of the ρ–H law (2×2 + uniform cells, GRPO, Qwen3-1.7B Lean SFT, VeriBench V1 D-013)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/README.md>

**TLDR:** This is the first test of the repo's main hypothesis (ρ–H law transfer, `docs/PLAN.md` lines 52–54) in Lean. It runs 02B collapsed to one scale: 5 environments (paper-style 2×2 cells + uniform) built from pre-RL probes of the Exp 08 `step_658` Qwen3-1.7B Lean SFT policy, with the forecast frozen before training, then 15 GRPO runs (3 seeds) at a matched token budget, scored on D-013 validation with Lean-checked strict pass@1. It tests L1 (existence) and L3 (coefficient transfer); L2 (cross-scale) stays untested. Design locked 12-13-2026 after two-reviewer QA. See `PROTOCOL.md`, `RESULTS.md` (verdict), `PUBLISHABILITY.md`, `STATUS.md` (live run state).
