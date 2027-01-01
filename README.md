# rl-4-code-verification

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/README.md>

**TLDR:** Can we predict which training environments help a model write verified Lean 4 programs? We test a rule fitted to math tasks, then ask how the reward changes the programs and proofs the model learns to write. The strongest warning so far comes from a run where 160 of 161 evaluable files still passed proof checking after we removed the implementation.

**Creating training data? Start with the [VeriBench data format guide and complete Python/Lean examples](docs/veribench_data_format/README.md).** It explains the required sections, meaningful proved properties, validation commands, and training-data eligibility; the original example archive is included.

## ICML 2027 readiness as of 12-31-2026

Experiment 43 tests whether allocating the same 16 draws across two reward-training methods covers more Lean 4 verification tasks than using the centered method alone. [Wave 7 protocol](experiments/43_h41b_fixed_split_coverage_start_01Jan2027/PROTOCOL.md)

Experiment 42 tests how the strict validation advantage of one reward-training method changes with the number of draws per task, helping distinguish single-draw reliability from broader coverage of Lean 4 verification tasks. [Wave 6 results](experiments/42_h41b_strict_draw_budget_start_01Jan2027/results.md)

Experiment 41 tests whether removing reward scaling helps models learn to write Lean programs that both behave correctly and have proofs that depend on their implementation. [Wave 5 offline verification](experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/CKPT_wave5.md) checks the launcher and the receipts needed for that comparison.

**6/10 · Submission ready NO · Award NO.** My assessment for the International Conference on Machine Learning (ICML) 2027 remains 6/10. The paper shows how to detect proofs that can survive removal of the program they describe. Its training claims are less secure. Two apparent rescues came from selecting failed seeds. On a previously successful seed the strict change was +0.42 points and fewer draws met the joint requirement. We have one model size for Lean training and an inconclusive environment comparison.

**What changed in Wave 4.** The [H200 comparison](experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md) removes the difference in GPU model for one selected seed. Centering alone yielded 143–159 joint passes out of 270, compared with 48–55 for standardization plus gating. The two methods differ in both reward scaling and which groups contribute gradients. This comparison cannot tell us whether dropping scaling improves on ordinary group relative policy optimization (GRPO).

**#1 blocker experiment [p 10/10]** Complete the [four preregistered H200 pairs](experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/PREREG.md) on seeds 41–44. Compare standard GRPO with centering alone (Dr.GRPO) from identical starting weights, with the same prompts, draw count and token cap. All eight H200s were occupied. We have 0/4 pairs and no estimate. Raise readiness to 7/10 only if the mean lower bound on the joint gain reaches +5 percentage points and at least three of four lower bounds are positive. This is a descriptive decision rule. Otherwise keep claims specific to the observed runs. The 222-task test split remains sealed for new work.

## Ranked evidence for the manuscript

As of 12-31-2026, rank reflects how much each result changes the paper's claims. The new Lean comparison uses veribench@1.3 validation without differential testing. For earlier supporting work, commit `7eaa6d0a` identifies the archived Wave 2 version of the linked folder. Strict passes require compiling code, passing examples and kernel proofs of every stated theorem. The joint endpoint also requires passing the fully applicable hidden suite and a proof that breaks when the implementation is erased. On seed 0, Dr.GRPO had 107 joint passes out of 270. Even crediting all 16 unknowns gives 123, below the 130 observed for standard training (132 including both unknowns). These are missing-data bounds only. In Wave 3 the scorer indexed all 896 public references, and a hash check read files across splits. These [file reads departed from the plan](experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md#recovery-and-file-access). Wave 3 generated and scored no test predictions. Wave 4 restricted the new reference index to the 135 validation tasks.

| Rank | Experiment Folder & Commit | Reviewer Objection Tested | Measured Result (n, CI/p) | Section/Appendix Placement |
|---:|---|---|---|---|
| 1 | [40 · Dr.GRPO on seed 0](experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md) [`a4a8632f`](https://github.com/brando90/rl-4-code-verification/commit/a4a8632f35fb296b1dc8adbe09f13ff76ff35d23) | Did selecting failed seeds inflate the apparent benefit of Dr.GRPO? | Seed 0, 1,086/2,160 (50.28%) vs 2,154/4,320 (49.86%). +0.42 points, 95% interval [-3.69, +4.59], p=0.85702 over 100 groups. Joint passes 107–123 vs 130–132 out of 270. | §4 and seed-0 appendix |
| 2 | [41 · H200 control](experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md) [`00bbc38b`](https://github.com/brando90/rl-4-code-verification/commit/00bbc38baf40330ce426fa6c09efbf22336ad3f7) | Does the seed-2 gap persist when the GPU model matches? | 1,295 vs 489 strict passes out of 2,160 each. Joint bounds 143–159 vs 48–55 out of 270. Lower gap +32.59 points, 95% interval [23.90, 41.42] over 100 groups. No separate p-value. | §4 and matched H200 appendix |
| 3 | [39 · Proof dependence](experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Can a program pass while proving claims independent of its implementation? | Erasure left 160/161 evaluable files provable in one run. Joint pass rate bounded at 0.37–2.59% over 270 draws. | §4 and erasure appendix |
| 4 | [26 · Five Lean environments](experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md) [`19b3dd08`](https://github.com/brando90/rl-4-code-verification/commit/19b3dd08) | Does the fitted allocation law transfer to Lean? | 14/15 runs, 30,240 responses. Amended complete-wave p=20/105=0.1905. All-run exploratory p=0.0119. | §5 and amendment history |
| 5 | [29 · Reruns of failed seeds](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Does removing group scaling rescue the two failed seeds? | 1,295 and 1,348 passes out of 2,160 each. A4000 gating reached 168/2,160 on seed 2. Joint prediction failed. Fisher p=0.40. | §4 and intervention appendix |
| 6 | [25 · Partial credit](experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md) [`1bc4faa4`](https://github.com/brando90/rl-4-code-verification/commit/1bc4faa4) | Does smoother feedback improve on binary rewards? | Three binary and four partial-credit runs, 4,320 draws each. Difference −21.00 points, run-level p=0.286. | §4 |
| 7 | [34 · Response length](experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md) [`9f282223`](https://github.com/brando90/rl-4-code-verification/commit/9f282223) | Does the math predictor survive adjustment for response length? | 16 Reasoning Gym environments. Partial correlation 0.0553 (p=0.8483) vs coverage 0.6143 (Holm p=0.1169). | §3 |
| 8 | [38 · Precision in training](experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md) [`dab38452`](https://github.com/brando90/rl-4-code-verification/commit/dab38452) | Does a precision mismatch imply failure to learn? | One seed exceeded the limit on 48/48 updates but passed 1,179/2,160 draws. Gain over start +50.14 points, 95% interval [43.10, 57.03]. | §2 and precision appendix |
| 9 | [36 · Advantage replay](experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md) [`9f282223`](https://github.com/brando90/rl-4-code-verification/commit/9f282223) | Does the standard numerical stabilizer remove amplification? | Replay of 43,008 draws. Failure-group energy on seed 2 changed from 87.39% to 87.23%. Deterministic. | §4 and estimator appendix |
| 10 | [37 · Split audit and power](experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md) [`0067e5e7`](https://github.com/brando90/rl-4-code-verification/commit/0067e5e7) | Could shared task groups explain the comparison? | The archived split audit found zero overlapping groups across 400 train, 100 validation and 164 test groups. Deterministic. | Split and power appendix |
| 11 | [28 · Four-billion-parameter pilot](experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md) [`5005b23e`](https://github.com/brando90/rl-4-code-verification/commit/5005b23e) | Does the training result extend to four billion parameters? | 108/1,080 strict passes before training. No completed reinforcement-learning comparison at this size. | Scope limitation |
| 12 | [12](experiments/12_scsc_vs_hidden_gold_tests_vbv1_across_systems/), [30](experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Could trivial programs pass the examples? | 29,694/29,699 applicable hidden checks passed over 28 conditions. Passing code can still have a vacuous proof. | §4 and behavior appendix |
| 13 | [32](experiments/32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026/), [35](experiments/35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Does the precision warning occur outside one family? | Seven models in five families. All seven crossed 1% in bfloat16 and none did in float16 (p=0.0078). | §2 |
| 14 | [18](experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/), [31](experiments/31_cross_domain_utility_law_and_starvation_boundary_start_23Dec2026/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | How broad is the non-Lean comparison? | 48 Reasoning Gym runs across 16 environments. The coverage rule had lower joint allocation regret across the math and reasoning tasks. | §3 |
| 15 | [16 heldout](experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Is the fitted law essential even within math? | On the 14B holdout, allocation regret was 0.287 points for coverage and 0.288 for the fitted law. | §3 |
| 16 | [05](experiments/05_qwen3_base_models_vbv1_g8_pass_signal_sft_derisk/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Is there a learning signal before supervised training? | Three base models, eight draws per task. Mixed-group shares were 0.000, 0.006 and 0.000 in the historical audit. | §2 motivation |
| 17 | [08](experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Does supervised initialization transfer across model families? | Across three seeds, Llama-3.2 rose from 2.96% at 1B to 7.35% at 3B. | Supervised training appendix |
| 18 | [16 toy](experiments/16_toy_env_generation_ginc_hmm_rho_h_law/), [17](experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Does the predictor transfer to simpler settings? | Two negative toy rank correlations (−0.10, −0.21). Lean prediction error rose from 1.372 to 1.790 points. | Boundary cases appendix |
| 19 | [20](experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | What stopped the early pilot? | 22,654/864,717 token comparisons failed the agreement check at update 2. | §2 and precision appendix |
| 20 | [33](experiments/33_theorem_richness_floor_causal_grpo_start_23Dec2026/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Does requiring at least three theorems help? | 26/48 training updates, no validation result. No comparison is supported. | Richness appendix |
| 21 | [21](experiments/21_vllm_vs_hf_logprob_mismatch_diagnostic_qwen3_1p7b_sft/), [22](experiments/22_logprob_mismatch_fix_candidates_qwen3_1p7b_sft/), [23](experiments/23_exp20_smoke_rerun_fp16_qwen3_1p7b_sft/), [24](experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/), [25 exp20](experiments/25_exp20_smoke_8update_fp16_real_lean_reward_qwen3_1p7b_sft/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Did the precision fix work in the training loop? | Eight pilot updates with mismatch of 0.059%–0.078%. | Precision appendix |
| 22 | [01](experiments/01_small_open_models_veribench_v1_single_call_baseline/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Was the base model comparison repeated? | The larger experiment 05 supersedes this single-call pilot. No independent estimate used. | Background only |
| 23 | [25 checkpoint](experiments/25_checkpoint_reuse_for_rho_h_law/), [27](experiments/27_tech_report_draft/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Do earlier analyses provide independent replications? | These reuse checkpoints or earlier results. Zero additional training replicates counted. | Archive |
| 24 | [06](experiments/06_swebench_lite_factor_feedback_matched_budget/), [07](experiments/07_scs4c_vs_pass1_swebench_across_models/), [10](experiments/10_hebe_promotion_gate_scalar_vs_factor_matrix_replay_swebench_verified_logs/), [11](experiments/11_hebe_gepa_factor_feedback_and_nonregression_gate_2x2_swebench_verified/), [14](experiments/14_irt_2pl_ability_vs_heldout_pass1_forecast_swebench_verified_164_systems/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Can software repair results establish the Lean claim? | Five separate benchmark or repair studies. No pooled estimate. | Outside this submission |
| 25 | [04](experiments/04_scsc_factor_guided_repair_and_rl_eval_vbv1_vbv2/), [09](experiments/09_qwen3_1p7b_grpo_scsc_scalar_vs_factor_feedback_vbv1_d013/), [13](experiments/13_irt_scsc_factor_guided_vs_direct_pass1_rl_sft_qwen3_vbv1_d013/), [15](experiments/15_irt_2pl_sft_rung_forecast_of_rl_signal_onset_qwen3_base_vbv1_validation/), [19](experiments/19_interpretable_irt_scsc_factors_predict_and_guide_strict_pass1_vbv1_d013/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Do factor-based repair studies resolve the environment comparison? | Five separate studies. Experiment 09 missed its technical gate. No pooled estimate. | Outside this submission |
| 26 | [02](experiments/02_rho_h_guided_lean_env_design_eval_vbv1_3_metrics/), [03](experiments/03_rl_on_never_solved_lean_prompts_binary_vs_dense_reward_eval_vbv1/) [`7eaa6d0a`](https://github.com/brando90/rl-4-code-verification/commit/7eaa6d0a) | Which early plans led to the present tests? | Two designs superseded by experiments 25 and 26. No independent measurements counted. | Archive |

[ICML draft](paper_latex/ICML_2027_RL4CV/00_main_icml2027.pdf) · [Technical report](paper_latex/mega_tech_report/mega_tech_report.pdf) · [All experiment folders](experiments/README.md) · [Previous ranking and decision history](https://github.com/brando90/rl-4-code-verification/blob/7eaa6d0a/README.md) · [Companion document](https://docs.google.com/document/d/1TvlWon2UJFXfk8Ppk74wASK8TSEbsg3QHdgC83zgUJw/edit)

## The question

The paper shows, in math, that the held-out utility of an RL prompt distribution can be forecast before training. It fits a five-coefficient model at 1.7B–8B, and that model predicted untouched 14B curves at 2.29-point RMSE.

The crux here is whether the same forecast works in a structurally different domain:

- **Verifier:** the Lean kernel.
- **Responses:** long structured files containing implementation, tests, specifications and proofs.
- **Target:** VeriBench's conjunctive SCSC score, whose least saturated factor, formal specification coverage (FSC), is judged by an LLM.

Details: [docs/PLAN.md](docs/PLAN.md).

## What we already know

([docs/FACTS_veribench_baselines.md](docs/FACTS_veribench_baselines.md))

- **Small models give essentially zero RL signal without an SFT warm start (updated 10-09-2026).** Experiment [`05`](experiments/05_qwen3_base_models_vbv1_g8_pass_signal_sft_derisk/results.md) measured Qwen3-1.7B/4B/8B-Base at G=8 on all 896 VeriBench V1 tasks (done 10-05/06-2026): `kernel_binary` mixed-group share is 0.000 (1.7B, the decider), 0.006 (4B) and 0.000 (8B), all far below the 0.05 "RL from Base viable" threshold — **SFT warm start needed** at every measured size. The smallest Qwen solver run before that (Qwen3.6-27B) scored SCSC 0.002, because almost none of its output compiled.
- **Version names.** VBV1 is the original VeriBench (896 tasks), VBV2 the private VeriSoftBench-derived tasks, and VBV3 VeriBench-Infinity (`brando90/veribench-inf`); the full glossary is in `CLAUDE.md`.
- **Frontier agents are nearly saturated on the kernel factors.** They score IC_tests and IC_proofs of about 0.98–1.0 on VeriBench V1. FSC is their lowest factor (0.90–0.96 raw, lower on VBV2).
- **The FSC judge is lenient.** It is lenient on partial coverage, and it scores files that do not compile. FSC is therefore always gated on compilation here.

## Repository map

| Path | Content |
|---|---|
| [`docs/PLAN.md`](docs/PLAN.md) | The full plan: hypotheses (levels L1–L5), environment families, reward channels, held-out panels, gates, compute, risks |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | Decision log, including the open decisions only Brando can make (D-101 to D-107) |
| [`docs/FACTS_veribench_baselines.md`](docs/FACTS_veribench_baselines.md) | Sourced VeriBench numbers: small-model gap, saturation, judge facts and cost |
| [`docs/DATASETS.md`](docs/DATASETS.md) | Candidate pools (FVAPPS, Vericoding, VERINA, synthetic) and contamination screens |
| [`docs/veribench_data_format/`](docs/veribench_data_format/README.md) | Contributor guide, browsable Python/Lean example pair, original archive, provenance, and validation receipt |
| [`docs/SMOOTH_TO_HARSH.md`](docs/SMOOTH_TO_HARSH.md) | Project line: Azalia's suggestion that the smooth score should improve the harsh score. Source email, what experiments 04 to 24 already did, state, first-step sketch |
| [`docs/meeting_notes/`](docs/meeting_notes/README.md) | Summaries plus the verbatim meeting notes |
| [`docs/related_work/`](docs/related_work/README.md) | AlphaApollo and AlphaDiana (Zhanke Zhou's agent systems): summary, AlphaApollo PDF, links to our factorized-metric experiments |
| [`experiments/`](experiments/README.md) | Numbered experiment lines `01`–`42`, including locked protocols, SHA-256-frozen forecasts, machine-readable receipts, and live `results.md` logs |
| [`src/rl4cv/`](src/rl4cv/__init__.py) | `experience` (ρ, H), `utility_model` (Eq. 7, LOSO, baselines), `forecast` (hash-frozen forecasts), `cells` (2×2 construction), `rewards` (reward channels), `screens` (contamination), `probe`, `veribench/` (experiment 103 prompt reuse, vLLM generation, scorer jobs, collection) |
| [`tests/`](tests/) | Full pytest suite (`1,162` test functions across core `rl4cv` + experiment harnesses, including exact reproduction of the frozen 14B math forecast scores) |
| [`external/deps.lock.json`](external/deps.lock.json) | Pinned commits of VeriBench, its frozen scorer, and the rl-env-scaling fork |

## Quick start

```bash
git clone https://github.com/brando90/rl-4-code-verification.git && cd rl-4-code-verification
make external          # pinned clones of veribench, the frozen scorer, rl-env-scaling (no submodules; see docs/DECISIONS.md D-002)
pip install -e ".[dev]" && make test
```

Running experiment 01 needs a GPU host with vLLM (`pip install -e ".[gen]"`); follow [its agent prompt](experiments/01_small_open_models_veribench_v1_single_call_baseline/expt_v1/cc.md).

## Relationship to other repositories

- **[VeriBench](https://github.com/brando90/veribench)** (private) is the target benchmark and a pinned dependency. Any VeriBench number reported here follows VeriBench's evaluation rules (see [CLAUDE.md](CLAUDE.md)).
- **[rl-env-scaling](https://github.com/brando90/rl-env-scaling)** is Brando's fork of the paper's workspace. It is still the 08-12-2026 planning snapshot, so the paper's code and NeMo RL configs arrive only after the fork is synced with upstream `madanva/rl-env-scaling` (decision D-105).

## License

Apache-2.0 ([LICENSE](LICENSE)).
