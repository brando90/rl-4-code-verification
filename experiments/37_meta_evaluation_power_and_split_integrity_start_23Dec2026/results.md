# Experiment 37 Results: 2-Domain Quantitative Meta-Evaluation (Math 14B + RG), Exact Power/MDE Curves, and Split/A12 Cell Integrity

- **Date:** 12-23-2026
- **Artifact:** [results/e37_summary.json](results/e37_summary.json) (`$0.00` spend, sealed test content untouched; every number below verified 1-to-1 against `e37_summary.json`)

## 1. 2-Domain Quantitative Meta-Evaluation (Math 14B + RG) with MDP & Lean Qualitative Regimes

Normalized top-1 regret is computed **per budget** on Math 14B (`mean_b(regret_b / span_b)` across $C \in \{8, 16, 24\}$M with spans `3.77, 6.79, 6.29` pp) and `regret / span` on Reasoning Gym (`span = 0.5057`):

| Selector | Fitted Params | Math 14B Per-Budget Norm. Regret (Pair Acc) | RG 16-Env Norm. Regret (Pair Acc) | **Mean 2-Domain Norm. Regret** | Synthetic MDP (Nights 3–5, Qualitative) | Lean Exp 26 Starvation (`LL_s0`, Single-Seed Calibration) |
|---|---:|---:|---:|---:|---|---|
| **`S_MM(rho, H; rho0=2)`** *(unfitted, fixed $\rho_0=2$)* | **0** | **`0.0422`** (`0.611`) | **`0.1610`** (`0.683`) | **`0.1016`** (**2.24× < Eq. 7**) | Starvation-safe | **Ranks `LL` last (`5/5`)** |
| `H_only` | 0 | `0.0422` (`0.611`) | `0.1610` (`0.683`) | `0.1016` | No $\rho$ gate | Fails when $H$ high at $\rho \to 0$ |
| `eq7_frozen` (Math 14B) | 5 | `0.0422` (`0.778`) | `0.4127` (`0.667`) | `0.2275` | Negative rank (`-0.10`, `-0.21`), N3 regret `10.78` vs `4.42` rand | **Ranks `LL` `#1` (`+10.70 pp` vs `-1.34 pp` obs., calibration err `-12.04 pp`)** |
| `rho_only` | 0 | `0.7773` (`0.444`) | `0.0799` (`0.408`) | `0.4286` | Fails | Picks `HH` |
| `Random` | 0 | `0.4817` (`0.500`) | `0.3898` (`0.500`) | `0.4357` | N3 regret `4.42` | — |

**Scope & sensitivity notes:** Across the two quantitative panels (Math 14B + RG), unfitted `S_MM(rho0=2)` matches `H_only` identically (`0.1016`) and cuts mean normalized regret **`2.24×`** vs frozen 5-parameter Eq. 7 (`0.2275`) and `4.29×` vs random (`0.4357`), while trailing Eq. 7 on Math 14B pairwise rank accuracy (`0.611` vs `0.778`). Note honestly that $\rho_0 = 2$ sits at the upper edge of Math 14B's optimal basin `[0.1, 2.0]` (at $\rho_0 = 3$, Math 14B regret jumps to `4.423` pp), and that single-seed `LL_s0` refutes Eq. 7's point calibration/starvation behavior (`+10.70` vs `-1.34 pp`) while full L3 pairwise ranking awaits the remaining 4 cells.

## 2. Exact Statistical Power / Minimum-Detectable-Effect Analysis

### Exp 25 Bimodal Collapse (`50%` Collapse Rate, `5,000` MC Draws)
We report both two-sided permutation definitions: **absolute-difference** (`|mean(B) - mean(A)|`, whose minimum $p$ for asymmetric `(3, 4)` is `1/35 = 0.02857`) and **doubled one-sided** (`min(1, 2*min(p_L, p_R))`, whose minimum $p$ for `(3, 4)` is `2/35 = 0.05714`, yielding identically `0.00%` power at $\alpha=0.05$):

| Design $(n_A, n_B)$ | Permutations | Min $p$ (abs / doubled) | Power $\alpha=0.05$ (abs / doubled) | Power $\alpha=0.10$ (abs / doubled) |
|---|---:|---:|---:|---:|
| **`3 vs 4` (Exp 25)** | `35` | `0.02857` / `0.05714` | **`7.28%`** / **`0.00%`** | `23.06%` / `17.54%` |
| `4 vs 4` | `70` | `0.02857` / `0.02857` | `15.74%` / `15.74%` | `31.46%` / `31.46%` |
| `5 vs 5` | `252` | `0.00794` / `0.00794` | `30.36%` / `30.36%` | `44.56%` / `44.56%` |
| `6 vs 6` | `924` | `0.00216` / `0.00216` | `40.64%` / `40.64%` | `55.98%` / `55.98%` |
| `8 vs 8` | `12,870` | `0.00016` / `0.00016` | **`56.50%`** / **`57.08%`** | `70.68%` / `71.10%` |

**Interpretation:** Under bimodal `50%` seed collapse, run-level permutation power at $\alpha=0.05$ for `3 vs 4` is `0.00%` (doubled-tail) or `7.28%` (abs-diff), and reaches only `56.5%–57.1%` even at `8 vs 8` full RL runs — explaining quantitatively why Exp 25's `-21.00 pp` pooled difference yielded run-level $p = 0.286$ and why mechanistic Lean 4 proofs, `43,008`-rollout counterfactual replay, and matched-seed causal interventions (Exp 29C) are necessary alongside run-level tests.

### Exp 26 Five-Cell `× 3`-Seed Design (`seed SD = 10 pp`, `20,000` MC Draws, Exact $\alpha=0.05$ Calibration)
Evaluated with exact Studentized Range (**Tukey HSD**, $k=5, \text{df}=10, q_{0.95}=4.6543$) and one-way **ANOVA F-test** ($F_{4,10,0.95}=3.4781$), verified to hold exact $\approx 5.0\%$ Type-I error at `spread = 0.0 pp`:

| True Spread (pp) | L1 Tukey HSD Power ($\alpha=0.05$) | L1 ANOVA F Power ($\alpha=0.05$) | L3 $P(\text{Pair Acc} \ge 0.70)$ | L3 $P(\text{Pair Acc} \ge 0.80)$ |
|---:|---:|---:|---:|---:|
| **`0.0` (Null Type-I check)** | **`5.17%`** | **`5.15%`** | `24.34%` | `11.33%` |
| `10.0` | `11.72%` | `11.87%` | `69.37%` | `47.17%` |
| `15.0` | `21.22%` | `22.21%` | `86.27%` | `67.69%` |
| **`20.0`** | **`36.65%`** | **`38.15%`** | **`94.92%`** | **`83.03%`** |
| **`30.0`** | **`72.41%`** | **`74.87%`** | **`99.51%`** | **`96.58%`** |
| **`40.0`** | **`93.36%`** | **`94.72%`** | **`99.97%`** | **`99.43%`** |

## 3. Split & Exp 26 A12 Cell Integrity Verification (`veribench@1.3`, `896` Tasks)
- **Task-ID counts & overlaps:** `539` train, `135` validation, `222` sealed test (`896` total): **`0` train∩val**, **`0` train∩test**, **`0` val∩test** overlaps.
- **Problem-family `group_id` counts & overlaps:** `400` train groups, `100` validation groups, `164` sealed test groups: **`0` train∩val**, **`0` train∩test**, **`0` val∩test** `group_id` overlaps.
- **Exp 26 A12 cells (`fc26["cells"]`):** All 5 cells (`HH, HL, LH, LL, UNI`) contain exactly **`104`** tasks each, all 6 pairwise intersections across quadrants `{HH, HL, LH, LL}` are **`0`**, and **`0`** tasks fall outside the `539`-task training split.
