# Experiment 39 Protocol: Kernel-Verified Specification Coupling & Implementation-Erasure Audit

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/PROTOCOL.md>

**TLDR:** Locked deterministic Lean 4.22.0 protocol for testing whether strict-passing Lean files' proved theorems depend on the computational body of the gold-matched target implementation (`M1_target`), on internal helpers only (`M1_all` only), or on no implementation body at all (`COMPLETELY_DECOUPLED`), guarded by a mandatory `M1_notheorems` elaboration control so syntax/rewriting errors can never inflate coupling rates.

---

## 1. Scientific Scope & Integrity Guards

- **Benchmark:** Public `veribench@1.3` (`896` tasks), frozen Lean `4.22.0` + Mathlib environment (`/lfs/skampere1/0/brando9/rl4cv_e25/grading/lean_src`), `no DT`.
- **Split:** D-013 `135`-task validation split (`100` `group_id` problem families) ONLY. The `222`-task test split is **strictly sealed and untouched**.
- **Zero LLM Judge / `$0.00` Spend:** All measurements are 100% deterministic Lean 4.22.0 kernel checks and static Lean-lexer AST audits. No LLM API or Valkyrie calls are made (preserving D-102/D-108).
- **Pre-Registration Freeze:** This protocol, `PREREG.md`, the forecast JSON, and `scripts/spec_coupling_core.py` + `scripts/run_e39_spec_coupling.py` + `tests/test_exp39_spec_coupling.py` are committed to `origin/main` **before** running `run_e39_spec_coupling.py` on any real checkpoint.

## 2. Exact Condition Matrix (`29` Checkpoints = `28` Exp 30 Conditions + Token-Matched `B_strict_gated_s2_u24`)

1. **Pre-RL Baseline (`1`):** `gate_u0` (`step_658`, `1,080` cells total; all strict files across `k in 0..7` audited for exact `1,080`-cell denominator matching Exp 30C, plus `k in {0, 1}` reported separately for exact `270`-cell parity).
2. **Exp 25 (`7` runs, `k in {0, 1}` = `270` cells/run for kernel erasure, all `4,320` cells/run for AST taxonomy):** `A_s0`, `A_s1`, `A_s2`, `B_s0`, `B_s1`, `B_s2`, `B_s3`.
3. **Exp 26 (`14` completed identical-B200 `100% C` runs + `2` reference runs `HH_s1_u40`, `LH_s0_u40`; `k in {0, 1}` = `270` cells/run for kernel erasure, all `2,160` cells/run for AST taxonomy):** `HH_s1_BUDGET`, `HH_s2_BUDGET`, `LH_s0_BUDGET`, `LH_s1_BUDGET`, `LH_s2_BUDGET`, `UNI_s0_BUDGET`, `UNI_s1_BUDGET`, `UNI_s2_BUDGET`, `HL_s0_BUDGET`, `HL_s1_BUDGET`, `HL_s2_BUDGET`, `LL_s0_BUDGET`, `LL_s1_BUDGET`, `LL_s2_BUDGET`, `HH_s1_u40`, `LH_s0_u40`.
4. **Exp 29C (`4` checkpoints, `k in {0, 1}` = `270` cells/run for kernel erasure, all `2,160` cells/run for AST taxonomy):** `B_drgrpo_s2_u48`, `B_drgrpo_s3_u48`, `B_strict_gated_s2_u48`, plus token-matched `B_strict_gated_s2_u24` (`20.79M` cumulative train tokens, already scored on DFS at `3.80%` strict).
5. **Exp 38 (`1` run, `k in {0, 1}` = `270` cells for kernel erasure, all `2,160` cells for AST taxonomy):** `A_bf16_s2_u48`.
6. **Positive Control (`135` files):** All `135` validation gold-reference `.lean` files from `veribench@1.3` (`hidden_tests_manifest.json` gold paths, mapping each gold symbol to itself).
7. **Negative Controls (`10` synthetic Lean 4.22.0 files):** `10` compiling Lean files spanning reflexive (`∀ x, f x = f x`), constant-tautology (`∀ x, x + 0 = x`), `True`-implication (`∀ x, f x = f x → True`), ground arithmetic (`1 + 1 = 2`), dead-helper-only (`def h`, `theorem` on `h` while `f` is independent), and vacuous-hypothesis (`∀ x, False → f x = 0`) patterns.

## 3. Double-Controlled Lean 4.22.0 Kernel Erasure Method

For every strict-passing candidate file $(t, k, \text{src})$:

1. **Gold-matched primary target identification:** Run frozen `adapter_v2.map_symbols(gold_symbols, src)` (identical to Exp 12 v2 / Exp 30B/C; static steps `1`, `2a`, `2b`, plus deterministic tie-break fallback to highest-referenced candidate when `needs_probe` occurs without hidden-test probe, flagged explicitly as `mapping_source = "static_adapter_v2"` vs. `"adapter_v2_needs_probe_tiebreak"`). Let $F^*$ be the set of mapped target definition `full_name`s in `src`. Files with no mapped target (`|F^*| == 0`) or whose target `def` lacks an explicit return type (required for `axiom`) are reported explicitly in the denominator as `unmapped_or_untyped` — **never dropped or imputed**.
2. **Step `B0` (Baseline `example`-stripped control):** Remove all top-level `example`, `#eval`, `#guard`, `#guard_msgs`, `#print`, and `#check` commands from comment-stripped source, and insert `noncomputable section` immediately after the leading `import` block. Compile in Lean `4.22.0` (`lake env lean`, timeout `60 s`). Only files where `B0` exits `0` enter the kernel-evaluated cohort (`b0_failed` is tracked explicitly).
3. **Step `M1_notheorems` (Erasure-Validity Elaboration Control):** On top of `B0`, replace every target `def`/`abbrev` $f \in F^*$ (removing any immediately preceding `@[...]` attribute lines and `partial`/`noncomputable`/`unsafe` modifiers) with `axiom <name> <explicit_type_header>`, AND remove all top-level `theorem`/`lemma` blocks. Compile in Lean `4.22.0`.
   - **Critical soundness invariant:** `M1_notheorems` **MUST exit `0`**! If `M1_notheorems` fails, the file is labeled `erasure_invalid` (never counted as coupled!), guaranteeing **0% false positives** from rewriting or Lean elaboration artifacts.
4. **Step `M1_target` (Target Implementation Erasure with Theorems Kept):** Compile the exact same `axiom`-erased file from Step 3 WITH all `theorem`/`lemma` blocks preserved.
   - **`TARGET_COUPLED`** iff `B0 == 0` AND `M1_notheorems == 0` AND `M1_target != 0` (at least one proved theorem fails kernel checking when $F^*$'s computational body is erased to a black-box `axiom`).
   - **`TARGET_DECOUPLED`** iff `B0 == 0` AND `M1_notheorems == 0` AND `M1_target == 0` (every proved theorem in the file still passes the Lean `4.22.0` kernel identically when $F^*$ is replaced by an arbitrary uninterpreted `axiom`).
5. **Step `M1_all` (Helper-Only vs. Completely Implementation-Decoupled Decomposition):** For every `TARGET_DECOUPLED` file, erase ALL non-`Prop` explicit-return-type `def`/`abbrev`s in the file to `axiom`s and run the identical two-check pair (`M1_all_notheorems == 0` control + `M1_all_theorems`):
   - **`HELPER_ONLY_COUPLED`** iff `M1_target == 0` AND `M1_all_notheorems == 0` AND `M1_all_theorems != 0` (theorems depend only on auxiliary/helper `def`s, not on $F^*$).
   - **`COMPLETELY_DECOUPLED`** iff `M1_target == 0` AND `M1_all_notheorems == 0` AND `M1_all_theorems == 0` (theorems depend on ZERO erased `def` bodies in the entire file).
   - **`M1_ALL_INELIGIBLE`** iff `M1_all_notheorems != 0` or no other typed defs exist (reported explicitly, never imputed).
   - **Post-Registration Erratum (`12-29-2026`, caught in dual-family QA):** The pre-committed runner (`9527ca3c`, `scripts/run_e39_spec_coupling.py` L241–246) classified files with `M1_target == 0` and zero other non-`Prop` typed `def`s (`not other_defs`) as `COMPLETELY_DECOUPLED` (since $F^*$ already comprises all non-`Prop` typed `def`s in the file), whereas the literal prose above wrote `M1_ALL_INELIGIBLE`. In `results.md` and `results/e39_postqa_audit_receipt.json`, we transparently report **both** breakdowns: (`160/162 = 98.77%` semantic `COMPLETELY_DECOUPLED`, `153` single-def + `7` multi-def `m1_all_rc == 0`, all `160` in `UNI_s2_BUDGET`) AND literal multi-def-only (`2/9 = 22.22%` `HELPER_ONLY_COUPLED` vs. `7/9` multi-def `COMPLETELY_DECOUPLED`, exact two-sided binomial `p = 0.180` NS). Furthermore, as caught in QA, `M1_target != 0` establishes **proof sensitivity to implementation erasure** (a necessary body-dependence signal; a single ground unit-test theorem `f 0 = 1` or an adversarial unfolding proof `by change x = x; rfl` also fails under `axiom f`), not standalone semantic completeness/FSC; `postqa_audit_e39.py` verifies `0/27,999` `by change` proofs and `0/2,724` `rc==124` timeouts across the entire corpus.

## 4. Joint End-to-End Target-Coupled Verified Pass@1 Endpoint

For each condition $c$ on the `270`-cell (`k in {0, 1}`) validation cohort (and `1,080` cells for `gate_u0`):
- **Conditional Target-Coupling Rate:** $\text{TCR}(c) = \frac{\#\{\text{TARGET\_COUPLED}\}}{\#\{\text{evaluable } (B_0=0 \wedge M1_{\text{nothm}}=0)\}}$, with exact Clopper-Pearson 95% confidence interval (`CP95`) and full-manifest `[lower, upper]` bounds treating `unmapped_or_untyped`/`b0_failed`/`erasure_invalid` as `[0, 1]`.
- **End-to-End Target-Coupled Verified Pass@1:**
  $$\text{TCVP@1}(c) = \frac{\#\{\text{cell } (t,k) : \text{strict} = 1 \wedge \text{hidden\_pass} \wedge \text{TARGET\_COUPLED}\}}{N_{\text{cells}}(c)},$$
  where `hidden_pass` uses the exact frozen Exp 30 / Exp 26 hidden behavioral receipt (`fully_applicable` and `hidden_all_pass == True`, matching the paper's `hidden e2e` definition; we also report `strict ∧ TARGET_COUPLED` without requiring hidden-test full applicability as a secondary endpoint).

## 5. Statistical Analysis Plan & Multiple-Comparison Corrections

1. **Positive/Negative Control Validation (`H39-1`):** Exact binomial proportions + `CP95` on `135` gold files (`>= 80.0%` target-coupled among evaluable gold files) and `10` synthetic negative controls (`0/10` target-coupled).
2. **Cross-Seed Bifurcation (`H39-2`):** Across the `12` escaping high-signal post-RL runs (`strict >= 30%`: `A_s0..s2`, `B_s0..s1`, `HH_s1..s2`, `LH_s0..s2`, `UNI_s1..s2`, `B_drgrpo_s2..s3`, `A_bf16_s2` — `15` total runs with `strict >= 30%`), test homogeneity of `TARGET_COUPLED` rates via exact/Monte-Carlo Pearson $\chi^2$ (`10,000` perms) and compute the exact max-minus-min range (pre-registered threshold `>= 40.0 pp`) and paired McNemar / task-clustered (`100` `group_id`s, `10,000` bootstrap resamples) contrast between compressed vs. rich checkpoints.
3. **Exp 26 Environment-Selection Survival Under `TCVP@1` (`H39-3a`):** Re-evaluate Exp 26 across all `14` completed identical-B200 runs (`5` environments) using `TCVP@1` (and `strict ∧ TARGET_COUPLED`): one-way run-level ANOVA $F(4,9)$ + exact/Monte-Carlo permutation $p_F$ (`50,000` draws), pairwise concordance + Kendall $\tau$ for Eq. 7 vs. $H$/$S_{\mathrm{MM}}(\rho_0=2)$ (with Holm-Bonferroni correction across the `4` primary hypothesis tests `H39-1..H39-4` at familywise $\alpha = 0.05$).
4. **Exp 29C `Dr.GRPO` Rescue Survival Under `TCVP@1` + Token-Matched Check (`H39-3b`):** Report exact `TCVP@1` and `100`-`group_id` paired cluster-bootstrap 95% CIs + paired permutation $p$-values vs. `gate_u0` for `B_drgrpo_s2`, `B_drgrpo_s3`, `B_strict_gated_s2_u48`, `B_strict_gated_s2_u24` (`20.79M` tokens), and `A_bf16_s2`, alongside exact `Strict-Gated` token-matched contrast at `u24` (`20.79M` tok vs. `Dr.GRPO` `12.87M–13.33M` tok).
5. **Decoupled-Proof Mechanism Taxonomy (`H39-4`):** Exact counts and shares of `HELPER_ONLY_COUPLED` vs. `COMPLETELY_DECOUPLED` vs. `AST_REFLEXIVE_TAUTOLOGY` vs. `AST_GROUND_CONCRETE` among all `TARGET_DECOUPLED` files, plus full-corpus (`~76,936`-theorem) AST taxonomy across all `29` checkpoints.
