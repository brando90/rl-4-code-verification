# rl-4-code-verification

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/README.md>

**TLDR:** This project tests whether the ρ–H environment-utility law generalizes from math to RL for Lean 4 code verification, and uses it to pick the environments and rewards that most improve VeriBench. The law comes from Varun and Brando's ICLR 2027 submission: before RL, it measures usable signal density ρ and effective coverage H under the starting policy, and from them predicts held-out RL gains across model scale. The measurement and prediction code is implemented and tested (it reproduces the paper's 14B numbers exactly). Five gated experiments are designed, starting with the first-ever VeriBench numbers for small open Qwen models.

**Creating training data? Start with the [VeriBench data format guide and complete Python/Lean examples](docs/veribench_data_format/README.md).** It explains the required sections, meaningful proved properties, validation commands, and training-data eligibility; the original example archive is included.

## Ranked Experiment Guide for ICML 2027 Paper Inclusion (Updated 12-27-2026; `agy` QA-Calibrated)

This table ranks **every experiment line in the repository (`01`–`38`)** strictly by scientific impact and readiness for the ICML 2027 submission ([`paper_latex/ICML_2027_RL4CV/`](paper_latex/ICML_2027_RL4CV/00_main_icml2027.pdf)), incorporating independent `agy` QA (`gemini-4-neon`, `12-27-2026`) triage feedback so you can decide at a glance what belongs in the 8-page main body, what belongs in the Appendix, and what to cut. All Lean metrics below are strict `kernel_binary` pass@1 (`no DT`, `veribench@1.3`); the `222`-task test split remains **strictly sealed** until final pre-submission approval.

### Tier S — Core Main-Paper Pillars (Must Include in 8-Page Body)

| Rank | Experiment(s) | Status (`12-27-2026`) | Verified Headline Result (Exact Denominators) | Why Include in ICML 2027 |
|---:|---|---|---|---|
| **1** | **Exp 29 (`29A/B/C`)** — [GRPO Hijacking Proof, Replay & Causal Double Dissociation](experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results.md) | Seed 2 **DONE**; Seed 3 Sherlock `48/48`u done (pre-fix Lustre caveat) + clean H200 `s3` & same-H200 `s2` **LIVE** | Lean 4.18 (`0 sorry`, 10 props, `2,601` `Fraction` checks); `43,008`-rollout replay (`87.39%` all-fail energy in `B_s2`, cut `36.9×–113.5×` by `Dr.GRPO`). Live seed-2 **double dissociation**: **`Dr.GRPO` rescues `3.82% -> 59.95%`** (`1,295/2,160`, `+56.13 pp`, `52.96%` hidden e2e) while **`Strict-Gated` stalls at `7.78%`** (`168/2,160`, `2.66×` tokens). | **#1 most original causal finding** (provided live H200 `s3` + same-H200 `s2` complete cleanly). Directly solves a practical RLVR failure mode (`Std-GRPO` partial-credit hijacking) and demonstrates (on seed 2; replicating on seed 3) that scale-proportional shaping (`Dr.GRPO`) beats both variance-inflated `Std-GRPO` and hard-zeroed gating. |
| **2** | **Exp 26** — [Pre-Registered 5-Cell Lean 4 `2×2` Environment-Utility Test](experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-27-2026.md) | **`13/14`** identical-B200 `100% C` runs **DONE** (`28,080` val cells); `UNI_s2` **LIVE** (`u28+`); A12 & A16 disclosed | All-13 identical-B200 pooled means (`0` unscored): **`LH 60.79%`** (`3s`, SD `2.62 pp`) > **`HH 47.55%`** (`2s`, SD `18.01 pp`; `HH_s0` gate-halted u26) > **`UNI 34.65%`** (`2s`, bistable `5.65%`/`63.66%`) > **`LL 3.83%`** (`3s`, SD `0.66 pp`) > **`HL 3.60%`** (`3s`, SD `3.25 pp`). Spread **`+57.19 pp`**; all-13 ANOVA $F(4,8){=}7.457$ ($p{=}0.0083$, perm $p_F{=}0.0099$, range perm $p{=}0.1847$; holds over entire `HH_s0` `[0%,100%]` bound!). Frozen Eq. 7 inverted (`2/10`, $\tau{=}-0.60$, $r{=}-0.915$) vs. $H$/$S_{\mathrm{MM}}$ (`8/10`, $\tau{=}+0.60$); **`3.2×–7.8×`** token-to-update amplification (`2.3×–7.4×` vs. `HL`). *(Formal A16 2-wave `4×2` perm `p = 20/105 = 0.1905` [floor `3/105 = 0.0286`], `INCONCLUSIVE (PARTIAL)`.)* | **Centerpiece Lean environment-selection test** (currently strongest multi-seed replication). Shows environment choice swings Lean RLVR by `~57 pp`, refutes blind Eq. 7 transfer (`L3` guaranteed `FAIL`), and uncovers both the `UNI` bistability cliff and the fixed-token update-amplification mechanism (plus `LH` beating `HH` on stability/mean!). |
| **3** | **Exp 25** — [Smooth vs. Strict Reward GRPO & Collapse Audit](experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/results.md) | **DONE** (`7` runs, `43,008` rollouts, `4,320` val cells/run) | Strict Arm A succeeds `3/3` (`37.34%`, `54.26%`, `61.06%`; pooled `50.89%`); Smooth Arm B stalls/regresses in `2/4` (`49.86%`, `50.23%`, **`3.82%`**, **`15.65%`**; 7-run perm $p{=}0.286$). Failing smooth runs double non-proving smooth credit (`+103%`, `+133%`) with `64.5%–82.4%` all-fail smooth-only groups. | **Essential motivation merged tightly with Rank 1 (Exp 29).** Establishes real-world failure of smooth partial credit in Lean GRPO and supplies the `43,008`-rollout corpus behind Exps 29B, 30, 34, and 36. |
| **4** | **Exp 30 (`+ 12`)** — [Hidden Behavioral Gold-Test & Proof-Substance Audit](experiments/30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026/results.md) | **DONE** (full Wave 0–2 Exp 26 suite completed `12-27-2026`) | **`0` trivial `: True` hacks** across **`71,541`** post-RL theorems (`25` checkpoints); unseen gold-reference hidden tests pass **`26,192 / 26,193` (`99.996%`, `1` genuine divergence on `HH_s1_BUDGET`)** across **`26` unique conditions**, lifting end-to-end hidden pass `10×–16.4×` over pre-RL (`3.52%`, up to `57.78%` `UNI_s1` / `57.04%` `LH_s2`) while exposing seed-dependent proof-surface compression. | **Mandatory Tier-S defense** (promoted to Rank 4 per `agy` QA). Kills Reviewer 2's #1 objection ("are the Lean gains just verifier/theorem-dropping reward hacks?") across every single Lean experiment. |
| **5** | **Exps 31, 34 & 18c** — [Collider-Free RG Length-Confound Audit & Unfitted $H$/$S_{\mathrm{MM}}$](experiments/34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026/results.md) | **DONE** (`16` RG envs × `3` seeds = `48` RL runs; `10,000` re-proj.\ perms) | In RG, frozen Eq. 7 tracks pre-RL length (`+0.944`) and **collapses to `r=+0.055` (`p=0.848`)** under collider-free pre-RL length control, whereas parameter-free $H$ / $S_{\mathrm{MM}}(\rho_0{=}2)$ stays positive (`r=+0.614`, `p=0.017`, Holm NS at $n{=}16$) and cuts 2-domain Math+RG regret **`2.24×`** (`0.1016` vs. `0.2275`). | **Tests generality beyond Lean** (borderline Tier S / top Tier A since RG partial Spearman is Holm-NS at $n{=}16$). Shows Eq. 7's breakdown is a structural length-confound / negative-$b_\rho$ flaw across verifiable RL domains, not a Lean quirk. |

### Tier A — High-Value Main-Text Support or Core Appendix (Include Selectively)

| Rank | Experiment(s) | Status (`12-27-2026`) | Verified Headline Result | Inclusion Rationale |
|---:|---|---|---|---|
| **6** | **Exps 32, 35 & 38** — [Cross-Family `bf16`/`fp16` Root Cause (`7/7` Models) & RLVR Causal Test](experiments/38_bf16_vs_fp16_downstream_rlvr_causal_impact_start_25Dec2026/results.md) | **DONE** (`453,243` tokens + `A_bf16_s2` `48`u; `A_bf16_s1` 2nd seed **QUEUED** on H200) | **`7/7` models across `5` families fail `bf16`** (`5.02%–13.87%`) and **`7/7` pass `fp16`** (`0.028%–0.156%`, $p{=}0.0078$); exact-`fp32` ablation isolates 7-bit mantissa rounding (`7.75×–8.79×` lower mean $|\Delta|$). In non-halting Lean RLVR (Exp 38), `bf16` fails `48/48` updates (peak `3.89%`), yet DAPO clipping keeps strict pass@1 robust (**`54.58%`** vs. `61.06%` `fp16`). | **Compact Sec 2.3 methodological prerequisite ($\le 0.4$ pages) + Appendix A.7** (demoted from Tier S per `agy` QA to avoid "three papers glued together" critique since DAPO makes `bf16` pass@1 robust). |
| **7** | **Exp 36** — [8-Estimator $\varepsilon$-GRPO (`trl`/`verl`) & Batch-Std Replay](experiments/36_grpo_estimator_eps_and_batchstd_ablation_start_23Dec2026/results.md) | **DONE** (`43,008` rollouts + Lean Props 5A–5B) | `trl` default $\varepsilon{=}10^{-4}$ (`verl` $10^{-6}$) cuts `B_s2` all-fail hijacking only **`1.01×`** (`87.39% -> 87.23%`); `Batch-Std` leaves `29.31%` vs. `Dr.GRPO` `14.03%`. | **Include 2 sentences in Main Sec 4 + full table in Appendix.** Preempts "doesn't standard `eps` in `trl`/`verl` already fix this?" |
| **8** | **Exp 16 (Math 14B)** — [Held-Out 14B Math Forecast vs. Pre-RL Rules](experiments/16_heldout_14b_rho_h_forecast_vs_prerl_rules_openr1_math/results.md) | **DONE** | Math 14B: parameter-free highest-$H$ matches Eq. 7 allocation regret (`0.287 pp` vs. `0.288 pp`). | **Include in Sec 3 Table 2** alongside RG to anchor the 2-domain Math+RG regret comparison (`2.24×` cut). *(Toy MDPs & SFT ladder split out to Tier B below.)* |
| **9** | **Exp 37** — [2-Domain Meta-Eval, Exact Power/MDE Curves & Split Integrity](experiments/37_meta_evaluation_power_and_split_integrity_start_23Dec2026/results.md) | **DONE** | `0` task-ID and `0` `group_id` overlaps across `539/135/222` splits (`400/100/164` groups); exact `3v4` power (`0.0%–7.3%`) & `5×3` Tukey/ANOVA power (`38%–95%`). | **Core Appendix A.9** (+ 1 sentence in Sec 2.2/4; promoted up inside Tier A per `agy` QA). Eliminates data-leakage and power-analysis objections. |
| **10** | **Exp 28** — [Qwen3-4B Lean $\rho$–$H$ Probe (Phase 0 for L2 Cross-Scale)](experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md) | **PROVISIONAL** (`10.00%` gate, `12,936` probes; `15/24` Slurm OOMs unaudited; 0 GRPO runs) | Gate `108/1,080 = 10.00%` (`2.25×` 1.7B); raw probes `9.83%` (`410+428+433 / 12,936`). | **THE Spotlight/Oral Lever — Strict Binary Rule:** Clear OOM audit + run 4B L2 GRPO with decoupled $(\rho, H)$ cells if time permits before ICML deadline; **otherwise CUT L2 from Table 1 & all main claims** rather than submitting a provisional probe. |
| **11** | **Exp 05** — [Qwen3 Base `1.7B/4B/8B` Zero-Signal Audit](experiments/05_qwen3_base_models_vbv1_g8_pass_signal_sft_derisk/results.md) | **DONE** (`896 × 8` per model) | Base `kernel_binary` mixed-group share = `0.000` (1.7B), `0.006` (4B), `0.000` (8B). | **1–2 sentences in Sec 2.2.** Clean empirical justification for why Lean RLVR requires SFT warm-starting. |

### Tier B — Supporting Receipts (Appendix Only or Cut to Free Main-Body Space)

| Rank | Experiment(s) | Status | Verified Result | Inclusion Rationale |
|---:|---|---|---|---|
| **12** | **Exp 08 (`v1/v26/v28`)** — [Matched Cross-Family Lean SFT Warm Start](experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/results.md) | Qwen3 & Llama-3.2 **DONE**; Gemma-3 active | Llama-3.2 1B `2.96%` -> 3B `7.35%` (`+4.38 pp`, 3s) mirrors Qwen3 1.7B `5.03%` -> 4B `8.84%` (1,315 train-only SFT examples). | **Appendix + 1 sentence in Sec 2.2** (demoted from Main Fig 3a per `agy` QA: 0 RL runs on Llama-3.2/Gemma-3, freeing space to expand Related Work to ~0.5 pages). |
| **13** | **Exps 16 toy (MDP/HMM) & 17 (SFT Ladder)** — [Toy MDP & SFT Boundary Stress Tests](experiments/17_heldout_prediction_of_unseen_experiments_agentic_rl_and_rsi_scaling_law/results.md) | **DONE** | Toy MDPs: Eq. 7 ranks negatively (`-0.10`, `-0.21`; regret `10.78` vs. random `4.42`). Lean SFT ladder: $(\rho,H)$ worsens RMSE (`1.372 -> 1.790 pp`). | **Appendix + 1-sentence summary in Sec 3** (split from Exp 16 Math per `agy` QA so toy MDPs and SFT ladders do not dilute the RLVR narrative). |
| **14** | **Exp 20** — [Phase 0 2PL IRT + `bf16` Gate Halt](experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013/results.md) | **DONE** | `bf16` update-2 halt (`22,654/864,717 = 2.62%`); IRT active-group `AUC=0.9313`, `ECE=0.1122`. | **Keep 1-sentence `bf16` halt in Sec 2.3; cut 2PL IRT from main body** unconditionally. |
| **15** | **Exp 33** — [Theorem-Richness-Floor Causal GRPO (`A_rich3_s2`)](experiments/33_theorem_richness_floor_causal_grpo_start_23Dec2026/results.md) | **PARTIAL** (`26/48`u before external GPU OOM, `0` val eval) | Passed `fp16` gate (`<=0.1098%`), but hard step-0 `n_thm>=3` floor slowed early takeoff (`5.47% -> 7.81% -> 3.91%`, `0/256` at `u25–26`). | **Cut unless finished to `u48` + val eval** (unfinished OOM pilot; do not cite in main body or core appendix). |
| **16** | **Exps 21, 22, 23, 24 & `25_exp20_smoke`** — [`fp16` Mismatch Debug Chain](experiments/24_exp20_smoke_8update_fp16_qwen3_1p7b_sft/README.md) | **DONE** | `fp16` + CPU `fp32` master + loss scale `16,384` cuts mismatch `33×` to `0.059%–0.078%` over `8`u (`0` non-finite). | **Appendix A.1 receipt only** (superseded in main body by 7-model Exp 32 & exact-`fp32` Exp 35). |
| **17** | **Exp 01** — [Small Open Qwen Single-Call VeriBench Baseline](experiments/01_small_open_models_veribench_v1_single_call_baseline/results.md) | **DONE** | Near-zero small-model single-call baseline on VBV1. | **Exclude / 1-line background** (superseded by Exp 05 & Exp 08). |
| **18** | **Exp 27** (`27_tech_report_draft`) & **Exp 25** (`25_checkpoint_reuse_for_rho_h_law`) — [Archive Draft & Reuse Study](experiments/25_checkpoint_reuse_for_rho_h_law/results.md) | **DONE / SUPERSEDED** | Early macro/draft pipeline (`fill_e26_numbers.py` still reused); Stage 0 & R5 checkpoint reuse diagnostics. | **Exclude from ICML 2027** (superseded by `paper_latex/ICML_2027_RL4CV/` and engineering note outside main thesis). |

### Tier C — Cut from This ICML 2027 Submission (Separate Paper Tracks / Superseded Plans)

| Rank | Experiment(s) | Track | Why Exclude from This Paper |
|---:|---|---|---|
| **19** | **Exps 06, 07, 10, 11, 14** — SWE-bench Lite/Verified Factor Feedback, SCS4C, AlphaHebe GEPA & 164-System IRT | SWE-bench / Factorized Eval | **Different benchmark & research story.** Mixing SWE-bench agent loops into a Lean 4 RLVR paper guarantees Reviewer 2 calls it "two unfocused papers glued together." Save for a dedicated SWE-bench / factorized-eval paper. |
| **20** | **Exps 04, 09, 13, 15, 19** — SCSC Factor-Guided Repair, Failed Factored-Score GRPO (Exp 09) & IRT Factor Lanes | Factorized Metrics / IRT | **Separate thread** (and Exp 09 failed its technical gate). Including IRT/SCSC factor experiments dilutes the crisp RLVR dynamics narrative. |
| **21** | **Exps 02, 03** — Early Planning Scaffolds (`rho-H` env design & zero-signal coverage gating) | Superseded Plans | **Fully superseded** by executed Exp 25 (reward density) and Exp 26 (`2×2` Lean environment-utility test). |

### Brando's 5-Minute Vacation Decision Checklist (Accept -> Spotlight/Oral)

1. **Let active zero-cost runs finish (`skampere3` `UNI_s2` + `skampere2` H200 GPU 5 causal queue):** `UNI_s2` completes `14/14` Amendment A16 runs; the H200 GPU-5 queue delivers clean zero-unresolved **`B_drgrpo_s3`**, **`B_strict_gated_s3`**, same-H200 **`B_strict_gated_s2_h200`** (kills cross-GPU critique!), 2nd-seed **`A_bf16_s1`**, and non-regression **`B_drgrpo_s0`**.
2. **Approve one-time evaluation on the sealed `222`-task test split** once headline checkpoints are locked (mandatory for a clean ICML submission).
3. **Align paper framing & choose Scope A vs. Scope B before ICML deadline** (calibrated by independent `agy` SAC audit, `12-27-2026`):
   - **Framing tip:** Make **Exp 29 (Dr.GRPO vs. partial-credit hijacking)** and **Exp 26 (fixed-token update-amplification & environment selection)** co-equal pillars of *sparse-verification RLVR dynamics*, rather than anchoring the paper's identity solely to an unpublished companion paper's Eq. 7, and expand Related Work to ~0.4–0.5 pages (freeing space by moving `Exp 08` SFT Fig 3a, `Exp 16 toy`/`17`, `Exp 20` IRT, and `Exp 33` out of the main body).
   - **Scope A (Fast, `7.3/10`, `~75–85%` Accept, `12–20%` Spotlight):** Lock in 2-seed Exp 29C + 14-run Exp 26 + 222-task sealed test, cut L2/Exp 28 cleanly from main claims, and remove all `(active)`/`provisional` text.
   - **Scope B (Higher Ceiling, `8.2/10`, `~85–92%` Accept, `25–38%` Spotlight, `6–12%` Oral, `1–2%` Best Paper):** Also clear Exp 28's `15/24` Slurm OOMs on Sherlock and run 4B L2 GRPO with naturally decoupled $(\rho, H)$ cells.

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
| [`experiments/`](experiments/README.md) | Three experiments for Brando's two goals (D-007): 01 the shared baseline (running), 02 Varun's question (ρ–H-guided Lean environment design, phases 02A–02D), 03 Allen's coverage question; plus deferred ideas. Each has a design README, and 01 has a locked protocol, run script and agent prompt |
| [`src/rl4cv/`](src/rl4cv/__init__.py) | `experience` (ρ, H), `utility_model` (Eq. 7, LOSO, baselines), `forecast` (hash-frozen forecasts), `cells` (2×2 construction), `rewards` (reward channels), `screens` (contamination), `probe`, `veribench/` (experiment 103 prompt reuse, vLLM generation, scorer jobs, collection) |
| [`tests/`](tests/) | 33 tests, including an exact reproduction of the paper's frozen 14B forecast scores |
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
