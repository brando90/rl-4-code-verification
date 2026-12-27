**Bottom line: Choose (a), retain (f) descriptively, and leave HH_s0 aborted. The defensible verdict is INCONCLUSIVE (PARTIAL).**

### 1. Is this a real correctness stop?

Yes. The [trainer](file:///Users/brandomiranda/rl-4-code-verification/experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/scripts/train_e26.py) and abort record confirm that the gate fired as designed, before the optimizer step.

- The original uninterrupted failure rules out resume as the necessary cause.
- The gradual drift and six reproducible failures strongly suggest trajectory-dependent disagreement.
- The gate breach establishes a violation of the recipe’s tolerance. It does **not** establish that the importance weights were materially corrupted or identify the underlying numerical cause.

Treat it as a legitimate correctness stop with unresolved root cause.

### 2. Is the partial verdict valid?

**Yes, under the registered analysis rules.** Once UNI_s2 finishes, seeds 1 and 2 supply 10 balanced runs. Seed 0 remains useful for descriptive results, instability analysis and failure diagnostics. Exclude it entirely from confirmatory L1/L3.

There is an important statistical consequence I verified against the analysis code.

- **L1 cannot pass.** With two seeds, there are 105 distinct partitions. Your reported scores guarantee at least six partitions with spread at least as large as observed, giving **p ≥ 6/105 = 0.0571**. The spread exceeds the 3.7-point failure threshold, so L1 is inconclusive.
- **L3 must fail.** The frozen forecast ranks LL and HL highest. Both finish below the other three environments regardless of UNI_s2’s score, guaranteeing six incorrect pairs out of ten.

Consequently, the combined verdict remains **INCONCLUSIVE (PARTIAL)** even after UNI_s2 finishes, assuming your reported scores hold.

### 3. Ranked options

| Rank | Option | Assessment |
|---|---|---|
| 1 | **(a)** | Preserves registered analysis. |
| 2 | **(f)** | Valid descriptive supplement, outside confirmatory analysis. |
| 3 | (b) | Same recipe, negligible expected benefit. |
| 4 | (d) | Post-hoc trajectory selection. |
| 5 | (e) | Changes registered analysis. |
| 6 | (c) | Changes correctness criteria selectively after observing failure. |

### 4. Required disclosures

- All 15 planned runs, 14 completions if UNI_s2 succeeds, and 10 analyzed runs.
- Inherited gate, threshold, drift, six aborts, retry history and absence of an update-26 optimizer step.
- Potentially informative missingness, substantial seed variability and limited two-seed inference.
- Existing **post-probe amended (A12)** designation, including the reconstructed cells and original zero-signal quadrants. L2 remains untested.

One correction: your [existing evaluation](file:///Users/brandomiranda/rl-4-code-verification/experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/results/e26_5cell_analysis_12-26-2026.json) already reports HH_s0_u24 at **298/2,160 = 13.8%**, labeled 8.443M tokens (45.9% of C). Reconcile that with your 6.0M estimate before publication.

**TLDR-end:** [Exp 26: read-only second opinion] Accept the missing run. Preserve the gate and report the partial verdict. Nothing changed.
