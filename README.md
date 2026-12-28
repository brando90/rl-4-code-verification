# rl-4-code-verification

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/README.md>

**TLDR:** This project tests whether the ρ–H environment-utility law generalizes from math to RL for Lean 4 code verification, and uses it to pick the environments and rewards that most improve VeriBench. The law comes from Varun and Brando's ICLR 2027 submission: before RL, it measures usable signal density ρ and effective coverage H under the starting policy, and from them predicts held-out RL gains across model scale. The measurement and prediction code is implemented and tested (it reproduces the paper's 14B numbers exactly). Five gated experiments are designed, starting with the first-ever VeriBench numbers for small open Qwen models.

**Creating training data? Start with the [VeriBench data format guide and complete Python/Lean examples](docs/veribench_data_format/README.md).** It explains the required sections, meaningful proved properties, validation commands, and training-data eligibility; the original example archive is included.

## Ranked Experiment Guide for ICML 2027 Paper Inclusion (Updated 12-28-2026)

This table ranks **every experiment line in the repository (`01`–`38`)** strictly by scientific impact and readiness for the ICML 2027 submission ([`paper_latex/ICML_2027_RL4CV/00_main_icml2027.pdf`](paper_latex/ICML_2027_RL4CV/00_main_icml2027.pdf)), with **0 `(active)` or `provisional` entries in the 8-page main body**, an expanded ~0.5-page Related Work section, `14/15` completed Exp 26 runs (`HH_s0` gate-aborted per A16), and `2/2` collapsing-seed `Dr.GRPO` causal reruns. All Lean metrics below are strict `kernel_binary` pass@1 (`no DT`, `veribench@1.3`); the `222`-task test split remains **strictly sealed** until Brando's explicit written sign-off.

### Tier S — Core Main-Paper Pillars (Included in 8-Page Body)

| Rank | Experiment(s) | Status (`12-28-2026`) | Verified Headline Result (Exact Denominators) | Placement & Rationale |
|---:|---|---|---|---|
| **1** | **Exp 29 (`29A/B/C`)** — [GRPO Hijacking Proof, Replay & 2-Seed Causal Rescue](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md) | **`2/2` collapsing-seed `Dr.GRPO` rescues DONE** (`s2` + `s3`); `Strict-Gated` `s2` DONE; same-H200 `s3`/`s2` controls queued | Lean 4.18 (`0 sorry`, 10 props, `2,601` `Fraction` checks); `43,008`-rollout replay (`87.39%` all-fail energy in `B_s2`, cut `36.9×–113.5×` by `Dr.GRPO`). Live causal rescues on **both** collapsing Exp 25 seeds: **`Dr.GRPO` rescues `B_s2` `3.82% -> 59.95%`** (`1,295/2,160`, `+56.13 pp`, `52.96%` hidden e2e) and **`B_s3` `15.65% -> 62.41%`** (`1,348/2,160`, `+46.76 pp`, `55.56%` hidden e2e, **`3.00` mean thms, zero compression**; 2-seed pooled **`61.18%`, SD `1.74 pp`**), while **`Strict-Gated` stalls at `7.78%`** (`168/2,160`, `2.66×` tokens). | **Main Sec 4 (Co-equal Pillar #1).** Most original, community-wide causal finding: solves `Std-GRPO` partial-credit hijacking across 2/2 collapsing seeds and shows scale-proportional shaping (`Dr.GRPO`) beats both variance-inflated `Std-GRPO` and hard-zeroed gating. |
| **2** | **Exp 26** — [Pre-Registered 5-Cell Lean 4 `2×2` Environment-Utility Test](experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md) | **COMPLETE (`14/15` planned identical-B200 `100% C` runs DONE, `30,240` val cells, `0` unscored at `100% C`)**; mega-QA finalized (`54c15f5b`); A12 & A16 disclosed | Pre-registered A16 2-wave `4×2` perm: **`INCONCLUSIVE (PARTIAL)`** (`p = 20/105 = 0.1905`, floor `3/105`; `10`-run 2-wave ANOVA `p=0.0017`). Exploratory all-14 identical-B200 means: **`LH 60.79%`** (`3s`, SD `2.62 pp`) > **`HH 47.55%`** (`2s`, SD `18.01 pp`; `HH_s0` gate-halted u26) > **`UNI 43.81%`** (`3s`, SD `33.06 pp`: `5.65%, 63.66%, 62.13%`) > **`LL 3.83%`** (`3s`, SD `0.66 pp`) > **`HL 3.60%`** (`3s`, SD `3.25 pp`). Spread **`+57.19 pp`**; exploratory ANOVA $F(4,9){=}7.220$ ($p{=}0.0069$, perm $p_F{=}0.0119$, range perm $p{=}0.1682$; ANOVA holds over `HH_s0` `[0%,100%]` MNAR bounds $p{\le}0.0221$, while 15-run range perm stays NS). Out-of-domain Eq. 7 inverted (`2/10`, $\tau{=}-0.60$, $r{=}-0.935$; `3/10` on 2-wave) vs. $H$/$S_{\mathrm{MM}}$ and $\rho$-only (`8/10`, $\tau{=}+0.60, p{=}0.117$; `5/6` all-14 / `3/6` 2-wave prosp.). | **Main Sec 5 (Co-equal Pillar #2).** Centerpiece Lean environment-selection test: shows environment choice swings Lean RLVR by `~57 pp`, refutes blind Eq. 7 transfer (`L3 FAIL`), and isolates endogenous update amplification & `UNI` bistability. |
| **3** | **Exp 25** — [Smooth vs. Strict Reward GRPO & Collapse Audit](experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md) | **DONE** (`7` runs, `43,008` rollouts, `4,320` val cells/run) | Strict Arm A succeeds `3/3` (`37.34%`, `54.26%`, `61.06%`; pooled `50.89%`); Smooth Arm B stalls/regresses in `2/4` (`49.86%`, `50.23%`, **`3.82%`**, **`15.65%`**; 7-run perm $p{=}0.286$). Failing smooth runs double non-proving smooth credit (`+103%`, `+133%`) with `64.5%–82.4%` all-fail smooth-only groups. | **Main Sec 4 (merged with Rank 1).** Establishes real-world partial-credit collapse in Lean GRPO and supplies the `43,008`-rollout replay corpus behind Exps 29B, 30, 34, and 36. |
| **4** | **Exp 30 (`+ 12`)** — [Hidden Behavioral Gold-Test & Proof-Substance Audit](experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md) | **DONE** (all `14/15` completed Exp 26 + `B_drgrpo_s3` audited `12-28-2026`) | **`0` trivial `: True` hacks** across **`76,936`** post-RL theorems (`27` checkpoints); evaluable unseen gold-reference hidden tests pass **`29,694 / 29,699` (`99.983%`, `5` fails: `1` `HH_s1`, `4` part-app `UNI_s2`)** across **`28` unique conditions**, lifting end-to-end hidden pass among escaping high-signal runs `9.3×–16.4×` over pre-RL (`3.52%`, up to `57.78%` `UNI_s1`, `57.04%` `LH_s2`, `55.56%` `B_drgrpo_s3`) while separating seed-specific proof-surface compression from genuine functional learning (noting unmeasured FSC specification coverage). | **Main Sec 4 & Appendix A.6 (Mandatory Defense).** Eliminates Reviewer 2's #1 reward-hacking objection across every Lean checkpoint in the paper. |
| **5** | **Exps 31, 34 & 18c** — [Collider-Free RG Length-Confound Audit & Unfitted $H$/$S_{\mathrm{MM}}$](experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md) | **DONE** (`16` RG envs × `3` seeds = `48` RL runs; `10,000` re-proj.\ perms) | In RG, frozen Eq. 7 tracks pre-RL length (`+0.944`) and **collapses to `r=+0.055` (`p=0.848`)** under collider-free pre-RL length control, whereas parameter-free $H$ / $S_{\mathrm{MM}}(\rho_0{=}2)$ stays positive (`r=+0.614`, `p=0.017`, Holm NS at $n{=}16$) and cuts 2-domain Math+RG regret **`2.24×`** (`0.1016` vs. `0.2275`). | **Main Sec 3 (Cross-Domain Generality).** Shows Eq. 7's negative-$b_\rho$ length confound is structural across verifiable RL domains, not a Lean quirk. |

### Tier A — High-Value Main-Text Support or Core Appendix

| Rank | Experiment(s) | Status (`12-28-2026`) | Verified Headline Result | Placement & Rationale |
|---:|---|---|---|---|
| **6** | **Exps 32, 35 & 38** — [Cross-Family `bf16`/`fp16` Root Cause (`7/7` Models) & RLVR Causal Test](experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md) | **DONE** (`453,243` tokens + `A_bf16_s2` `48`u; `A_bf16_s1` 2nd seed queued on H200) | **`7/7` models across `5` families fail `bf16`** (`5.02%–13.87%`) and **`7/7` pass `fp16`** (`0.028%–0.156%`, $p{=}0.0078$); exact-`fp32` ablation isolates 7-bit mantissa rounding (`7.75×–8.79×` lower mean $|\Delta|$). In non-halting Lean RLVR (Exp 38), `bf16` fails `48/48` updates (peak `3.89%`), yet DAPO clipping preserves strict pass@1 (**`54.58%`** vs. `61.06%` `fp16`). | **Compact Main Sec 2.3 ($\le 0.4$p) + Appendix A.7/A.9.** Methodological prerequisite keeping main narrative focused rather than diluting it into a third separate paper. |
| **7** | **Exp 36** — [8-Estimator $\varepsilon$-GRPO (`trl`/`verl`) & Batch-Std Replay](experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md) | **DONE** (`43,008` rollouts + Lean Props 5A–5B) | `trl` default $\varepsilon{=}10^{-4}$ (`verl` $10^{-6}$) cuts `B_s2` all-fail hijacking only **`1.01×`** (`87.39% -> 87.23%`); `Batch-Std` leaves `29.31%` vs. `Dr.GRPO` `14.03%`. | **2 sentences in Main Sec 4 + Appendix A.10.** Preempts "doesn't standard `eps` in `trl`/`verl` already fix this?" |
| **8** | **Exp 16 (Math 14B)** — [Held-Out 14B Math Forecast vs. Pre-RL Rules](experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md) | **DONE** | Math 14B: parameter-free highest-$H$ matches Eq. 7 allocation regret (`0.287 pp` vs. `0.288 pp`). | **Main Sec 3 Table 2.** Anchors the 2-domain Math+RG regret comparison (`2.24×` cut). |
| **9** | **Exp 37** — [2-Domain Meta-Eval, Exact Power/MDE Curves & Split Integrity](experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md) | **DONE** | `0` task-ID and `0` `group_id` overlaps across `539/135/222` splits (`400/100/164` groups); exact `3v4` power (`0.0%–7.3%`) & `5×3` Tukey/ANOVA power (`38%–95%`). | **Core Appendix A.11 + 1 sentence in Sec 2.2/4.** Eliminates data-leakage and statistical-power objections. |
| **10** | **Exp 05** — [Qwen3 Base `1.7B/4B/8B` Zero-Signal Audit](experiments/05_qwen3_base_models_vbv1_g8_pass_signal_sft_derisk/results.md) | **DONE** (`896 × 8` per model) | Base `kernel_binary` mixed-group share = `0.000` (1.7B), `0.006` (4B), `0.000` (8B). | **1 sentence in Main Sec 2.2.** Clean empirical justification for why Lean RLVR requires SFT warm-starting. |

### Tier B — Supporting Receipts (Moved to Appendix or Cut from Main 8 Pages)

| Rank | Experiment(s) | Status | Verified Result | Placement & Rationale |
|---:|---|---|---|---|
| **11** | **Exp 28** — [Qwen3-4B Lean $\rho$–$H$ Probe (Phase 0 for L2 Cross-Scale)](experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md) | **DEFERRED / PROVISIONAL** (`10.00%` gate, `12,936` probes; `15/24` Sherlock Slurm OOMs unaudited; 0 GRPO runs) | Gate `108/1,080 = 10.00%` (`2.25×` 1.7B); raw probes `9.83%` (`410+428+433 / 12,936`). | **Cut from main 8 pages -> Appendix A.13 only** (strict binary rule: Sherlock requires human Duo for OOM audit and 4B GRPO has 0 runs, so cut provisional L2 claims from main body unless Scope B is executed before deadline). |
| **12** | **Exp 08 (`v1/v26/v28`)** — [Matched Cross-Family Lean SFT Warm Start](experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md) | Qwen3 & Llama-3.2 **DONE**; Gemma-3 deferred | Llama-3.2 1B `2.96%` -> 3B `7.35%` (`+4.38 pp`, 3s) mirrors Qwen3 1.7B `5.03%` -> 4B `8.84%` (1,315 train-only SFT examples). | **Moved out of main body -> Appendix A.12 (`fig_cross_family_sft.pdf`) + 1 sentence in Sec 2.2.** Freed ~0.35p for expanded Related Work. |
| **13** | **Exps 16 toy (MDP/HMM) & 17 (SFT Ladder)** — [Toy MDP & SFT Boundary Stress Tests](experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md) | **DONE** | Toy MDPs: Eq. 7 ranks negatively (`-0.10`, `-0.21`; regret `10.78` vs. random `4.42`). Lean SFT ladder: $(\rho,H)$ worsens RMSE (`1.372 -> 1.790 pp`). | **Moved to Appendix A.12 + 1-sentence summary in Sec 3.** Keeps main narrative focused on RLVR. |
| **14** | **Exp 20** — [Phase 0 2PL IRT + `bf16` Gate Halt](experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md) | **DONE** | `bf16` update-2 halt (`22,654/864,717 = 2.62%`); IRT active-group `AUC=0.9313`, `ECE=0.1122`. | **Keep 1-sentence `bf16` halt in Sec 2.3; 2PL IRT moved to Appendix A.12.** |
| **15** | **Exp 33** — [Theorem-Richness-Floor Causal GRPO (`A_rich3_s2`)](experiments/33_theorem_richness_floor_causal_grpo_start_23Dec2026/results.md) | **PARTIAL** (`26/48`u before external GPU OOM, `0` val eval) | Passed `fp16` gate (`<=0.1098%`), but hard step-0 `n_thm>=3` floor slowed early takeoff (`5.47% -> 7.81% -> 3.91%`, `0/256` at `u25–26`). | **Cut from main body** (unfinished OOM pilot; brief note in Appendix A.6 only). |
| **16** | **Exps 21, 22, 23, 24 & `25_exp20_smoke`** — [`fp16` Mismatch Debug Chain](experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md) | **DONE** | `fp16` + CPU `fp32` master + loss scale `16,384` cuts mismatch `33×` to `0.059%–0.078%` over `8`u (`0` non-finite). | **Appendix A.1 receipt only** (superseded in main body by 7-model Exp 32 & exact-`fp32` Exp 35). |
| **17** | **Exp 01** — [Small Open Qwen Single-Call VeriBench Baseline](experiments/01_small_open_models_veribench_v1_single_call_baseline/results.md) | **DONE** | Near-zero small-model single-call baseline on VBV1. | **Exclude / 1-line background** (superseded by Exp 05 & Exp 08). |
| **18** | **Exp 27** (`27_tech_report_draft`) & **Exp 25** (`25_checkpoint_reuse_for_rho_h_law`) — [Archive Draft & Reuse Study](experiments/25_checkpoint_reuse_for_rho_h_law/results.md) | **DONE / SUPERSEDED** | Exp 27 finalized & rebuilt for Exp 26 mega-QA (`54c15f5b`); Stage 0 & R5 checkpoint reuse diagnostics. | **Exclude from ICML 2027** (superseded by `paper_latex/ICML_2027_RL4CV/`). |

### Tier C — Cut from This ICML 2027 Submission (Separate Paper Tracks / Superseded Plans)

| Rank | Experiment(s) | Track | Why Exclude from This Paper |
|---:|---|---|---|
| **19** | **Exps 06, 07, 10, 11, 14** — SWE-bench Lite/Verified Factor Feedback, SCS4C, AlphaHebe GEPA & 164-System IRT | SWE-bench / Factorized Eval | **Different benchmark & research story.** Mixing SWE-bench agent loops into a Lean 4 RLVR paper guarantees Reviewer 2 calls it "two unfocused papers glued together." Save for a dedicated SWE-bench / factorized-eval paper. |
| **20** | **Exps 04, 09, 13, 15, 19** — SCSC Factor-Guided Repair, Failed Factored-Score GRPO (Exp 09) & IRT Factor Lanes | Factorized Metrics / IRT | **Separate thread** (and Exp 09 failed its technical gate). Including IRT/SCSC factor experiments dilutes the crisp RLVR dynamics narrative. |
| **21** | **Exps 02, 03** — Early Planning Scaffolds (`rho-H` env design & zero-signal coverage gating) | Superseded Plans | **Fully superseded** by executed Exp 25 (reward density) and Exp 26 (`2×2` Lean environment-utility test). |

### Honest ICML 2027 Readiness & Vacation Decision Checklist (`12-28-2026`)

- **What just closed (`12-28-2026`):** (1) **Exp 26 completed (`14/15` planned identical-B200 runs; `HH_s0` gate-halted u26 per A16)** (`30,240` val cells, `0` unscored at `100% C`, `UNI_s2 = 62.13%`; formal A16 2-wave `4×2` perm `INCONCLUSIVE (PARTIAL)`, `p = 20/105 = 0.1905`; exploratory all-14 ANOVA `F(4,9)=7.22, p=0.0069, p_F=0.0119`); (2) **Exp 29C `Dr.GRPO` update-matched causal reruns succeeded on `2/2` collapsing seeds** (`B_drgrpo_s2 = 59.95%`, `B_drgrpo_s3 = 62.41%`, pooled `61.18%`, SD `1.74 pp`, `100%` evaluable hidden unit tests [`52.96%`/`55.56%` hidden e2e], ZERO proof compression on seed 3; small-sample Fisher `p = 0.40`); (3) **Complete `28`-condition hidden behavioral audit** (`29,694/29,699 = 99.983%`, `76,936` theorems, `0 : True`); (4) **Dual-family independent QA (`agy` Gemini 4 Carbon High + Stanford Claude) reconciled** ([dual QA report](paper_latex/ICML_2027_RL4CV/qa/dual_qa_and_icml2027_readiness_12-28-2026.md)): all blocking/major catches fixed, strict 8.0p body + Page 9 Impact Statement, `153/153 % SRC:` verified, `0` leaks/Overfull/Undefined.
- **Brutally honest dual-reviewer ICML 2027 & Award verdict:**
  - **Best Paper / Oral today:** **`< 0.5%`** (consensus across BOTH independent reviewers). Single `1.7B` RL scale, co-ordered $(\rho, H)$ cells (`H`, $S_{\mathrm{MM}}$, and $\rho$-only tie at `8/10`), formal A16 `INCONCLUSIVE (PARTIAL)` on L1, small-sample update-matched causal reruns, and unmeasured FSC specification coverage preclude award contention without Scope B.
  - **Realistic ICML 2027 score & accept range (two independent calibrated views):**
    - **Tough Area-Chair view (Stanford Claude):** **`~5.0–5.5 / 10`** (`~30–40%` accept) after our `12-28` framing/statistical fixes — flags four threads in 8 pages, single `1.7B` RL scale, `2–3` seeds, and validation-only reporting.
    - **Methodology-focused view (`agy` Gemini 4 Carbon High):** **`~6.3–6.7 / 10`** today (`~55–65%` accept), rising to **`~7.0–7.5 / 10`** (`~75–85%` accept, `12–20%` Spotlight) once Scope A lands (one-time frozen `222`-task test evaluation + queued same-H200 controls).
- **Remaining 2 decisions for Brando before submission:**
  1. **Approve one-time evaluation of locked headline checkpoints on the sealed `222`-task `veribench@1.3` test split** (mandatory for a clean ICML submission; strictly held sealed until your written sign-off).
  2. **Harvest the live `skampere2` H200 GPU-5 continuation queue** (`tmux h200-gpu5-causal` v2, auto-scored on `skampere1`: `B_strict_gated_s3` -> same-H200 `B_strict_gated_s2_h200` -> `A_bf16_s1` -> `B_drgrpo_s0`), and decide **Scope A** (submit cleanly at single RL scale after sealed test + H200 controls) vs. **Scope B** (also sign into Sherlock Duo to audit Exp 28's `15/24` Slurm OOMs, run 4B L2 GRPO with decoupled $(\rho,H)$ cells, and expand `Dr.GRPO` vs. `Strict-Gated` to `>= 4–8` same-hardware token-matched seeds + FSC evaluation to target Strong Accept / Spotlight / Oral).

---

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
| [`experiments/`](experiments/README.md) | Numbered experiment lines `01`–`38` (ranked by ICML 2027 paper impact above), including locked protocols, SHA-256-frozen forecasts, machine-readable receipts, and live `results.md` logs |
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
