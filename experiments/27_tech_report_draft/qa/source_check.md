# Source check: every number in main.tex against the repo

124 SRC comments, 124 found, 0 missing.

| tex line | source | status | needle |
|---|---|---|---|
| main.tex:46 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | Spearman **+0.482** (95% CI [-0.04, +0.80] |
| main.tex:47 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | Adding usable signal density and coverage makes the error worse (1.790) |
| main.tex:56 | `docs/PLAN.md#L36` | OK | Choosing the environment moves held-out utility by up to 11.4 points (4B). |
| main.tex:60 | `docs/PLAN.md#L19` | OK | A five-coefficient model fit on 1.7B–8B then predicted untouched 14B utility curves with 2 |
| main.tex:61 | `docs/PLAN.md#L38` | OK | The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regret 0.2 |
| main.tex:65 | `docs/PLAN.md#L37` | OK | The first 8B forecast failed: it picked the best cell 0 of 3 times |
| main.tex:66 | `docs/PLAN.md#L42` | OK | Simple rules (fixed HL cell, success/mixedness crossover) match or beat the model on alloc |
| main.tex:67 | `docs/PLAN.md#L43` | OK | A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points |
| main.tex:70 | `docs/PLAN.md#L21` | OK | show predictive relationship translates across domains |
| main.tex:76 | `docs/PLAN.md#L30` | OK | A clean "no" is also a result |
| main.tex:80 | `docs/PLAN.md#L53` | OK | / L2 Form transfer (primary) / The Eq. 7 family, refit on Lean at small scales and frozen, |
| main.tex:94 | `docs/PLAN.md#L52` | OK | / L1 Existence / Environment choice changes held-out Lean utility at matched token budget |
| main.tex:95 | `docs/PLAN.md#L52` | OK | exceeds the two-seed endpoint gap at ≥ 2 of 4 scales (paper spreads: 3.7–11.4 points) |
| main.tex:96 | `docs/PLAN.md#L54` | OK | / L3 Coefficient transfer (exploratory) / The paper's math-fit coefficients, applied to Le |
| main.tex:97 | `docs/PLAN.md#L55` | OK | / L4 Reward-channel transfer / |
| main.tex:98 | `docs/PLAN.md#L56` | OK | / L5 Target transfer / Cell effects on the within-source panel carry to VeriBench |
| main.tex:111 | `docs/PLAN.md#L34` | OK | U(E, N, C) is the held-out pass@1 change from each scale's warm start at generated-action- |
| main.tex:125 | `src/rl4cv/experience.py#L60` | OK | Unnormalized leave-one-out advantages a_i = r_i - mean_{j != i} r_j (paper Eq. 2). |
| main.tex:126 | `src/rl4cv/experience.py#L88` | OK | capped responses remain in the reward baseline but carry zero loss weight. |
| main.tex:127 | `src/rl4cv/experience.py#L85` | OK | Return (raw mass, admitted mass, token-weighted admitted mass) for one group (Eq. 4). |
| main.tex:128 | `src/rl4cv/experience.py#L165` | OK | rho=TOKENS_PER_MILLION * total_adm / total_tokens, |
| main.tex:129 | `src/rl4cv/experience.py#L12` | OK | rho        admitted leave-one-out /advantage/ mass per million generated tokens (Eq. 5) |
| main.tex:130 | `src/rl4cv/experience.py#L103` | OK | Normalized effective sample size (sum m)^2 / (n * sum m^2), with 0 when all masses are 0 ( |
| main.tex:131 | `src/rl4cv/experience.py#L78` | OK | Raw /advantage/ mass of a binary group with k successes: 2k(G-k)/(G-1) (paper Eq. 8). |
| main.tex:141 | `src/rl4cv/utility_model.py#L5` | OK | U_hat = b0 + bN * x_N + bC * s(C) + b_rho * s(C) * z(log rho) + b_H * s(C) * z(H) |
| main.tex:142 | `src/rl4cv/utility_model.py#L7` | OK | with s(C) = C / (C + C0), x_N = log(N / N_a) / log(N_b / N_a) (the paper uses N_a = 1.7B, |
| main.tex:143 | `src/rl4cv/utility_model.py#L41` | OK | Which environment coordinates enter the model; both False gives the budget/scale-only base |
| main.tex:147 | `src/rl4cv/utility_model.py#L130` | OK | beta=np.array([-0.006221, -0.008124, 0.023489, -0.076673, 0.093314]), |
| main.tex:148 | `src/rl4cv/utility_model.py#L132` | OK | logrho_mean=2.280467, |
| main.tex:149 | `src/rl4cv/utility_model.py#L133` | OK | logrho_sd=0.975934, |
| main.tex:150 | `src/rl4cv/utility_model.py#L131` | OK | C0=14.36651 |
| main.tex:151 | `src/rl4cv/utility_model.py#L134` | OK | H_mean=0.429913 |
| main.tex:152 | `src/rl4cv/utility_model.py#L135` | OK | H_sd=0.290342 |
| main.tex:153 | `src/rl4cv/utility_model.py#L8` | OK | N_b = 4B |
| main.tex:154 | `src/rl4cv/utility_model.py#L10` | OK | as a fraction (0.01 = one percentage point) |
| main.tex:158 | `src/rl4cv/utility_model.py#L108` | OK | Environment contrast per unit s(C); it fixes the environment ordering within a scale. |
| main.tex:162 | `docs/PLAN.md#L44` | OK | reproduces RMSE 2.291, rank accuracy 14/18 = 77.8% and regret 0.287 points |
| main.tex:163 | `tests/test_utility_model.py#L57` | OK | pairwise_rank_accuracy(obs, preds) == pytest.approx(14 / 18) |
| main.tex:164 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L20` | OK | The paper reports 2.29 and regret 0.288 |
| main.tex:171 | `src/rl4cv/cells.py#L1` | OK | Policy-relative 2x2 environment construction: group signal (mixedness) x admission/cost. |
| main.tex:172 | `src/rl4cv/cells.py#L8` | OK | prefer it and keep this module as the documented approximation. |
| main.tex:173 | `src/rl4cv/cells.py#L3` | OK | This follows the rules described in the paper's Section 4 and Appendix A as closely as the |
| main.tex:174 | `src/rl4cv/cells.py#L5` | OK | three independent G=8 probes |
| main.tex:175 | `src/rl4cv/cells.py#L6` | OK | mean starting success across cells |
| main.tex:183 | `docs/FACTS_veribench_baselines.md#L15` | OK | **VBV1:** VeriBench V1, 896 tasks: a 614-task core plus the 282-task IndustrySet. |
| main.tex:184 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/PROTOCOL.md#L9` | OK | Benchmark: public `veribench@1.3` (Harbor registry, 896 tasks) |
| main.tex:185 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11` | OK | (train 539 / validation 135 / test 222). Test is never touched. |
| main.tex:192 | `docs/PLAN.md#L75` | OK | / `kernel_binary` / 1 if the file typechecks, has ≥1 `example`, every stated theorem is ke |
| main.tex:193 | `docs/PLAN.md#L71` | OK | a theorem counts as proved only if its axioms are within {`propext`, `Classical.choice`, ` |
| main.tex:194 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11` | OK | - Lean: 4.22.0 VeriBench scorer |
| main.tex:200 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L9` | OK | - Start policy: Experiment 08 v1 `step_658` float16 (Qwen3-1.7B Lean SFT) |
| main.tex:201 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L9` | OK | Pre-RL validation reference: 53/1,080 = 4.91% strict pass@1 |
| main.tex:202 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L29` | OK | Update-0 baseline: fresh fp16 generation of step_658, 46/1080 strict (4.26%), 8 samples (t |
| main.tex:211 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L26` | OK | lr 5e-6, 16 groups x 8 rollouts, 12,288 tokens |
| main.tex:212 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L26` | OK | in-loop mismatch gate at most 0.14% on any update (limit 1%) |
| main.tex:213 | `docs/HEURISTICS.md#L10` | OK | When bf16 fails the mismatch gate, fp16 is the measured fallback |
| main.tex:214 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L10` | OK | trims the final update so every run stops within ±5% of C/2 and C |
| main.tex:239 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L9` | OK | The scored panel is 14B, four environments, three budgets (8, 16, and 24 million generated |
| main.tex:240 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L13` | OK | / Equation 7, frozen ρ–H model / HL at all three budgets / 0.778 (14/18) / 0.287 / |
| main.tex:241 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L14` | OK | / Highest H / HL at all three budgets / 0.611 / 0.287 / |
| main.tex:242 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L15` | OK | / Fixed label HL / HL at all three budgets / 0.694 / 0.287 / |
| main.tex:243 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L16` | OK | / Highest ρ / HH at all three budgets / 0.444 / 4.423 / |
| main.tex:244 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L18` | OK | / Uniform choice / — / — / 2.717 / |
| main.tex:255 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v2/results/pilot_v3/RESULTS_night2.md#L5` | OK | **TLDR:** TIE WITH BASELINES. All 384 budget cells completed; 224/384 have strictly positi |
| main.tex:256 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L17` | OK | / rho-H law / 10.78 / [9.53, 12.28] / - / - / |
| main.tex:257 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L20` | OK | 4.42 |
| main.tex:258 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L15` | OK | / P1 law+alpha interval below random's / 1.08 [0.55, 1.82] vs 2.22 [2.03, 2.63] / 0.96 [0. |
| main.tex:259 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L27` | OK | the law's own predictions rank it at −0.21, law+alpha at 0.46 (Night 4: 0.63 / −0.10 / 0.4 |
| main.tex:260 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L37` | OK | the plain law also beats random here (0.93 [0.44, 1.73]) |
| main.tex:261 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L22` | OK | / ρ–H law (Eq. 7) / e08, e08, e08 / 0.93 / [0.53, 1.66] / |
| main.tex:262 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L17` | OK | / P3 best-on-n3 lowest point regret / 0.12 / 0.14 (m02 again) / yes / |
| main.tex:263 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L29` | OK | n4 is a forgetting regime (132 of 144 cells not positive) |
| main.tex:264 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L16` | OK | / P2 law+alpha not better than law / diff [−0.23, +0.51] / diff [−0.24, +0.32] / yes / |
| main.tex:271 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | predicts the 100% validation pass-rate gain at 1.7B, 4B, 8B, and 14B with root mean square |
| main.tex:272 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | Carrying the 50% measurement forward has error 3.468 percentage points, so the curve cuts  |
| main.tex:273 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L57` | OK | *Verdict:* **WITHDRAWN as a law result.** |
| main.tex:282 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens |
| main.tex:283 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | top-1 regret **0.209** vs 0.197 expected for a random pick |
| main.tex:284 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081) |
| main.tex:285 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] |
| main.tex:286 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | 3-seed reliability +0.663 |
| main.tex:287 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L8` | OK | Qwen3-1.7B (revision `70d244cc...`) thinking off |
| main.tex:297 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L21` | OK | Pooled over 2 seeds, B minus A |
| main.tex:298 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L39` | OK | Gain over update 0 at 48: A +41.54 [35.20, 47.70], B +45.79 [38.68, 52.84]. |
| main.tex:299 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65 |
| main.tex:300 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | is -21.00 points, task-only 95% interval [-24.29, -17.73] |
| main.tex:301 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | The task-only interval excludes seed variance. |
| main.tex:302 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | exact permutation test over the 7 run means, two-sided p = 0.286 |
| main.tex:303 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L13` | OK | / B minus A / +12.52 / -4.03 / -57.25 / -16.25 [-19.17, -13.28] / |
| main.tex:311 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L3` | OK | **Locked:** 12-13-2026 (Sun 13 Dec 2026), v2 after design QA |
| main.tex:327 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L16` | OK | 1. Probe: three independent G=8 probes of the start policy on all 539 D-013 train tasks |
| main.tex:328 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L16` | OK | (temperature 0.6, top_p 0.95, top_k 20, max 12,288 new tokens) |
| main.tex:329 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L17` | OK | n_cell = the largest size all four cells can fill, minimum 24. |
| main.tex:330 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L19` | OK | 4. Stage D: the paper's fresh confirmation probe is **waived** |
| main.tex:331 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L17` | OK | 2. Cells, primary rule: `rl4cv.cells.stage_a_bands` on probe 1, then `select_balanced_cell |
| main.tex:332 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L21` | OK | 6. Every environment must have ρ > 0 |
| main.tex:338 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L26` | OK | measured **per probe stage at G = 8** (groups keyed by (stage, task id), never merged into |
| main.tex:339 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L27` | OK | Frozen with `freeze_forecast` into `forecasts/`, committed and pushed to main before the f |
| main.tex:347 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L31` | OK | - Budget: matched generated-action-token budget C per run = 32 × (Exp 25 groups per update |
| main.tex:348 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L32` | OK | - Seeds: 0, 1, 2 per environment → 15 runs |
| main.tex:349 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L9` | OK | Gate: our pipeline must reproduce it within ±1.5 points before any training |
| main.tex:350 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L33` | OK | strict Lean-checked `kernel_binary` pass@1 on the 135 D-013 validation tasks × **16** samp |
| main.tex:364 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L37` | OK | Resampling unit for every CI: D-013 validation `group_id` clusters (from the split manifes |
| main.tex:365 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L39` | OK | **FAIL** if p ≥ 0.05 and the spread point estimate is below 3.7 pp (the paper's smallest c |
| main.tex:366 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L40` | OK | primary over all 10 pairs of the 5 environments, secondary over the 6 pairs of the 2×2 cel |
| main.tex:367 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L42` | OK | - L1 FAIL → "NOT SUPPORTED at 1.7B: environment choice does not move held-out Lean utility |
| main.tex:368 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L43` | OK | - L1 PASS and L3 PASS → "SUPPORTED at a single scale (L1, L3); L2 cross-scale transfer UNT |
| main.tex:369 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L44` | OK | - L1 PASS and L3 FAIL → "REFUTED for coefficient transfer at 1.7B; L2 UNTESTED." |
| main.tex:370 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L45` | OK | fewer than 2 complete waves → "INCONCLUSIVE (PARTIAL)" regardless. |
| main.tex:371 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L54` | OK | hard stop Thu 12-17-2026 23:59 PST |
| main.tex:404 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS.md#L65` | OK | / HH / missing / 50.09 / 19.63 / |
| main.tex:405 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS.md#L69` | OK | / UNI / 5.32 / 11.44 / 6.99 / 5.65 / 63.66 / 62.13 / |
| main.tex:406 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/analysis/out/results_e26.json#L139` | OK | "perm_p": 0.2857142857142857 |
| main.tex:409 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS.md#L93` | OK | fixed HL (pp) / 58.06 |
| main.tex:415 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS.md#L110` | OK | 298/2,160 = 13.80% |
| main.tex:437 | `docs/PLAN.md#L39` | OK | Leave-one-scale-out (LOSO) RMSE 2.09. |
| main.tex:446 | `docs/DATASETS.md#L19` | OK | **Do not use.** It is derived from HumanEval, which overlaps VeriBench's `humaneval_set`. |
| main.tex:454 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L5` | OK | The full 02B design needs 4 scales up to 14B. |
| main.tex:459 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L33` | OK | This replaces PLAN §5's ~1,000-task within-source panel |
| main.tex:472 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L15` | OK | stated theorems per cell at 48: A s2 1.38, B s2 5.57 (start 9.16 |
| main.tex:473 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/PROTOCOL.md#L9` | OK | (frozen scorer, `--skip-tc`) |
| main.tex:477 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L22` | OK | Per environment, record starting pass@1 and the share of prompts seen in Exp 08 SFT data. |
| main.tex:481 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L51` | OK | Host: skampere3 GPUs 5 and 7 only (shared). |
| main.tex:484 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L14` | OK | gate 0/1,080 was a scorer-port bug, not a model result |
