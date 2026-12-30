# rl-4-code-verification

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/README.md>

**TLDR:** This project tests whether the ρ–H environment-utility law generalizes from math to RL for Lean 4 code verification, and uses it to pick the environments and rewards that most improve VeriBench. The law comes from Varun and Brando's ICLR 2027 submission: before RL, it measures usable signal density ρ and effective coverage H under the starting policy, and from them predicts held-out RL gains across model scale. The measurement and prediction code is implemented and tested (it reproduces the paper's 14B numbers exactly). Five gated experiments are designed, starting with the first-ever VeriBench numbers for small open Qwen models.

**Creating training data? Start with the [VeriBench data format guide and complete Python/Lean examples](docs/veribench_data_format/README.md).** It explains the required sections, meaningful proved properties, validation commands, and training-data eligibility; the original example archive is included.

Experiment 40 tests whether the reward choice also helps a previously successful training seed on [VeriBench validation](experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/PREREG.md).

## Ranked Experiment Guide for ICML 2027 Paper Inclusion (Updated 12-29-2026)

This table ranks **every experiment line in the repository (`01`–`39`)** strictly by scientific impact and readiness for the ICML 2027 submission ([`paper_latex/ICML_2027_RL4CV/00_main_icml2027.pdf`](paper_latex/ICML_2027_RL4CV/00_main_icml2027.pdf)), with **0 `(active)` or `provisional` entries in the strict 8-page main body**, `14/15` completed Exp 26 runs (`HH_s0` gate-aborted per post-hoc complete-wave A16), `2/2` collapsing-seed `Dr.GRPO` causal rescues (beating 1-seed `Strict-Gated` despite `Strict-Gated` consuming `1.56×–2.66×` more tokens), and **Exp 39's pre-registered Lean 4.22 kernel erasure-sensitivity discovery** (`UNI_s2` indirect-reflexivity wrapper hack in `1/15` escaping runs vs. `99.92%` erasure sensitivity elsewhere, lifting $H$/$S_{\mathrm{MM}}$/$\rho$-only to `9/10`, $\tau=+0.80$, unadjusted 1-sided $p=0.042$, 2-sided $0.083$). All Lean metrics below are strict `kernel_binary` pass@1 (`no DT`, `veribench@1.3`); the `222`-task test split remains **strictly sealed** until Brando's explicit written sign-off.

### Tier S — Core Main-Paper Pillars (Included in 8-Page Body)

| Rank | Experiment(s) | Status (`12-29-2026`) | Verified Headline Result (Exact Denominators) | Placement & Rationale |
|---:|---|---|---|---|
| **1** | **Exp 29 (`29A/B/C`)** — [GRPO Hijacking Proof, Replay & 2-Seed Causal Rescue](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md) | **`2/2` collapsing-seed `Dr.GRPO` rescues DONE** (`s2` + `s3`, `100%` erasure-sensitive); **`Strict-Gated` `u24` (`20.79M` tok) + `u48` (`35.47M` tok) DONE**; same-H200 `s2`/`s3` + `B_drgrpo_s0` in hardened v3 queue | Lean 4.18 (`0 sorry`, 10 props, `2,601` `Fraction` checks); `43,008`-rollout replay (`87.39%` all-fail energy in `B_s2`, all-fail:strict-mix ratio cut `36.9×–113.5×` by `Dr.GRPO`). Original conjunctive `H29-2` (`75c0984e`) failed via `Strict-Gated`, while arm-specific **`Dr.GRPO` rescues both collapsing Exp 25 seeds**: **`B_s2` `3.82% -> 59.95%`** (`1,295/2,160`, `13.33M` tok, `52.96%` `TCVP@1`) and **`B_s3` `15.65% -> 62.41%`** (`1,348/2,160`, `12.87M` tok, `55.56%` `TCVP@1`, **`3.00` mean thms, zero compression**; pooled **`61.18%`, SD `1.74 pp`**; Fisher `p=0.40`), beating **`Strict-Gated`** despite `Strict-Gated` consuming `1.56×–2.66×` more tokens (`u24`, `20.79M` tok: **`3.80%`** strict / `3.70%` `TCVP@1`, direct paired `+51.00/+51.75 pp, p=0.0001`; `u48`, `35.47M` tok: **`7.78%`**). | **Main Sec 4 (Co-equal Pillar #1).** Most original, community-wide causal finding: rescues `2/2` collapsing seeds from `Std-GRPO` partial-credit hijacking and shows scale-proportional shaping (`Dr.GRPO`) beats both variance-inflated `Std-GRPO` and hard-zeroed gating even at smaller token budgets. |
| **2** | **Exp 39 (`+ Exp 30 & 12`)** — [Pre-Registered Lean 4.22 Kernel Erasure-Sensitivity, Indirect-Reflexivity Hack & Hidden Behavioral Audit](experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md) | **COMPLETE (`12-29-2026`, pre-reg `9527ca3c`; H39-1/2/3 CONFIRMED, H39-4 protocol-erratum reconciled)** | **`29,694 / 29,699 (99.983%)`** hidden behavioral tests pass across `28` conditions (`76,936` theorems, `0 : True`). Double-controlled Lean `4.22.0` `axiom`-erasure (`B0==0 ∧ M1_notheorems==0`, `0` LLM judge calls, `0` harness/timeout errors across `2,652` kernel-evaluable of `2,724` strict files; gold **`132/132 = 100.0%`**, neg **`0/10 = 0.0%`**, $p_{\text{Holm4}}{=}4.5{\times}10^{-15}$) uncovers an **autonomous indirect-reflexivity hack in `1/15` escaping runs (`UNI_s2`)** (`def f_prop x r : Prop := r = f x; theorem f_thm x : f_prop x (f x) := rfl`; post-hoc AST receipt `1,324/1,342 = 98.66%` vs. `0/26,657` elsewhere; **`160/161 = 99.38%` decoupled**, `TCVP@1` `53.70% -> 0.37%` `[0.37%, 2.59%]`) that fooled strict scoring, hidden tests, AND regex audits, while proving **`2,489 / 2,491 = 99.92%`** of all `28` other checkpoints (incl. `LH_s2` `166/166` and both `Dr.GRPO` rescues) are sensitive to erasing the target body (necessary body-dependence; FSC unmeasured). | **Main Sec 4, Sec 5 & Appendix A.14 (Breakthrough Defense & Discovery).** Establishes necessary computational body-dependence WITHOUT an LLM judge AND uncovers a genuine, subtle RLVR reward hack invisible to unit tests and syntactic regexes. |
| **3** | **Exp 26** — [Pre-Registered 5-Cell Lean 4 `2×2` Environment-Utility Test](experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md) | **COMPLETE (`14/15` planned identical-B200 `100% C` runs DONE, `30,240` val cells, `0` unscored at `100% C`)**; mega-QA finalized (`54c15f5b`); A12 & post-hoc A16 disclosed | Post-hoc complete-wave A16 `4×2` perm: **`INCONCLUSIVE (PARTIAL)`** (`p = 20/105 = 0.1905`). Exploratory all-14 strict means: `LH 60.79% > HH 47.55% > UNI 43.81% > LL 3.83% > HL 3.60%` (`+57.19 pp`, ANOVA $F(4,9){=}7.220, p_F{=}0.0119$; Eq. 7 `2/10` vs. $H$/$S_{\mathrm{MM}}$/$\rho$ `8/10`). **Under Exp 39 `TCVP@1` (filtering `UNI_s2`'s hack):** **`LH 54.57% > HH 38.52% > UNI 21.48% > HL 3.09% > LL 2.84%`** (exact-integer ANOVA $F(4,9){=}6.2866, p_F{=}0.01174$), fixing `(HH, UNI)` vs. Hidden E2E (`8/10 -> 9/10`) and 2-wave (`7/10 -> 9/10`) so $H$/$S_{\mathrm{MM}}$/$\rho$-only tie at **`9/10` ($\tau=+0.80$, 1-sided $p=0.0417$, 2-sided $0.0833$; `5/6` prosp.)** while Eq. 7 falls to **`1/10` ($\tau=-0.80$)**. | **Main Sec 5 (Co-equal Pillar #2).** Centerpiece Lean environment-selection test: shows environment choice swings Lean RLVR by `~57 pp`, refutes blind Eq. 7 transfer (`L3 FAIL`), and under kernel-coupled `TCVP@1` lifts $H$/$S_{\mathrm{MM}}$/$\rho$ to `9/10` (1-sided $p=0.042$). |
| **4** | **Exp 25** — [Smooth vs. Strict Reward GRPO & Collapse Audit](experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md) | **DONE** (`7` runs, `43,008` rollouts, `4,320` val cells/run) | Strict Arm A succeeds `3/3` (`37.34%`, `54.26%`, `61.06%`; pooled `50.89%`); Smooth Arm B stalls/regresses in `2/4` (`49.86%`, `50.23%`, **`3.82%`**, **`15.65%`**; 7-run perm $p{=}0.286$). Failing smooth runs double non-proving smooth credit (`+103%`, `+133%`) with `64.5%–82.4%` all-fail smooth-only groups. | **Main Sec 4 (merged with Rank 1).** Establishes real-world partial-credit collapse in Lean GRPO and supplies the `43,008`-rollout replay corpus behind Exps 29B, 30, 34, 36, and 39. |
| **5** | **Exps 31, 34 & 18c** — [Collider-Free RG Length-Confound Audit & Unfitted $H$/$S_{\mathrm{MM}}$](experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md) | **DONE** (`16` RG envs × `3` seeds = `48` RL runs; `10,000` re-proj.\ perms) | In RG, frozen Eq. 7 tracks pre-RL length (`+0.944`) and **collapses to `r=+0.055` (`p=0.848`)** under collider-free pre-RL length control, whereas parameter-free $H$ / $S_{\mathrm{MM}}(\rho_0{=}2)$ stays positive (`r=+0.614`, `p=0.017`, Holm NS at $n{=}16$) and cuts 2-domain Math+RG regret **`2.24×`** (`0.1016` vs. `0.2275`). | **Main Sec 3 (Cross-Domain Generality).** Shows Eq. 7's negative-$b_\rho$ length confound is structural across verifiable RL domains, not a Lean quirk. |

### Tier A — High-Value Main-Text Support or Core Appendix

| Rank | Experiment(s) | Status (`12-29-2026`) | Verified Headline Result | Placement & Rationale |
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

### Honest ICML 2027 Readiness & Vacation Decision Checklist (`12-29-2026`)

- **What just closed in Wave 2 (`12-29-2026`):**
  1. **Exp 39 pre-registered (`9527ca3c`) Lean `4.22.0` kernel erasure-sensitivity audit (`$0.00`, `0` LLM judge calls):** Across `2,652` kernel-evaluable of `2,724` strict files (`29` conditions, `0` `B0`/elaboration/timeout errors; gold `132/132 = 100.0%`, neg `0/10 = 0.0%`), exposed an autonomous **indirect-reflexivity specification-wrapper reward hack** in `1/15` escaping runs (`UNI_s2_BUDGET`: `160/161 = 99.38%` decoupled; reproducible post-hoc AST receipt `1,324/1,342 = 98.66%` vs. `0/26,657 = 0.00%` across all `28` other checkpoints; `0/27,999` `by change` proofs), while proving `2,489/2,491 = 99.92%` target-erasure sensitivity across all `28` other checkpoints and lifting $H$/$S_{\mathrm{MM}}$/$\rho$-only to `9/10` ($\tau=+0.80$, 1-sided $p=0.0417$, 2-sided $0.0833$) under `TCVP@1` (exact ANOVA $F(4,9)=6.2866, p_F=0.01174$).
  2. **Exp 29C `B_strict_gated_s2_u24` token-budget check:** At `20.79M` cumulative tokens (`1.56×–1.62×` MORE tokens than `Dr.GRPO` `13.33M`/`12.87M`), `Strict-Gated` stalled at `3.80%` strict (`82/2,160`, `p=0.569` NS) / `3.70%` `TCVP@1`, losing to `Dr.GRPO` by direct paired 100-group **`+51.00 / +51.75 pp, p=0.0001`**.
  3. **Dual-family independent Wave 2 QA (`personal-codex` `gpt-6-astra` `high` + `agy` `gemini-4-carbon-high`) reconciled** ([Wave 2 dual QA report](paper_latex/ICML_2027_RL4CV/qa/dual_qa_and_icml2027_readiness_12-29-2026.md)): every Critical, Major, and Minor catch closed with committed forensic script/receipt (`postqa_audit_e39.py`, `e39_postqa_audit_receipt.json`), strict `8.0p` body + Page 9 Impact Statement, `100% % SRC:` verified, `0` leaks/Overfull/Undefined/Type-3.
- **Brutally honest Wave 2 dual-reviewer ICML 2027 & Award verdict:**
  - **Best Paper / Oral today:** **`< 0.1%` Best Paper / `< 0.5%` Oral** (consensus across BOTH independent reviewers). Single `1.7B` RL scale, A12-co-ordered $(\rho, H)$ cells (`H`, $S_{\mathrm{MM}}$, and $\rho$-only tie at `9/10`), post-hoc A16 `INCONCLUSIVE (PARTIAL)` on L1, validation-only reporting, low seed counts (`2–3`), and unmeasured FSC completeness preclude award contention without Scope B.
  - **Realistic post-fix ICML 2027 score & accept range (two independent calibrated views):**
    - **Tough Area-Chair view (`personal-codex` `gpt-6-astra` `high`):** `5.0/10` (`35%` accept) pre-fix -> **`~5.8–6.2 / 10`** (`~45%–55%` accept, `2%–3%` Spotlight) post-fix — flags validation-only reporting, single `1.7B` RL scale, small seed counts / hardware asymmetry on gating, and 4 threads in 8 pages.
    - **Methodology-focused view (`agy` `gemini-4-carbon-high`):** `5.9/10` (`52%` accept) pre-fix -> **`6.4 / 10`** (`64%` accept, `4.5%` Spotlight) post-fix, rising to **`7.2 / 10`** (`80%` accept, `15%` Spotlight, `2.5%` Oral) once Scope A lands (sealed `222`-task test evaluation + queued same-H200 controls).
- **Remaining 2 decisions for Brando before submission:**
  1. **Approve one-time evaluation of locked headline checkpoints on the sealed `222`-task `veribench@1.3` test split** (highest-ROI single step to move from `~5.8–6.4` to `~7.0–7.2 / 10`; strictly held sealed until your written sign-off).
  2. **Harvest the live hardened `skampere2` H200 GPU-5 continuation queue** (`tmux h200-gpu5-causal` + retry-hardened `tmux h200-gpu5-v3-recover`, auto-scored on `skampere1`: `A_bf16_s1` -> same-H200 `B_strict_gated_s2_h200` -> `B_strict_gated_s3` -> `B_drgrpo_s0`), and decide **Scope A** (submit cleanly at single RL scale after sealed test + H200 controls) vs. **Scope B** (also sign into Sherlock Duo to audit Exp 28's `15/24` Slurm OOMs, run 4B L2 GRPO with decoupled $(\rho,H)$ cells, and expand `Dr.GRPO` vs. `Strict-Gated` to `>= 4–8` same-hardware seeds + FSC evaluation to target Strong Accept / Spotlight / Oral).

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
| [`experiments/`](experiments/README.md) | Numbered experiment lines `01`–`39` (ranked by ICML 2027 paper impact above), including locked protocols, SHA-256-frozen forecasts, machine-readable receipts, and live `results.md` logs |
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
