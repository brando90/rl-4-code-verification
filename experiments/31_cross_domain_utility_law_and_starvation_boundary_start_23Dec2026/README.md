# Experiment 31: Cross-Domain Utility Law Synthesis, Length-Confound Audit, and Starvation-Boundary Law

- **Experiment ID:** `31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Tests the central thesis of the ICML 2027 RL-for-code-verification paper — whether probe-time reward-signal coordinates $(\rho, H)$ predict held-out RL utility across domains once response-length confounds and the sparse-reward starvation boundary ($\rho \lesssim 1$) are modeled explicitly — and prospectively SHA-256-freezes a zero-parameter starvation-gated ranking for all unmeasured Exp 26 cells (`HH`, `LH`, `UNI`, `HL`) and Exp 28 (`4B`).
- **API Spend:** `$0.00` (CPU-only analysis over committed Exp 18c Reasoning Gym, frozen Math 14B, and Exp 26 VeriBench `veribench@1.3` probe artifacts; D-013 222-task test split untouched).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [scripts/analyze_e31.py](scripts/analyze_e31.py)
  - [results/e31_summary.json](results/e31_summary.json)
  - [forecasts/e31_prospective_e26_e28_forecast_12-23-2026.json](forecasts/e31_prospective_e26_e28_forecast_12-23-2026.json) (`sha256: 6db04ab2808b83941a7f6a40d1212dc65660def7d7f7dc25165e6531a371deeb`)
  - [results.md](results.md)

## Headline Findings (12-23-2026)

1. **Length-Confound Audit Demolishes Reviewer 2's Spurious-Proxy Objection (Exp 18c, 16 Reasoning Gym environments):**
   - Raw `rho` is strongly anti-correlated with response length (`Spearman(rho, mean_len) = -0.8353`), which makes frozen Math Eq. 7 (whose negative `-b log(rho)` term rewards long responses) track `mean_len` (`+0.7382`), whereas `H` is nearly orthogonal to length (`-0.1206`).
   - **Controlling for `mean_len`:** `H_only` strengthens to partial Spearman **`r = +0.6893` (95% CI `[+0.2113, +0.8923]`, exact permutation `p = 0.0047`)**, while frozen Math Eq. 7 collapses to non-significant **`r = +0.2202` (`[-0.2141, +0.6118]`, `p = 0.4176`)**.
   - **Controlling for both `mean_len` and `total_tok`:** `H_only` stays **`r = +0.6856` (`p = 0.0024`)**, and **`rho_only` flips sign from `-0.2500` raw to `+0.5309` (`p = 0.0326`)**!
2. **Operating-Regime Separation Explains the Cross-Domain Sign Paradox:**
   - Reasoning Gym (`Exp 18c`): $\rho \in [131.6, 18{,}224.2]$ (deeply saturated; every env has $\rho/(\rho+2) \ge 0.985$).
   - Math 14B (`PAPER_14B_CELLS`): $\rho \in [2.94, 29.13]$ (moderate-to-saturated; zero starved cells).
   - Lean 4 VeriBench `veribench@1.3` (`Exp 26`, Qwen3-1.7B SFT, `no DT`): $\rho \in [0.179, 55.914]$ (**crosses the $\rho < 1$ starvation boundary**, where linear $-b\log\rho$ diverges to $+\infty$ as proved in Exp 29A Theorem 5 and predicts `LL` as `#1` at `+10.70 pp`, already falsified by `LL_s0_BUDGET` at `-1.34 pp`).
3. **Zero-Parameter Michaelis–Menten Starvation-Gated Law $S_{\mathrm{MM}}(\rho, H; \rho_0{=}2) = \frac{\rho}{\rho + 2} H$:**
   - **Reasoning Gym (16 envs):** `0.6833` pairwise accuracy, `0.0814` top-1 regret (**2.56× lower regret** than Math Eq. 7's `0.2087`, and **2.42× lower** than random's `0.1971`).
   - **Math 14B (9 budget-matched cells):** `0.287 pp` mean top-1 regret (**tied with Math Eq. 7** with zero fitted parameters; **15.4× lower** than `rho_only`'s `4.423 pp`) and `0.6111` pairwise accuracy.
   - **Lean 4 Exp 26 (prospectively frozen SHA-256 before `HH`/`LH`/`UNI`/`HL` evals):** ranks **`HH > LH > UNI > HL > LL`** (exact inverse of Math Eq. 7's `LL > HL > UNI > LH > HH`).
