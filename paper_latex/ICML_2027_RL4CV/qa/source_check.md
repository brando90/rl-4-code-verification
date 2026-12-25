# ICML 2027 Source Check: Every `% SRC:` Comment Verified Against the Repo

154 SRC comments, 154 found, 0 missing.

| TeX location | Source | Status | Needle |
|---|---|---|---|
| `body.tex:6` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L40` | OK | `/ **`H_only`** / **`+0.6893`** / `[+0.2113, +0.8923]` / **`0.0047`** / **`+0.6856`** ` |
| `body.tex:7` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L32` | OK | `/ **`S_MM(rho0=2)`** / **`+0.5441`** / `[+0.0876, +0.8321]` / **`0.0326`** / `0.3260`` |
| `body.tex:8` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L35` | OK | `/ `eq7_frozen` (Math 14B) / `+0.4824` / `[-0.0269, +0.8036]` / `0.0554` / `0.3877` / ` |
| `body.tex:10` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L29` | OK | `**`9.81%–14.81%`**` |
| `body.tex:11` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L30` | OK | `**`vLLM(fp16)` reaches `0.0244%–0.0793%` (`84×–509×` closer to `fp32`)**` |
| `body.tex:12` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L44` | OK | `**`152.9×–253.8×`**` |
| `body.tex:13` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L4` | OK | `**`453,243` exact audited completion tokens**` |
| `body.tex:14` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L21` | OK | `/ `SmolLM3-3B` / SmolLM3 / 3.0B / **`13.8678%`** / `33` / `0.6988` / **`0.0841%`** / ` |
| `body.tex:15` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L19` | OK | `/ `Qwen2.5-Coder-1.5B-Inst` / Qwen2.5 / 1.5B / **`8.7280%`** / `21` / `0.5790` / **`0` |
| `body.tex:16` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L66` | OK | `geometric-mean mismatch reduction **`112.22×`**` |
| `body.tex:20` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L43` | OK | `/ `B_s2` / Smooth (**COLLAPSED**) / **`3.82%`** / **`87.39%` (`6.930×`)** / **`14.03%` |
| `body.tex:21` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L58` | OK | `/ **Grand Total (`9` conditions, `851` files)** / — / — / **`763 / 763` (`100%`)** / ` |
| `body.tex:23` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L39` | OK | `**`+50.46 pp`, 95% CI `[+42.23, +58.43]`, exact 100-`group_id` sign-flip permutation ` |
| `body.tex:24` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L53` | OK | `**`2 / 10` pairs (`20.0%`), Kendall $\tau = -0.60$, Spearman $\rho_s = -0.80$, Pearso` |
| `body.tex:25` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L54` | OK | `**`8 / 10` pairs (`80.0%`), Kendall $\tau = +0.60$, Spearman $\rho_s = +0.80$, Pearso` |
| `sections/01_intro.tex:5` | `docs/PLAN.md#L36` | OK | `Choosing the environment moves held-out utility by up to 11.4 points (4B).` |
| `sections/01_intro.tex:8` | `docs/PLAN.md#L38` | OK | `The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regre` |
| `sections/01_intro.tex:12` | `docs/PLAN.md#L37` | OK | `The first 8B forecast failed: it picked the best cell 0 of 3 times` |
| `sections/01_intro.tex:13` | `docs/PLAN.md#L43` | OK | `A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points` |
| `sections/01_intro.tex:34` | `docs/PLAN.md#L52` | OK | `/ L1 Existence / Environment choice changes held-out Lean utility at matched token bu` |
| `sections/01_intro.tex:35` | `docs/PLAN.md#L53` | OK | `/ L2 Form transfer (primary) / The Eq. 7 family, refit on Lean at small scales and fr` |
| `sections/01_intro.tex:36` | `docs/PLAN.md#L54` | OK | `/ L3 Coefficient transfer (exploratory) / The paper's math-fit coefficients, applied ` |
| `sections/01_intro.tex:37` | `docs/PLAN.md#L55` | OK | `/ L4 Reward-channel transfer /` |
| `sections/01_intro.tex:38` | `docs/PLAN.md#L56` | OK | `/ L5 Target transfer / Cell effects on the within-source panel carry to VeriBench` |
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
| `sections/02_method.tex:41` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L49` | OK | ``400` train groups, `100` validation groups, `164` sealed test groups: **`0` train∩va` |
| `sections/02_method.tex:42` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11` | OK | `(train 539 / validation 135 / test 222). Test is never touched.` |
| `sections/02_method.tex:43` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L5` | OK | `539 train tasks in 400 groups` |
| `sections/02_method.tex:45` | `docs/PLAN.md#L75` | OK | `/ `kernel_binary` / 1 if the file typechecks, has ≥1 `example`, every stated theorem ` |
| `sections/02_method.tex:46` | `docs/PLAN.md#L71` | OK | `a theorem counts as proved only if its axioms are within {`propext`, `Classical.choic` |
| `sections/02_method.tex:49` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L29` | OK | `Update-0 baseline: fresh fp16 generation of step_658, 46/1080 strict (4.26%), 8 sampl` |
| `sections/02_method.tex:54` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L26` | OK | `lr 5e-6, 16 groups x 8 rollouts, 12,288 tokens` |
| `sections/02_method.tex:57` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L16` | OK | `Update 2 has **22,654/864,717 = 2.61982%** mismatched token positions` |
| `sections/02_method.tex:59` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L27` | OK | `Gate value (max over updates) 0.0783%, 12.8x under 1%.` |
| `sections/02_method.tex:60` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L27` | OK | `all 7 runs `<= 0.384%`, well under the `1%` limit` |
| `sections/02_method.tex:61` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/TELEMETRY_AUDIT_12-23-2026.md#L19` | OK | ``max_gate_share <= 0.000945`` |
| `sections/02_method.tex:67` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L4` | OK | `**`453,243` exact audited completion tokens**` |
| `sections/02_method.tex:68` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L66` | OK | `yields **$W = 28.0$, $p = 0.00781$**, with geometric-mean mismatch reduction **`112.2` |
| `sections/02_method.tex:69` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L29` | OK | `**`9.81%–14.81%`**` |
| `sections/02_method.tex:70` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L30` | OK | `**`vLLM(fp16)` reaches `0.0244%–0.0793%` (`84×–509×` closer to `fp32`)**` |
| `sections/02_method.tex:71` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L44` | OK | `**`152.9×–253.8×`**` |
| `sections/02_method.tex:72` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L16` | OK | `/ `Qwen3-0.6B` / Qwen3 / 0.6B / **`5.0232%`** / `14` / `0.5561` / **`0.0763%`** / `1`` |
| `sections/02_method.tex:73` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L20` | OK | `/ `Llama-3.2-3B-Inst` / Llama-3.2 / 3.0B / **`9.8755%`** / `26` / `0.6370` / **`0.073` |
| `sections/02_method.tex:74` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L22` | OK | `/ `Granite-3.3-2B-Inst` / Granite / 2.0B / **`9.6176%`** / `20` / `0.9517` / **`0.125` |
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
| `sections/03_cross_domain.tex:42` | `experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6` | OK | `mean response length per rollout vs gain is **+0.476** [-0.07, +0.83]` |
| `sections/03_cross_domain.tex:48` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L32` | OK | `/ **`S_MM(rho0=2)`** / **`+0.5441`** / `[+0.0876, +0.8321]` / **`0.0326`** / `0.3260`` |
| `sections/03_cross_domain.tex:49` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L35` | OK | `/ `eq7_frozen` (Math 14B) / `+0.4824` / `[-0.0269, +0.8036]` / `0.0554` / `0.3877` / ` |
| `sections/03_cross_domain.tex:50` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L41` | OK | `/ `rho_only` / `-0.2500` / `[-0.7474, +0.3153]` / `0.3411` / `1.0000` / `0.4083` / `0` |
| `sections/03_cross_domain.tex:57` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L7` | OK | ``sha256`: `6db04ab2808b83941a7f6a40d1212dc65660def7d7f7dc25165e6531a371deeb`` |
| `sections/03_cross_domain.tex:58` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L75` | OK | `/ **`S_MM(rho, H; rho0=2)` (0 params)** / `0.6111` / **`0.287`** /` |
| `sections/03_cross_domain.tex:59` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L10` | OK | `Across the **entire 20× parameter basin $\rho_0 \in [0.1, 2.0]$**, $S_{\mathrm{MM}}$ ` |
| `sections/03_cross_domain.tex:60` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L43` | OK | `ONLY the three coverage/mixedness selectors survive at $\alpha = 0.05$ (`q_mixed` $p_` |
| `sections/03_cross_domain.tex:61` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L12` | OK | `/ **`S_MM(rho, H; rho0=2)`** *(unfitted, fixed $\rho_0=2$)* / **0** / **`0.0422`** (`` |
| `sections/03_cross_domain.tex:64` | `experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L15` | OK | `/ P1 law+alpha interval below random's / 1.08 [0.55, 1.82] vs 2.22 [2.03, 2.63] / 0.9` |
| `sections/03_cross_domain.tex:66` | `experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7` | OK | `Carrying the 50% measurement forward has error 3.468 percentage points, so the curve ` |
| `sections/03_cross_domain.tex:78` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L3` | OK | `Llama-3.2-1B reaches 2.96% validation pass@1 (no DT, 3 seeds, SD 0.52 pts) and Llama-` |
| `sections/03_cross_domain.tex:79` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L23` | OK | `/ Qwen3-1.7B-Base pooled (3 seeds, V26/expt_v16) / 163 / 3240 / 5.03% [2.87, 7.56] / ` |
| `sections/03_cross_domain.tex:80` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md#L24` | OK | `/ Qwen3-4B-Base pooled (2 seeds, V26) / 191 / 2160 / 8.84% [5.69, 12.45] / n/a /` |
| `sections/03_cross_domain.tex:83` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md#L14` | OK | `Predicted active share is **0.2485 [0.2273, 0.2694]**, versus observed **0.1373 [0.10` |
| `sections/04_reward_collapse.tex:5` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | `A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65` |
| `sections/04_reward_collapse.tex:9` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L7` | OK | `A 50.89% [43.55, 57.84], B 34.64% [28.99, 40.15]` |
| `sections/04_reward_collapse.tex:12` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L5` | OK | `exact permutation test over the 7 run means, two-sided p = 0.286` |
| `sections/04_reward_collapse.tex:15` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L15` | OK | `stated theorems per cell at 48: A s2 1.38, B s2 5.57 (start 9.16` |
| `sections/04_reward_collapse.tex:28` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | ``165–190 / 256` groups (`64.5%–74.2%`)` |
| `sections/04_reward_collapse.tex:29` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | ``165–211 / 256` (`64.5%–82.4%`)` |
| `sections/04_reward_collapse.tex:31` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L11` | OK | `(`B_s2`: `0.0459 → 0.0934`, `+103%`; `B_s3`: `0.0490 → 0.1142`, `+133%`)` |
| `sections/04_reward_collapse.tex:32` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L27` | OK | `highest late-stage gradient norm of all seven runs (`0.4323` in `u33–48`` |
| `sections/04_reward_collapse.tex:41` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L13` | OK | `(`2,401` exact rational `fractions.Fraction` assertions across all `10` theorems, `0`` |
| `sections/04_reward_collapse.tex:42` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L19` | OK | `Popoviciu bound: for $r_i \in [0, \varepsilon]$, unnormalized Dr.GRPO satisfies $\sum` |
| `sections/04_reward_collapse.tex:47` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L43` | OK | `/ `B_s2` / Smooth (**COLLAPSED**) / **`3.82%`** / **`87.39%` (`6.930×`)** / **`14.03%` |
| `sections/04_reward_collapse.tex:48` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L44` | OK | `/ `B_s3` / Smooth (**REGRESSED**) / **`15.65%`** / **`80.08%` (`4.021×`)** / **`9.84%` |
| `sections/04_reward_collapse.tex:49` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L54` | OK | `**31 updates COMPLETED (`3,968` rollouts; `ckpt_u008`, `ckpt_u016`, `ckpt_u024` saved` |
| `sections/04_reward_collapse.tex:50` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L58` | OK | `All-fail gradient dominance (`76.99%–85.45%`) is already active in `u1–8` across **al` |
| `sections/04_reward_collapse.tex:51` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L21` | OK | `/ **`Std-GRPO (eps=1e-4, trl default)`** / `62.12%` / `55.53%` / **`87.23%`** (`6.83×` |
| `sections/04_reward_collapse.tex:52` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L25` | OK | `/ `Group-Centered Batch-Std` / `5.42%` / `5.72%` / `29.31%` (`0.41×`) / `18.13%` (`0.` |
| `sections/04_reward_collapse.tex:53` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L33` | OK | `run-level permutation power at $\alpha=0.05$ for `3 vs 4` is `0.00%` (doubled-tail) o` |
| `sections/04_reward_collapse.tex:59` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L55` | OK | `/ **`gate_u0` (Before RL)** / `1,080` / `4.44%` (`48`) / `38 / 38` (`100%`) / `8 / 8`` |
| `sections/04_reward_collapse.tex:60` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L56` | OK | `/ **`LL_s0_BUDGET` (Exp 26 `#1` starved)** / `2,160` / `3.10%` (`67`) / `53 / 53` (`1` |
| `sections/04_reward_collapse.tex:61` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L68` | OK | `/ **`A_s0`** (rich proofs) / `1,613` / `6,565` / `99.74%` / **`91.65%`** / **`100.00%` |
| `sections/04_reward_collapse.tex:62` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L70` | OK | `/ **`A_s2`** (surface-compressed) / `2,638` / `3,555` / `100.00%` / **`22.39%`** / **` |
| `sections/04_reward_collapse.tex:63` | `experiments/33_theorem_richness_floor_causal_grpo_start_23Dec2026/results.md#L5` | OK | `(`sha256: 4f9a77d24156e95137f5b9815fad8a1880cb8035571614500eaeba736bc6053f`)` |
| `sections/04_reward_collapse.tex:87` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L22` | OK | `/ `B_s2` / `3.82%` /` |
| `sections/04_reward_collapse.tex:88` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L23` | OK | `/ `B_s3` / `15.65%` /` |
| `sections/05_lean_2x2.tex:4` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L3` | OK | `**Locked:** 12-13-2026 (Sun 13 Dec 2026), v2 after design QA` |
| `sections/05_lean_2x2.tex:8` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/STATUS.md#L36` | OK | `**48/1,080 = 4.44% strict pass@1**, inside the pre-registered 37-69 band` |
| `sections/05_lean_2x2.tex:9` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L36` | OK | `Over the 3 probes only 93 of 539 train tasks (17.3%) are ever mixed` |
| `sections/05_lean_2x2.tex:23` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/AMENDMENTS.md#L70` | OK | `Eq. 7 frozen 14B Û ranking: LL > HL > UNI > LH > HH` |
| `sections/05_lean_2x2.tex:49` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L18` | OK | `/ **`LH`** (`LH_s0_u40`) / `(20.44, 0.222)` / `-6.31 pp` (**`#4`**) / `0.2023` (**`#2` |
| `sections/05_lean_2x2.tex:50` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L19` | OK | `/ **`HH`** (`HH_s1_u40`) / `(55.91, 0.401)` / `-7.51 pp` (**`#5`**) / `0.3872` (**`#1` |
| `sections/05_lean_2x2.tex:51` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L20` | OK | `/ **`UNI`** (`UNI_s0_BUDGET`) / `(9.99, 0.135)` / `-4.71 pp` (**`#3`**) / `0.1126` (*` |
| `sections/05_lean_2x2.tex:52` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L21` | OK | `/ **`LL`** (`LL_s0_BUDGET`) / `(0.18, 0.006)` / `+10.70 pp` (**`#1`**) / `0.0005` (**` |
| `sections/05_lean_2x2.tex:53` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L22` | OK | `/ **`HL`** (`HL_s0_BUDGET`) / `(0.74, 0.016)` / `+4.60 pp` (**`#2`**) / `0.0043` (**`` |
| `sections/05_lean_2x2.tex:61` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L70` | OK | `**`2,977 / 2,977` (`100.0%`, `0` fail)**` |
| `sections/05_lean_2x2.tex:62` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L70` | OK | `**L1 Hidden Spread: `+44.44 pp` (`LH` vs `HL`)!**` |
| `sections/05_lean_2x2.tex:66` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md#L11` | OK | `**`108 / 1,080 = 10.00%` strict pass@1** (`31 / 135` pass@8 tasks, `no DT`, `veribenc` |
| `sections/05_lean_2x2.tex:67` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md#L12` | OK | ``410 / 4,312 = 9.51%`` |
| `sections/05_lean_2x2.tex:68` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md#L13` | OK | ``428 / 4,312 = 9.93%`` |
| `sections/05_lean_2x2.tex:69` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md#L14` | OK | ``433 / 4,312 = 10.04%`` |
| `sections/06_related_limits.tex:5` | `docs/PLAN.md#L39` | OK | `Leave-one-scale-out (LOSO) RMSE 2.09.` |
| `sections/06_related_limits.tex:8` | `docs/DATASETS.md#L19` | OK | `**Do not use.** It is derived from HumanEval, which overlaps VeriBench's `humaneval_s` |
| `sections/A_appendix.tex:7` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L18` | OK | `/ 1 / 857,536 / 18 / 538 / 0.0648% / 0.00053 / 0.230 / pass /` |
| `sections/A_appendix.tex:8` | `experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md#L25` | OK | `/ 8 / 685,342 / 22 / 488 / 0.0744% / 0.00060 / 0.260 / pass /` |
| `sections/A_appendix.tex:35` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md#L23` | OK | `/ `B_s3` / `15.65%` / `6.15%` / `0.1008` / `15.82%` / `0.2061` / `4.98%` / `0.1420` /` |
| `sections/A_appendix.tex:86` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L65` | OK | `/ **`LH_s0_u40`** (`77.4% C`) / `1,114` / `3,346` / **`33.50%`** / **`99.85%`** / **`` |
| `sections/A_appendix.tex:87` | `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-25-2026.md#L66` | OK | `/ **`HH_s1_u40`** (`40.7% C`) / `1,014` / `3,042` / **`33.50%`** / **`100.00%`** / **` |
| `sections/A_appendix.tex:94` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L13` | OK | `(`2,401` exact rational `fractions.Fraction` assertions across all `10` theorems, `0`` |
| `sections/A_appendix.tex:113` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L41` | OK | `/ `B_s0` / Smooth (escaped) / `49.86%` / `63.01%` (`1.703×`) / **`2.19%` (`0.022×`)**` |
| `sections/A_appendix.tex:114` | `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md#L42` | OK | `/ `B_s1` / Smooth (escaped) / `50.23%` / `56.19%` (`1.283×`) / **`1.12%` (`0.011×`)**` |
| `sections/A_appendix.tex:135` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L30` | OK | `/ `H_only` (binary reward entropy) / `+0.5441` / `-0.1206` (orthogonal to length) /` |
| `sections/A_appendix.tex:136` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L31` | OK | `/ `rho_only` (non-zero-advantage density) / `-0.2500` / `-0.8353` (heavily length-con` |
| `sections/A_appendix.tex:137` | `experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/results.md#L32` | OK | `/ `eq7_frozen` (Math 14B frozen Eq. 7) / `+0.4824` / `+0.7382` (length proxy via $-b\` |
| `sections/A_appendix.tex:168` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L69` | OK | `/ **`A_s1`** (one-liner tactic) / `2,344` / `6,874` / `100.00%` / `36.63%` / `94.62%`` |
| `sections/A_appendix.tex:169` | `experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md#L72` | OK | `/ **`B_s1`** (rich proofs) / `2,170` / `6,509` / `98.48%` / **`77.92%`** / **`100.00%` |
| `sections/A_appendix.tex:194` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L17` | OK | `/ `Qwen3-1.7B` / Qwen3 / 1.7B / **`9.1370%`** / `18` / `1.1470` / **`0.1556%`** / `2`` |
| `sections/A_appendix.tex:195` | `experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/results.md#L18` | OK | `/ `Qwen3-4B-Base` / Qwen3 / 4.0B / **`7.6452%`** / `11` / `0.6455` / **`0.0717%`** / ` |
| `sections/A_appendix.tex:218` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L55` | OK | `/ `B_s2` (**`3.82%`**, stalled) / **`84.68%`** / **`9.15%`** / **`87.27%`** / **`11.4` |
| `sections/A_appendix.tex:219` | `experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md#L56` | OK | `/ `B_s3` (**`15.65%`**, collapsed) / **`77.98%`** / **`4.87%`** / **`67.23%`** / **`3` |
| `sections/A_appendix.tex:243` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L12` | OK | `/ `Qwen3-1.7B` (`16,384`) / `8.6426%` / `9.0149%` / `9.4482%` / **`9.3994%`** / **`6.` |
| `sections/A_appendix.tex:244` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L13` | OK | `/ `Llama-3.2-3B-Inst` (`16,384`) / `9.7595%` / `9.8450%` / `9.9731%` / **`9.7900%`** ` |
| `sections/A_appendix.tex:245` | `experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/results.md#L14` | OK | `/ `SmolLM3-3B` (`15,916–16,265`) / `14.2875%` / `13.9379%` / `14.6959%` / **`14.8907%` |
| `sections/A_appendix.tex:272` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L21` | OK | `/ **`Std-GRPO (eps=1e-4, trl default)`** / `62.12%` / `55.53%` / **`87.23%`** (`6.83×` |
| `sections/A_appendix.tex:273` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L25` | OK | `/ `Group-Centered Batch-Std` / `5.42%` / `5.72%` / `29.31%` (`0.41×`) / `18.13%` (`0.` |
| `sections/A_appendix.tex:274` | `experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md#L26` | OK | `/ **`Dr.GRPO` (unnormalized)** / **`2.19%`** / **`1.12%`** / **`14.03%`** (`0.16×`) /` |
| `sections/A_appendix.tex:301` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L12` | OK | `/ **`S_MM(rho, H; rho0=2)`** *(unfitted, fixed $\rho_0=2$)* / **0** / **`0.0422`** (`` |
| `sections/A_appendix.tex:302` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L27` | OK | `/ **`3 vs 4` (Exp 25)** / `35` / `0.02857` / `0.05714` / **`7.28%`** / **`0.00%`** / ` |
| `sections/A_appendix.tex:303` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L40` | OK | `/ **`0.0` (Null Type-I check)** / **`5.17%`** / **`5.15%`** / `24.34%` / `11.33%` /` |
| `sections/A_appendix.tex:304` | `experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md#L43` | OK | `/ **`20.0`** / **`36.65%`** / **`38.15%`** / **`94.92%`** / **`83.03%`** /` |
| `sections/A_appendix.tex:311` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/PROTOCOL.md#L89` | OK | ``gemma-3-1b-pt` pooled validation pass@1 (no DT): `[0.2%, 3.5%]`` |
| `sections/A_appendix.tex:313` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/PROTOCOL.md#L31` | OK | `Uniform-pool `ρ_4B > ρ_1.7B` (`> 9.99`) and `H_4B > H_1.7B` (`> 0.135`).` |
| `sections/A_appendix.tex:314` | `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md#L14` | OK | ``433 / 4,312 = 10.04%`` |
