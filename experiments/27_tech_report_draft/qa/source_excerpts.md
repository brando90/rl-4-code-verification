# Cited source lines (line before, cited line, line after), generated for QA

## main.tex:45 -> experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6
```

**TLDR:** All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens, none overshoot, none budget_limited, no failed cell, no re-run). The frozen rho_h law again ranks the 16 environments better than chance but not significantly: Spearman **+0.482** (95% CI [-0.04, +0.80]; 18b +0.476 [+0.04, +0.74]), top-1 regret **0.209** vs 0.197 expected for a random pick (18b 0.382 vs 0.232), so it still does not beat a random pick on regret. Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081). The token confound did not go away: mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] (18b +0.606), above my forecast of +0.25. Cross-check 18c v

```

## main.tex:46 -> experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7
```

**TLDR:** On experiment 08's supervised fine-tuning ladder, a budget-and-scale curve fit only on the 12.5%, 25%, and 50% rungs predicts the 100% validation pass-rate gain at 1.7B, 4B, 8B, and 14B with root mean squared error 1.372 percentage points. Carrying the 50% measurement forward has error 3.468 percentage points, so the curve cuts that error by 60.43%. Adding usable signal density and coverage makes the error worse (1.790). The earlier "law succeeds" labels below used the final rung's own pass counts as features, and the budget-only curve already beat the law. Those labels are withdrawn.

```

## main.tex:55 -> docs/PLAN.md#L36
```
- **Paper evidence.**
  - Choosing the environment moves held-out utility by up to 11.4 points (4B).
  - The first 8B forecast failed: it picked the best cell 0 of 3 times and its intervals covered 0 of 12 means.
```

## main.tex:59 -> docs/PLAN.md#L19
```

The ICLR 2027 submission (Varun and Brando) shows that, in math, the utility of an RL prompt distribution can be predicted before RL. It measures, under the starting policy, how much group-relative signal survives the loss (usable signal density ρ) and how broadly that signal is spread over prompts (effective coverage H). A five-coefficient model fit on 1.7B–8B then predicted untouched 14B utility curves with 2.29-point RMSE.

```

## main.tex:60 -> docs/PLAN.md#L38
```
  - The first 8B forecast failed: it picked the best cell 0 of 3 times and its intervals covered 0 of 12 means.
  - The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regret 0.288.
  - Leave-one-scale-out (LOSO) RMSE 2.09.
```

## main.tex:64 -> docs/PLAN.md#L37
```
  - Choosing the environment moves held-out utility by up to 11.4 points (4B).
  - The first 8B forecast failed: it picked the best cell 0 of 3 times and its intervals covered 0 of 12 means.
  - The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regret 0.288.
```

## main.tex:65 -> docs/PLAN.md#L42
```
  - One domain, and a held-out panel from the same source as training.
  - Simple rules (fixed HL cell, success/mixedness crossover) match or beat the model on allocation regret.
  - A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points, so mixture composition is a missing coordinate.
```

## main.tex:66 -> docs/PLAN.md#L43
```
  - Simple rules (fixed HL cell, success/mixedness crossover) match or beat the model on allocation regret.
  - A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points, so mixture composition is a missing coordinate.
- **Reproduced here.** Running the paper's frozen 14B coefficients through our implementation on its Table 5 and Table 4 values reproduces RMSE 2.291, rank accuracy 14/18 = 77.8% and regret 0.287 points. Our Table 5 standardizers match the paper's to within 2×10⁻⁴. See `tests/test_utility_model.py`.
```

## main.tex:69 -> docs/PLAN.md#L21
```

Meeting notes B record the reviewers' likely objection: a math-only paper is not novel enough. They also record the stated goal: "show predictive relationship translates across domains".
Meeting notes A add the target: find the RL environment that most improves VeriBench, and (Azalea) show that VeriBench's metrics guide environment and reward design.
```

## main.tex:75 -> docs/PLAN.md#L30
```

A clean "no" is also a result: it marks where the law stops working, just as the paper's 8B miss and uniform-mixture failure did.

```

## main.tex:79 -> docs/PLAN.md#L53
```
| L1 Existence | Environment choice changes held-out Lean utility at matched token budget | Best-to-worst cell spread at the largest shared budget exceeds the two-seed endpoint gap at ≥ 2 of 4 scales (paper spreads: 3.7–11.4 points) | 02B |
| L2 Form transfer (primary) | The Eq. 7 family, refit on Lean at small scales and frozen, predicts untouched larger-scale Lean curves | At the frozen 14B test: RMSE below the budget/scale-only baseline, pairwise rank accuracy ≥ 70% (paper 77.8%), regret ≤ the fixed-label rule; the 8B test is scored and reported whatever its outcome | 02B |
| L3 Coefficient transfer (exploratory) | The paper's math-fit coefficients, applied to Lean ρ and H, still rank Lean cells | Rank accuracy > 50% with a bootstrap interval that excludes 50% | 02B |
```

## main.tex:93 -> docs/PLAN.md#L52
```
|---|---|---|---|
| L1 Existence | Environment choice changes held-out Lean utility at matched token budget | Best-to-worst cell spread at the largest shared budget exceeds the two-seed endpoint gap at ≥ 2 of 4 scales (paper spreads: 3.7–11.4 points) | 02B |
| L2 Form transfer (primary) | The Eq. 7 family, refit on Lean at small scales and frozen, predicts untouched larger-scale Lean curves | At the frozen 14B test: RMSE below the budget/scale-only baseline, pairwise rank accuracy ≥ 70% (paper 77.8%), regret ≤ the fixed-label rule; the 8B test is scored and reported whatever its outcome | 02B |
```

## main.tex:94 -> docs/PLAN.md#L54
```
| L2 Form transfer (primary) | The Eq. 7 family, refit on Lean at small scales and frozen, predicts untouched larger-scale Lean curves | At the frozen 14B test: RMSE below the budget/scale-only baseline, pairwise rank accuracy ≥ 70% (paper 77.8%), regret ≤ the fixed-label rule; the 8B test is scored and reported whatever its outcome | 02B |
| L3 Coefficient transfer (exploratory) | The paper's math-fit coefficients, applied to Lean ρ and H, still rank Lean cells | Rank accuracy > 50% with a bootstrap interval that excludes 50% | 02B |
| L4 Reward-channel transfer | ρ and H measured under a judge-gated reward (`fsc_compiled`, `scsc`) predict utility as well as under the kernel reward | Rank accuracy within 10 points of the kernel channel's | 02C |
```

## main.tex:107 -> docs/PLAN.md#L34
```

- **Definitions.** U(E, N, C) is the held-out pass@1 change from each scale's warm start at generated-action-token budget C. ρ and H follow paper Eqs. 2–6. Û follows Eq. 7. All are implemented in [`src/rl4cv/`](../src/rl4cv/).
- **Paper evidence.**
```

## main.tex:121 -> src/rl4cv/experience.py#L60
```
def loo_advantages(rewards: Sequence[float]) -> np.ndarray:
    """Unnormalized leave-one-out advantages a_i = r_i - mean_{j != i} r_j (paper Eq. 2)."""
    r = np.asarray(rewards, dtype=float)
```

## main.tex:122 -> src/rl4cv/experience.py#L88
```
    The advantage baseline uses every response, including capped ones, matching overlong
    filtering: capped responses remain in the reward baseline but carry zero loss weight.
    The token-weighted mass multiplies each admitted |advantage| by its generated length and
```

## main.tex:123 -> src/rl4cv/experience.py#L12
```
               that hit the generation cap stays in the reward baseline but has zero loss weight
    rho        admitted leave-one-out |advantage| mass per million generated tokens (Eq. 5)
    H          normalized effective sample size of admitted mass across prompts (Eq. 6)
```

## main.tex:124 -> src/rl4cv/experience.py#L103
```
def effective_coverage(masses: Sequence[float]) -> float:
    """Normalized effective sample size (sum m)^2 / (n * sum m^2), with 0 when all masses are 0 (Eq. 6)."""
    m = np.asarray(masses, dtype=float)
```

## main.tex:125 -> src/rl4cv/experience.py#L78
```
def binary_raw_mass(k: int, group_size: int) -> float:
    """Raw |advantage| mass of a binary group with k successes: 2k(G-k)/(G-1) (paper Eq. 8)."""
    if not 0 <= k <= group_size:
```

## main.tex:134 -> src/rl4cv/utility_model.py#L5
```

    U_hat = b0 + bN * x_N + bC * s(C) + b_rho * s(C) * z(log rho) + b_H * s(C) * z(H)

```

## main.tex:135 -> src/rl4cv/utility_model.py#L7
```

with s(C) = C / (C + C0), x_N = log(N / N_a) / log(N_b / N_a) (the paper uses N_a = 1.7B,
N_b = 4B), and z() a population-standard-deviation standardization computed on the training
```

## main.tex:136 -> src/rl4cv/utility_model.py#L41
```
class FeatureSet:
    """Which environment coordinates enter the model; both False gives the budget/scale-only baseline."""

```

## main.tex:140 -> src/rl4cv/utility_model.py#L130
```
    return UtilityModel(
        beta=np.array([-0.006221, -0.008124, 0.023489, -0.076673, 0.093314]),
        C0=14.36651,
```

## main.tex:141 -> src/rl4cv/utility_model.py#L132
```
        C0=14.36651,
        logrho_mean=2.280467,
        logrho_sd=0.975934,
```

## main.tex:142 -> src/rl4cv/utility_model.py#L133
```
        logrho_mean=2.280467,
        logrho_sd=0.975934,
        H_mean=0.429913,
```

## main.tex:146 -> src/rl4cv/utility_model.py#L108
```
    def env_term(self, rho: float, H: float) -> float:
        """Environment contrast per unit s(C); it fixes the environment ordering within a scale."""
        k = 3
```

## main.tex:149 -> docs/PLAN.md#L44
```
  - A frozen uniform mixture was predicted last but observed at +1.4 to +4.6 points, so mixture composition is a missing coordinate.
- **Reproduced here.** Running the paper's frozen 14B coefficients through our implementation on its Table 5 and Table 4 values reproduces RMSE 2.291, rank accuracy 14/18 = 77.8% and regret 0.287 points. Our Table 5 standardizers match the paper's to within 2×10⁻⁴. See `tests/test_utility_model.py`.

```

## main.tex:150 -> tests/test_utility_model.py#L57
```
    assert rmse_pp == pytest.approx(2.29, abs=0.01)  # paper: 2.29-point curve RMSE
    assert pairwise_rank_accuracy(obs, preds) == pytest.approx(14 / 18)  # paper: 77.8%
    regret_pp = 100 * allocation_regret(obs, model_rule(m))
```

## main.tex:151 -> experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L20
```

Root mean squared error of equation 7 is 2.291 percentage points. The paper reports 2.29 and regret 0.288; the 0.001-point difference is the rounded Table 4 inputs.

```

## main.tex:158 -> src/rl4cv/cells.py#L1
```
"""Policy-relative 2x2 environment construction: group signal (mixedness) x admission/cost.

```

## main.tex:159 -> src/rl4cv/cells.py#L8
```
selection code lives in its submission archive; when it is synced into the rl-env-scaling fork,
prefer it and keep this module as the documented approximation.
"""
```

## main.tex:167 -> docs/FACTS_veribench_baselines.md#L15
```
- **SCSC:** VeriBench's aggregate, (IC_tests · IC_proofs · FSC)^(1/3).
- **VBV1:** VeriBench V1, 896 tasks: a 614-task core plus the 282-task IndustrySet.
- **VBV2:** VeriBench V2.
```

## main.tex:168 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/PROTOCOL.md#L9
```
## 2. Data and policy
Benchmark: public `veribench@1.3` (Harbor registry, 896 tasks); pins `c11b99ba` (task packs), `59059a20` (frozen scorer, `--skip-tc`). Split D-013 (manifest SHA-256 `157ce781...`): train 539, validation 135, test 222 sealed (loaders drop test ids; one test pass only on Brando's word). Start policy: Experiment 08 v1 `step_658` (validation strict 4.91% = 53/1080), weights SHA recorded. The Phase 0 numbers (strict 4.43%, 13.7% mixed groups) were measured on the Sherlock v4 replicate, not this checkpoint; the pilot re-measures them on step_658.

```

## main.tex:169 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11
```
- Trainer: `train_e26.py`, a copy of Experiment 25 `expt_v1/code/train_e25.py` (which stays untouched), arm A (strict, Lean-checked `kernel_binary` reward), Exp 25 hyperparameters unchanged except: (i) the prompt set (removes the 539-task assertion), (ii) a cumulative generated-token budget stop that trims the final update so every run stops within ±5% of C/2 and C, and (iii) vLLM memory utilization 0.70 on the shared GPUs. Overlong/capped responses are treated identically in `rl4cv.experience` (admission) and the trainer loss.
- Lean: 4.22.0 VeriBench scorer, `veribench@1.3` D-013 split (train 539 / validation 135 / test 222). Test is never touched.
- Code for ρ, H, cells, Eq. 7 and forecast freezing: `src/rl4cv/experience.py`, `src/rl4cv/cells.py`, `src/rl4cv/utility_model.py` (`paper_frozen_14b_model`), `src/rl4cv/forecast.py` (`freeze_forecast`).
```

## main.tex:176 -> docs/PLAN.md#L75
```
|---|---|---|
| `kernel_binary` | 1 if the file typechecks, has ≥1 `example`, every stated theorem is kernel-proved and none is vacuous | no |
| `proof_fraction` | IC_tests × IC_proofs, 0 if any theorem is vacuous | no |
```

## main.tex:177 -> docs/PLAN.md#L71
```

Reward channels (definitions in [`src/rl4cv/rewards.py`](../src/rl4cv/rewards.py)). Every channel uses VeriBench's kernel rule: a theorem counts as proved only if its axioms are within {`propext`, `Classical.choice`, `Quot.sound`}.

```

## main.tex:178 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L11
```
- Trainer: `train_e26.py`, a copy of Experiment 25 `expt_v1/code/train_e25.py` (which stays untouched), arm A (strict, Lean-checked `kernel_binary` reward), Exp 25 hyperparameters unchanged except: (i) the prompt set (removes the 539-task assertion), (ii) a cumulative generated-token budget stop that trims the final update so every run stops within ±5% of C/2 and C, and (iii) vLLM memory utilization 0.70 on the shared GPUs. Overlong/capped responses are treated identically in `rl4cv.experience` (admission) and the trainer loss.
- Lean: 4.22.0 VeriBench scorer, `veribench@1.3` D-013 split (train 539 / validation 135 / test 222). Test is never touched.
- Code for ρ, H, cells, Eq. 7 and forecast freezing: `src/rl4cv/experience.py`, `src/rl4cv/cells.py`, `src/rl4cv/utility_model.py` (`paper_frozen_14b_model`), `src/rl4cv/forecast.py` (`freeze_forecast`).
```

## main.tex:184 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L9
```

- Start policy: Experiment 08 v1 `step_658` float16 (Qwen3-1.7B Lean SFT), the Experiment 25 start policy, SHA256 pin in `experiments/25_.../PROTOCOL.md`. Pre-RL validation reference: 53/1,080 = 4.91% strict pass@1 (Exp 25 update-0 gate). Gate: our pipeline must reproduce it within ±1.5 points before any training; the baseline subtracted in U is the **gate value measured in this pipeline** (same dtype and sampler), not 4.91%.
- Trainer: `train_e26.py`, a copy of Experiment 25 `expt_v1/code/train_e25.py` (which stays untouched), arm A (strict, Lean-checked `kernel_binary` reward), Exp 25 hyperparameters unchanged except: (i) the prompt set (removes the 539-task assertion), (ii) a cumulative generated-token budget stop that trims the final update so every run stops within ±5% of C/2 and C, and (iii) vLLM memory utilization 0.70 on the shared GPUs. Overlong/capped responses are treated identically in `rl4cv.experience` (admission) and the trainer loss.
```

## main.tex:185 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L9
```

- Start policy: Experiment 08 v1 `step_658` float16 (Qwen3-1.7B Lean SFT), the Experiment 25 start policy, SHA256 pin in `experiments/25_.../PROTOCOL.md`. Pre-RL validation reference: 53/1,080 = 4.91% strict pass@1 (Exp 25 update-0 gate). Gate: our pipeline must reproduce it within ±1.5 points before any training; the baseline subtracted in U is the **gate value measured in this pipeline** (same dtype and sampler), not 4.91%.
- Trainer: `train_e26.py`, a copy of Experiment 25 `expt_v1/code/train_e25.py` (which stays untouched), arm A (strict, Lean-checked `kernel_binary` reward), Exp 25 hyperparameters unchanged except: (i) the prompt set (removes the 539-task assertion), (ii) a cumulative generated-token budget stop that trims the final update so every run stops within ±5% of C/2 and C, and (iii) vLLM memory utilization 0.70 on the shared GPUs. Overlong/capped responses are treated identically in `rl4cv.experience` (admission) and the trainer loss.
```

## main.tex:186 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L27
```
- Validation evaluation: frozen v12 sampler seed 91, 135 validation tasks; 32 samples at update 48 (4,320 cells per run), 8 samples at 16 and 32 (1,080 cells). Test split sealed and not scored. Training prompts were checked from `rollouts.jsonl`: every rollout of every lane is a train-split task (539 of 539 used, 0 validation, 0 test).
- Update-0 baseline: fresh fp16 generation of step_658, 46/1080 strict (4.26%), 8 samples (the saved-score replay is 53/1080).

```

## main.tex:192 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L24
```
## What ran
- 4 lanes (arm A strict reward, arm B smooth reward) x seeds 0 and 1, 48 updates each, lr 5e-6, 16 groups x 8 rollouts, 12,288 tokens, `--save-at 16,32,48`. All four reached update 48 (`RUN_DONE`), no `ABORT.json`, no non-finite value, in-loop mismatch gate at most 0.14% on any update (limit 1%).
- Training A100 time from state files: A s0 8.57 h, A s1 10.72 h, B s0 13.27 h, B s1 9.17 h = 41.7 A100-h (cap 75, section 7); evaluation generation 5.2 A100-h (cap 25; scoring is CPU). Excludes updates lost to crashes and re-done.
```

## main.tex:193 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L24
```
## What ran
- 4 lanes (arm A strict reward, arm B smooth reward) x seeds 0 and 1, 48 updates each, lr 5e-6, 16 groups x 8 rollouts, 12,288 tokens, `--save-at 16,32,48`. All four reached update 48 (`RUN_DONE`), no `ABORT.json`, no non-finite value, in-loop mismatch gate at most 0.14% on any update (limit 1%).
- Training A100 time from state files: A s0 8.57 h, A s1 10.72 h, B s0 13.27 h, B s1 9.17 h = 41.7 A100-h (cap 75, section 7); evaluation generation 5.2 A100-h (cap 25; scoring is CPU). Excludes updates lost to crashes and re-done.
```

## main.tex:194 -> docs/HEURISTICS.md#L10
```
1. **bf16 is the community default; any other precision needs a measured reason on the target GPU.** NeMo RL v0.6.0 ships `precision: "bfloat16"` and verl's rollout dtype is bfloat16 ([NeMo RL config](https://raw.githubusercontent.com/NVIDIA-NeMo/RL/v0.6.0/examples/configs/grpo_math_1B.yaml), [verl rollout.yaml](https://raw.githubusercontent.com/volcengine/verl/main/verl/trainer/config/rollout/rollout.yaml)). Start from bf16 plus a rollout-correction (token-level truncated importance sampling with cap 2 to 5, or sequence-level masking: [verl rollout_corr](https://verl.readthedocs.io/en/latest/algo/rollout_corr.html)); MiniMax-M1 ([arXiv 2506.13585](https://arxiv.org/abs/2506.13585)) and Scal
2. **When bf16 fails the mismatch gate, fp16 is the measured fallback, not a hardware preference.** For Qwen3-1.7B SFT bf16/bf16 gave 6.1% (A100) and 6.4% (A4000) mismatched tokens against a 1% gate, fp16/fp16 0.109% (A100) (Experiments 21 to 24; fp16 trainer smokes 0.06% to 0.08%). fp16 needs fp32 master weights and loss scaling (static 16384 in Experiment 24). One lab argues fp16 is generally better for RL ([Qi et al., arXiv 2510.26788](https://arxiv.org/abs/2510.26788)); another argues the mismatch is an optimisation problem and does not test fp16 ([arXiv 2602.01826](https://arxiv.org/abs/2602.01826)). Record the dtype and why in every protocol. Do not change a frozen gate to make bf16 pa
3. **Reuse Varun's RL setup before building our own.** His verl Pilot 1 recipe (Qwen3-1.7B: G=8, lr 1e-6, clip 0.2/0.28, KL 0, T 0.6, top-p 0.95, top-k 20, vLLM memory 0.45, bf16, FlashAttention-2 with remove-padding) and his NeMo RL paper runs (bf16, lr 2e-6, importance correction on). Adapt only what the hardware forces (for example, B200-only Triton kernels, sm_100 wheels and FP8 do not exist on Ampere A4000/A100). His NeMo YAMLs are not in any repository we can read (they are in the paper's supplementary archive); ask Varun for them before claiming what his precision or correction settings were.
```

## main.tex:219 -> experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L9
```

The fit used 1.7B, 4B, and 8B. The scored panel is 14B, four environments, three budgets (8, 16, and 24 million generated tokens), 12 points, 18 environment pairs. Utilities are pass@1 change from the warm start, in percentage points. Machine-readable scores: [results/heldout_14b_scores.json](results/heldout_14b_scores.json).

```

## main.tex:220 -> experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L13
```
|---|---|---:|---:|
| Equation 7, frozen ρ–H model | HL at all three budgets | 0.778 (14/18) | 0.287 |
| Highest H | HL at all three budgets | 0.611 | 0.287 |
```

## main.tex:221 -> experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L14
```
| Equation 7, frozen ρ–H model | HL at all three budgets | 0.778 (14/18) | 0.287 |
| Highest H | HL at all three budgets | 0.611 | 0.287 |
| Fixed label HL | HL at all three budgets | 0.694 | 0.287 |
```

## main.tex:222 -> experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L15
```
| Highest H | HL at all three budgets | 0.611 | 0.287 |
| Fixed label HL | HL at all three budgets | 0.694 | 0.287 |
| Highest ρ | HH at all three budgets | 0.444 | 4.423 |
```

## main.tex:223 -> experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L16
```
| Fixed label HL | HL at all three budgets | 0.694 | 0.287 |
| Highest ρ | HH at all three budgets | 0.444 | 4.423 |
| Highest ρ×H | HH at all three budgets | 0.444 | 4.423 |
```

## main.tex:224 -> experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md#L18
```
| Highest ρ×H | HH at all three budgets | 0.444 | 4.423 |
| Uniform choice | — | — | 2.717 |

```

## main.tex:232 -> experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v2/results/pilot_v3/RESULTS_night2.md#L5
```

**TLDR:** TIE WITH BASELINES. All 384 budget cells completed; 224/384 have strictly positive joint target utility.

```

## main.tex:233 -> experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L17
```
|---|---|---|---|---|
| rho-H law | 10.78 | [9.53, 12.28] | - | - |
| rho-only | 10.78 | [9.53, 12.28] | [+0.00, +0.00] | 0.00 |
```

## main.tex:234 -> experiments/16_toy_env_generation_ginc_hmm_rho_h_law/expt_v3/results/mdp_v2/analysis_mdp_v2.md#L20
```
| H-only | 4.77 | [3.84, 6.21] | [+3.57, +8.39] | 0.00 |
| uniform random | 4.42 | [4.21, 4.93] | [+4.96, +7.78] | 0.00 |
| best fixed from s1-s5 | 1.47 | [0.18, 2.93] | [+8.68, +9.92] | 0.00 |
```

## main.tex:235 -> experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L15
```
|---|---|---|---|
| P1 law+alpha interval below random's | 1.08 [0.55, 1.82] vs 2.22 [2.03, 2.63] | 0.96 [0.56, 1.73] vs 2.23 [2.08, 2.72] | yes |
| P2 law+alpha not better than law | diff [−0.23, +0.51] | diff [−0.24, +0.32] | yes |
```

## main.tex:236 -> experiments/16_toy_env_generation_ginc_hmm_rho_h_law/results.md#L27
```

Other numbers: alpha ranks observed n4 utility at Spearman 0.72 (grad_cos 0.66, k-step NLL drop 0.65); the law's own predictions rank it at −0.21, law+alpha at 0.46 (Night 4: 0.63 / −0.10 / 0.45). alpha is nearly uncorrelated with log ρ (0.10) and H (0.01). Positive cells (of 144): n1 31, n2 30, n3 28, n4 12 (Night 4: 18, 46, 41, 17); mean final KL 0.12 / 0.19 / 0.22 / 0.27. At n4 only m01 and m02 gain at the largest budget (+0.27, +0.31 pts); e00 loses 11.3 pts. Denominators: 16 environments × 3 seeds × 3 budgets per scale, 4,000 target prompts, bootstrap 2,000 draws with every rule refit per draw.

```

## main.tex:243 -> experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7
```

**TLDR:** On experiment 08's supervised fine-tuning ladder, a budget-and-scale curve fit only on the 12.5%, 25%, and 50% rungs predicts the 100% validation pass-rate gain at 1.7B, 4B, 8B, and 14B with root mean squared error 1.372 percentage points. Carrying the 50% measurement forward has error 3.468 percentage points, so the curve cuts that error by 60.43%. Adding usable signal density and coverage makes the error worse (1.790). The earlier "law succeeds" labels below used the final rung's own pass counts as features, and the budget-only curve already beat the law. Those labels are withdrawn.

```

## main.tex:244 -> experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L7
```

**TLDR:** On experiment 08's supervised fine-tuning ladder, a budget-and-scale curve fit only on the 12.5%, 25%, and 50% rungs predicts the 100% validation pass-rate gain at 1.7B, 4B, 8B, and 14B with root mean squared error 1.372 percentage points. Carrying the 50% measurement forward has error 3.468 percentage points, so the curve cuts that error by 60.43%. Adding usable signal density and coverage makes the error worse (1.790). The earlier "law succeeds" labels below used the final rung's own pass counts as features, and the budget-only curve already beat the law. Those labels are withdrawn.

```

## main.tex:245 -> experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md#L57
```

*Verdict:* **WITHDRAWN as a law result.** The 45.87% figure uses the final rung's own pass counts as features. With features taken from the 50% rung only, the budget-and-scale curve has error 1.372 percentage points and the ρ–H fit has 1.790, against 3.468 for carrying the 50% gain forward. The curve succeeds. The ρ–H terms do not improve it.

```

## main.tex:253 -> experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6
```

**TLDR:** All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens, none overshoot, none budget_limited, no failed cell, no re-run). The frozen rho_h law again ranks the 16 environments better than chance but not significantly: Spearman **+0.482** (95% CI [-0.04, +0.80]; 18b +0.476 [+0.04, +0.74]), top-1 regret **0.209** vs 0.197 expected for a random pick (18b 0.382 vs 0.232), so it still does not beat a random pick on regret. Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081). The token confound did not go away: mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] (18b +0.606), above my forecast of +0.25. Cross-check 18c v

```

## main.tex:254 -> experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6
```

**TLDR:** All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens, none overshoot, none budget_limited, no failed cell, no re-run). The frozen rho_h law again ranks the 16 environments better than chance but not significantly: Spearman **+0.482** (95% CI [-0.04, +0.80]; 18b +0.476 [+0.04, +0.74]), top-1 regret **0.209** vs 0.197 expected for a random pick (18b 0.382 vs 0.232), so it still does not beat a random pick on regret. Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081). The token confound did not go away: mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] (18b +0.606), above my forecast of +0.25. Cross-check 18c v

```

## main.tex:255 -> experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6
```

**TLDR:** All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens, none overshoot, none budget_limited, no failed cell, no re-run). The frozen rho_h law again ranks the 16 environments better than chance but not significantly: Spearman **+0.482** (95% CI [-0.04, +0.80]; 18b +0.476 [+0.04, +0.74]), top-1 regret **0.209** vs 0.197 expected for a random pick (18b 0.382 vs 0.232), so it still does not beat a random pick on regret. Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081). The token confound did not go away: mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] (18b +0.606), above my forecast of +0.25. Cross-check 18c v

```

## main.tex:256 -> experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6
```

**TLDR:** All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens, none overshoot, none budget_limited, no failed cell, no re-run). The frozen rho_h law again ranks the 16 environments better than chance but not significantly: Spearman **+0.482** (95% CI [-0.04, +0.80]; 18b +0.476 [+0.04, +0.74]), top-1 regret **0.209** vs 0.197 expected for a random pick (18b 0.382 vs 0.232), so it still does not beat a random pick on regret. Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081). The token confound did not go away: mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] (18b +0.606), above my forecast of +0.25. Cross-check 18c v

```

## main.tex:257 -> experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L6
```

**TLDR:** All 48 runs finished on budget (every run 2,000,111 to 2,170,979 response tokens, none overshoot, none budget_limited, no failed cell, no re-run). The frozen rho_h law again ranks the 16 environments better than chance but not significantly: Spearman **+0.482** (95% CI [-0.04, +0.80]; 18b +0.476 [+0.04, +0.74]), top-1 regret **0.209** vs 0.197 expected for a random pick (18b 0.382 vs 0.232), so it still does not beat a random pick on regret. Only H_only beats random by the CI rule (+0.544 [+0.09, +0.83], regret 0.081). The token confound did not go away: mean response length per rollout vs gain is **+0.476** [-0.07, +0.83] (18b +0.606), above my forecast of +0.25. Cross-check 18c v

```

## main.tex:258 -> experiments/18_reasoning_gym_generated_env_prerl_scoring_qwen3/expt_18c/results_18c.md#L8
```

**Harness and model:** custom PyTorch/HF GRPO (`expt_18b` `grpo.py`, `train.py` via `train18c.py`), Qwen3-1.7B (revision `70d244cc...`) thinking off, vLLM 0.30.0 post-evaluation, skampere2 H200 (GPUs 4 to 7). No agent harness, no model API, no DT label, no spend. Protocol and forecasts frozen in commit 88b7b196 (12:06 PST) before the first job (12:17 PST).

```

## main.tex:267 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L37
```

Gain over update 0 at 48: A +41.54 [35.20, 47.70], B +45.79 [38.68, 52.84].

```

## main.tex:268 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L3
```

**UPDATE 11-30-2026 (AT-3558 / AT-3562, fourth seed of arm B): B seed 3 ended at 15.65% strict pass@1 (676/4320) at update 48; the pooled B minus A (A seeds 0-2, B seeds 0-3) is -21.00 points, task-only 95% interval [-24.29, -17.73] (before: -16.25 with B seeds 0-2).** The pre-registered rule is not met and B came out worse than A. At the run level (3 A runs vs 4 B runs: A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65) the difference is not separable from seed noise: exact permutation test over the 7 run means, two-sided p = 0.286 (the smallest possible p with 3 vs 4 runs is 0.057). The task-only interval excludes seed variance. B seed 3 learned a little (training strict successes per 128

```

## main.tex:269 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L3
```

**UPDATE 11-30-2026 (AT-3558 / AT-3562, fourth seed of arm B): B seed 3 ended at 15.65% strict pass@1 (676/4320) at update 48; the pooled B minus A (A seeds 0-2, B seeds 0-3) is -21.00 points, task-only 95% interval [-24.29, -17.73] (before: -16.25 with B seeds 0-2).** The pre-registered rule is not met and B came out worse than A. At the run level (3 A runs vs 4 B runs: A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65) the difference is not separable from seed noise: exact permutation test over the 7 run means, two-sided p = 0.286 (the smallest possible p with 3 vs 4 runs is 0.057). The task-only interval excludes seed variance. B seed 3 learned a little (training strict successes per 128

```

## main.tex:270 -> experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md#L3
```

**UPDATE 11-30-2026 (AT-3558 / AT-3562, fourth seed of arm B): B seed 3 ended at 15.65% strict pass@1 (676/4320) at update 48; the pooled B minus A (A seeds 0-2, B seeds 0-3) is -21.00 points, task-only 95% interval [-24.29, -17.73] (before: -16.25 with B seeds 0-2).** The pre-registered rule is not met and B came out worse than A. At the run level (3 A runs vs 4 B runs: A 37.34, 54.26, 61.06; B 49.86, 50.23, 3.82, 15.65) the difference is not separable from seed noise: exact permutation test over the 7 run means, two-sided p = 0.286 (the smallest possible p with 3 vs 4 runs is 0.057). The task-only interval excludes seed variance. B seed 3 learned a little (training strict successes per 128

```

## main.tex:278 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L3
```

**Locked:** 12-13-2026 (Sun 13 Dec 2026), v2 after design QA (Cursor CLI + Gemini 4 Carbon high via agy, both GO-AFTER-FIXES, `qa/design_qa_12-13-2026.md`), before any probe, training run or outcome of this experiment exists. Changes after this point go in `AMENDMENTS.md`, dated, and are reported as deviations.

```

## main.tex:288 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L16
```

1. Probe: three independent G=8 probes of the start policy on all 539 D-013 train tasks, strict reward, **with Exp 25's training sampler** (temperature 0.6, top_p 0.95, top_k 20, max 12,288 new tokens), so that ρ/H describe the same rollouts GRPO will see.
2. Cells, primary rule: `rl4cv.cells.stage_a_bands` on probe 1, then `select_balanced_cells` pooled over probes 1–3 → HH, HL, LH, LL, disjoint, n_cell = the largest size all four cells can fill, minimum 24.
```

## main.tex:289 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L16
```

1. Probe: three independent G=8 probes of the start policy on all 539 D-013 train tasks, strict reward, **with Exp 25's training sampler** (temperature 0.6, top_p 0.95, top_k 20, max 12,288 new tokens), so that ρ/H describe the same rollouts GRPO will see.
2. Cells, primary rule: `rl4cv.cells.stage_a_bands` on probe 1, then `select_balanced_cells` pooled over probes 1–3 → HH, HL, LH, LL, disjoint, n_cell = the largest size all four cells can fill, minimum 24.
```

## main.tex:290 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L17
```
1. Probe: three independent G=8 probes of the start policy on all 539 D-013 train tasks, strict reward, **with Exp 25's training sampler** (temperature 0.6, top_p 0.95, top_k 20, max 12,288 new tokens), so that ρ/H describe the same rollouts GRPO will see.
2. Cells, primary rule: `rl4cv.cells.stage_a_bands` on probe 1, then `select_balanced_cells` pooled over probes 1–3 → HH, HL, LH, LL, disjoint, n_cell = the largest size all four cells can fill, minimum 24.
3. **Pre-declared fallback (used if the primary rule cannot fill four disjoint cells of ≥ 24, or crashes on its thresholds, as QA predicts is likely at `step_658`'s low mixedness):** median splits on the pooled 3-probe statistics: mixedness (share of the three G=8 groups that are mixed) × admission (share of non-capped responses; ties broken by mean generated length), giving four disjoint quadrants; then `stable_hash`-capped to a common n_cell ≥ 24 with mean starting success balanced as `select_balanced_cells` does. Which rule was used is recorded in the frozen forecast.
```

## main.tex:291 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L19
```
3. **Pre-declared fallback (used if the primary rule cannot fill four disjoint cells of ≥ 24, or crashes on its thresholds, as QA predicts is likely at `step_658`'s low mixedness):** median splits on the pooled 3-probe statistics: mixedness (share of the three G=8 groups that are mixed) × admission (share of non-capped responses; ties broken by mean generated length), giving four disjoint quadrants; then `stable_hash`-capped to a common n_cell ≥ 24 with mean starting success balanced as `select_balanced_cells` does. Which rule was used is recorded in the frozen forecast.
4. Stage D: the paper's fresh confirmation probe is **waived** (539 tasks give too few prompts for a fourth probe budget); instead, the cell ordering on probe 3 alone is reported as a confirmation check, and the result is not used to reselect.
5. UNI: n_cell prompts drawn by `stable_hash` uniformly from all 539 train tasks.
```

## main.tex:297 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L27
```
- ρ and H per environment via `rl4cv.experience`, measured **per probe stage at G = 8** (groups keyed by (stage, task id), never merged into G = 24) and averaged over the three stages, with bootstrap SE over prompts.
- Frozen with `freeze_forecast` into `forecasts/`, committed and pushed to main before the first training job: (a) Û from `paper_frozen_14b_model()` at the matched budget, with the budget passed in the units that model expects (verified against `utility_model.py` and its tests); (b) rule picks: highest H, highest ρ, fixed HL, highest mixedness; (c) the full ranking of the five environments under (a); (d) which cell rule (§2.2 or §2.3) was used; (e) C.

```

## main.tex:304 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L31
```

- Budget: matched generated-action-token budget C per run = 32 × (Exp 25 groups per update × G) × median probe response length, fixed in the forecast file. Checkpoints and evaluation at C/2 and C.
- Seeds: 0, 1, 2 per environment → 15 runs, queued **seed-major** (all five environments at seed 0, then seed 1, then seed 2) on two lanes, so a hard stop leaves balanced waves.
```

## main.tex:305 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L32
```
- Budget: matched generated-action-token budget C per run = 32 × (Exp 25 groups per update × G) × median probe response length, fixed in the forecast file. Checkpoints and evaluation at C/2 and C.
- Seeds: 0, 1, 2 per environment → 15 runs, queued **seed-major** (all five environments at seed 0, then seed 1, then seed 2) on two lanes, so a hard stop leaves balanced waves.
- Held-out outcome: strict Lean-checked `kernel_binary` pass@1 on the 135 D-013 validation tasks × **16** samples at C/2 and C. U_e(C) = mean over seeds of pass@1(C) − gate pass@1. This replaces PLAN §5's ~1,000-task within-source panel (intentional single-scale deviation; the test split is never touched).
```

## main.tex:306 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L33
```
- Seeds: 0, 1, 2 per environment → 15 runs, queued **seed-major** (all five environments at seed 0, then seed 1, then seed 2) on two lanes, so a hard stop leaves balanced waves.
- Held-out outcome: strict Lean-checked `kernel_binary` pass@1 on the 135 D-013 validation tasks × **16** samples at C/2 and C. U_e(C) = mean over seeds of pass@1(C) − gate pass@1. This replaces PLAN §5's ~1,000-task within-source panel (intentional single-scale deviation; the test split is never touched).

```

## main.tex:316 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L37
```

Resampling unit for every CI: D-013 validation `group_id` clusters (from the split manifest), resampled **paired across all runs**, crossed with seeds resampled independently per environment; 10,000 resamples, fixed RNG seed.

```

## main.tex:317 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L39
```

- **L1 (existence), on the four 2×2 cells at C:** statistic = spread = max_e U_e − min_e U_e. Test = exact permutation test of seed-run labels across the 4 × K runs (K = completed seeds). **PASS** if p < 0.05. **FAIL** if p ≥ 0.05 and the spread point estimate is below 3.7 pp (the paper's smallest cell spread). Otherwise **INCONCLUSIVE**.
- **L3 (coefficient transfer):** pairwise rank accuracy of Û vs observed U, primary over all 10 pairs of the 5 environments, secondary over the 6 pairs of the 2×2 cells, with the CI above. **PASS** if > 50% and the CI excludes 50%. **FAIL** if the point estimate ≤ 50%. Else **INCONCLUSIVE**. Also reported: Pearson r, Spearman ρ and Kendall τ-b between Û and U; top-1 regret of Eq. 7 vs the §3(b) rules and a random pick (expected regret).
```

## main.tex:318 -> experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/PROTOCOL.md#L40
```
- **L1 (existence), on the four 2×2 cells at C:** statistic = spread = max_e U_e − min_e U_e. Test = exact permutation test of seed-run labels across the 4 × K runs (K = completed seeds). **PASS** if p < 0.05. **FAIL** if p ≥ 0.05 and the spread point estimate is below 3.7 pp (the paper's smallest cell spread). Otherwise **INCONCLUSIVE**.
- **L3 (coefficient transfer):** pairwise rank accuracy of Û vs observed U, primary over all 10 pairs of the 5 environments, secondary over the 6 pairs of the 2×2 cells, with the CI above. **PASS** if > 50% and the CI excludes 50%. **FAIL** if the point estimate ≤ 50%. Else **INCONCLUSIVE**. Also reported: Pearson r, Spearman ρ and Kendall τ-b between Û and U; top-1 regret of Eq. 7 vs the §3(b) rules and a random pick (expected regret).
- **Verdict on the main hypothesis (L2 primary), one label:**
```

## main.tex:361 -> docs/PLAN.md#L39
```
  - The revised model was frozen and scored on 14B: RMSE 2.29, rank accuracy 77.8%, regret 0.288.
  - Leave-one-scale-out (LOSO) RMSE 2.09.
- **Paper limits.**
```

## main.tex:370 -> docs/DATASETS.md#L19
```
| [VERINA](https://huggingface.co/datasets/sunblaze-ucb/verina) ([paper](https://arxiv.org/abs/2505.23135)) | A natural-language problem; the reference has a Lean implementation, specification and optional proof | 189 | kernel_binary, spec checks | Yes (gold) | Cross-source held-out panel only | verify license |
| [CLEVER](https://arxiv.org/abs/2505.13938) | Specification-first verified code generation | 161 | — | — | **Do not use.** It is derived from HumanEval, which overlaps VeriBench's `humaneval_set`. | excluded |
| [FVSpec](https://arxiv.org/abs/2606.01008) | Real-world property-based tests turned into Lean challenges | verify | kernel_binary | verify | Candidate specification family | verify |
```

