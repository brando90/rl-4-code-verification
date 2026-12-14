# Experiment 26 results: single-scale Lean test of the ρ–H law

**Status (12-13-2026, Sun 13 Dec 2026, PST): DESIGN LOCKED; GPU PIPELINE BEING LAUNCHED. No Exp 26 outcome exists yet.** This file is filled in by `scripts/finalize.sh` once the runs finish (end condition: all 10 runs evaluated, or hard stop Thu 12-17-2026 23:59 PST). Live state is in `STATUS.md`.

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
