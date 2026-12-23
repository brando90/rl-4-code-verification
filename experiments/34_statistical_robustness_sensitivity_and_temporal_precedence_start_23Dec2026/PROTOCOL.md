# Experiment 34 Protocol: Statistical Bulletproofing Suite (Sensitivity, 10-Baseline Shootout, Temporal Precedence, Exact Cross-Family Tests)

- **Date:** 12-23-2026
- **API Spend:** `\$0.00` (deterministic CPU analysis over committed Exp 18c, Math 14B, Exp 25, Exp 26, and Exp 32 artifacts; test split sealed).

## Four Pre-Specified Checks
1. **$\rho_0$ Sensitivity Sweep:** Evaluate $S_{\mathrm{MM}}(\rho, H; \rho_0) = \frac{\rho}{\rho + \rho_0} H$ across an 11-point grid spanning 3 orders of magnitude ($\rho_0 \in \{0.1, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 25.0, 100.0\}$) on Reasoning Gym (Exp 18c, 16 envs), Math 14B (9 cells / 3 budgets), and Lean Exp 26 (5 cells).
2. **10-Baseline Shootout on Reasoning Gym:** Compare `S_MM(rho0=2)`, `H_only`, `eq7_frozen`, `q_mixed_empirical`, `pass_at_1_probe`, `bernoulli_var_p1mp`, `difficulty_baseline`, `smaller_model_baseline`, `rho_only`, and `mean_len_confound` with 10,000-draw bootstrap 95% CIs, 10,000-draw two-sided permutation $p$-values, and Holm-Bonferroni correction.
3. **Temporal Precedence of GRPO Hijacking (`Exp 29B`):** Partition all `43,008` Exp 25 rollouts into four sequential training blocks (`u1–8`, `u9–16`, `u17–32`, `u33–48`) and verify whether all-fail squared advantage energy under `Std-GRPO` already dominates (`> 75%`) in `u1–8` prior to `B_s2` stalling and `B_s3`'s `u17–32` regression, ruling out reverse causation.
4. **Exact Nonparametric Cross-Family `bf16` vs. `fp16` Tests (`Exp 32`):** Exact binomial sign test, exact Wilcoxon signed-rank test on $\log(\text{gate}_{\text{bf16}} / \text{gate}_{\text{fp16}})$, geometric mean reduction factor, and exact audited token sum across all 14 JSON artifacts.
