# Experiment 28: Qwen3-4B Lean `ρ–H` probe (Phase 0 of the L2 multi-scale law test, Sherlock, no DT)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/README.md>

**Goal link (Project Goal First):** Directly tests whether scaling the warm-start policy from Qwen3-1.7B (`4.44%` val pass@1, Exp 26) to Qwen3-4B (`8.98%` val pass@1, Exp 08 v26) opens non-degenerate `(ρ, H)` support across all four natural 2×2 Lean prompt quadrants on the 539 VeriBench V1 D-013 train tasks, providing the second scale's pre-RL measurements needed for the primary L2 cross-scale transfer test in the ICML 2027 paper.

- **Protocol (locked 12-23-2026):** [PROTOCOL.md](PROTOCOL.md)
- **Frozen prospective forecast:** [forecasts/e28_probe_forecast_12-23-2026.json](forecasts/e28_probe_forecast_12-23-2026.json)
- **Live results ledger:** [results.md](results.md)
- **Scripts:** [scripts/submit_e28.sh](scripts/submit_e28.sh), [scripts/gen_probe_e28.sbatch](scripts/gen_probe_e28.sbatch), [scripts/score_probe_e28.sbatch](scripts/score_probe_e28.sbatch), [scripts/collect_e28.sh](scripts/collect_e28.sh)
- **Compute & spend:** Sherlock `gpu` (`1× H100/L40S`) and `normal` CPU partitions (`sanmi` account), **`$0` paid API spend**, `no DT`, **test split sealed and untouched**.
