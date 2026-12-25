# Experiment 36 Results: Why Standard `ε`-Stabilized GRPO (`trl`/`verl`) and Group-Centered Batch-Std Fail to Cure Partial-Credit Hijacking

- **Date:** 12-23-2026
- **Artifact:** [results/e36_summary.json](results/e36_summary.json) (`43,008` Exp 25 rollouts, `$0.00` spend, `veribench@1.3`, `no DT`)
- **Formal Lean 4.18 Proofs (`0 sorry`, `[propext, Quot.sound]`):** `RL4CV.Theory.eps_grpo_l2_sq_eq` and `RL4CV.Theory.eps_grpo_hijacking_lower_bound` in [GRPOHijackingAndUtilityLaws.lean](../29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/lean/GRPOHijackingAndUtilityLaws.lean) (part of our **10 machine-checked scalar advantage-energy and functional identities**).
- **Variance / default-stabilizer notes:** Replay uses population std (`ddof=0`, matching $\sum \hat A_i^2 = G$ at $\varepsilon=0$). Note that Exp 25's own `loss_e20.py` already used $\varepsilon = 10^{-4}$ (giving `87.23%` true trainer all-fail scalar energy on `B_s2`, matching `trl`'s default $\varepsilon = 10^{-4}$, while `verl` defaults to $\varepsilon = 10^{-6}$). Changing from `ddof=0` to `trl`'s `ddof=1` scales every group uniformly by $(G-1)/G$ only at $\varepsilon = 0$; when $\varepsilon > 0$, $\sigma_1 = \sqrt{G/(G-1)}\,\sigma_0$ scales $\sigma$ but not $\varepsilon$, slightly shifting all-fail shares across groups of different $\sigma$. The batch-std baseline normalizes group-centered differences $r_i - \bar r_g$ by the per-update batch standard deviation (`Group-Centered Batch-Std`).

## 1. Formal Proof Summary (`eps_grpo_hijacking_lower_bound`)

For any group $r \in F^G$ with standard deviation $\sigma > 0$ and additive denominator stabilizer $\varepsilon \ge 0$,
$$\sum_{i=1}^G \left(\frac{r_i - \bar r}{\sigma + \varepsilon}\right)^2 = G\left(\frac{\sigma}{\sigma + \varepsilon}\right)^2 \ge \frac{G}{(1 + c)^2} \quad \text{whenever } \varepsilon \le c\sigma.$$
In Exp 25's failing smooth runs, all-fail groups have mean $\sigma \approx 0.051\text{--}0.052$ (`median = 0.059`, vs `0.365–0.387` for strict-mixed groups). Under `trl`'s default $\varepsilon = 10^{-4}$ (and even more so under `verl`'s $\varepsilon = 10^{-6}$), $c = 10^{-4} / 0.05 \approx 0.002 \implies (1+c)^{-2} = 0.996$, retaining **`> 99%`** of full `Std-GRPO` hijacking energy.

## 2. Exact 8-Estimator Replay Across All `43,008` Exp 25 Rollouts

All-fail share of total squared $L_2$ advantage energy (and ratio cut vs `Std-GRPO` `eps=1e-8`) across all four smooth Arm B runs (every cell verified 1-to-1 against `results/e36_summary.json`; all 3 Arm A strict runs are identically `0.00%`):

| Estimator | `B_s0` (`49.86%`, esc.) | `B_s1` (`50.23%`, esc.) | **`B_s2` (`3.82%`, stalled)** | **`B_s3` (`15.65%`, collapsed)** | `B_s2` Ratio Cut |
|---|---:|---:|---:|---:|---:|
| `Std-GRPO (eps=1e-8)` | `63.01%` | `56.19%` | **`87.39%`** (`6.93×`) | **`80.08%`** (`4.02×`) | `1.00×` |
| **`Std-GRPO (eps=1e-4, trl default)`** | `62.12%` | `55.53%` | **`87.23%`** (`6.83×`) | **`79.88%`** (`3.97×`) | **`1.01×`** |
| `Std-GRPO (eps=1e-2)` | `44.85%` | `37.27%` | **`81.71%`** (`4.47×`) | **`72.24%`** (`2.60×`) | `1.55×` |
| `Std-GRPO (eps=5e-2)` | `24.56%` | `16.71%` | **`67.88%`** (`2.11×`) | **`55.89%`** (`1.27×`) | `3.28×` |
| `Std-GRPO (eps=0.10)` | `15.90%` | `9.82%` | **`56.50%`** (`1.30×`) | `44.17%` (`0.79×`) | `5.34×` |
| `Group-Centered Batch-Std` | `5.42%` | `5.72%` | `29.31%` (`0.41×`) | `18.13%` (`0.22×`) | `16.72×` |
| **`Dr.GRPO` (unnormalized)** | **`2.19%`** | **`1.12%`** | **`14.03%`** (`0.16×`) | **`9.84%`** (`0.11×`) | **`42.46×`** |
| **`Strict-Gated Smooth`** | **`0.00%`** | **`0.00%`** | **`0.00%`** (`0.00×`) | **`0.00%`** (`0.00×`) | **`∞`** |

**Takeaway:** Standard library stabilizers (`eps = 1e-4` in `trl`; `verl`'s `1e-6` is even smaller) cut all-fail hijacking by a negligible **`1.01×`** (`87.39% -> 87.23%` in `B_s2`, `80.08% -> 79.88%` in `B_s3`). Even `eps = 0.10` leaves `56.50%` of `B_s2`'s update energy in non-proving failures, and `Group-Centered Batch-Std` still leaves `29.31%` (`2.54×` higher all-fail-to-strict ratio than `Dr.GRPO`: `0.4145` vs `0.1632`) because early all-fail updates have small batch std. Only removing per-group variance division (`Dr.GRPO`: **`36.9×–113.5×`** cut) or gating partial credit on strict success (`Strict-Gated`: **`0.00%`**) eliminates variance-amplified hijacking cleanly.
