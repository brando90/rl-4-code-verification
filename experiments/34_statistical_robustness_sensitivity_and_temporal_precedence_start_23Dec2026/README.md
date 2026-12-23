# Experiment 34: Statistical Robustness, Hyperparameter Sensitivity, Baseline Shootout, and Temporal-Precedence Audit

- **Experiment ID:** `34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Closes all remaining Reviewer 2 statistical objections across Exps 29, 31, and 32: (1) proves $S_{\mathrm{MM}}(\rho, H; \rho_0)$ is insensitive across a 20× parameter basin $\rho_0 \in [0.1, 2.0]$ (zero cherry-picking), (2) benchmarks against 10 pre-RL selectors on Reasoning Gym with 10,000-draw CIs, permutation $p$-values, and Holm-Bonferroni correction, (3) establishes **temporal precedence** of `Std-GRPO` all-fail hijacking (`77%–85%` in `u1–8` BEFORE collapse) across all `43,008` Exp 25 rollouts, and (4) provides exact nonparametric significance tests for the Exp 32 cross-family `bf16` vs. `fp16` matrix (`453,243` audited tokens).
- **API Spend:** `$0.00` (CPU analysis over committed artifacts; D-013 test split untouched).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [scripts/run_e34.py](scripts/run_e34.py)
  - [results/e34_summary.json](results/e34_summary.json)
  - [results/e29b_temporal_precedence.json](results/e29b_temporal_precedence.json)
  - [results.md](results.md)
