# Experiment 26 results: single-scale Lean test of the ρ–H law

**Status (12-27-2026, Sun 27 Dec 2026, ~19:00 PST): FINAL after mega-QA. Verdict: INCONCLUSIVE (PARTIAL), post-probe amended (A12); HH_s0 missing (A16); L2 UNTESTED.** The 12-13-2026 design-locked text below is kept as the historical record; the outcome is in "Final outcome" at the end.

## Main hypothesis, as the repo states it

[`docs/PLAN.md` line 53](../../docs/PLAN.md#L53), level L2, marked "(primary)": *"The Eq. 7 family, refit on Lean at small scales and frozen, predicts untouched larger-scale Lean curves"*. Pass criterion, same line: at the frozen 14B test, RMSE below the budget/scale-only baseline, pairwise rank accuracy ≥ 70% (paper 77.8%), and regret ≤ the fixed-label rule; "the 8B test is scored and reported whatever its outcome". The project-level framing is [`README.md` line 5](../../README.md#L5) and lines 13–17: does the ρ–H environment-utility law generalize from math RL to Lean 4 code verification? L1 (existence) and L3 (coefficient transfer) are [`docs/PLAN.md` lines 52 and 54](../../docs/PLAN.md#L52).

## Verdict before Exp 26 (from existing results only)

**INCONCLUSIVE: untested in Lean (n = 0 Lean environment-cell RL trajectories).** 02B, the designed test, is `0/4` trajectories (`docs/NEXT_STEPS_12-01-2026.md`, R2). The evidence that exists comes from adjacent domains, and it is weak:

| Evidence | Domain | Number(s) | Seeds / n | Bearing |
|---|---|---|---|---|
| Paper reproduction (`tests/test_utility_model.py`) | Math (OpenR1), paper's own data | RMSE 2.291, rank accuracy 14/18 = 77.8%, regret 0.287 pp | paper's 2-seed means | Implementation is correct; no new evidence |
| Exp 16 (10-18-2026) | Math, paper's 14B panel | Eq. 7 and highest-H both pick HL, regret 0.287 pp; highest-ρ picks HH, regret 4.423 pp | paper data | Same data as the paper, not a sealed forecast |
| Exp 17 (corrected 10-18-2026) | Lean SFT ladder (Exp 08), curve fit | Budget+scale curve RMSE 1.372 pp vs 3.468 copy-halfway; **adding ρ–H terms worsens it to 1.790** | 1 ladder | Against ρ–H adding value (not RL environment choice) |
| Exp 18c (11-25-2026) | Reasoning Gym, Qwen3-1.7B GRPO, 16 envs, token-matched | Spearman +0.482, 95% CI [−0.04, +0.80]; top-1 regret 0.209 vs 0.197 random | 3 seeds × 16 envs = 48 runs | Better than chance but not significant; no selection skill |
| Exp 16 toy, Night 2 (GINC HMM) | Synthetic | TIE: 224/384 positive (58.33%); law-selected gain +0.0375 pp [−0.35, +0.45], p = 0.50 | 384 cells | Null |
| Exp 16 toy, Night 3 (known MDP, 6 scales) | Synthetic | NO ADVANTAGE: ρ–H law regret 10.78 [9.53, 12.28] vs uniform random 4.42 [4.21, 4.93] | 5,940 rows | Against |
| Exp 16 toy, Nights 4–5 (fresh starts) | Synthetic | POSITIVE only for law+α: regret 1.08 [0.55, 1.82] vs random 2.22 (N4); 0.96 [0.56, 1.73] vs 2.23 (N5); **Eq. 7 alone ranks utility at Spearman −0.10 (N4) and −0.21 (N5)** | 576 cells each | Against Eq. 7 as is; for an added alignment term |
| Exp 25b (10-30-2026) | Toy, checkpoint reuse | Rolling ρ/H form not supported; Lean pilot (Stage 2b) not run | 492 runs | Neutral to negative |
| Exp 25 (reward channels, not env cells) | Lean, Qwen3-1.7B SFT GRPO | Strict A s0/s1/s2 = 37.34/54.26/61.06%; smooth B s0/s1/s2/s3 = 49.86/50.23/3.82/15.65%; 3v3 B−A = −16.25 pp [−19.17, −13.28] (task bootstrap), permutation p = 0.50; 3A vs 4B −21.00 pp [−24.29, −17.73] (task bootstrap, conditional on the trained models), exact permutation p = 0.286 | 3 + 4 seeds | Shows Lean GRPO at 1.7B has large signal (2-seed pooled gains over update 0 at update 48: A +41.54, B +45.79 pp) and big seed variance (A 37–61%), which drives Exp 26's 3 seeds. Not a ρ–H test |

## Choice of experiment and why

- **R1 (14B rungs) is not admissible.** Fresh inventory 12-13-2026 17:04–17:05 PST: skampere1 has 8/8 A100s busy (6–12 GiB free each); skampere2 has 8/8 H200s busy (users rschaef, truongvo, ericc27); skampere3 B200s are 0–4 and 6 busy, and 5 and 7 have about 170 GiB free but are shared (user yallouah, about 12.6 GiB each). `admit_node` needs 8 exclusive GPUs, so it fails. R1 is also not a test of the main hypothesis.
- **More Exp 25 seeds** would sharpen a reward-channel result, not the ρ–H law. Not chosen.
- **Full 02B (4 scales to 14B)** is the real L2 test, at roughly 100+ GPU-days with 8B/14B. Not feasible in 1–3 days on two shared GPUs.
- **Chosen: Exp 26 = 02B collapsed to one scale (1.7B), 5 environments × 3 seeds = 15 runs (seed-major), matched budget of 32 Exp-25-update equivalents**, reusing the Exp 25 trainer, start policy and Lean reward (all known to work) on VeriBench V1 D-013 train prompts, which already have working Lean rewards. It does not depend on the VERINA pool (02A), whose 24/24 reference-proof repair landed 12-11-2026 in `41762d8a`. It tests L1 and L3 in Lean for the first time. L2 stays untested, and the verdict says so.

## Commands, runs, QA log

Filled in at launch (`STATUS.md`) and at finalization. Pipeline: `scripts/driver.sh` in tmux `e26-driver` on skampere3, log `/lfs/skampere3/0/brando9/rl4cv_exp26/logs/driver.log`, run manifest `manifest_runs.jsonl`.

### QA log
- 12-13-2026 ~17:20–17:35 PST, design QA (reviewers: Cursor CLI `cursor-agent -p`, default model; Gemini 4 Carbon high via `agy -p`), prompt `qa/design_qa_prompt_12-13-2026.txt`, outputs `qa/design_qa_cursor_12-13-2026.md` and `qa/design_qa_gemini_12-13-2026.md`. **Both GO-AFTER-FIXES.** Consensus fixes applied before launch (PROTOCOL v2): probe sampler = Exp 25's (T 0.6), explicit Stage-D waiver and a reachable pre-declared cell fallback, 3 seeds seed-major, L1 as an exact permutation test with an INCONCLUSIVE branch, paired `group_id`-cluster bootstrap, ρ/H per stage at G = 8, gate-measured baseline, `train_e26.py` copy with budget stop and 0.70 VRAM, eval ×16, L3 on 10 and 6 pairs with r/ρ/τ, corrected Exp 16 toy and Exp 25 rows (numbers re-verified against the source files), and SDR privacy/coauthor caveats. Not adopted: folder-name `_start_13Dec2026` suffix (not this repo's convention).

## Final outcome (12-27-2026, after mega-QA)

**Verdict label (PROTOCOL §5): INCONCLUSIVE (PARTIAL)** at the primary budget C (BUDGET) and at C/2 (HALF). Labels that must travel with it: **post-probe amended (A12)**, **PARTIAL** (2 of 3 seed waves complete; HH_s0 missing), and **L2 UNTESTED**.

> Exp 26 verdict (Qwen3-1.7B Lean SFT `step_658`, Lean 4 GRPO, VeriBench V1 D-013 validation, 135 tasks; **post-probe amended (A12)**: the natural median-split LH and LL quadrants had ρ = 0 at 1.7B, so the cells are padded mixed-support sets, n_cell = 104; **PARTIAL**: 14/15 planned runs completed, HH_s0 aborted at update 26 by the inherited 1% log-prob mismatch gate (A16, post-hoc), no imputation; primary analysis on the complete seed waves 1 and 2, 10 runs): **INCONCLUSIVE (PARTIAL)** at BUDGET (C = 18.39M generated tokens) and at HALF (C/2). **L1 INCONCLUSIVE**: 2×2 cell spread (HH, HL, LH, LL; UNI excluded) 57.08 pp [49.15, 66.59] at C, exact permutation p = 20/105 = 0.1905; 42.38 pp [35.05, 51.12], p = 30/105 = 0.2857 at C/2. **L3 FAIL**: the frozen Eq. 7 forecast (paper 14B math coefficients) 10-pair rank accuracy 3/10 = 0.30 [0.10, 0.40] at C and 1/10 = 0.10 [0.00, 0.20] at C/2; Kendall τ-b −0.40 at C, −0.80 at C/2. The overall label is not "REFUTED for coefficient transfer" because that branch requires L1 PASS. Descriptively, the excluded seed-0 runs agree with seeds 1–2 on LH/HL/LL (59.81% / 1.11% / 3.10% at C) but show seed bistability on UNI (UNI_s0 5.65% vs 63.66% and 62.13%). The primary cross-scale form-transfer hypothesis **L2 remains UNTESTED** in Lean.

Source: `analysis/out/results_e26.json` (automatic finalize, 12-27-2026 15:13 PST, node commit `171e98be`, merged into main as `c88c1462`). I reran `analysis/analyze_e26.py` on the preserved eval rows (`evals/<env>_s<seed>_<HALF|BUDGET>/rows.jsonl`, 2,160 rows = 135 tasks × 16 samples each, 28 eval dirs) with the split manifest `group_id` clusters, and it reproduced `results_e26.json` exactly.

### Runs and seeds

14 of 15 runs reached C and were evaluated at C/2 and C. HH_s0 aborted at update 26 (mismatch gate share 0.0108 > 0.01; A16) and has no HALF or BUDGET eval. A complete seed wave is a seed present for all 5 environments, so **complete seeds = 1, 2**; seed 0 is incomplete (no HH_s0). UNI_s2 finished training 12-27 11:31 PST and was evaluated at HALF (12:53 PST) and BUDGET (13:53 PST).

| env | ρ (probe mean) | H (probe mean) | frozen Û (pp) |
|---|---|---|---|
| HH | 55.91 | 0.401 | −7.51 |
| HL | 0.74 | 0.016 | +4.60 |
| LH | 20.44 | 0.222 | −6.31 |
| LL | 0.18 | 0.006 | +10.70 |
| UNI | 9.99 | 0.135 | −4.71 |

Source: `forecasts/e26_forecast.json` (frozen before training, commit `34eb6d6f`). LL had ρ = 0 on probes 2 and 3; only its probe mean is positive (A12).

Strict pass@1 (%) per run, task-mean over 135 tasks (from `rows.jsonl`). Update-0 gate: 48/1,080 = 4.44%.

| env | HALF s0 | HALF s1 | HALF s2 | BUDGET s0 | BUDGET s1 | BUDGET s2 | BUDGET mean, seeds 1–2 | U at C, seeds 1–2 (pp) | frozen Û (pp) |
|---|---|---|---|---|---|---|---|---|---|
| HH | missing | 50.09 | 19.63 | missing | 60.28 | 34.81 | 47.55 | +43.10 | −7.51 |
| HL | 1.02 | 6.30 | 4.72 | 1.11 | 7.27 | 2.41 | 4.84 | +0.39 | +4.60 |
| LH | 16.62 | 44.86 | 49.35 | 59.81 | 58.80 | 63.75 | 61.27 | +56.83 | −6.31 |
| LL | 2.78 | 4.77 | 4.68 | 3.10 | 4.40 | 3.98 | 4.19 | −0.25 | +10.70 |
| UNI | 5.32 | 11.44 | 6.99 | 5.65 | 63.66 | 62.13 | 62.90 | +58.45 | −4.71 |

Seed 0 is shown for description only; it is not in the official analysis because HH_s0 is missing. Data note: in the official `LH_s0_HALF` rows, sample index 11 is unscored for all 135 tasks (`scored: false`, stored reward 0), so `rows.jsonl` gives 359/2,160 = 16.62%, while the eval summary counts only scored cells (359/2,025 = 17.73%). The 12-25 STATUS line `392/2,160 = 18.15%` was an off-host mercury2 preview. LH_s0 is seed 0, so none of these enters the official analysis. U = mean run pass@1 over complete seeds minus the gate. Note the gate used 1,080 cells (135 × 8), while each run eval used 2,160 (135 × 16); this shifts absolute U by a constant and changes no contrast.

HALF U, seeds 1–2 (pp): LH +42.66, HH +30.42, UNI +4.77, HL +1.06, LL +0.28.

Observed order at C: UNI > LH > HH > HL > LL. Frozen Eq. 7 order: LL > HL > UNI > LH > HH.

### L1, L3 and verdict

| quantity | BUDGET (C) | HALF (C/2) |
|---|---|---|
| complete seeds | 1, 2 | 1, 2 |
| tasks / clusters | 135 / 100 group_id | 135 / 100 group_id |
| L1 spread over the four 2×2 cells (pp) | 57.08 | 42.38 |
| L1 bootstrap 95% CI (pp) | [49.15, 66.59] | [35.05, 51.12] |
| L1 exact permutation p (4×2 runs, 105 partitions) | 20/105 = 0.1905 | 30/105 = 0.2857 |
| L1 label | INCONCLUSIVE | INCONCLUSIVE |
| L3 pairwise accuracy, 10 pairs | 3/10 = 0.30, CI [0.10, 0.40] | 1/10 = 0.10, CI [0.00, 0.20] |
| L3 pairwise accuracy, 6 pairs of the 2×2 | 1/6 = 0.17, CI [0.00, 0.33] | 1/6 = 0.17, CI [0.00, 0.33] |
| L3 label | FAIL | FAIL |
| Pearson / Spearman / Kendall τ-b | −0.91 / −0.60 / −0.40 | −0.75 / −0.90 / −0.80 |
| top-1 regret, Eq. 7 (picks LL) (pp) | 58.70 | 42.38 |
| top-1 regret, random pick expected (pp) | 26.75 | 26.82 |
| top-1 regret, fixed HL (pp) | 58.06 | 41.60 |
| top-1 regret, highest H / ρ / mixedness (pick HH) (pp) | 15.35 | 12.25 |
| verdict | INCONCLUSIVE (PARTIAL) | INCONCLUSIVE (PARTIAL) |

Reading notes (mega-QA):
- L1 is INCONCLUSIVE, not FAIL: p ≥ 0.05, but the spread (57.08 pp) is far above the 3.7 pp FAIL threshold. The bootstrap spread CI describes the size of the observed spread; it is not the L1 test.
- With K = 2 the smallest p this exact test can return is 3/105 = 0.0286 (3 partitions attain the largest possible spread, 58.82 pp at C), so L1 PASS was reachable with 2 seeds. The observed p = 0.1905 comes from these data: HH_s1 (60.28%) is close to LH, and HH_s2 (34.81%) sits in the middle.
- L3 FAIL is a component result. Do not describe it as "significantly below chance": the bootstrap CI resamples clusters and the 2 available seeds, so it does not cover seed-level failures such as UNI_s0 (5.65% at C). Lead with the rank statistics.
- L3 tests the paper's frozen 14B math coefficients on 1.7B Lean cells, so domain and scale change together.
- Missing not at random: HH_s0 was dropped for training instability (gate drift). If unstable HH runs tend to be poor, the 2-seed HH mean can be biased upward. No verdict changes.

### What this means for the main hypothesis (L2)

L2 (PLAN line 53, primary): the Eq. 7 family, refit on Lean at small scales and frozen, predicts untouched larger-scale Lean curves. Exp 26 is one scale, so it cannot test L2. What it does show at 1.7B: environment choice moves held-out Lean utility a lot (about 57 pp spread across the 2×2 cells at C), but with 2 complete seeds the pre-registered L1 test is INCONCLUSIVE; and the frozen math Eq. 7 forecast ranks the Lean environments poorly (3/10 pairs, negative rank correlation), with top-1 regret 58.70 pp vs 26.75 pp for a random pick. This is a caution for L2, not a test of it: a forecast that ranks environments badly at one scale gives no support to the cross-scale prediction, but L2 could still hold or fail on its own terms. L2 stays UNTESTED until the 2×2 is run at more scales with frozen cross-scale forecasts. Per Brando (12-20-2026), no further experiment is started now.

### Descriptive partial point: HH_s0

HH_s0 `ckpt_u024` held-out eval: 298/2,160 = 13.80%, descriptive only, not used by the official analysis. Token count: reconciled 6,001,082 generated tokens over updates 1–24 (32.6% of C). An earlier 8.443M (8,442,600) sum was wrong: it added lines 0–5 of the pre-A13 crashed attempt (~2.44M) to the post-A13 run. At 32.6% of C, HH_s0 never reached the C/2 checkpoint, so it cannot contribute at either budget point. The `ckpt_u024` eval was scored off-host on mercury2 (fp16, seed 91). The stale tuple `("HH_s0_u24", "HH", 8442600, 45.9)` in `scripts/analyze_m2_heldout.py` is the superseded side-analysis input; it is not used by `analyze_e26.py`.

### Compute and commands

- Host: skampere3, GPUs 5 and 7 (shared), tmux `e26-driver`; `markers/finalized` written 12-27-2026 15:13 PST; driver.log: `lanes finished`, `finalize start`, `finalize done` at 15:13 PST.
- Analysis: `python analysis/analyze_e26.py <exp_dir> /lfs/skampere3/0/brando9/rl4cv_exp26/evals <repo>/experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split/vbv1_split_manifest.csv`.
- Verification rerun (box, clean clone): same command on the preserved eval rows; output identical to `analysis/out/results_e26.json`.

### Deviations and amendments

- **A12** (12-20-2026, post-probe, before training and before any outcome; owner approved 16:20 PST): padded mixed-support cells, n_cell = 104, after the median-split LH/LL quadrants had ρ = 0. Results test Eq. 7 on constructed mixed-density cells, not the protocol's median-split quadrants. Label: "post-probe amended (A12)".
- **A13** (12-21-2026, during training): scoring job dirs tolerate a task repeated within an update (HH_s0 crash at update 7).
- **A14/A15** (12-22/23-2026, operational): `run_one.sh` output path fix and GPU guard changes.
- **A16** (12-27-2026 ~06:40 PST, post-hoc: after held-out results of 13 runs had been seen, before UNI_s2 finished): HH_s0 aborted by the inherited mismatch gate; keep the gate, finish without HH_s0, no imputation, verdict on seeds 1 and 2 labeled PARTIAL (QA consensus).

### QA log (results stage, 12-27-2026)

Round-robin: picker selected GitHub Copilot Student (`copilot-rr`, model gpt-6-luna); second pick with `--exclude github-copilot` selected Vals Claude (`claude -p --model opus`); a third reviewer, Gemini 4 Carbon high via `agy`, was added because the Copilot lane reported gpt-6-luna. Token tracker (as of 12-27 4:00 PM PT): Copilot Student 100% left, Vals Claude weekly 89% left, Gemini 5-hour 88% left; none near the 70%-used stop. Prompt: `qa/final_qa_prompt_12-27-2026.md`. Outputs: `qa/final_qa_copilot_12-27-2026.md`, `qa/final_qa_vals_claude_12-27-2026.md`, `qa/final_qa_gemini_12-27-2026.md`.

All three reviewers returned **APPROVE-WITH-FIXES**. All three found no arithmetic or rule error in `results_e26.json`, agreed that **INCONCLUSIVE (PARTIAL)** is the correct overall label (not "REFUTED for coefficient transfer", which needs L1 PASS), agreed L3 is a component FAIL, and agreed L2 stays UNTESTED.

Fixes applied:
- Report p as 20/105 = 0.1905 (Copilot). Done.
- State the A12 cell amendment (n_cell = 104) and the A12-mandated disclosure that the natural LH/LL quadrants had ρ = 0 (Copilot, Gemini). Done.
- List amendments and timing: A12 post-probe before training; A13 during training; A16 post-hoc after 13 runs' held-out results were seen (Claude). Done.
- Missing-not-at-random caveat for HH_s0 (Claude). Done.
- Name the forecast source: paper frozen 14B math coefficients (Claude). Done.
- Say the L1 spread is over the four 2×2 cells (Claude, Gemini). Done.
- Include HALF component statistics in the verdict wording (Claude, Gemini). Done.
- Do not call L3 "significantly below chance"; lead with rank statistics (Claude). Done.
- Replace the PRE-QA tag with the final QA record in the documents and Exp 27 macros (Claude, Gemini). Done. `results_e26.json` itself is left unchanged as the machine output.
- Minimum attainable p: Claude said PASS was reachable with K = 2. Checked: 3 of 105 partitions attain the largest possible spread, so the smallest attainable p is 3/105 = 0.0286. The prompt's "only in special cases" phrasing was dropped; RESULTS says PASS was reachable. Done.
- State 14/15 runs completed and 10 analyzed, and the seed-0 UNI bistability (Gemini). Done.
- Fill PUBLISHABILITY.md "Exp 26 outcome" (Gemini). Done.
- STATUS.md final entry, including the LH_s0_HALF reconciliation (Gemini). Done.
- Exp 27: document A12/A16, HALF results, baseline regrets, remove PRE-QA and placeholder banners, write the conclusion (Gemini). Done where it does not require new citations.

Not done, left as TODOs (need sources or author decisions): coauthor list, GRPO and VeriBench citations, further related work. Optional suggestions not adopted: mechanism paragraph on update amplification; secondary HH_s0 [0%, 100%] bounds are referenced from the 12-27 side analysis rather than repeated.

