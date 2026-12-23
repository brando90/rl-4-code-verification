# ICML 2027 Source Check: Every `% SRC:` Comment Verified Against the Repo

86 SRC comments, 86 found, 0 missing.

| TeX location | Source | Status | Needle |
|---|---|---|---|
| `body.tex:7` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `Spearman **+0.482** (95% CI [-0.04, +0.80]` |
| `body.tex:8` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `top-1 regret **0.209** vs 0.197 expected for a random pick` |
| `body.tex:9` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081)` |
| `body.tex:10` | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | `Adding usable signal density and coverage makes the error worse (1.790)` |
| `body.tex:12` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L16` | OK | `Update 2 has **22,654/864,717 = 2.61982%** mismatched token positions` |
| `body.tex:13` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | `is -21.00 points, task-only 95% interval [-24.29, -17.73]` |
| `body.tex:14` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | ``165–190 / 256` groups (`64.5%–74.2%`)` |
| `body.tex:15` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L27` | OK | `all 7 runs `<= 0.384%`, well under the `1%` limit` |
| `body.tex:17` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/TELEMETRY_AUDIT_12-23-2026.md#L20` | OK | `exhausted its entire `18.39M`-token budget in 18 updates with only **1 active group (` |
| `sections/01_intro.tex:5` | `docs/PLAN.md#L36` | OK | `Choosing the environment moves held-out utility by up to 11.4 points (4B).` |
| `sections/01_intro.tex:8` | `docs/PLAN.md#L38` | OK | `The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regre` |
| `sections/01_intro.tex:12` | `docs/PLAN.md#L37` | OK | `The first 8B forecast failed: it picked the best cell 0 of 3 times` |
| `sections/01_intro.tex:13` | `docs/PLAN.md#L43` | OK | `A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points` |
| `sections/01_intro.tex:35` | `docs/PLAN.md#L52` | OK | `/ L1 Existence / Environment choice changes held-out Lean utility at matched token bu` |
| `sections/01_intro.tex:36` | `docs/PLAN.md#L53` | OK | `/ L2 Form transfer (primary) / The Eq. 7 family, refit on Lean at small scales and fr` |
| `sections/01_intro.tex:37` | `docs/PLAN.md#L54` | OK | `/ L3 Coefficient transfer (exploratory) / The paper's math-fit coefficients, applied ` |
| `sections/01_intro.tex:38` | `docs/PLAN.md#L55` | OK | `/ L4 Reward-channel transfer /` |
| `sections/01_intro.tex:39` | `docs/PLAN.md#L56` | OK | `/ L5 Target transfer / Cell effects on the within-source panel carry to VeriBench` |
| `sections/02_method.tex:6` | `docs/PLAN.md#L34` | OK | `U(E, N, C) is the held-out pass@1 change from each scale's warm start at generated-ac` |
| `sections/02_method.tex:15` | `src/rl4cv/experience.py#L60` | OK | `Unnormalized leave-one-out advantages a_i = r_i - mean_{j != i} r_j (paper Eq. 2).` |
| `sections/02_method.tex:16` | `src/rl4cv/experience.py#L165` | OK | `rho=TOKENS_PER_MILLION * total_adm / total_tokens,` |
| `sections/02_method.tex:17` | `src/rl4cv/experience.py#L103` | OK | `Normalized effective sample size (sum m)^2 / (n * sum m^2), with 0 when all masses ar` |
| `sections/02_method.tex:19` | `src/rl4cv/experience.py#L78` | OK | `Raw /advantage/ mass of a binary group with k successes: 2k(G-k)/(G-1) (paper Eq. 8).` |
| `sections/02_method.tex:26` | `src/rl4cv/utility_model.py#L5` | OK | `U_hat = b0 + bN * x_N + bC * s(C) + b_rho * s(C) * z(log rho) + b_H * s(C) * z(H)` |
| `sections/02_method.tex:28` | `src/rl4cv/utility_model.py#L130` | OK | `beta=np.array([-0.006221, -0.008124, 0.023489, -0.076673, 0.093314]),` |
| `sections/02_method.tex:29` | `src/rl4cv/utility_model.py#L131` | OK | `C0=14.36651` |
| `sections/02_method.tex:33` | `docs/PLAN.md#L44` | OK | `reproduces RMSE 2.291, rank accuracy 14/18 = 77.8% and regret 0.287 points` |
| `sections/02_method.tex:34` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L20` | OK | `The paper reports 2.29 and regret 0.288` |
| `sections/02_method.tex:39` | `docs/FACTS_veribench_baselines.md#L15` | OK | `**VBV1:** VeriBench V1, 896 tasks: a 614-task core plus the 282-task IndustrySet.` |
| `sections/02_method.tex:41` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11` | OK | `(train 539 / validation 135 / test 222). Test is never touched.` |
| `sections/02_method.tex:42` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L5` | OK | `539 train tasks in 400 groups` |
| `sections/02_method.tex:44` | `docs/PLAN.md#L75` | OK | `/ `kernel_binary` / 1 if the file typechecks, has ≥1 `example`, every stated theorem ` |
| `sections/02_method.tex:45` | `docs/PLAN.md#L71` | OK | `a theorem counts as proved only if its axioms are within {`propext`, `Classical.choic` |
| `sections/02_method.tex:48` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L29` | OK | `Update-0 baseline: fresh fp16 generation of step_658, 46/1080 strict (4.26%), 8 sampl` |
| `sections/02_method.tex:53` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L26` | OK | `lr 5e-6, 16 groups x 8 rollouts, 12,288 tokens` |
| `sections/02_method.tex:56` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L16` | OK | `Update 2 has **22,654/864,717 = 2.61982%** mismatched token positions` |
| `sections/02_method.tex:58` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L27` | OK | `Gate value (max over updates) 0.0783%, 12.8x under 1%.` |
| `sections/02_method.tex:59` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L27` | OK | `all 7 runs `<= 0.384%`, well under the `1%` limit` |
| `sections/02_method.tex:60` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/TELEMETRY_AUDIT_12-23-2026.md#L19` | OK | ``max_gate_share <= 0.000945`` |
| `sections/03_cross_domain.tex:21` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L13` | OK | `/ Equation 7, frozen ρ–H model / HL at all three budgets / 0.778 (14/18) / 0.287 /` |
| `sections/03_cross_domain.tex:22` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L16` | OK | `/ Highest ρ / HH at all three budgets / 0.444 / 4.423 /` |
| `sections/03_cross_domain.tex:23` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L17` | OK | `/ rho-H law / 10.78 / [9.53, 12.28] / - / - /` |
| `sections/03_cross_domain.tex:24` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L27` | OK | `the law's own predictions rank it at −0.21, law+alpha at 0.46 (Night 4: 0.63 / −0.10 ` |
| `sections/03_cross_domain.tex:25` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L17` | OK | `/ P3 best-on-n3 lowest point regret / 0.12 / 0.14 (m02 again) / yes /` |
| `sections/03_cross_domain.tex:26` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L115` | OK | `**224/384 (58.33% [56.51, 60.16], p-val=n/a)** have strictly positive observed joint ` |
| `sections/03_cross_domain.tex:27` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L22` | OK | `/ ρ–H law (Eq. 7) / e08, e08, e08 / 0.93 / [0.53, 1.66] /` |
| `sections/03_cross_domain.tex:28` | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | `predicts the 100% validation pass-rate gain at 1.7B, 4B, 8B, and 14B with root mean s` |
| `sections/03_cross_domain.tex:29` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L13` | OK | `AUC **0.9313 [0.9093, 0.9519], p-val=0.0001**` |
| `sections/03_cross_domain.tex:30` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L14` | OK | `Expected calibration error (ECE, ten equal-width bins) is **0.1122 [0.0978, 0.1375]` |
| `sections/03_cross_domain.tex:35` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L14` | OK | `/ Highest H / HL at all three budgets / 0.611 / 0.287 /` |
| `sections/03_cross_domain.tex:36` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L15` | OK | `/ Fixed label HL / HL at all three budgets / 0.694 / 0.287 /` |
| `sections/03_cross_domain.tex:39` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens` |
| `sections/03_cross_domain.tex:40` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `3-seed reliability +0.663` |
| `sections/03_cross_domain.tex:43` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `mean response length per rollout vs gain is **+0.476** [-0.07, +0.83]` |
| `sections/03_cross_domain.tex:46` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L15` | OK | `/ P1 law+alpha interval below random's / 1.08 [0.55, 1.82] vs 2.22 [2.03, 2.63] / 0.9` |
| `sections/03_cross_domain.tex:48` | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | `Carrying the 50% measurement forward has error 3.468 percentage points, so the curve ` |
| `sections/03_cross_domain.tex:60` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L3` | OK | `Llama-3.2-1B reaches 2.96% validation pass@1 (no DT, 3 seeds, SD 0.52 pts) and Llama-` |
| `sections/03_cross_domain.tex:61` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L23` | OK | `/ Qwen3-1.7B-Base pooled (3 seeds, V26/expt_v16) / 163 / 3240 / 5.03% [2.87, 7.56] / ` |
| `sections/03_cross_domain.tex:62` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L24` | OK | `/ Qwen3-4B-Base pooled (2 seeds, V26) / 191 / 2160 / 8.84% [5.69, 12.45] / n/a /` |
| `sections/03_cross_domain.tex:65` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L14` | OK | `Predicted active share is **0.2485 [0.2273, 0.2694]**, versus observed **0.1373 [0.10` |
| `sections/04_reward_collapse.tex:5` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | `A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65` |
| `sections/04_reward_collapse.tex:9` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L7` | OK | `A 50.89% [43.55, 57.84], B 34.64% [28.99, 40.15]` |
| `sections/04_reward_collapse.tex:12` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | `exact permutation test over the 7 run means, two-sided p = 0.286` |
| `sections/04_reward_collapse.tex:15` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L15` | OK | `stated theorems per cell at 48: A s2 1.38, B s2 5.57 (start 9.16` |
| `sections/04_reward_collapse.tex:29` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | ``165–190 / 256` groups (`64.5%–74.2%`)` |
| `sections/04_reward_collapse.tex:30` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | ``165–211 / 256` (`64.5%–82.4%`)` |
| `sections/04_reward_collapse.tex:32` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | `(`B_s2`: `0.0459 → 0.0934`, `+103%`; `B_s3`: `0.0490 → 0.1142`, `+133%`)` |
| `sections/04_reward_collapse.tex:33` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L27` | OK | `highest late-stage gradient norm of all seven runs (`0.4323` in `u33–48`` |
| `sections/04_reward_collapse.tex:59` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L22` | OK | `/ `B_s2` / `3.82%` /` |
| `sections/04_reward_collapse.tex:60` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L23` | OK | `/ `B_s3` / `15.65%` /` |
| `sections/05_lean_2x2.tex:4` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L3` | OK | `**Locked:** 12-13-2026 (Sun 13 Dec 2026), v2 after design QA` |
| `sections/05_lean_2x2.tex:8` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/STATUS.md#L36` | OK | `**48/1,080 = 4.44% strict pass@1**, inside the pre-registered 37-69 band` |
| `sections/05_lean_2x2.tex:10` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L36` | OK | `Over the 3 probes only 93 of 539 train tasks (17.3%) are ever mixed` |
| `sections/05_lean_2x2.tex:13` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L53` | OK | `Result: HH 44, LH 45, HL 2, LL 2 mixed tasks.` |
| `sections/05_lean_2x2.tex:27` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L70` | OK | `Eq. 7 frozen 14B Û ranking: LL > HL > UNI > LH > HH` |
| `sections/05_lean_2x2.tex:51` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/TELEMETRY_AUDIT_12-23-2026.md#L11` | OK | `/ `LL_s0` / `+10.70 pp` (#1) / `18` / `19,286,539` (`104.9%`) / `1` (`17 / 18`) /` |
| `sections/05_lean_2x2.tex:52` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/TELEMETRY_AUDIT_12-23-2026.md#L12` | OK | `/ `LH_s0` / `-6.31 pp` (#4) / `42` / `14,549,457` (`79.1%`) / `345` (`0 / 42`) /` |
| `sections/05_lean_2x2.tex:53` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/TELEMETRY_AUDIT_12-23-2026.md#L13` | OK | `/ `HH_s1` / `-7.51 pp` (#5) / `44` / `7,942,872` (`43.2%`) / `308` (`0 / 44`) /` |
| `sections/05_lean_2x2.tex:71` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/PROTOCOL.md#L29` | OK | `increase from `93/539` (`17.3%`, Exp 26 at 1.7B) to `[135, 260] / 539` (`25%–48%`) at` |
| `sections/06_related_limits.tex:5` | `docs/PLAN.md#L39` | OK | `Leave-one-scale-out (LOSO) RMSE 2.09.` |
| `sections/06_related_limits.tex:8` | `docs/DATASETS.md#L19` | OK | `**Do not use.** It is derived from HumanEval, which overlaps VeriBench's `humaneval_s` |
| `sections/A_appendix.tex:7` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L18` | OK | `/ 1 / 857,536 / 18 / 538 / 0.0648% / 0.00053 / 0.230 / pass /` |
| `sections/A_appendix.tex:8` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L25` | OK | `/ 8 / 685,342 / 22 / 488 / 0.0744% / 0.00060 / 0.260 / pass /` |
| `sections/A_appendix.tex:35` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L23` | OK | `/ `B_s3` / `15.65%` / `6.15%` / `0.1008` / `15.82%` / `0.2061` / `4.98%` / `0.1420` /` |
| `sections/A_appendix.tex:72` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/PROTOCOL.md#L89` | OK | ``gemma-3-1b-pt` pooled validation pass@1 (no DT): `[0.2%, 3.5%]`` |
| `sections/A_appendix.tex:74` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/PROTOCOL.md#L31` | OK | `Uniform-pool `ρ_4B > ρ_1.7B` (`> 9.99`) and `H_4B > H_1.7B` (`> 0.135`).` |
