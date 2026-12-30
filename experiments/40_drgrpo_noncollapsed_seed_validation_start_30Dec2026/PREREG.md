# Experiment 40. Does unnormalized credit help an already successful seed? 12-30-2026

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/PREREG.md>

**TLDR:** Before any Wave 3 scoring, compare the one newly available, previously unscored seed-0 checkpoint against the successful standard seed-0 run. A benefit confined to previously failed seeds would narrow the claim.

## Timing and scope

As of 12-30-2026 the H200 queue has **already** generated 2,160 validation responses for B_drgrpo_s0_u48. Its watcher expired before generation finished. Only file presence, counts and job completion were checked. Standard B_s0 and the two earlier rescues are known. This locks a new analysis before reading candidate outcomes or scoring. It cannot preregister earlier collection. No new sampling, human data, judge, paid API, training or test access. The 222 test tasks stay sealed. No post-hoc amendments.

## Fixed materials

- Use public veribench@1.3, D-013 validation only. Match the 135 validation IDs in experiment 08 v1 (SHA-256 666d6d6b31cb3f736d8ca0eee625ff5ad5ea31efa7e0ce3a10c350091848c84d), 100 task groups. Task packs and prompts at c11b99badfa386fd26810b208eef1eb8dc9f6806, scorer at 59059a20d40adf3289869e58302169ad78102877. Lean 4.22.0, --skip-tc, no differential testing or formal specification coverage judge.
- Both arms use Qwen3-1.7B experiment 08 supervised step_658, smooth reward B, seed 0, 48 updates of 16 groups of 8, learning rate 5e-6, fp16, static scale 16384, 1% mismatch gate. Candidate experiment 29 Dr.GRPO on H200 centers rewards without dividing by group standard deviation. Comparator experiment 25 B_s0_u048 on A100 divides by it (known 2154/4320). Match tasks and training seed, not hardware or token budget. No causal identification across machines.
- The exact prompt is defined by src/rl4cv/veribench/exp103.py at 7eaa6d0a. System = pinned experiment 103 single_call.py SYSTEM_PROMPT. User = instruction.rstrip() + "\n\n---\n\n" + verbatim prompts/addendum_vbv1.md from the same pin. Use the saved prompts' hashes and original Qwen chat template with thinking on. No additional messages. Existing vLLM decoding uses seed 91, temperature 0.6, top-p 0.95, top-k 20, 12,288 tokens, context 20,480, batch 128, tensor parallelism 1, stop <|im_end|>. All samples k=0..15 (candidate) and 0..31 (standard). Do not match k across arms for inference.

## One primary hypothesis and decision rule

H40 predicts higher strict pass@1 for the candidate on these tasks. Compute binary reward with rl4cv.veribench.jobs.scored_response and rl4cv.rewards.reward_kernel_binary for both arms. Compilation with a passing example and at least one theorem, all stated theorems kernel-proved, earns one. Missing proofs or extraction failure earn zero if scored. For each task subtract standard mean from candidate mean, then average equally over 135 tasks. Multiply by 100 for percentage points.

Use a two-sided paired sign-flip test on the 100 group sums of differences, assuming independent symmetric group differences under the null. Sort group IDs lexicographically. Draw 100,000 independent Rademacher sign vectors via NumPy default_rng(20261230), integers 0/1 mapped to -1/+1. Count absolute sums at least the observed absolute sum, using integer counts in units of 1/32. Add one to numerator and denominator. One comparison, familywise alpha 0.05, no multiplicity adjustment. For 95% percentile intervals for the difference and both rates, resample 100 whole groups with replacement 20,000 times using default_rng(20261231), dividing by resampled task counts. Intervals condition on the two runs. They exclude between-seed uncertainty.

Require positive difference, p < 0.05 and lower interval endpoint > 0 to claim a strict improvement on this pair. Otherwise report failure to establish improvement. Incomplete validation or a comparator mismatch precludes the test. No interim looks, extra contrasts, pooled hypothesis tests or seed selection.

## Descriptive safeguards only

- Report training gate, late strict (updates 33–48), failures and tokens. Use experiment 29's latest log row and last 128 rollouts per update. Report validation truncation, at least three proved theorems among strict passes, and the mean and sample standard deviation over all three available Dr.GRPO strict rates (0, 2, 3). Never treat responses as independent training seeds.
- Fix k=0,1 for every validation task (270 slots). Among strict passes, run experiment 12 v2 hidden behavioral checks and experiment 39's controlled erasure procedure. Deduplicate by task and source, count each slot. Report full applicability, passed checks, and how many proofs break upon erasure after both controls compile. Timeouts, missing results and invalid controls are unknown. This diagnostic does not measure completeness.
- The joint endpoint requires strict success, fully applicable hidden tests all passing, and target erasure sensitivity. Report observed successes over 270 plus bounds allowing unknown cases to pass. Compare descriptively to experiment 39's B_s0 (130 observed, two unmapped). Require >132 observed joint passes to claim improvement robust to both baseline unknowns. A strict gain alone does not support that claim. No secondary p-values.
- Retain every failure. Only identical infrastructure retries permitted. Archive raw compiler logs on the scoring host. If incomplete by the wrapper cutoff, publish counts, missing work and continuation with no imputation. Do not restart training or the watcher.

## ICML 2027 statistical analysis disclosure

**Yes.** This paper tests hypotheses using newly generated model outputs, including synthetic Lean programs and proofs. These validation outputs were generated before the present plan. We fixed this comparison before scoring the new checkpoint. Earlier exploratory analyses, protocol amendments and selection of previously failed seeds remain disclosed. No anonymous public preregistration URL is supplied. The internal Git record is identifiable and does not establish prospective collection. See the [ICML announcement](https://blog.icml.cc/2026/12/28/introducing-protections-against-p-hacking-and-llm-based-p-hacking/).
