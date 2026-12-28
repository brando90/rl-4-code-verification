**Verdict: APPROVE-WITH-FIXES.** The numbers and the "INCONCLUSIVE (PARTIAL)" label match your pre-registered rules. I found no arithmetic or rule error in the official output. What needs fixing is the wording around it: one wrong descriptive sentence, two missing labels, and one attribution gap.

This was a read-only review of `analyze_e26.py`, `results_e26.json` and your prompt in `~/agent-tools/rl4cv1213/qa26final/`. I changed nothing. I rechecked the key numbers myself. I did not have PROTOCOL.md, rows.jsonl or the seed-0 eval rows, so the seed-0 numbers are taken from your prompt. This counts as `1 model, 1 stage` QA (one Claude pass).

## 1. Numbers and rule labels

- **U values:** I recomputed U (mean run pass@1 minus the 48/1080 = 4.44% gate) for all five environments at C (full budget) and C/2 (half budget). All match.
- **L1 (existence test):**
  - I re-enumerated all 105 ways to split the 8 runs into pairs. The count at or above the observed spread is 20/105 = 0.1905 at C and 30/105 = 0.2857 at C/2. Both match.
  - Neither p is below 0.05, and both spreads are well above 3.7 pp (percentage points). So INCONCLUSIVE is correct.
- **L3 (frozen Eq. 7 forecast ranks the environments):**
  - At C, 3 of 10 pairs are ranked correctly: UNI>LH, UNI>HH and LH>HH. All 7 pairs involving LL or HL are wrong. At C/2, 1 of 10 is right. The 6-pair score is 1/6 at both points.
  - The point estimate is at or below 50%, so FAIL is correct.
- **Other statistics:**
  - Spearman: −0.60 at C and −0.90 at C/2. Kendall (computed without ties, so it equals tau-b): −0.40 and −0.80.
  - All regrets match, including the random baselines of 26.75 and 26.82 pp.
- **Overall label:**
  - L1 is INCONCLUSIVE, so the "otherwise" branch gives INCONCLUSIVE.
  - Only 2 seed waves reached C, so "(PARTIAL)" is appended. The code applies this as `2 <= len(complete_seeds) < 3`, which matches the rule.
- **Bookkeeping:** 15 runs × 2 budget points − 2 for HH_s0 = 28 eval directories. Each run's pass@1 times 2,160 is a whole number, so every row is a 0/1 strict reward.

**One error, in the descriptive text.** You wrote that the minimum attainable p of 3/105 = 0.0286 occurs "only in special cases". That is wrong. Whenever the top-2 runs share a cell and the bottom-2 runs share a cell, p = 3/105, because the middle four runs can be paired 3 ways that all give the same spread. I confirmed this count is 3 at both budget points. So L1 could have passed with 2 seeds. It got p = 0.19 because of this data:
- HH_s1 (60.28%) beats LH_s1 (58.80%).
- HH_s2 (34.81%) sits in the middle.
- LL does not hold the two lowest runs: HL_s2 = 2.41% is the lowest.

Saying the 2-seed design made PASS impossible would overstate the case.

## 2. INCONCLUSIVE (PARTIAL) vs REFUTED

INCONCLUSIVE (PARTIAL) is right. The rule only allows REFUTED when L1 passes, and here it did not. Report L3 FAIL as a component result. Then say explicitly why the overall label is not REFUTED: the pre-registered rule needs L1 PASS first.

L3 FAIL is robust:
- The 6 pairs of LL or HL against UNI, LH and HH are wrong by gaps of at least 43 pp.
- Even flipping the LL–HL near-tie (0.64 pp apart) only reaches 4/10.
- Adding seed 0 where it exists (HH has only s1 and s2) gives LH 56.34 > HH 43.10 > UNI 39.37 > LL −0.62 > HL −0.85, which scores 2/10. This is descriptive only.

## 3. Are the labels complete and honest?

Mostly, with four gaps:
- **A13 is missing.** Your HH_s0 caveat cites a "pre-A13 crashed attempt", but the wording lists only A12 and A16. The final documents need the full list of amendments that touched the analyzed runs.
- **A16 is a post-hoc decision, and its timing must be stated.** Say whether it was made before any C or C/2 held-out results were seen.
- **The forecast source is unstated.** The code reads `paper_frozen_14b_U_hat`. If those coefficients came from the 14B math fit, then L3 tests 14B-math → 1.7B-Lean. That changes domain and scale at once, so "coefficient transfer fails" needs that qualifier.
- **What L1 measures is unstated.** The L1 spread covers only the four 2×2 cells; UNI is excluded. The wording should say so.

The "post-probe amended (A12)" label, PARTIAL, HH_s0 missing and L2 UNTESTED are all present and correct.

## 4. HH_s0 token caveat

It is handled correctly. I checked:
- 6,001,082 / 18,391,040 = 32.6% of C.
- 8.443M − 6.001M = 2.44M, which is the double-counted pre-A13 segment.
- 298/2160 = 13.80%.

It is right to keep it descriptive. Add one clause: at 32.6% of C it never reached the C/2 checkpoint either, so it can't contribute at either budget point. Also search every document that quoted 8.443M and correct it.

## 5. Fixes before RESULTS.md, STATUS.md and the Exp 27 technical report

**Required:**
1. **[p 9/10] Correct the minimum-p sentence:** "Minimum attainable p = 3/105 = 0.029, so PASS was reachable with K = 2. The observed p = 20/105 because HH_s1 ≥ LH_s1 and HH_s2 is in the middle."
2. **[p 9/10] List all amendments with their timing:** A12 (post-probe, approved by you), A13 and A16 (post-hoc), and say whether each came before or after results were seen.
3. **[p 9/10] Add the missing-not-at-random caveat.** HH_s0 was dropped because of training instability. If unstable HH runs tend to be poor runs, the 2-seed HH mean is biased upward. No verdict changes: L3 FAIL holds with or without HH, and L1 is already INCONCLUSIVE.
4. **[p 8/10] Name the forecast source scale** (14B math, if that is what the key means) in the L3 sentence.
5. **[p 8/10] Put the C/2 component statistics in the wording,** since it claims a verdict "at HALF" too: L1 p = 0.286, L3 1/10.
6. **[p 8/10] Do not call the forecast "significantly below chance".** The L3 interval [0.10, 0.40] is anti-conservative: with 2 seeds the bootstrap never sees seed-level failures like UNI_s0 = 5.65%. Lead the "negatively correlated" claim with the rank statistics (Kendall −0.40 / −0.80). Pearson −0.91 on n = 5 is driven by two clusters.
7. **[p 8/10] Replace the PRE-QA tag** in results_e26.json and the documents with the final QA record.

**Optional:**
- **[p 6/10] Note the gate's sample count.** 1080 = 135 × 8, so the gate seems to use 8 samples per task, against 16 for the runs. It is a constant shift and changes no verdict statistic, only absolute U.
- **[p 6/10] Describe the outcomes as bimodal, take-off vs no take-off.**
  - HL and LL never learn (U ≈ 0).
  - UNI_s0 stays at 5.65% while UNI_s1 and s2 jump from 11.44% and 6.99% at C/2 to 63.66% and 62.13% at C.
  - HH splits 60 vs 35.
  - So U mixes take-off probability with take-off timing, and the ranking at C/2 vs C is partly about when runs take off.
- **[p 4/10] Leave the bootstrap spread interval [49.15, 66.59] out of the verdict text,** or add a caveat, so readers don't mistake it for L1 evidence.

**Suggested final wording:**
> "Exp 26 verdict (Qwen3-1.7B, Lean 4 GRPO [Group Relative Policy Optimization]; post-probe amended (A12); PARTIAL: HH_s0 excluded after the A16 post-hoc mismatch-gate abort at update 26 [32.6% of C], no imputation; complete seeds 1 and 2): INCONCLUSIVE (PARTIAL) at C and C/2. L1 INCONCLUSIVE: 2×2 cell spread 57.08 pp at C (42.38 at C/2), exact permutation p = 20/105 = 0.190 (30/105 = 0.286); minimum attainable p was 3/105. L3 FAIL: the frozen [14B math] Eq. 7 forecast ranked 3/10 pairs correctly at C (1/10 at C/2), and rank correlations are negative (Kendall τ −0.40 / −0.80). Because L1 did not pass, the pre-registered rule does not permit REFUTED. L2 (cross-scale transfer, the main hypothesis) is UNTESTED."

## 6. Is it publishable?

Yes. A scoped arXiv technical report or Stanford Digital Repository (SDR) deposit is reasonable as a pre-registered, single-scale, partial, inconclusive result with a failed forecast component. It must:
- Say that it is pre-registered, and point to a timestamped PROTOCOL.md version, ideally with its hash.
- Give every amendment and its timing.
- Report the result as PARTIAL with 2 seeds, plus the HH_s0 exclusion and the bias it may introduce.
- Name the single model and scale: 135 tasks, 100 clusters, budget C.
- State the L3 FAIL with its source-scale qualifier.
- Not claim "REFUTED", and not say "the ρ-H law does not transfer to Lean".
- State that L2 is UNTESTED.
- Report the bimodal outcomes.
- Release the code, eval rows and forecast file.

Keep the title neutral, for example "A pre-registered single-scale test of…".

**TLDR-end:** [Exp 26 (Lean 4 GRPO, Qwen3-1.7B): final-results review] APPROVE-WITH-FIXES. The numbers and "INCONCLUSIVE (PARTIAL)" follow the rules, and L3 FAIL holds even with seed 0 added. Seven fixes are needed before finalizing, mainly the wrong minimum-p sentence, listing A13 and the timing of A16, the HH_s0 exclusion bias, and naming the forecast's source scale.
