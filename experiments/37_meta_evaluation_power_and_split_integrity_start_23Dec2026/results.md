# Experiment 37 Results: Unified 4-Domain Meta-Evaluation, Power/MDE Curves, and Split Integrity

- **Date:** 12-23-2026
- **Artifact:** [results/e37_summary.json](results/e37_summary.json) (`$0.00` spend, D-013 sealed test content untouched)

## 1. Unified 4-Domain Selector Meta-Evaluation (Normalized Top-1 Regret = Regret / Domain Span)

| Selector | Params | Math 14B Norm. Regret (Pair Acc) | RG 16-Env Norm. Regret (Pair Acc) | **Mean Norm. Regret (Math+RG)** | Synthetic MDP (Nights 3–5) | Lean Exp 26 Starvation (`LL`) |
|---|---:|---:|---:|---:|---|---|
| **`S_MM(rho, H; rho0=2)`** | **0** | **`0.0511`** (`0.611`) | **`0.1610`** (`0.683`) | **`0.1060`** (**2.19× < Eq. 7**) | Starvation-safe | **Ranks `LL` last (`5/5`)** |
| `H_only` | 0 | `0.0511` (`0.611`) | `0.1610` (`0.683`) | `0.1060` | No $\rho$ gate | Fails when $H$ high at $\rho \to 0$ |
| `eq7_frozen` (Math 14B) | 5 | `0.0511` (`0.778`) | `0.4127` (`0.667`) | `0.2319` | Negative rank (`-0.10`, `-0.21`), N3 regret `10.78` vs `4.42` rand | **Ranks `LL` `#1` (`+10.70 pp` vs `-1.34 pp` obs., error `-12.04 pp`)** |
| `rho_only` | 0 | `0.7875` (`0.444`) | `0.0799` (`0.408`) | `0.4337` | Fails | Picks `HH` |
| `Random` | 0 | `0.4837` (`0.500`) | `0.3898` (`0.500`) | `0.4368` | N3 regret `4.42` | — |

## 2. Exact Statistical Power / Minimum-Detectable-Effect Analysis

### Exp 25 Bimodal Collapse (`50%` Collapse Rate, `5,000` MC Draws)
| Design $(n_A, n_B)$ | Permutations | Power ($\alpha = 0.05$) | Power ($\alpha = 0.10$) |
|---|---:|---:|---:|
| **`3 vs 4` (Exp 25)** | `35` | **`7.9%`** | `23.6%` |
| `4 vs 4` | `70` | `14.9%` | `31.1%` |
| `5 vs 5` | `252` | `30.6%` | `44.7%` |
| `6 vs 6` | `924` | `40.1%` | `56.2%` |
| `8 vs 8` | `12,870` | `56.1%` | `70.2%` |

**Interpretation:** Under bimodal `50%` seed collapse, even `8 vs 8` full RL runs achieve only `56.1%` run-level permutation power at $\alpha=0.05$ (`7.9%` at `3 vs 4`), explaining quantitatively why Exp 25's `-21.00 pp` pooled difference yielded run-level $p = 0.286$ and why our mechanistic Lean 4 proofs, `43,008`-rollout counterfactual replay, and matched-seed causal interventions (Exp 29C) are strictly necessary alongside run-level tests.

### Exp 26 Five-Cell `× 3`-Seed Design (`seed SD = 10 pp`, `5,000` MC Draws)
| True Spread (pp) | L1 Power (Approx.) | L3 $P(\text{Pair Acc} \ge 0.70)$ | L3 $P(\text{Pair Acc} \ge 0.80)$ |
|---:|---:|---:|---:|
| `5.0` | `34.1%` | `46.0%` | `26.5%` |
| `10.0` | `50.7%` | `69.7%` | `47.6%` |
| `15.0` | `70.9%` | `86.6%` | `68.1%` |
| **`20.0`** | **`85.9%`** | **`95.0%`** | **`83.5%`** |
| **`30.0`** | **`99.1%`** | **`99.6%`** | **`96.5%`** |

## 3. D-013 Split-Integrity Verification (`veribench@1.3`, `896` Tasks)
- **Task-ID counts & overlaps:** `539` train, `135` validation, `222` sealed test (`896` total): **`0` train∩val**, **`0` train∩test**, **`0` val∩test** overlaps.
- **Problem-family `group_id` counts & overlaps:** `400` train groups, `100` validation groups, `164` sealed test groups: **`0` train∩val**, **`0` train∩test**, **`0` val∩test** `group_id` overlaps (zero family leakage across splits).
