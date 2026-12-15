Hey, I'm Brando. I need a blunt second opinion on a pre-registered experiment that just hit a hole in its own protocol. Please don't touch any files or run anything, just reason and answer. Be direct, and tell me where you disagree with each other's likely take.

## The experiment (Exp 26, rl4cv)
Does the "rho-H" environment-utility law (from math RL) transfer to Lean 4 code verification? Single scale: Qwen3-1.7B SFT checkpoint, VeriBench V1 D-013, 539 train tasks, 135 val tasks. Pre-registered, frozen-before-training design:
- 3 independent probes of ALL 539 train tasks, G=8 samples each (T=0.6, max 12288 tokens). Reward is strict pass (0/1).
- Build 4 disjoint "environments" (cells) HH/HL/LH/LL = (signal high/low) x (admission high/low), where signal = share of the 3 G=8 groups that are *mixed* (some success, some failure), and admission = share of non-length-capped responses; plus UNI (stable-hash uniform draw). Each cell n_cell prompts. Primary rule (stage_a_bands + select_balanced_cells) -> if it cannot fill 4 disjoint cells of >=24, a pre-declared fallback (PROTOCOL 2.3): median splits on pooled stats, hash-capped to common n_cell.
- Forecast model: frozen 14B-fitted Eq. 7: U_hat = b0 + bN*x_N + bC*s(C) + b_rho*s(C)*z(log rho) + b_H*s(C)*z(H). rho = admitted leave-one-out |advantage| mass per million generated tokens, H = normalized effective sample size. log rho needs rho > 0.
- Forecast frozen+committed before training. Then 15 GRPO runs (5 envs x 3 seeds, budget C=32 update-equivalents). Outcome = strict pass@1 on 135 val tasks x16 samples.
- Hypotheses: L1 = existence (permutation test that predicted-U ordering/slope is > chance), L3 = coefficient transfer (rank accuracy of the forecast across envs). L2 (cross-scale form transfer) is explicitly UNTESTED. Verdicts: L1 fail -> NOT SUPPORTED at 1.7B; L1&L3 pass -> SUPPORTED at a single scale; L1 pass & L3 fail -> REFUTED for coefficient transfer; else INCONCLUSIVE.
- Hard stop Thu Dec 17 2026 23:59 PST. ~3 days left; each run is GPU hours; 2 GPU lanes.

PROTOCOL 2.6 (verbatim): "Every environment must have rho > 0 (else log rho is undefined); an environment with rho = 0 is replaced by the next hash-ranked candidate set before freezing, recorded."
Amendment A5 (fallback tie-breaks): mixedness ties -> higher pooled success then stable hash; admission ties -> shorter mean length then stable hash; fallback does not re-balance mean starting success.
"Candidate set" is not defined anywhere in the protocol.

## What happened
The primary rule failed at every n (the HL stage-A band pool is empty), so the fallback median split ran: n_cell = 104, quadrants HH 165, HL 104, LH 104, LL 166 tasks (cells are hash-capped to 104).
Pooled stats over the 3 probes (all measured, nothing frozen yet):
- Mixedness values: 0.0 for 446 tasks; 0.33 for 19; 0.67 for 25; 1.0 for 49. So only 93 of 539 tasks (17%) are ever mixed. All 446 other tasks had 0 successes in all 24 samples (no all-success tasks exist). Mixed groups per probe: 73, 67, 76.
- 89 of the 93 mixed tasks are in the high-admission half (HH/HL+...); quadrant counts of mixed tasks: HH 89, HL 4, LH 0, LL 0. (Admission is poor in general: 446 tasks have some capped response, 7 have admission 0.)
- Measured rho (probe1/2/3): HH 49.4/44.6/52.3; HL 1.01/0.66/1.11 (H 0.038/0.01/0.019); LH 0/0/0; LL 0/0/0; UNI 11.8/7.9/10.3.
- Strict pass@1 per probe on train: 0.046, 0.04, 0.044 — a 17%-of-prompts tail carries all the signal.
So LH and LL both have rho = 0, and not by bad luck: the entire quadrants contain zero mixed prompts. A literal "next hash-ranked candidate set" inside the same quadrant is still all-zero-reward prompts; LH has exactly n_cell=104 members so there is no "next" window at all, LL has 166 (one more window, still zero). Any cell with rho>0 must include some of the 93 mixed prompts, which the median-split quadrants give to HH (89) and HL (4).

## What I need from you
1. Is PROTOCOL 2.6 fully determined here (i.e., can it be executed literally and mechanically to give 5 envs with rho>0)? Yes/no and why.
2. If no: is there a replacement that stays within the *spirit and wording* of 2.6 (and the pre-registration discipline: decided from probe data only, before freezing, no outcome peeking, hash-based, recorded) and does NOT change the hypotheses/verdict logic? Or does every fix amount to a design change that should be flagged to the owner instead of silently applied? Be explicit: pick one.
3. Rank concrete options. Candidates I thought of (add your own):
   (a) Redefine the 4 cells over the 93 mixed prompts only (split mixed prompts by mixedness x admission, hash-capped to ~23 each; below the 24 floor in the primary rule), UNI stays a uniform draw from all 539.
   (b) Keep the median-split cells; keep HH, HL, UNI; replace LH/LL with hash-ranked candidate sets drawn from *all not-yet-used prompts with mixedness>0* on the cell's own admission side — but there are only ~0 left, so effectively infeasible.
   (c) Run LH/LL as-is (they have rho = 0, their expected utility is ~0 change, GRPO gets no gradient), exclude them from Eq. 7 forecasting (log rho undefined) and report L1/L3 on the defined envs only. Or substitute a pre-declared rho floor epsilon for log rho — flag that this is a change to the frozen Eq. 7.
   (d) Change the sampling/probe regime (more samples per prompt, higher T, different reward) to find more mixed prompts — costs GPU time, breaks the "3 probes G=8" design.
   (e) Stop and report to the owner, run nothing.
   For each: does it keep L1/L3 meaningful (statistical power with ~3 usable envs and 3 seeds?), does it risk p-hacking, does it fit the Dec 17 deadline?
4. Your recommendation: the single option to execute, the exact mechanical rule to write into AMENDMENTS.md (A11), and the verdict-wording caveats that must be stated. If your answer is "stop and report", say precisely what the owner needs to decide.
Keep it under ~600 words. Start with a one-line bottom line.
