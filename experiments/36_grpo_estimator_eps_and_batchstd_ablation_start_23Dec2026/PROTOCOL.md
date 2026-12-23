# Experiment 36 Protocol: 8-Estimator GRPO `ε`-Stabilizer & Batch-Std Ablation

- **Scope:** All `43,008` deduplicated Exp 25 rollouts (`7` runs × `48` updates × `16` groups × `G=8`, `veribench@1.3`, `no DT`, D-013 train split).
- **Estimators compared on identical rollout groups:**
  1. `Std-GRPO (eps=1e-8)`: $(r_i - \bar r)/(\sigma_g + 10^{-8})$
  2. `Std-GRPO (eps=1e-4, trl/verl default)`: $(r_i - \bar r)/(\sigma_g + 10^{-4})$
  3. `Std-GRPO (eps=1e-2)`
  4. `Std-GRPO (eps=5e-2)`
  5. `Std-GRPO (eps=1e-1)`
  6. `Batch-Std / REINFORCE++`: $(r_i - \bar r)/(\sigma_{\text{batch}} + 10^{-8})$ where $\sigma_{\text{batch}}$ is computed across all `128` centered rollouts in the update
  7. `Dr.GRPO`: $r_i - \bar r$
  8. `Strict-Gated Smooth`: `Std-GRPO` multiplied by $\mathbb{1}[\exists i, \text{strict}_i = 1]$
- **Formal companion:** Prove in Lean `4.18.0` (`0 sorry`, standard axioms only) the exact identity $\sum_i ((r_i - \bar r)/(\sigma + \varepsilon))^2 = G (\sigma/(\sigma + \varepsilon))^2$ (`eps_grpo_l2_sq_eq`) and the lower bound $\ge G/(1+c)^2$ whenever $\varepsilon \le c\sigma$ (`eps_grpo_hijacking_lower_bound`).
