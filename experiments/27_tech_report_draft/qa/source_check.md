# Source check: every number in main.tex against the repo

81 SRC comments, 81 found, 0 missing.

| tex line | source | status | needle |
|---|---|---|---|
| main.tex:45 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | Spearman **+0.482** (95% CI [-0.04, +0.80] |
| main.tex:46 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | Adding usable signal density and coverage makes the error worse (1.790) |
| main.tex:55 | `docs/PLAN.md#L36` | OK | Choosing the environment moves held-out utility by up to 11.4 points (4B). |
| main.tex:59 | `docs/PLAN.md#L19` | OK | A five-coefficient model fit on 1.7B–8B then predicted untouched 14B utility curves with 2 |
| main.tex:60 | `docs/PLAN.md#L38` | OK | The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regret 0.2 |
| main.tex:64 | `docs/PLAN.md#L37` | OK | The first 8B forecast failed: it picked the best cell 0 of 3 times |
| main.tex:65 | `docs/PLAN.md#L42` | OK | Simple rules (fixed HL cell, success/mixedness crossover) match or beat the model on alloc |
| main.tex:66 | `docs/PLAN.md#L43` | OK | A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points |
| main.tex:69 | `docs/PLAN.md#L21` | OK | show predictive relationship translates across domains |
| main.tex:75 | `docs/PLAN.md#L30` | OK | A clean "no" is also a result |
| main.tex:79 | `docs/PLAN.md#L53` | OK | / L2 Form transfer (primary) / The Eq. 7 family, refit on Lean at small scales and frozen, |
| main.tex:93 | `docs/PLAN.md#L52` | OK | / L1 Existence / Environment choice changes held-out Lean utility at matched token budget |
| main.tex:94 | `docs/PLAN.md#L54` | OK | / L3 Coefficient transfer (exploratory) / The paper's math-fit coefficients, applied to Le |
| main.tex:107 | `docs/PLAN.md#L34` | OK | U(E, N, C) is the held-out pass@1 change from each scale's warm start at generated-action- |
| main.tex:121 | `src/rl4cv/experience.py#L60` | OK | Unnormalized leave-one-out advantages a_i = r_i - mean_{j != i} r_j (paper Eq. 2). |
| main.tex:122 | `src/rl4cv/experience.py#L88` | OK | capped responses remain in the reward baseline but carry zero loss weight. |
| main.tex:123 | `src/rl4cv/experience.py#L12` | OK | rho        admitted leave-one-out /advantage/ mass per million generated tokens (Eq. 5) |
| main.tex:124 | `src/rl4cv/experience.py#L103` | OK | Normalized effective sample size (sum m)^2 / (n * sum m^2), with 0 when all masses are 0 ( |
| main.tex:125 | `src/rl4cv/experience.py#L78` | OK | Raw /advantage/ mass of a binary group with k successes: 2k(G-k)/(G-1) (paper Eq. 8). |
| main.tex:134 | `src/rl4cv/utility_model.py#L5` | OK | U_hat = b0 + bN * x_N + bC * s(C) + b_rho * s(C) * z(log rho) + b_H * s(C) * z(H) |
| main.tex:135 | `src/rl4cv/utility_model.py#L7` | OK | with s(C) = C / (C + C0), x_N = log(N / N_a) / log(N_b / N_a) (the paper uses N_a = 1.7B, |
| main.tex:136 | `src/rl4cv/utility_model.py#L41` | OK | Which environment coordinates enter the model; both False gives the budget/scale-only base |
| main.tex:140 | `src/rl4cv/utility_model.py#L130` | OK | beta=np.array([-0.006221, -0.008124, 0.023489, -0.076673, 0.093314]), |
| main.tex:141 | `src/rl4cv/utility_model.py#L132` | OK | logrho_mean=2.280467, |
| main.tex:142 | `src/rl4cv/utility_model.py#L133` | OK | logrho_sd=0.975934, |
| main.tex:146 | `src/rl4cv/utility_model.py#L108` | OK | Environment contrast per unit s(C); it fixes the environment ordering within a scale. |
| main.tex:149 | `docs/PLAN.md#L44` | OK | reproduces RMSE 2.291, rank accuracy 14/18 = 77.8% and regret 0.287 points |
| main.tex:150 | `tests/test_utility_model.py#L57` | OK | pairwise_rank_accuracy(obs, preds) == pytest.approx(14 / 18) |
| main.tex:151 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L20` | OK | The paper reports 2.29 and regret 0.288 |
| main.tex:158 | `src/rl4cv/cells.py#L1` | OK | Policy-relative 2x2 environment construction: group signal (mixedness) x admission/cost. |
| main.tex:159 | `src/rl4cv/cells.py#L8` | OK | prefer it and keep this module as the documented approximation. |
| main.tex:167 | `docs/FACTS_veribench_baselines.md#L15` | OK | **VBV1:** VeriBench V1, 896 tasks: a 614-task core plus the 282-task IndustrySet. |
| main.tex:168 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/PROTOCOL.md#L9` | OK | Benchmark: public `veribench@1.3` (Harbor registry, 896 tasks) |
| main.tex:169 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11` | OK | (train 539 / validation 135 / test 222). Test is never touched. |
| main.tex:176 | `docs/PLAN.md#L75` | OK | / `kernel_binary` / 1 if the file typechecks, has ≥1 `example`, every stated theorem is ke |
| main.tex:177 | `docs/PLAN.md#L71` | OK | a theorem counts as proved only if its axioms are within {`propext`, `Classical.choice`, ` |
| main.tex:178 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11` | OK | - Lean: 4.22.0 VeriBench scorer |
| main.tex:184 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L9` | OK | - Start policy: Experiment 08 v1 `step_658` float16 (Qwen3-1.7B Lean SFT) |
| main.tex:185 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L9` | OK | Pre-RL validation reference: 53/1,080 = 4.91% strict pass@1 |
| main.tex:186 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L27` | OK | Update-0 baseline: fresh fp16 generation of step_658, 46/1080 strict (4.26%), 8 samples (t |
| main.tex:192 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L24` | OK | lr 5e-6, 16 groups x 8 rollouts, 12,288 tokens |
| main.tex:193 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L24` | OK | in-loop mismatch gate at most 0.14% on any update (limit 1%) |
| main.tex:194 | `docs/HEURISTICS.md#L10` | OK | fp16/fp16 0.109% (A100) |
| main.tex:219 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L9` | OK | The scored panel is 14B, four environments, three budgets (8, 16, and 24 million generated |
| main.tex:220 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L13` | OK | / Equation 7, frozen ρ–H model / HL at all three budgets / 0.778 (14/18) / 0.287 / |
| main.tex:221 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L14` | OK | / Highest H / HL at all three budgets / 0.611 / 0.287 / |
| main.tex:222 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L15` | OK | / Fixed label HL / HL at all three budgets / 0.694 / 0.287 / |
| main.tex:223 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L16` | OK | / Highest ρ / HH at all three budgets / 0.444 / 4.423 / |
| main.tex:224 | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L18` | OK | / Uniform choice / — / — / 2.717 / |
| main.tex:232 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v2/results/pilot_v3/RESULTS_night2.md#L5` | OK | **TLDR:** TIE WITH BASELINES. All 384 budget cells completed; 224/384 have strictly positi |
| main.tex:233 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L17` | OK | / rho-H law / 10.78 / [9.53, 12.28] / - / - / |
| main.tex:234 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L20` | OK | 4.42 |
| main.tex:235 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L15` | OK | / P1 law+alpha interval below random's / 1.08 [0.55, 1.82] vs 2.22 [2.03, 2.63] / 0.96 [0. |
| main.tex:236 | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L27` | OK | the law's own predictions rank it at −0.21, law+alpha at 0.46 (Night 4: 0.63 / −0.10 / 0.4 |
| main.tex:243 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | predicts the 100% validation pass-rate gain at 1.7B, 4B, 8B, and 14B with root mean square |
| main.tex:244 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | Carrying the 50% measurement forward has error 3.468 percentage points, so the curve cuts  |
| main.tex:245 | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L57` | OK | *Verdict:* **WITHDRAWN as a law result.** |
| main.tex:253 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens |
| main.tex:254 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | top-1 regret **0.209** vs 0.197 expected for a random pick |
| main.tex:255 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081) |
| main.tex:256 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] |
| main.tex:257 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | 3-seed reliability +0.663 |
| main.tex:258 | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L8` | OK | Qwen3-1.7B (revision `70d244cc...`) thinking off |
| main.tex:267 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L37` | OK | Gain over update 0 at 48: A +41.54 [35.20, 47.70], B +45.79 [38.68, 52.84]. |
| main.tex:268 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L3` | OK | A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65 |
| main.tex:269 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L3` | OK | is -21.00 points, task-only 95% interval [-24.29, -17.73] |
| main.tex:270 | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L3` | OK | exact permutation test over the 7 run means, two-sided p = 0.286 |
| main.tex:278 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L3` | OK | **Locked:** 12-13-2026 (Sun 13 Dec 2026), v2 after design QA |
| main.tex:288 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L16` | OK | 1. Probe: three independent G=8 probes of the start policy on all 539 D-013 train tasks |
| main.tex:289 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L16` | OK | (temperature 0.6, top_p 0.95, top_k 20, max 12,288 new tokens) |
| main.tex:290 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L17` | OK | n_cell = the largest size all four cells can fill, minimum 24. |
| main.tex:291 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L19` | OK | 4. Stage D: the paper's fresh confirmation probe is **waived** |
| main.tex:297 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L27` | OK | Frozen with `freeze_forecast` into `forecasts/`, committed and pushed to main before the f |
| main.tex:304 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L31` | OK | - Budget: matched generated-action-token budget C per run = 32 × (Exp 25 groups per update |
| main.tex:305 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L32` | OK | - Seeds: 0, 1, 2 per environment → 15 runs |
| main.tex:306 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L33` | OK | strict Lean-checked `kernel_binary` pass@1 on the 135 D-013 validation tasks × **16** samp |
| main.tex:316 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L37` | OK | Resampling unit for every CI: D-013 validation `group_id` clusters (from the split manifes |
| main.tex:317 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L39` | OK | **FAIL** if p ≥ 0.05 and the spread point estimate is below 3.7 pp (the paper's smallest c |
| main.tex:318 | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L40` | OK | primary over all 10 pairs of the 5 environments, secondary over the 6 pairs of the 2×2 cel |
| main.tex:361 | `docs/PLAN.md#L39` | OK | Leave-one-scale-out (LOSO) RMSE 2.09. |
| main.tex:370 | `docs/DATASETS.md#L19` | OK | **Do not use.** It is derived from HumanEval, which overlaps VeriBench's `humaneval_set`. |
