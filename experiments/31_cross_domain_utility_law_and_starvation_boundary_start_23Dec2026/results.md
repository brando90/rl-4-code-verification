# Experiment 31 Results: Cross-Domain Utility Law, Length-Confound Partial Audit, and Starvation-Gated Forecast

- **Date:** 12-23-2026
- **Source script:** [scripts/analyze_e31.py](scripts/analyze_e31.py)
- **Raw artifact:** [results/e31_summary.json](results/e31_summary.json)
- **Frozen prospective forecast:** [forecasts/e31_prospective_e26_e28_forecast_12-23-2026.json](forecasts/e31_prospective_e26_e28_forecast_12-23-2026.json)
  - `sha256`: `6db04ab2808b83941a7f6a40d1212dc65660def7d7f7dc25165e6531a371deeb`
  - **Disclosure:** Exp 26 `LL_s0` (`-1.34 pp` at budget $C$, `no DT`, `veribench@1.3`) was observed prior to freezing this forecast; **all remaining Exp 26 cells (`HH`, `LH`, `UNI`, `HL`) across all 3 seed waves and all Exp 28 (`Qwen3-4B`) runs had zero held-out evaluations at freeze time.**

---

## 1. Operating Regimes Across Three Verifiable RL Domains

| Domain / Benchmark | Model Scale | $\rho$ Range (per 1M tok) | Starvation Regime ($\rho < 1$)? | Math Eq. 7 Behavior |
|---|---:|---:|---|---|
| Reasoning Gym (`Exp 18c`, 16 envs) | 1.5B | `[131.59, 18,224.22]` | No (deep plateau) | Tracks length (`+0.738`); `top1_regret = 0.2087` |
| Math (`PAPER_14B_CELLS`, 9 cells) | 14B | `[2.94, 29.13]` | No (above knee) | Fits in-domain (`pair_acc = 0.7778`, `regret = 0.287 pp`) |
| Lean 4 VeriBench `veribench@1.3` (`Exp 26`, `no DT`) | 1.7B SFT | `[0.179, 55.914]` | **Yes (`LL=0.179`, `HL=0.742`)** | **Diverges via $-b\log\rho$; predicts `LL` `#1` (`+10.70 pp`), falsified (`-1.34 pp`)** |

---

## 2. Length-Confound Partial-Spearman Audit (`Exp 18c`, 16 Reasoning Gym Envs)

> **12-25-2026 Mega QA Methodological Update (Collider-Free Pre-RL Length Control):** The original Exp 31 partial audit conditioned on post-RL training `mean_len` and `total_tok` from `results_18c.json` (`11/48` RG runs collapsed to 8-token outputs with negative gains and small budget overshoot, making post-RL length/tokens post-treatment mediators/colliders). The unified, collider-free primary audit in [Exp 34 `run_e34.py`](../34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/scripts/run_e34.py) ([`e34_summary.json`](../34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results/e34_summary.json)) controls strictly for **pre-RL probe length** (`mean_generated_tokens` from `envs_18a.jsonl`) using re-projected Freedman--Lane rank-permutation tests (`10,000` draws) and `10,000` bootstrap draws (note: `analyze_e31.py` also ran `10,000` bootstrap draws, not `2,000`).

### Primary Collider-Free Pre-RL Probe Length Audit (`envs_18a.jsonl`, `10,000` Re-Projected Permutations & Bootstraps)

| Predictor | Raw Spearman with Gain $U$ | Raw Spearman with Pre-RL Probe Length | Partial $r$ (ctrl Pre-RL Len) | 95% CI | Re-Projected Perm $p$ | 8-Way Dedup $p_{\mathrm{Holm}}$ (`9-way`) |
|---|---:|---:|---:|---|---:|---:|
| **`q_mixed_empirical`** | `+0.5235` | `-0.0824` | **`+0.6512`** | `[+0.1325, +0.8870]` | **`0.0096`** | `0.0768` (`0.0864`, NS) |
| **`H_only` / `S_MM(rho0=2)`** | **`+0.5441`** | **`+0.0206`** *(orthogonal)* | **`+0.6143`** | **`[+0.1119, +0.8713]`** | **`0.0167`** | `0.1169` (`0.1336`, NS) |
| `rho_only` | `-0.2500` | `-0.8706` *(strongly confounded)* | `+0.4212` | `[-0.4597, +0.7675]` | `0.1124` (NS) | `0.4496` (`0.4496`, NS) |
| **`eq7_frozen`** *(Math 14B)* | `+0.4824` | **`+0.9441`** *(near-collinear length proxy!)* | **`+0.0553`** | `[-0.4348, +0.6267]` | **`0.8483`** | `1.0000` (`1.0000`, NS) |

**Primary Interpretation (Collider-Free):** Controlling strictly for pre-RL probe length (`mean_generated_tokens`) shows that frozen Math Eq. 7 is nearly collinear with pre-RL rollout length ($r = +0.9441$) and **collapses completely to zero** once pre-RL length is removed ($r = +0.0553$ `[-0.4348, +0.6267]`, $p = 0.8483$). By contrast, $H$ / $S_{\mathrm{MM}}$ is orthogonal to pre-RL length ($+0.0206$) and retains a positive partial association ($r = +0.6143$, 95% CI `[+0.1119, +0.8713]` excluding zero, unadjusted $p = 0.0167$), though **0 of 8 deduplicated (0 of 9 total) selectors survive Holm--Bonferroni correction at $\alpha = 0.05$** (`q_mixed` $p_{\mathrm{Holm8}} = 0.0768$, `H_only`/`S_MM` $p_{\mathrm{Holm8}} = 0.1169$), and `rho_only`'s positive point estimate ($+0.4212$) is non-significant even unadjusted ($p = 0.1124$).

### Legacy Post-RL Diagnostic (Retained Strictly as Post-Treatment Sensitivity Check — NOT Primary Inference)

Controlling for post-RL training `mean_len` and `total_tok` (which are affected by RL length collapse in `11/48` runs and thus subject to post-treatment collider bias — e.g., inflating the zero-signal `smaller_model` baseline from $-0.0147$ to $+0.6599$) yields `H_only` $+0.6893$ (re-projected perm $p=0.0070, p_{\mathrm{Holm9}}=0.0560$ NS) / $+0.6856$ (`len+tok`, $p=0.0051, p_{\mathrm{Holm9}}=0.0408$), `rho_only` $+0.3062$ (`p=0.2631`) / $+0.5309$ (`p=0.0584` NS), and `eq7_frozen` $+0.2202$ (`p=0.4339`) / $+0.2191$ (`p=0.4319`). These post-RL numbers are reported strictly as a diagnostic sensitivity check and are NOT used for headline inference.

---

## 3. Zero-Parameter Selector Shootout & LOEO Validation

### Reasoning Gym (`Exp 18c`, 16 Envs; Random Expected Top-1 Regret = `0.1971`)

| Selector | Spearman | Kendall $\tau$ | Pair Acc | Top-1 Pick | Top-1 Regret | Top-3 Regret |
|---|---:|---:|---:|---|---:|---:|
| **`S_MM(rho, H; rho0=2)`** | **`+0.5441`** | **`+0.3667`** | **`0.6833`** | `rg/simple_equations/L0` | **`0.0814`** | `0.0404` |
| `S_MM(rho, H; rho0=1 or 5)` | `+0.5441` | `+0.3667` | `0.6833` | `rg/simple_equations/L0` | `0.0814` | `0.0404` |
| `H_only` | `+0.5441` | `+0.3667` | `0.6833` | `rg/simple_equations/L0` | `0.0814` | `0.0404` |
| `eq7_frozen` (Math 14B) | `+0.4824` | `+0.3333` | `0.6667` | `rg/mini_sudoku/L2` | `0.2087` | `0.0152` |
| `sqrt(rho) * H` | `-0.0529` | `0.0000` | `0.5000` | `rg/basic_arithmetic/L0` | `0.0404` | `0.0404` |
| `rho_only` | `-0.2500` | `-0.1833` | `0.4083` | `rg/basic_arithmetic/L0` | `0.0404` | `0.0404` |

### Leave-One-Environment-Out (LOEO) Regression on Reasoning Gym (`n = 16`)

| Fitted Model Family | LOEO RMSE | Spearman | Pair Acc | Top-1 Regret |
|---|---:|---:|---:|---:|
| `unconstrained_eq7_loeo` | `0.1645` | `+0.5500` | `0.6833` | `0.0814` |
| `mm_saturating_loeo` (`a + b * rho/(rho+rho0) * H`) | **`0.1624`** | `+0.4029` | `0.6167` | `0.0814` |
| `sign_constrained_loeo` | **`0.1624`** | `+0.4029` | `0.6167` | `0.0814` |
| `H_linear_loeo` | **`0.1624`** | `+0.4029` | `0.6167` | `0.0814` |

### Math 14B Budget-Matched Selection (`PAPER_14B_CELLS`, 9 cells across 3 budgets)

| Selector | Pairwise Acc | Mean Top-1 Regret (pp) |
|---|---:|---:|
| `eq7_frozen` (in-domain fitted) | `0.7778` | **`0.287`** |
| **`S_MM(rho, H; rho0=2)` (0 params)** | `0.6111` | **`0.287`** |
| `S_MM(rho, H; rho0=1)` (0 params) | `0.6111` | `0.287` |
| `H_only` (0 params) | `0.6111` | `0.287` |
| `S_MM(rho, H; rho0=5)` (0 params) | `0.4444` | `4.423` |
| `rho_only` (0 params) | `0.4444` | `4.423` |

---

## 4. Prospectively Frozen Exp 26 Ranking (`veribench@1.3`, `no DT`, Qwen3-1.7B SFT)

| Cell | Probe $\rho$ | Probe $H$ | Math Eq. 7 $\hat{U}$ (pp) | Eq. 7 Rank | $S_{\mathrm{MM}}(\rho_0{=}2)$ | $S_{\mathrm{MM}}$ Rank | Observed $U(C)$ (`no DT`) |
|---|---:|---:|---:|---:|---:|---:|---|
| **`HH`** | `55.9138` | `0.4011` | `-7.51` | `#5` | **`0.3872`** | **`#1`** | *Pending (unmeasured at freeze)* |
| **`LH`** | `20.4443` | `0.2221` | `-6.31` | `#4` | **`0.2023`** | **`#2`** | *Pending (`79.1%` trained)* |
| **`UNI`** | `9.9874` | `0.1351` | `-4.71` | `#3` | **`0.1126`** | **`#3`** | *Pending (unmeasured at freeze)* |
| **`HL`** | `0.7421` | `0.0160` | `+4.60` | `#2` | **`0.0043`** | **`#4`** | *Pending (unmeasured at freeze)* |
| **`LL`** | `0.1790` | `0.0064` | `+10.70` | `#1` | **`0.0005`** | **`#5`** | **`-1.34 pp` (`LL_s0`, 95% CI `[-2.81, +0.00]`)** |

**Pre-registered falsifiable predictions (`sha256: 6db04ab2...`):**
- **P31.1:** `HH` and `LH` achieve the highest held-out validation gains on Exp 26, beating `HL` and `LL` by $\ge +5.0\text{ pp}$ pooled.
- **P31.2:** Zero-parameter $S_{\mathrm{MM}}(\rho, H; \rho_0{=}2)$ achieves pairwise rank accuracy $\ge 0.70$ (`>= 7/10` pairs) on Exp 26 final held-out validation, beating frozen Math Eq. 7 by $\ge +0.30$ pairwise accuracy and cutting top-1 regret by $\ge 5.0\text{ pp}$.
- **P31.3:** Low-signal cells (`LL`, `HL`, $\rho < 1$) remain $< +3.0\text{ pp}$, while high-signal cells (`HH`, `LH`, $\rho > 18$) exceed $+10.0\text{ pp}$.
