**Experiment 39 exposes a real and striking failure mode in Lean reinforcement learning. However, I found a Lean-checked counterexample to the audit’s semantic interpretation, two material preregistration discrepancies, and an incorrectly labeled token-matched comparison. My current recommendation is weak reject.**

I audited the requested local Wave 2 files independently, without consulting the other reviewer reports. I recomputed the statistics from the JSON receipts, inspected the execution and classification code, ran all seven Experiment 39 unit tests, and tested the erasure method directly with Lean 4.22.0.

**Read-only throughout. No files edited.**

One provenance qualification: GitHub `main` and local HEAD both resolved to [`9527ca3c`](https://github.com/brando90/rl-4-code-verification/commit/9527ca3cd96fdeb5890707cebb1132a3cb3276b4), the preregistration commit. The Wave 2 results and manuscript changes were present locally but remained uncommitted at audit time.

# A. Verified primary numbers

## A1. Experiment 39 — kernel specification coupling

Primary source: [e39_results.json](experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results/e39_results.json) · [results.md](experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md) · [PREREG.md](experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/PREREG.md)

I independently aggregated all 29 condition records and checked their reported rates and exact binomial confidence intervals.

| Quantity | Independently recomputed | Verdict |
|---|---:|---|
| Kernel-audit candidate cells | 8,640 | PASS |
| Strict candidate files | 2,724 | PASS |
| Evaluable files | 2,652 | PASS |
| Unmapped/untyped | 72 | PASS |
| Target-coupled | 2,490/2,652 = 93.89% | PASS |
| Helper-only | 2 | PASS numerically |
| Completely decoupled | 160 | PASS numerically |
| Excluding `UNI_s2` | 2,489/2,491 = 99.92% | PASS |
| Full-corpus theorem count | 77,807 | PASS |
| Gold controls | 132/132, 95% CI [97.24%, 100%] | PASS |
| Synthetic negatives | 0/10, 95% CI [0%, 30.85%] | PASS |
| `UNI_s2` coupling | 1/161 = 0.62%, CI [0.02%, 3.41%] | PASS |
| `UNI_s2` decoupling | 160/161 = 99.38% | PASS |
| `UNI_s2` joint verified pass | 1/270 = 0.37% | PASS |
| Full-split indirect-reflexivity prevalence | 1,337/1,342 = 99.63% | **UNVERIFIED** |

The last percentage is arithmetically correct. Its numerator is absent from the primary JSON and the supplied analysis scripts.

### Preregistered hypothesis statistics

| Hypothesis | Independent calculation | Holm-adjusted p | Assessment |
|---|---|---:|---|
| H39-1 | Fisher exact \(p=1.5055\times10^{-15}\) | \(4.5165\times10^{-15}\) | Reproduced |
| H39-2 | \(\chi^2=2142.5662\), range 99.38 pp, 0/10,000 exceedances | 0.000200 | Reproduced |
| H39-3 | \(F(4,9)=6.28687\), 585/50,000 exceedances | 0.011720 | ANOVA reproduced |
| H39-4 | 160/162 = 98.77%, CI [95.61%, 99.85%] | \(1.8069\times10^{-44}\) | Reproduced under implemented classification |

**The arithmetic survives independent scrutiny. The interpretation of all four hypotheses as confirmed does not.** The blocking issues below explain why.

H39-3’s paired group-bootstrap component could only be checked against the reported JSON values because the receipt does not include the underlying 100 group-level outcomes.

## A2. Experiment 26 under target-coupled verified pass@1

Target-coupled verified pass@1 (TCVP@1) requires strict success, fully applicable hidden behavioral success, and target coupling.

| Environment | Strict pass@1 | Hidden end-to-end | Recomputed TCVP@1 |
|---|---:|---:|---:|
| LH | 60.79% | 54.57% | **54.57%** |
| HH | 47.55% | 38.70% | **38.52%** |
| UNI | 43.81% | 39.26% | **21.48%** |
| HL | 3.60% | 3.09% | **3.09%** |
| LL | 3.83% | 2.84% | **2.84%** |

- High-signal minus starved environments: **+35.2263 percentage points**.
- Maximum–minimum spread: **51.7284 points**.
- Exact-count ANOVA: \(F=6.28665\), permutation \(p=0.011740\).
- Published rounded-input ANOVA: \(F=6.28687\), permutation \(p=0.011720\).
- Coverage \(H\) and \(S_{\mathrm{MM}}\): **9/10**, Kendall \(\tau=+0.80\).
- Frozen Eq. 7: **1/10**, \(\tau=-0.80\).

These match `05_lean_2x2.tex:62`, `A_appendix.tex:390`, and `README.md:19` to publication precision.

I also independently recovered the original Experiment 26 two-wave range permutation **20/105 = 0.190476**. Its inconclusive verdict is correct.

### The ranking result is considerably weaker than the abstract suggests

| Analysis | Concordance | Exact one-sided p |
|---|---:|---:|
| Five environments, strict | 8/10 | 0.1167 |
| Five environments, TCVP@1 | 9/10 | 0.0417 |
| Four prospective environments, TCVP@1 | 5/6 | **0.1667** |

The two-sided five-environment result is \(p=0.0833\). The prospective subset excludes `LL`, as defined in Experiment 26’s `scripts/analyze_e26_5cell.py:430–433`.

The paper’s 0.0417 is mathematically correct. It is a fragile, one-sided, five-environment result.

## A3. Experiment 29C — reward intervention and token comparison

Primary sources: [strict evaluation receipt](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results/e26_m2_partial_B_strict_gated_s2_u24.json) · [hidden evaluation receipt](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results/e26_hidden_B_strict_gated_s2_u24.json) · [training receipt](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results/e29c_bsg_s2_full48_receipt.json)

| Intervention | Training tokens | Strict pass@1 | Hidden tests | TCVP@1 |
|---|---:|---:|---:|---:|
| Dr.GRPO seed 2 | 13.331M | 1,295/2,160 = 59.95% | 1,687/1,687 | 52.96% |
| Dr.GRPO seed 3 | 12.868M | 1,348/2,160 = 62.41% | 1,762/1,762 | 55.56% |
| Strict-Gated seed 2, u24 | 20.790M | 82/2,160 = 3.80% | 147/147 | 3.70% |
| Strict-Gated seed 2, u48 | 35.474M | 168/2,160 = 7.78% | 309/309 | 7.78% |

The pooled Dr.GRPO strict result is **61.1806%, sample SD 1.7350 points**, with mean improvement of **51.4468 points** over the two selected collapsing seeds.

The u24 receipt also confirms:

- 22/135 tasks passed at least once in 16 samples.
- 535 theorems across 82 strict files.
- 11/270 strict passes in the hidden-evaluation subset, comprising 10 fully applicable and one partially applicable file.
- Strict difference from `gate_u0` of −0.65 points, 95% CI [−2.71, +1.25], \(p=0.56914\).

**The performance separation is substantial. The token matching claim is false.**

# B. Categorized catches

## Critical / Blocking

### C1. The erasure method cannot establish semantic non-vacuity

**Locations**

- `paper_latex/ICML_2027_RL4CV/sections/A_appendix.tex:371–376,389`
- `sections/04_reward_collapse.tex:55–57`
- `body.tex:7`
- `README.md:18`

The manuscript claims “genuine target coupling” and “eliminating syntax/elaboration false positives by construction.”

I constructed the following counterexample and compiled it using the repository’s rewriting functions and Lean **4.22.0**, directly through standard input.

```lean
def f (x : Nat) : Nat := x

def f_prop (x r : Nat) : Prop := r = f x

example : f 1 = 1 := rfl

theorem t (x : Nat) : f_prop x (f x) :=
  by change x = x; rfl
```

The theorem is exactly the indirect reflexivity pattern the paper seeks to detect.

| Proof of identical statement | B0 | Erased without theorems | Erased with theorem | Classification |
|---|---:|---:|---:|---|
| `rfl` | 0 | 0 | 0 | Decoupled |
| `by change x = x; rfl` | 0 | 0 | 1 | **Target-coupled** |

Both original proofs compile without additional axioms.

**Changing only the proof changes the classification of the same tautological proposition.** The second proof depends on unfolding the implementation even though the proposition imposes no restriction on its behavior.

There is an additional implementation defect in `run_e39_spec_coupling.py:95–96,187–195,223–226`. Timeouts return exit code 124, and any nonzero exit code counts as evidence of coupling or helper dependence. The aggregate receipt cannot establish whether this occurred in the measured corpus.

**Fix:** Rename the measured quantity to *proof sensitivity to implementation erasure*. Separate timeouts and infrastructure failures, retain compiler diagnostics, and add adversarial controls including the counterexample above. Validate semantic claims through statement-level analysis or genuinely incorrect implementation mutants.

The 99.92% result remains meaningful as a proof-sensitivity measurement. It cannot certify specification adequacy.

### C2. Experiment 29C’s stated preregistration contradicts the frozen forecast

**Locations**

- [Experiment 29 PROTOCOL.md:7–15](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/PROTOCOL.md)
- [Frozen forecast:13–24](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/forecasts/e29_causal_forecast_12-23-2026.json)
- `experiments/29_…/results.md:53,61–74`
- `sections/A_appendix.tex:109–112`

I verified the forecast SHA-256 beginning `75c0984e`.

| Frozen requirement | Reported requirement |
|---|---|
| Seed 2, both intervention arms | Two collapsing-seed Dr.GRPO rescues |
| Validation ≥18.8% and ≥15-point gain | Validation ≥25% |
| Late training strict ≥20% | Largely omitted from verdict |
| Conditional smooth reward <0.080 through u17–48 | Inflation <50% |
| 8 or 32 validation samples/task | 16 samples/task |
| Both arms on the specified A4000 setup | Dr.GRPO H200 versus gated A4000 |

The original H29-2 explicitly requires **BOTH** arms to recover.

Recomputed late-training strict rates are 47.22% for Dr.GRPO seed 2 and **4.93%** for Strict-Gated seed 2.

**The original conjunctive H29-2 fails.** This is scientifically interesting and entirely publishable if accurately reported.

**Fix:** Restore the original hypothesis and verdict. Present the Dr.GRPO recovery as an arm-specific success, seed 3 as a subsequent replication, and document deviations from the frozen design. I found no corresponding amendment in Experiment 29’s protocol, forecasts, or results files.

### C3. “Matched tokens” is factually incorrect

**Locations**

- `body.tex:6`
- `sections/01_intro.tex:45`
- `sections/04_reward_collapse.tex:41,57`
- `sections/06_related_limits.tex:23,26`
- `sections/A_appendix.tex:390,412`
- `README.md:11,17`

Strict-Gated u24 consumed **55.95% more tokens** than Dr.GRPO seed 2 and **61.56% more** than seed 3.

The u24 evaluation JSON itself records `cum_train_tokens: 0` at line 7. I independently recovered approximately 20,789,592 tokens from the first three training blocks.

Crucially, **Strict-Gated u16 consumed approximately 13.514M tokens**, only 1.37% above Dr.GRPO seed 2. That is the natural near-matched checkpoint.

**Fix:** Replace “matched tokens” throughout with “despite consuming 1.56× more tokens.” Evaluate u16 for the near-matched comparison and report the actual token counts from training receipts.

### C4. The headline 99.63% reward-hack prevalence lacks reproducible evidence

**Locations**

- Experiment 39 `results.md:5,28–39`
- `e39_results.json:1065–1079`
- `spec_coupling_core.py:404–454,530–568`
- `sections/04_reward_collapse.tex:56`
- `sections/A_appendix.tex:389`
- `README.md:18`

The primary JSON contains:

- 1,342 strict files.
- 1,348 theorems.
- 1,348 direct target references.
- Zero syntactically detected tautologies.
- Zero upstream-wrapper-only references.

It contains neither the **1,337** indirect-reflexivity classifications nor the **1,323** narrower pattern matches claimed in the results narrative.

The syntactic classifier does not unfold the predicates. Even its existing unit test explicitly classifies `postcond x (target x)` as a direct reference (`tests/test_exp39_spec_coupling.py:80–96`).

**Fix:** Supply a deterministic full-corpus classification script, per-file classifications and hashes, exception cases, and a validation sample. Label the discovery analysis post hoc. Until then, retain the directly supported **160/161** erasure result and remove 99.63% from the abstract.

## Major

### M1. H39-4 implementation deviates from the frozen protocol

`PROTOCOL.md:37–40` assigns files with no other typed definitions to `M1_ALL_INELIGIBLE`.

`run_e39_spec_coupling.py:208–213` instead immediately assigns `COMPLETELY_DECOUPLED` without running the additional erasure checks.

I verified that nine of the ten synthetic controls have no other eligible typed definitions. The discrepancy is demonstrable.

The aggregate JSON does not reveal how many of the 160 candidate classifications took this shortcut.

**Fix:** Reconcile the rule with the preregistration, publish the shortcut count, and recompute H39-4 under the original definition. Withdraw “all four confirmed” pending reconciliation.

### M2. Experiment 26 A16 is incorrectly presented as preregistered

`A_appendix.tex:59` claims every design change was recorded before outcome observation. `body.tex:7`, `01_intro.tex:25,46`, and `05_lean_2x2.tex:20–23` repeatedly describe the A16 analysis as preregistered.

But [Experiment 26 RESULTS.md:123](experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS.md) explicitly records A16 as post hoc after **13 runs’ held-out results had been seen**. `AMENDMENTS.md:141` confirms the timing.

**Fix:** Distinguish the original preregistered range statistic from the post-hoc complete-wave restriction. Preserve `INCONCLUSIVE (PARTIAL)`.

### M3. The reported p-values overstate independent replication

`spec_coupling_core.py:629–668` globally shuffles file outcomes. H39-4 treats 162 decoupled files as independent binomial observations.

Yet all 160 completely decoupled files come from **one checkpoint**. The 15 escaping checkpoints also share validation tasks and include different training environments and interventions.

The \(10^{-44}\) result describes concentration among files under the implemented model. It provides little evidence about how frequently independent training seeds discover this behavior.

**Fix:** Report checkpoint-level incidence of **1/15 escaping runs**, retain the file-level descriptive result, and provide task-clustered within-checkpoint inference. Include the paired compressed-versus-rich comparison promised in `PROTOCOL.md:53`.

### M4. The paper implies an unperformed direct intervention test

`04_reward_collapse.tex:57` associates \(p=0.0001\) with Dr.GRPO versus both baseline and token-matched gating.

The execution code at `run_e39_spec_coupling.py:597–607` computes contrasts exclusively against `gate_u0`.

There is also an estimand mismatch.

| Condition | Pooled difference vs. baseline | Equal-group difference in JSON |
|---|---:|---:|
| Dr.GRPO s2 | +49.44 pp | +51.13 pp |
| Dr.GRPO s3 | +52.04 pp | +51.88 pp |
| Gated u24 | +0.19 pp | +0.13 pp |
| Gated u48 | +4.26 pp | +2.88 pp |

The latter numbers are legitimate equal-weight averages over problem families. They require explicit labeling.

**Fix:** Report the weighting convention and compute direct paired intervention contrasts. Distinguish uncertainty across validation tasks from uncertainty across training seeds.

### M5. The 9/10 result receives excessive inferential weight

`body.tex:7`, `05_lean_2x2.tex:62`, and `README.md:19` emphasize \(p=0.042\).

That p-value is outside the four-test Holm family. The preregistered ranking criterion requires superiority over Eq. 7. It does not establish statistically significant predictive generalization.

Furthermore:

- Only five environments determine the result.
- The four prospective environments yield \(p=0.1667\).
- \(H\), \(S_{\mathrm{MM}}\), and signal density alone produce the same ordering.
- Removing wave 1 reduces TCVP@1 concordance to 8/10.
- Applying the original four-environment, two-wave range permutation to TCVP@1 gives **9/105 = 0.0857**, an additional exploratory sensitivity check I computed.

**Fix:** Present the result as improved descriptive concordance with limited prospective evidence. Reserve the stronger predictive claim for a design that separates the competing selectors.

### M6. Missingness and denominator reporting need correction

`A_appendix.tex:372–375,419` reports zero compilation failures across 2,724 files.

The runner exits before compilation for unmapped or untyped cases (`run_e39_spec_coupling.py:155–169`). Thus only **2,652** candidates reached the compilation controls.

Additionally, `e39_results.json:1404–1429` records 130 coupled files for `HH_s1_u40` but only 124 with hidden receipts. The runner silently excludes missing hidden receipts from successes.

The robust full-manifest coupling bounds are:

- `UNI_s2`: **0.60%–4.19%**.
- Other checkpoints pooled: **97.34%–99.92%**.

These bounds preserve the striking separation.

**Fix:** Report attempted, evaluable, and missing counts separately. Include joint endpoint bounds or reconcile missing hidden receipts with the original behavioral records.

### M7. “Causal sufficiency” exceeds the intervention evidence

`experiments/29_…/results.md:71–78`, `A_appendix.tex:109–112`, and `README.md:17` claim causal resolution of the mechanism.

The intervention is compelling, but the study selects previously failing seeds, changes hardware, and has only one fully evaluated strict-gated seed. The reported one-sided Fisher \(p=0.40\) is arithmetically correct, although its independent-arm interpretation is questionable given seed selection and reuse.

**Fix:** Describe successful targeted reruns and the mechanistic hypothesis. Use same-hardware paired reruns across independently selected seeds to estimate the general intervention effect.

## Minor

| Location | Catch | Concrete fix |
|---|---|---|
| `README.md:101` | Repository map still says 01–38. | Update to 01–39. |
| Experiment 39 `README.md:5` | Says 28 conditions while including u24. | Change to 29. |
| `A_appendix.tex:390` | Two-wave HL reported as 4.45%. | Exact count is 24/540 = **4.44%**. |
| `A_appendix.tex:371` | `ab5e54b0` appears to identify the preregistration document. | Identify it as the forecast hash and separately cite commit `9527ca3c`. |
| `run_e39_spec_coupling.py:584–589` | ANOVA uses rounded percentages. | Compute from integer numerators and denominators. |
| `spec_coupling_core.py:585–592` | Wilson fallback can be labeled exact Clopper–Pearson. | Require SciPy or label the fallback explicitly. |
| `04_reward_collapse.tex:37` | The 36.9×–113.5× reduction refers to the nuisance-to-proof energy ratio. | Distinguish it from the reduction in all-fail energy share. |
| `README.md:11,17–19` | “Solves,” “proving,” and reviewer-objection language overstate the findings. | Use measured outcomes and explicit limitations. |
| `e26_m2_partial_B_strict_gated_s2_u24.json:2,7–8` | Stale date, zero cumulative tokens, ambiguous 50% budget. | Populate actual evaluation provenance and separate fraction of updates from fraction of tokens. |

# C. Independent ICML 2027 Senior Area Chair assessment

Using the [ICML 2027 reviewer criteria](https://icml.cc/Conferences/2027/ReviewerInstructions) for soundness, originality, significance, and presentation, translated to your requested ten-point scale:

| Dimension | Score |
|---|---:|
| Originality | 7.5/10 |
| Potential significance | 7.5/10 |
| Experimental breadth | 8.0/10 |
| Technical soundness | 4.5/10 |
| Statistical rigor | 5.0/10 |
| Reproducibility | 5.5/10 |
| Clarity and focus | 5.0/10 |
| **Overall** | **5.0/10 — Weak Reject** |

### Decision probabilities

These are my subjective, unconditional forecasts for the manuscript in its audited state.

| Outcome | Probability |
|---|---:|
| **Main Track acceptance** | **35%** |
| Spotlight or Oral | **2%** |
| Oral | **0.4%** |
| Best Paper Award | **0.02%** |

### What is genuinely strong

The most compelling discovery is the divergence between executable correctness and proof substance. `UNI_s2` obtains 145/270 fully applicable hidden successes yet only 1/270 joint verified successes.

Even without the unavailable full-split classifier, the aggregate counts imply that **at least 138 of those 145 hidden-success files were classified completely decoupled**. That is a powerful empirical result, conditional on the implemented classification.

The Dr.GRPO intervention also produces a large, practically interesting improvement on two previously collapsing seeds. The scalar advantage analysis and empirical replay make the proposed mechanism plausible.

### Top three remaining weaknesses

**1. Semantic validity of the new endpoint.**  
The Lean-checked false positive is the most serious issue. The paper currently claims substantially more than the erasure experiment establishes.

**2. Confirmatory integrity and causal identification.**  
The changed rescue threshold, post-hoc A16 timing, unmatched tokens, selected seeds, and asymmetric hardware collectively undermine confidence in the strongest claims.

**3. Generalization and scientific focus.**  
One 1.7B reinforcement-learning scale, five co-ordered environments, validation-only results, and four competing scientific narratives leave the original cross-scale research question unresolved. The manuscript needs a clearer central contribution.

### What would change my recommendation

| Priority | Resolution | Estimated overall score |
|---|---|---:|
| **[p 10/10]** | Correct the preregistration record, semantic claims, token comparison and unsupported prevalence figure. | 5.8–6.2 |
| **[p 9/10]** | Validate erasure against adversarial tautologies and incorrect implementation mutants, with auditable per-file evidence. | 6.3–6.8 |
| **[p 8/10]** | Complete same-hardware paired controls and evaluate frozen claims on the authorized sealed test split. | 6.8–7.4 |

These are prospective judgments, contingent on the evidence holding up.

**My decisive test:** Run the erasure audit against a blinded collection of meaningful specifications, indirect reflexivity with alternative proof scripts, and semantically incorrect implementation mutants. If the corrected endpoint reliably separates those cases and the observed `UNI_s2` separation survives, I would substantially upgrade the paper.

The newest discovery has stronger publication potential than the current manuscript’s broad claim about environment-utility laws. Its value depends on being precise about what Lean actually verifies.

---

**Audit scope:** 1 model, 1 stage. Seven deterministic unit tests passed. Lean 4.22.0 counterexample reproduced. Aggregate JSON statistics independently recomputed. The full remote kernel cache, per-file wrapper classifications, and group-level bootstrap inputs were unavailable in the inspected checkout. No sealed test data accessed.

**TLDR-end:** [RL4CV: Wave 2 read-only audit] **5.0/10, 35% acceptance, weak reject.** The headline arithmetic largely reproduces. Four blocking issues prevent submission readiness, led by a demonstrated semantic false positive and contradictions with the frozen experimental record. No files changed.