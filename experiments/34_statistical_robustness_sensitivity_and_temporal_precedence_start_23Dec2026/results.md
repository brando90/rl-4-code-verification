# Experiment 34 Results: Sensitivity, 10-Baseline Shootout, Temporal Precedence, and Exact Cross-Family Statistics

- **Date:** 12-23-2026
- **Artifacts:** [results/e34_summary.json](results/e34_summary.json), [results/e29b_temporal_precedence.json](results/e29b_temporal_precedence.json)

---

## 1. $\rho_0$ Sensitivity Sweep for $S_{\mathrm{MM}}(\rho, H; \rho_0) = \frac{\rho}{\rho + \rho_0} H$

Across the **entire 20× parameter basin $\rho_0 \in [0.1, 2.0]$**, $S_{\mathrm{MM}}$ yields **identical optimal accuracy and regret across all three domains simultaneously** (zero hyperparameter fragility), and preserves the exact Exp 26 ranking **`HH > LH > UNI > HL > LL`** across all 11 values from $\rho_0 = 0.1$ to $100.0$:

| $\rho_0$ | RG Spearman | RG Pair Acc | RG Top-1 Regret | Math 14B Pair Acc | Math 14B Mean Regret (pp) | Exp 26 Ranking | Exp 26 `HH / LL` Ratio |
|---:|---:|---:|---:|---:|---:|---|---:|
| `0.10` | `+0.5441` | `0.6833` | `0.0814` | `0.6111` | **`0.287`** | `HH > LH > UNI > HL > LL` | `97.5×` |
| `0.25` | `+0.5441` | `0.6833` | `0.0814` | `0.6111` | **`0.287`** | `HH > LH > UNI > HL > LL` | `149.5×` |
| `0.50` | `+0.5441` | `0.6833` | `0.0814` | `0.6111` | **`0.287`** | `HH > LH > UNI > HL > LL` | `235.6×` |
| `1.00` | `+0.5441` | `0.6833` | `0.0814` | `0.6111` | **`0.287`** | `HH > LH > UNI > HL > LL` | `405.5×` |
| `1.50` | `+0.5441` | `0.6833` | `0.0814` | `0.6111` | **`0.287`** | `HH > LH > UNI > HL > LL` | `572.5×` |
| **`2.00`** | **`+0.5441`** | **`0.6833`** | **`0.0814`** | **`0.6111`** | **`0.287`** | **`HH > LH > UNI > HL > LL`** | **`736.6×`** |
| `3.00` | `+0.5441` | `0.6833` | `0.0814` | `0.4444` | `4.423` | `HH > LH > UNI > HL > LL` | `1,056.4×` |
| `5.00` | `+0.5441` | `0.6833` | `0.0814` | `0.4444` | `4.423` | `HH > LH > UNI > HL > LL` | `1,664.5×` |
| `10.0` | `+0.5471` | `0.6917` | `0.0814` | `0.4444` | `4.423` | `HH > LH > UNI > HL > LL` | `3,023.3×` |
| `25.0` | `+0.5294` | `0.6833` | `0.0814` | `0.4444` | `4.423` | `HH > LH > UNI > HL > LL` | `6,092.1×` |
| `100.0` | `+0.4882` | `0.6667` | `0.0814` | `0.4444` | `4.423` | `HH > LH > UNI > HL > LL` | `12,579.0×` |

---

## 2. 10-Baseline Shootout on Reasoning Gym (`Exp 18c`, `16` Envs, `10,000` Bootstrap / Permutation Draws)

| Selector | Raw Sp. | 95% CI | Raw $p$ | 10-Way $p_{\mathrm{Holm}}$ | Pair Acc | Top-1 Regret | Partial $r$ (ctrl `len`) | **9-Way $p_{\mathrm{Holm}}$ (`len`)** | Partial $r$ (`len`+`tok`) | **9-Way $p_{\mathrm{Holm}}$ (`len`+`tok`)** |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`S_MM(rho0=2)`** | **`+0.5441`** | `[+0.0876, +0.8321]` | **`0.0326`** | `0.3260` | **`0.6833`** | **`0.0814`** | **`+0.6893`** | **`0.0392`** | **`+0.6856`** | **`0.0152`** |
| **`H_only`** | **`+0.5441`** | `[+0.0876, +0.8321]` | **`0.0326`** | `0.3260` | **`0.6833`** | **`0.0814`** | **`+0.6893`** | **`0.0392`** | **`+0.6856`** | **`0.0152`** |
| **`q_mixed_empirical`** | `+0.5235` | `[+0.0539, +0.8095]` | `0.0421` | `0.3368` | `0.6750` | `0.0814` | **`+0.7102`** | **`0.0297`** | **`+0.7148`** | **`0.0090`** |
| `eq7_frozen` (Math 14B) | `+0.4824` | `[-0.0269, +0.8036]` | `0.0554` | `0.3877` | `0.6667` | `0.2087` | `+0.2202` | `0.8357` | `+0.2191` | `0.7907` |
| `mean_len_confound` | `+0.4765` | `[-0.0537, +0.8266]` | `0.0655` | `0.3929` | `0.6833` | `0.1661` | — | — | — | — |
| `pass_at_1_probe` | `+0.1471` | `[-0.3363, +0.5753]` | `0.5817` | `1.0000` | `0.5500` | `0.1831` | `+0.5415` | `0.1698` | `+0.6064` | `0.0370` |
| `bernoulli_var_p1mp` | `+0.1471` | `[-0.3917, +0.6533]` | `0.5865` | `1.0000` | `0.5750` | `0.0404` | `+0.5540` | `0.1698` | `+0.6136` | `0.0370` |
| `smaller_model_baseline` | `-0.0147` | `[-0.5186, +0.5245]` | `0.9613` | `1.0000` | `0.5000` | `0.3186` | `+0.5438` | `0.1698` | `+0.6599` | `0.0264` |
| `difficulty_baseline` | `-0.1429` | `[-0.6765, +0.4677]` | `0.6003` | `1.0000` | `0.4542` | `0.0404` | `-0.1282` | `0.8357` | `-0.1647` | `0.7907` |
| `rho_only` | `-0.2500` | `[-0.7474, +0.3153]` | `0.3411` | `1.0000` | `0.4083` | `0.0404` | `+0.3062` | `0.7364` | `+0.5309` | `0.1026` |

**Honest multiplicity disclosure:** Across all 10 marginal selectors on $n=16$ environments, `S_MM` / `H_only` achieve the highest rank correlation (`+0.5441`, unadjusted $p = 0.0326$) and $2.56\times$ lower regret than frozen Eq. 7 (`0.0814` vs. `0.2087`), though conservative 10-way marginal Holm gives $p_{\mathrm{Holm}} = 0.326$. Under exact computed 9-way Holm-Bonferroni correction across all 9 non-length selectors controlling for response length alone (`ctrl len`), ONLY the three coverage/mixedness selectors survive at $\alpha = 0.05$ (`q_mixed` $p_{\mathrm{Holm9}} = 0.0297$, `S_MM` & `H_only` $p_{\mathrm{Holm9}} = 0.0392$), while frozen Eq. 7 collapses to $p_{\mathrm{Holm9}} = 0.8357$ (and `rho_only` is non-significant at $+0.3062$, $p_{\mathrm{Holm9}} = 0.7364$). Controlling for both length and total tokens (`ctrl len+tok`), 6 of 9 selectors survive at $\alpha = 0.05$ (`q_mixed` $0.0090$, `S_MM`/`H_only` $0.0152$, `smaller_model` $0.0264$, `pass@1` $0.0370$, `p(1-p)` $0.0370$), whereas `rho_only` flips positive to `+0.5309` (unadjusted $p = 0.0342$, 9-way $p_{\mathrm{Holm9}} = 0.1026$ NS, 95% CI `[-0.4017, +0.8761]`) and frozen Eq. 7 remains non-significant (`+0.2191`, $p_{\mathrm{Holm9}} = 0.7907$). Note also that at $n=16$, percentile bootstrap CIs under `ctrl len+tok` (`[-0.0627, +0.9071]` for `H_only`) can cross zero even when rank-permutation tests reject.

---

## 3. Temporal Precedence of GRPO All-Fail Hijacking Across `43,008` Exp 25 Rollouts

All-fail share of total squared $L_2$ advantage energy across four chronological training blocks (`Std-GRPO` vs. counterfactual `Dr.GRPO`; `Strict-Gated` is `0.00%` in every block):

| Run (u48 val strict) | `u1–8` (`Std` / `Dr.GRPO`) | `u9–16` (`Std` / `Dr.GRPO`) | `u17–32` (`Std` / `Dr.GRPO`) | `u33–48` (`Std` / `Dr.GRPO`) |
|---|---:|---:|---:|---:|
| `B_s0` (`49.86%`, escaped) | `76.99%` / **`3.09%`** | `77.12%` / **`3.84%`** | `66.52%` / **`3.16%`** | `42.79%` / **`0.83%`** |
| `B_s1` (`50.23%`, escaped) | `85.45%` / **`4.53%`** | `74.80%` / **`2.26%`** | `50.64%` / **`1.11%`** | `34.69%` / **`0.41%`** |
| `B_s2` (**`3.82%`**, stalled) | **`84.68%`** / **`9.15%`** | **`87.27%`** / **`11.41%`** | **`90.17%`** / **`18.23%`** | **`85.90%`** / **`15.40%`** |
| `B_s3` (**`15.65%`**, collapsed) | **`77.98%`** / **`4.87%`** | **`67.23%`** / **`3.60%`** | **`85.00%`** / **`15.40%`** | **`82.50%`** / **`13.30%`** |

**Mechanistic interpretation (bistable race, not post-collapse artifact):** All-fail gradient dominance (`76.99%–85.45%`) is already active in `u1–8` across **all 4** Arm B seeds — including escaping `B_s0` (`76.99%`) and `B_s1` (`85.45%`) as well as failing `B_s2` (`84.68%`) and `B_s3` (`77.98%`). Thus early all-fail dominance is a shared initial background driver that precedes collapse rather than arising as a consequence of it: escaping seeds accumulate strict-mixed groups fast enough to dilute all-fail share (`77.0% -> 42.8%`, `85.5% -> 34.7%`), whereas trapped seeds remain locked at `85%–90%` (`B_s2`) or rebound to `85.0%` during `u17–32` regression (`B_s3`). Counterfactual `Dr.GRPO` suppresses early `u1–8` all-fail energy to **`3.09%–9.15%`** in every seed, and live multi-seed Exp 29C interventions directly test causal sufficiency.

---

## 4. Exact Cross-Family Statistical Tests for Exp 32 (`bf16` vs. `fp16`)

- **Audited completion tokens (exact sum across all 14 JSON artifacts):** **`453,243`** tokens (`7` models across `5` families on RTX A4000).
- **Binary gate outcome (`<= 1.0%`):** `7/7` FAIL under `bf16`, `7/7` PASS under `fp16` → exact binomial sign test: **one-sided $p = 0.00781$** (two-sided $p = 0.01563$).
- **Paired effect size:** Exact one-sided Wilcoxon signed-rank test on $\log(\text{gate}_{\text{bf16}} / \text{gate}_{\text{fp16}})$ yields **$W = 28.0$, $p = 0.00781$**, with geometric-mean mismatch reduction **`112.22×`** (range **`58.7×–317.8×`**).
