# ICML 2027 Source Check: Every `% SRC:` Comment Verified Against the Repo

206 SRC comments, 206 found, 0 missing.

| TeX location | Source | Status | Needle |
|---|---|---|---|
| `body.tex:17` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L28` | OK | `1,086/2,160 (50.28%)` |
| `body.tex:18` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L37` | OK | `/ **`S_MM(rho0=2)`** *(ties `H_only`)* / **`+0.5441`** / `[+0.0876, +0.8321]` / **`0.` |
| `body.tex:19` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L40` | OK | `/ `eq7_frozen` (Math 14B) / `+0.4824` / `[-0.0269, +0.8036]` / `0.0554` / `0.3877` / ` |
| `body.tex:20` | `experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md#L18` | OK | `**`1,179 / 2,160 = 54.58%`**` |
| `body.tex:21` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L72` | OK | `**`59.95%`** (`1,295/2,160`)` |
| `body.tex:22` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L73` | OK | `**`62.41%`** (`1,348/2,160`)` |
| `body.tex:23` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L74` | OK | `**`7.78%`** (`168/2,160`)` |
| `body.tex:24` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L75` | OK | `**`3.80%`** (`82/2,160`)` |
| `body.tex:25` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L37` | OK | `**`+57.19 pp [+49.28, +64.82]` (`p = 0.0001`, task-cluster CI)**` |
| `body.tex:26` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L51` | OK | `**`29,694 / 29,699` (`99.983%`, `5` fails)** unique unseen hidden behavioral tests ac` |
| `body.tex:27` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L18` | OK | `**`132 / 132 = 100.00%`**` |
| `body.tex:28` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L19` | OK | ``2,489 / 2,491 = 99.92%`` |
| `body.tex:29` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L5` | OK | ``9/10` ($\tau=+0.80, \rho_s=+0.90$, unadjusted 1-sided $p=5/120=0.0417$, 2-sided $p=0` |
| `sections/01_intro.tex:5` | `docs/PLAN.md#L36` | OK | `Choosing the environment moves held-out utility by up to 11.4 points (4B).` |
| `sections/01_intro.tex:8` | `docs/PLAN.md#L38` | OK | `The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regre` |
| `sections/01_intro.tex:12` | `docs/PLAN.md#L37` | OK | `The first 8B forecast failed: it picked the best cell 0 of 3 times` |
| `sections/01_intro.tex:13` | `docs/PLAN.md#L43` | OK | `A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points` |
| `sections/01_intro.tex:33` | `docs/PLAN.md#L52` | OK | `/ L1 Existence / Environment choice changes held-out Lean utility at matched token bu` |
| `sections/01_intro.tex:34` | `docs/PLAN.md#L53` | OK | `/ L2 Form transfer (primary) / The Eq. 7 family, refit on Lean at small scales and fr` |
| `sections/01_intro.tex:35` | `docs/PLAN.md#L54` | OK | `/ L3 Coefficient transfer (exploratory) / The paper's math-fit coefficients, applied ` |
| `sections/01_intro.tex:36` | `docs/PLAN.md#L55` | OK | `/ L4 Reward-channel transfer /` |
| `sections/01_intro.tex:37` | `docs/PLAN.md#L56` | OK | `/ L5 Target transfer / Cell effects on the within-source panel carry to VeriBench` |
| `sections/01_intro.tex:55` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L28` | OK | `1,086/2,160 (50.28%)` |
| `sections/02_method.tex:6` | `docs/PLAN.md#L34` | OK | `U(E, N, C) is the held-out pass@1 change from each scale's warm start at generated-ac` |
| `sections/02_method.tex:16` | `src/rl4cv/experience.py#L60` | OK | `Unnormalized leave-one-out advantages a_i = r_i - mean_{j != i} r_j (paper Eq. 2).` |
| `sections/02_method.tex:17` | `src/rl4cv/experience.py#L165` | OK | `rho=TOKENS_PER_MILLION * total_adm / total_tokens,` |
| `sections/02_method.tex:18` | `src/rl4cv/experience.py#L103` | OK | `Normalized effective sample size (sum m)^2 / (n * sum m^2), with 0 when all masses ar` |
| `sections/02_method.tex:20` | `src/rl4cv/experience.py#L78` | OK | `Raw /advantage/ mass of a binary group with k successes: 2k(G-k)/(G-1) (paper Eq. 8).` |
| `sections/02_method.tex:27` | `src/rl4cv/utility_model.py#L5` | OK | `U_hat = b0 + bN * x_N + bC * s(C) + b_rho * s(C) * z(log rho) + b_H * s(C) * z(H)` |
| `sections/02_method.tex:29` | `src/rl4cv/utility_model.py#L130` | OK | `beta=np.array([-0.006221, -0.008124, 0.023489, -0.076673, 0.093314]),` |
| `sections/02_method.tex:30` | `src/rl4cv/utility_model.py#L131` | OK | `C0=14.36651` |
| `sections/02_method.tex:34` | `docs/PLAN.md#L44` | OK | `reproduces RMSE 2.291, rank accuracy 14/18 = 77.8% and regret 0.287 points` |
| `sections/02_method.tex:35` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L20` | OK | `The paper reports 2.29 and regret 0.288` |
| `sections/02_method.tex:40` | `docs/FACTS_veribench_baselines.md#L15` | OK | `**VBV1:** VeriBench V1, 896 tasks: a 614-task core plus the 282-task IndustrySet.` |
| `sections/02_method.tex:42` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L49` | OK | ``400` train groups, `100` validation groups, `164` sealed test groups: **`0` train∩va` |
| `sections/02_method.tex:43` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11` | OK | `(train 539 / validation 135 / test 222).` |
| `sections/02_method.tex:44` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L5` | OK | `539 train tasks in 400 groups` |
| `sections/02_method.tex:46` | `docs/PLAN.md#L75` | OK | `/ `kernel_binary` / 1 if the file typechecks, has ≥1 `example`, every stated theorem ` |
| `sections/02_method.tex:47` | `docs/PLAN.md#L71` | OK | `a theorem counts as proved only if its axioms are within {`propext`, `Classical.choic` |
| `sections/02_method.tex:50` | `experiments/05_qwen3_base_models_vbv1_g8_pass_signal_sft_derisk/results.md#L5` | OK | `0.000` |
| `sections/02_method.tex:51` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L29` | OK | `Update-0 baseline: fresh fp16 generation of step_658, 46/1080 strict (4.26%), 8 sampl` |
| `sections/02_method.tex:52` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L3` | OK | `Llama-3.2-1B reaches 2.96% validation pass@1 (no DT, 3 seeds, SD 0.52 pts) and Llama-` |
| `sections/02_method.tex:57` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L26` | OK | `lr 5e-6, 16 groups x 8 rollouts, 12,288 tokens` |
| `sections/02_method.tex:60` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L16` | OK | `Update 2 has **22,654/864,717 = 2.61982%** mismatched token positions` |
| `sections/02_method.tex:62` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L27` | OK | `Gate value (max over updates) 0.0783%, 12.8x under 1%.` |
| `sections/02_method.tex:63` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L27` | OK | `all 7 runs `<= 0.384%`, well under the `1%` limit` |
| `sections/02_method.tex:64` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L10` | OK | `**`771/771` unique updates held `max_gate_share <= 0.1630%`**` |
| `sections/02_method.tex:71` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L4` | OK | `**`453,243` exact audited completion tokens**` |
| `sections/02_method.tex:72` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L74` | OK | `yields **$W = 28.0$, $p = 0.00781$**, with geometric-mean mismatch reduction **`112.2` |
| `sections/02_method.tex:73` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L29` | OK | `**`9.81%–14.81%`**` |
| `sections/02_method.tex:74` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L30` | OK | `**`7.75×–8.34×`**` |
| `sections/02_method.tex:75` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L44` | OK | `**`8.49×–8.79×`**` |
| `sections/02_method.tex:76` | `experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md#L16` | OK | `**`48 / 48` updates (`100.0%`)**, peaking at **`3.8855%`**` |
| `sections/02_method.tex:77` | `experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md#L18` | OK | `**`1,179 / 2,160 = 54.58%`**` |
| `sections/02_method.tex:78` | `experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md#L20` | OK | `**`1,553 / 1,553` (`100.0%`, `0` failures)**` |
| `sections/02_method.tex:79` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L16` | OK | `/ `Qwen3-0.6B` / Qwen3 / 0.6B / **`5.0232%`** / `14` / `0.5561` / **`0.0763%`** / `1`` |
| `sections/02_method.tex:80` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L20` | OK | `/ `Llama-3.2-3B-Inst` / Llama-3.2 / 3.0B / **`9.8755%`** / `26` / `0.6370` / **`0.073` |
| `sections/02_method.tex:81` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L22` | OK | `/ `Granite-3.3-2B-Inst` / Granite / 2.0B / **`9.6176%`** / `20` / `0.9517` / **`0.125` |
| `sections/03_cross_domain.tex:19` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L13` | OK | `/ Equation 7, frozen ρ–H model / HL at all three budgets / 0.778 (14/18) / 0.287 /` |
| `sections/03_cross_domain.tex:20` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L16` | OK | `/ Highest ρ / HH at all three budgets / 0.444 / 4.423 /` |
| `sections/03_cross_domain.tex:21` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L17` | OK | `/ rho-H law / 10.78 / [9.53, 12.28] / - / - /` |
| `sections/03_cross_domain.tex:22` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L27` | OK | `the law's own predictions rank it at −0.21, law+alpha at 0.46 (Night 4: 0.63 / −0.10 ` |
| `sections/03_cross_domain.tex:23` | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | `predicts the 100% validation pass-rate gain at 1.7B, 4B, 8B, and 14B with root mean s` |
| `sections/03_cross_domain.tex:28` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L14` | OK | `/ Highest H / HL at all three budgets / 0.611 / 0.287 /` |
| `sections/03_cross_domain.tex:29` | `experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L15` | OK | `/ Fixed label HL / HL at all three budgets / 0.694 / 0.287 /` |
| `sections/03_cross_domain.tex:32` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens` |
| `sections/03_cross_domain.tex:33` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `3-seed reliability +0.663` |
| `sections/03_cross_domain.tex:47` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L37` | OK | `/ **`S_MM(rho0=2)`** *(ties `H_only`)* / **`+0.5441`** / `[+0.0876, +0.8321]` / **`0.` |
| `sections/03_cross_domain.tex:48` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L40` | OK | `/ `eq7_frozen` (Math 14B) / `+0.4824` / `[-0.0269, +0.8036]` / `0.0554` / `0.3877` / ` |
| `sections/03_cross_domain.tex:49` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L46` | OK | `/ `rho_only` / `-0.2500` / `[-0.7474, +0.3153]` / `0.3411` / `1.0000` / `0.4083` / `0` |
| `sections/03_cross_domain.tex:57` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L7` | OK | ``sha256`: `6db04ab2808b83941a7f6a40d1212dc65660def7d7f7dc25165e6531a371deeb`` |
| `sections/03_cross_domain.tex:58` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L70` | OK | `/ **`S_MM(rho, H; rho0=2)` (0 params)** / `0.6111` / **`0.287`** /` |
| `sections/03_cross_domain.tex:59` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L10` | OK | `Across the **entire 20× parameter basin $\rho_0 \in [0.1, 2.0]$**, $S_{\mathrm{MM}}$ ` |
| `sections/03_cross_domain.tex:60` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L50` | OK | `$\rho_0^* = 2.487$` |
| `sections/03_cross_domain.tex:61` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L12` | OK | `/ **`S_MM(rho, H; rho0=2)`** *(unfitted, fixed $\rho_0=2$)* / **0** / **`0.0422`** (`` |
| `sections/04_reward_collapse.tex:5` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | `A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65` |
| `sections/04_reward_collapse.tex:9` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L7` | OK | `A 50.89% [43.55, 57.84], B 34.64% [28.99, 40.15]` |
| `sections/04_reward_collapse.tex:12` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | `exact permutation test over the 7 run means, two-sided p = 0.286` |
| `sections/04_reward_collapse.tex:15` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L15` | OK | `stated theorems per cell at 48: A s2 1.38, B s2 5.57 (start 9.16` |
| `sections/04_reward_collapse.tex:31` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | ``165–190 / 256` groups (`64.5%–74.2%`)` |
| `sections/04_reward_collapse.tex:32` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | ``165–211 / 256` (`64.5%–82.4%`)` |
| `sections/04_reward_collapse.tex:34` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | `(`B_s2`: `0.0459 → 0.0934`, `+103%`; `B_s3`: `0.0490 → 0.1142`, `+133%`)` |
| `sections/04_reward_collapse.tex:35` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L27` | OK | `highest late-stage gradient norm of all seven runs (`0.4323` in `u33–48`` |
| `sections/04_reward_collapse.tex:52` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L41` | OK | `489/2,160 (22.64%)` |
| `sections/04_reward_collapse.tex:61` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L8` | OK | `+0.42 points, 95% interval [-3.69, +4.59], p=0.85702` |
| `sections/04_reward_collapse.tex:63` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L28` | OK | `1,086/2,160 (50.28%)` |
| `sections/04_reward_collapse.tex:64` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L72` | OK | `**`59.95%`** (`1,295/2,160`)` |
| `sections/04_reward_collapse.tex:65` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L73` | OK | `**`62.41%`** (`1,348/2,160`)` |
| `sections/04_reward_collapse.tex:66` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L74` | OK | `**`7.78%`** (`168/2,160`)` |
| `sections/04_reward_collapse.tex:67` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L75` | OK | `**`3.80%`** (`82/2,160`)` |
| `sections/04_reward_collapse.tex:68` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L72` | OK | `**`1,687 / 1,687` (`100%`, `0` fail)**` |
| `sections/04_reward_collapse.tex:69` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L73` | OK | `**`1,762 / 1,762` (`100%`, `0` fail)**` |
| `sections/04_reward_collapse.tex:70` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L74` | OK | `**`309 / 309` (`100%`, `0` fail)**` |
| `sections/04_reward_collapse.tex:71` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L75` | OK | `**`147 / 147` (`100%`, `0` fail)**` |
| `sections/04_reward_collapse.tex:72` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L66` | OK | `All-fail gradient dominance (`76.99%–85.45%`) is already active in `u1–8` across **al` |
| `sections/04_reward_collapse.tex:73` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L21` | OK | `/ **`Std-GRPO (eps=1e-4, trl default)`** / `62.12%` / `55.53%` / **`87.23%`** (`6.83×` |
| `sections/04_reward_collapse.tex:92` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L55` | OK | `/ **`gate_u0` (Before RL)** / `1,080` / `4.44%` (`48`) / `38 / 38` (`100%`) / `8 / 8`` |
| `sections/04_reward_collapse.tex:93` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L51` | OK | `**`29,694 / 29,699` (`99.983%`, `5` fails)** unique unseen hidden behavioral tests ac` |
| `sections/04_reward_collapse.tex:94` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L18` | OK | `**`132 / 132 = 100.00%`**` |
| `sections/04_reward_collapse.tex:95` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L29` | OK | `**`1,324 / 1,342 = 98.66%`**` |
| `sections/04_reward_collapse.tex:96` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L19` | OK | `**`1 / 161 = 0.62%`**` |
| `sections/04_reward_collapse.tex:97` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L19` | OK | ``2,489 / 2,491 = 99.92%`` |
| `sections/04_reward_collapse.tex:98` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L20` | OK | `**`+51.00 pp [+42.50, +59.50]` (`s2`) / `+51.75 pp [+43.50, +60.25]` (`s3`), `p=0.000` |
| `sections/04_reward_collapse.tex:122` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L22` | OK | `/ `B_s2` / `3.82%` /` |
| `sections/04_reward_collapse.tex:123` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L23` | OK | `/ `B_s3` / `15.65%` /` |
| `sections/04_reward_collapse.tex:143` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L19` | OK | `107/270 joint passes` |
| `sections/04_reward_collapse.tex:144` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L58` | OK | `(`130/270`)` |
| `sections/04_reward_collapse.tex:145` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L60` | OK | `(`9/270`)` |
| `sections/04_reward_collapse.tex:146` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L61` | OK | `(`30/270`)` |
| `sections/04_reward_collapse.tex:147` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L78` | OK | `(`143/270`)` |
| `sections/04_reward_collapse.tex:148` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L79` | OK | `(`150/270`)` |
| `sections/04_reward_collapse.tex:159` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L40` | OK | `1/1,086 proved at least three theorems.` |
| `sections/04_reward_collapse.tex:162` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L58` | OK | `+32.59 / [23.90, 41.42]` |
| `sections/04_reward_collapse.tex:163` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L50` | OK | `143–159/270 / 48–55/270` |
| `sections/04_reward_collapse.tex:164` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L19` | OK | `107/270 joint passes` |
| `sections/05_lean_2x2.tex:4` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L3` | OK | `**Locked:** 12-13-2026 (Sun 13 Dec 2026), v2 after design QA` |
| `sections/05_lean_2x2.tex:8` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/STATUS.md#L36` | OK | `**48/1,080 = 4.44% strict pass@1**, inside the pre-registered 37-69 band` |
| `sections/05_lean_2x2.tex:9` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L36` | OK | `Over the 3 probes only 93 of 539 train tasks (17.3%) are ever mixed` |
| `sections/05_lean_2x2.tex:24` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L70` | OK | `Eq. 7 frozen 14B Û ranking: LL > HL > UNI > LH > HH` |
| `sections/05_lean_2x2.tex:50` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L24` | OK | `**`60.79%`** (**SD `2.62 pp`**, `n=3`)` |
| `sections/05_lean_2x2.tex:51` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L25` | OK | `**`47.55%`** (SD `18.01 pp`, `n=2`)` |
| `sections/05_lean_2x2.tex:52` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L26` | OK | `**`43.81%`** (SD `33.06 pp`, `n=3`, **bistable**)` |
| `sections/05_lean_2x2.tex:53` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L27` | OK | `**`3.83%`** (**SD `0.66 pp`**, `n=3`)` |
| `sections/05_lean_2x2.tex:54` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L28` | OK | `**`3.60%`** (SD `3.25 pp`, `n=3`)` |
| `sections/05_lean_2x2.tex:66` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-27-2026.md#L43` | OK | ``40×–633×` more trained sequences` |
| `sections/05_lean_2x2.tex:68` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L38` | OK | `**`F = 7.220`, parametric `p = 0.0069`, exact run-level permutation `p_F = 0.0119`**` |
| `sections/05_lean_2x2.tex:69` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L45` | OK | `**`2 / 10` (`20.0%`, $\tau = -0.60$, $\rho_s = -0.80$, $r = -0.9345$)**` |
| `sections/05_lean_2x2.tex:70` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L46` | OK | `**`8 / 10` (`80.0%`, $\tau = +0.60$, $\rho_s = +0.80$, $r = +0.7881$ / $+0.7675$)**` |
| `sections/05_lean_2x2.tex:71` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L49` | OK | `**`12,309 / 12,314` (`99.959%`, `5` fails: `1` on `HH_s1_BUDGET` + `4` part-app on `U` |
| `sections/05_lean_2x2.tex:72` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L5` | OK | `**`LH 54.57% > HH 38.52% > UNI 21.48% > HL 3.09% > LL 2.84%`**` |
| `sections/05_lean_2x2.tex:73` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L20` | OK | `**`F(4,9)=6.2866`** (`p_param=0.0107`, **`p_F=0.01174`**)` |
| `sections/05_lean_2x2.tex:74` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L5` | OK | ``9/10` ($\tau=+0.80, \rho_s=+0.90$, unadjusted 1-sided $p=5/120=0.0417$, 2-sided $p=0` |
| `sections/06_related_limits.tex:7` | `docs/PLAN.md#L39` | OK | `Leave-one-scale-out (LOSO) RMSE 2.09.` |
| `sections/06_related_limits.tex:19` | `docs/DATASETS.md#L19` | OK | `**Do not use.** It is derived from HumanEval, which overlaps VeriBench's `humaneval_s` |
| `sections/06_related_limits.tex:30` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L55` | OK | `analyzing all 896 public Lean references` |
| `sections/A_appendix.tex:7` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L18` | OK | `/ 1 / 857,536 / 18 / 538 / 0.0648% / 0.00053 / 0.230 / pass /` |
| `sections/A_appendix.tex:8` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L25` | OK | `/ 8 / 685,342 / 22 / 488 / 0.0744% / 0.00060 / 0.260 / pass /` |
| `sections/A_appendix.tex:35` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L23` | OK | `/ `B_s3` / `15.65%` / `6.15%` / `0.1008` / `15.82%` / `0.2061` / `4.98%` / `0.1420` /` |
| `sections/A_appendix.tex:100` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L50` | OK | `**`14,976 / 14,981` (`99.967%`, `5` fails)** hidden tests across `30,410` theorems (`` |
| `sections/A_appendix.tex:101` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L48` | OK | `**`53.70%`** (`145/270`) end-to-end hidden pass` |
| `sections/A_appendix.tex:102` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md#L51` | OK | `**`29,694 / 29,699` (`99.983%`, `5` fails)** unique unseen hidden behavioral tests ac` |
| `sections/A_appendix.tex:113` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L89` | OK | `The maximum was 0.1231.` |
| `sections/A_appendix.tex:114` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L72` | OK | `**`59.95%`** (`1,295/2,160`)` |
| `sections/A_appendix.tex:115` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L73` | OK | `**`62.41%`** (`1,348/2,160`)` |
| `sections/A_appendix.tex:116` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L74` | OK | `**`7.78%`** (`168/2,160`)` |
| `sections/A_appendix.tex:117` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L83` | OK | ``B_drgrpo_s3` u48 train strict `50.78%`` |
| `sections/A_appendix.tex:136` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L49` | OK | `/ `B_s0` / Smooth (escaped) / `49.86%` / `63.01%` (`1.703×`) / **`2.19%` (`0.022×`)**` |
| `sections/A_appendix.tex:137` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L50` | OK | `/ `B_s1` / Smooth (escaped) / `50.23%` / `56.19%` (`1.283×`) / **`1.12%` (`0.011×`)**` |
| `sections/A_appendix.tex:160` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L28` | OK | `1,086/2,160 (50.28%)` |
| `sections/A_appendix.tex:161` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L34` | OK | `57.55% (sample standard deviation 6.41 points)` |
| `sections/A_appendix.tex:170` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L41` | OK | `1,446/1,446 passed.` |
| `sections/A_appendix.tex:172` | `experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#L19` | OK | `107/270 joint passes` |
| `sections/A_appendix.tex:204` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L83` | OK | `13,331,147 / 21,087,309` |
| `sections/A_appendix.tex:205` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L41` | OK | `1,295/2,160 (59.95%) / 489/2,160 (22.64%)` |
| `sections/A_appendix.tex:206` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L43` | OK | `106/135 / 86/135` |
| `sections/A_appendix.tex:207` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L44` | OK | `24/2,160 / 7/2,160` |
| `sections/A_appendix.tex:208` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L46` | OK | `159/270 / 55/270` |
| `sections/A_appendix.tex:209` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L47` | OK | `143/159 / 48/55` |
| `sections/A_appendix.tex:210` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L48` | OK | `153/159 / 52/55` |
| `sections/A_appendix.tex:211` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L50` | OK | `143–159/270 / 48–55/270` |
| `sections/A_appendix.tex:218` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L65` | OK | `11 of 14 checks could run` |
| `sections/A_appendix.tex:221` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L57` | OK | `+37.31 / [31.65, 42.99]` |
| `sections/A_appendix.tex:222` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L51` | OK | `16/270 / 7/270` |
| `sections/A_appendix.tex:223` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L45` | OK | `0/2,160 / 7/2,160` |
| `sections/A_appendix.tex:232` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L58` | OK | `+32.59 / [23.90, 41.42]` |
| `sections/A_appendix.tex:233` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L59` | OK | `+41.11 / [32.75, 49.31]` |
| `sections/A_appendix.tex:234` | `experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md#L61` | OK | `100 validation groups in pairs 20,000 times` |
| `sections/A_appendix.tex:255` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L39` | OK | `/ **`q_mixed_empirical`** / `+0.5235` / `[+0.0539, +0.8095]` / `0.0421` / `0.3368` / ` |
| `sections/A_appendix.tex:256` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L38` | OK | `/ **`H_only`** *(identical ranks)* / **`+0.5441`** / `[+0.0876, +0.8321]` / **`0.0326` |
| `sections/A_appendix.tex:257` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L40` | OK | `/ `eq7_frozen` (Math 14B) / `+0.4824` / `[-0.0269, +0.8036]` / `0.0554` / `0.3877` / ` |
| `sections/A_appendix.tex:266` | `experiments/33_theorem_richness_floor_causal_grpo_start_23Dec2026/results.md#L19` | OK | ``max_gate = 0.1098%`` |
| `sections/A_appendix.tex:289` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L69` | OK | `/ **`A_s1`** (one-liner tactic) / `2,344` / `6,874` / `100.00%` / `36.63%` / `94.62%`` |
| `sections/A_appendix.tex:290` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L72` | OK | `/ **`B_s1`** (rich proofs) / `2,170` / `6,509` / `98.48%` / **`77.92%`** / **`100.00%` |
| `sections/A_appendix.tex:315` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L17` | OK | `/ `Qwen3-1.7B` / Qwen3 / 1.7B / **`9.1370%`** / `18` / `1.1470` / **`0.1556%`** / `2`` |
| `sections/A_appendix.tex:316` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L18` | OK | `/ `Qwen3-4B-Base` / Qwen3 / 4.0B / **`7.6452%`** / `11` / `0.6455` / **`0.0717%`** / ` |
| `sections/A_appendix.tex:339` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L63` | OK | `/ `B_s2` (**`3.82%`**, stalled) / **`84.68%`** / **`9.15%`** / **`87.27%`** / **`11.4` |
| `sections/A_appendix.tex:340` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L64` | OK | `/ `B_s3` (**`15.65%`**, collapsed) / **`77.98%`** / **`4.87%`** / **`67.23%`** / **`3` |
| `sections/A_appendix.tex:348` | `experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md#L16` | OK | `**`48 / 48` updates (`100.0%`)**, peaking at **`3.8855%`**` |
| `sections/A_appendix.tex:349` | `experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md#L18` | OK | `**`1,179 / 2,160 = 54.58%`**` |
| `sections/A_appendix.tex:350` | `experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md#L20` | OK | `**`1,553 / 1,553` (`100.0%`, `0` failures)**` |
| `sections/A_appendix.tex:367` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L12` | OK | `/ `Qwen3-1.7B` (`16,384`) / `8.6426%` / `9.0149%` / `9.4482%` / **`9.3994%`** / **`6.` |
| `sections/A_appendix.tex:368` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L13` | OK | `/ `Llama-3.2-3B-Inst` (`16,384`) / `9.7595%` / `9.8450%` / `9.9731%` / **`9.7900%`** ` |
| `sections/A_appendix.tex:369` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L14` | OK | `/ `SmolLM3-3B` (`15,916–16,265`) / `14.2875%` / `13.9379%` / `14.6959%` / **`14.8907%` |
| `sections/A_appendix.tex:396` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L21` | OK | `/ **`Std-GRPO (eps=1e-4, trl default)`** / `62.12%` / `55.53%` / **`87.23%`** (`6.83×` |
| `sections/A_appendix.tex:397` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L25` | OK | `/ `Group-Centered Batch-Std` / `5.42%` / `5.72%` / `29.31%` (`0.41×`) / `18.13%` (`0.` |
| `sections/A_appendix.tex:398` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L26` | OK | `/ **`Dr.GRPO` (unnormalized)** / **`2.19%`** / **`1.12%`** / **`14.03%`** (`0.16×`) /` |
| `sections/A_appendix.tex:425` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L12` | OK | `/ **`S_MM(rho, H; rho0=2)`** *(unfitted, fixed $\rho_0=2$)* / **0** / **`0.0422`** (`` |
| `sections/A_appendix.tex:426` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L27` | OK | `/ **`3 vs 4` (Exp 25)** / `35` / `0.02857` / `0.05714` / **`7.28%`** / **`0.00%`** / ` |
| `sections/A_appendix.tex:427` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L40` | OK | `/ **`0.0` (Null Type-I check)** / **`5.17%`** / **`5.15%`** / `24.34%` / `11.33%` /` |
| `sections/A_appendix.tex:428` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L43` | OK | `/ **`20.0`** / **`36.65%`** / **`38.15%`** / **`94.92%`** / **`83.03%`** /` |
| `sections/A_appendix.tex:436` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L3` | OK | `Llama-3.2-1B reaches 2.96% validation pass@1 (no DT, 3 seeds, SD 0.52 pts) and Llama-` |
| `sections/A_appendix.tex:437` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L23` | OK | `/ Qwen3-1.7B-Base pooled (3 seeds, V26/expt_v16) / 163 / 3240 / 5.03% [2.87, 7.56] / ` |
| `sections/A_appendix.tex:438` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L24` | OK | `/ Qwen3-4B-Base pooled (2 seeds, V26) / 191 / 2160 / 8.84% [5.69, 12.45] / n/a /` |
| `sections/A_appendix.tex:440` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L115` | OK | `**224/384 (58.33% [56.51, 60.16], p-val=n/a)** have strictly positive observed joint ` |
| `sections/A_appendix.tex:441` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L17` | OK | `/ P3 best-on-n3 lowest point regret / 0.12 / 0.14 (m02 again) / yes /` |
| `sections/A_appendix.tex:443` | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | `Carrying the 50% measurement forward has error 3.468 percentage points, so the curve ` |
| `sections/A_appendix.tex:445` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L13` | OK | `AUC **0.9313 [0.9093, 0.9519], p-val=0.0001**` |
| `sections/A_appendix.tex:446` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L14` | OK | `Expected calibration error (ECE, ten equal-width bins) is **0.1122 [0.0978, 0.1375]` |
| `sections/A_appendix.tex:447` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L14` | OK | `Predicted active share is **0.2485 [0.2273, 0.2694]**, versus observed **0.1373 [0.10` |
| `sections/A_appendix.tex:461` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/PROTOCOL.md#L89` | OK | ``gemma-3-1b-pt` pooled validation pass@1 (no DT): `[0.2%, 3.5%]`` |
| `sections/A_appendix.tex:463` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/PROTOCOL.md#L31` | OK | `Uniform-pool `ρ_4B > ρ_1.7B` (`> 9.99`) and `H_4B > H_1.7B` (`> 0.135`).` |
| `sections/A_appendix.tex:464` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md#L14` | OK | ``433 / 4,312 = 10.04%`` |
| `sections/A_appendix.tex:519` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L18` | OK | `**`132 / 132 = 100.00%`** (`CP95 [97.24%, 100.00%]`` |
| `sections/A_appendix.tex:520` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L18` | OK | `**`0 / 10 = 0.00%`**` |
| `sections/A_appendix.tex:521` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L21` | OK | ``160 / 162 = 98.77%`` |
| `sections/A_appendix.tex:522` | `experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md#L83` | OK | `**`2,490`** / **`93.89%`** (**`99.92%`** excl. `UNI_s2`)` |
