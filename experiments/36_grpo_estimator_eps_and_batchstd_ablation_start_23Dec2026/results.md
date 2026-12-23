# Experiment 36 Results: Why Standard `ε`-Stabilized GRPO (`trl`/`verl`) and Batch-Std Fail to Cure Partial-Credit Hijacking

- **Date:** 12-23-2026
- **Artifact:** [results/e36_summary.json](results/e36_summary.json) (`43,008` Exp 25 rollouts, `$0.00` spend, `veribench@1.3`, `no DT`)
- **Formal Lean 4.18 Proofs (`0 sorry`, `[propext, Quot.sound]`):** `RL4CV.Theory.eps_grpo_l2_sq_eq` and `RL4CV.Theory.eps_grpo_hijacking_lower_bound` in [GRPOHijackingAndUtilityLaws.lean](../29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/lean/GRPOHijackingAndUtilityLaws.lean) (expanding our machine-checked suite from `7` to **`9` theorems**).

## 1. Formal Proof Summary (`eps_grpo_hijacking_lower_bound`)

For any group $r \in F^G$ with standard deviation $\sigma > 0$ and additive denominator stabilizer $\varepsilon \ge 0$,
$$\sum_{i=1}^G \left(\frac{r_i - \bar r}{\sigma + \varepsilon}\right)^2 = G\left(\frac{\sigma}{\sigma + \varepsilon}\right)^2 \ge \frac{G}{(1 + c)^2} \quad \text{whenever } \varepsilon \le c\sigma.$$
In Exp 25's failing smooth runs, all-fail groups have mean $\sigma \approx 0.051\text{--}0.052$ (`median = 0.059`, vs `0.365–0.387` for strict-mixed groups). Under `trl`/`verl`'s default $\varepsilon = 10^{-4}$, $c = 10^{-4} / 0.05 \approx 0.002 \implies (1+c)^{-2} = 0.996$, retaining **`> 99%`** of full `Std-GRPO` hijacking energy!

## 2. Exact 8-Estimator Replay Across All `43,008` Exp 25 Rollouts

All-fail share of total squared $L_2$ advantage energy (and ratio cut vs `Std-GRPO` `eps=1e-8`) across all four smooth Arm B runs (all 3 Arm A strict runs are identically `0.00%` across every estimator):

| Estimator | `B_s0` (`49.86%`, esc.) | `B_s1` (`50.23%`, esc.) | **`B_s2` (`3.82%`, stalled)** | **`B_s3` (`15.65%`, collapsed)** | `B_s2` Ratio Cut |
|---|---:|---:|---:|---:|---:|
| `Std-GRPO (eps=1e-8)` | `63.01%` | `56.19%` | **`87.39%`** (`6.93×`) | **`80.08%`** (`4.02×`) | `1.00×` |
| **`Std-GRPO (eps=1e-4, trl/verl)`** | `62.53%` | `55.53%` | **`87.23%`** (`6.83×`) | **`79.88%`** (`3.97×`) | **`1.01×`** |
| `Std-GRPO (eps=1e-2)` | `45.32%` | `37.27%` | **`81.71%`** (`4.47×`) | **`72.24%`** (`2.60×`) | `1.55×` |
| `Std-GRPO (eps=5e-2)` | `23.72%` | `16.71%` | **`67.88%`** (`2.11×`) | **`55.89%`** (`1.27×`) | `3.28×` |
| `Std-GRPO (eps=0.10)` | `15.56%` | `9.82%` | **`56.50%`** (`1.30×`) | `44.17%` (`0.79×`) | `5.34×` |
| `Batch-Std / REINFORCE++` | `7.17%` | `5.72%` | `29.31%` (`0.41×`) | `18.13%` (`0.22×`) | `16.72×` |
| **`Dr.GRPO` (unnormalized)** | **`2.19%`** | **`1.12%`** | **`14.03%`** (`0.16×`) | **`9.84%`** (`0.11×`) | **`42.46×`** |
| **`Strict-Gated Smooth`** | **`0.00%`** | **`0.00%`** | **`0.00%`** (`0.00×`) | **`0.00%`** (`0.00×`) | **`∞`** |

**Takeaway:** Standard library stabilizers (`eps = 1e-4` in `trl`/`verl`) cut all-fail hijacking by a negligible **`1.01×`** (`87.39% -> 87.23%` in `B_s2`, `80.08% -> 79.88%` in `B_s3`). Even a huge `eps = 0.10` leaves `56.50%` of `B_s2`'s update energy in non-proving failures, and `Batch-Std / REINFORCE++` still leaves `29.31%` (`2.54×` higher ratio than `Dr.GRPO`) because early all-fail updates have small batch std. Only removing per-group variance division (`Dr.GRPO`: **`36.9×–113.5×`** cut) or gating partial credit on strict success (`Strict-Gated`: **`0.00%`**) eliminates variance-amplified hijacking cleanly.
