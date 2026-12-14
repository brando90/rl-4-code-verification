# Experiment 26 protocol: single-scale Lean test of the ρ–H law (2×2 + uniform cells, GRPO, Qwen3-1.7B Lean SFT, VeriBench V1 D-013)

**Locked:** 12-13-2026 (Sun 13 Dec 2026), v2 after design QA (Cursor CLI + Gemini 4 Carbon high via agy, both GO-AFTER-FIXES, `qa/design_qa_12-13-2026.md`), before any probe, training run or outcome of this experiment exists. Changes after this point go in `AMENDMENTS.md`, dated, and are reported as deviations.

**Why this experiment.** The repo's primary hypothesis is L2 "form transfer" ([`docs/PLAN.md` line 53](../../docs/PLAN.md#L53)): "The Eq. 7 family, refit on Lean at small scales and frozen, predicts untouched larger-scale Lean curves". As of commit `41762d8a` (12-11-2026), zero Lean RL trajectories over distinct environment cells exist (02B is `0/4`), so L1, L2 and L3 are all untested in Lean. The full 02B design needs 4 scales up to 14B. On 12-13-2026 17:04–17:05 PST no SNAP node passed `admit_node` (skampere1: 8/8 A100s occupied; skampere2: 8/8 H200s occupied by other users; skampere3: only GPUs 5 and 7 have about 170 GiB free, shared with another user's small jobs). This experiment is the **scaled-down version that still tests the law in Lean**: one scale (1.7B), the paper's policy-relative 2×2 cells plus a uniform cell, matched generated-token budget, three seeds. It can test **L1 (existence)** and **L3 (coefficient transfer)** in Lean. It **cannot** confirm L2, which needs a fit at smaller scales and a frozen prediction at a larger one. That limit is stated in every verdict.

## 1. Fixed ingredients (reused, not re-designed)

- Start policy: Experiment 08 v1 `step_658` float16 (Qwen3-1.7B Lean SFT), the Experiment 25 start policy, SHA256 pin in `experiments/25_.../PROTOCOL.md`. Pre-RL validation reference: 53/1,080 = 4.91% strict pass@1 (Exp 25 update-0 gate). Gate: our pipeline must reproduce it within ±1.5 points before any training; the baseline subtracted in U is the **gate value measured in this pipeline** (same dtype and sampler), not 4.91%.
- Trainer: `train_e26.py`, a copy of Experiment 25 `expt_v1/code/train_e25.py` (which stays untouched), arm A (strict, Lean-checked `kernel_binary` reward), Exp 25 hyperparameters unchanged except: (i) the prompt set (removes the 539-task assertion), (ii) a cumulative generated-token budget stop that trims the final update so every run stops within ±5% of C/2 and C, and (iii) vLLM memory utilization 0.70 on the shared GPUs. Overlong/capped responses are treated identically in `rl4cv.experience` (admission) and the trainer loss.
- Lean: 4.22.0 VeriBench scorer, `veribench@1.3` D-013 split (train 539 / validation 135 / test 222). Test is never touched.
- Code for ρ, H, cells, Eq. 7 and forecast freezing: `src/rl4cv/experience.py`, `src/rl4cv/cells.py`, `src/rl4cv/utility_model.py` (`paper_frozen_14b_model`), `src/rl4cv/forecast.py` (`freeze_forecast`).

## 2. Environments (cells)

1. Probe: three independent G=8 probes of the start policy on all 539 D-013 train tasks, strict reward, **with Exp 25's training sampler** (temperature 0.6, top_p 0.95, top_k 20, max 12,288 new tokens), so that ρ/H describe the same rollouts GRPO will see.
2. Cells, primary rule: `rl4cv.cells.stage_a_bands` on probe 1, then `select_balanced_cells` pooled over probes 1–3 → HH, HL, LH, LL, disjoint, n_cell = the largest size all four cells can fill, minimum 24.
3. **Pre-declared fallback (used if the primary rule cannot fill four disjoint cells of ≥ 24, or crashes on its thresholds, as QA predicts is likely at `step_658`'s low mixedness):** median splits on the pooled 3-probe statistics: mixedness (share of the three G=8 groups that are mixed) × admission (share of non-capped responses; ties broken by mean generated length), giving four disjoint quadrants; then `stable_hash`-capped to a common n_cell ≥ 24 with mean starting success balanced as `select_balanced_cells` does. Which rule was used is recorded in the frozen forecast.
4. Stage D: the paper's fresh confirmation probe is **waived** (539 tasks give too few prompts for a fourth probe budget); instead, the cell ordering on probe 3 alone is reported as a confirmation check, and the result is not used to reselect.
5. UNI: n_cell prompts drawn by `stable_hash` uniformly from all 539 train tasks.
6. Every environment must have ρ > 0 (else `log ρ` is undefined); an environment with ρ = 0 is replaced by the next hash-ranked candidate set before freezing, recorded.
7. Per environment, record starting pass@1 and the share of prompts seen in Exp 08 SFT data.

## 3. Pre-RL measurement and frozen forecasts (before any training)

- ρ and H per environment via `rl4cv.experience`, measured **per probe stage at G = 8** (groups keyed by (stage, task id), never merged into G = 24) and averaged over the three stages, with bootstrap SE over prompts.
- Frozen with `freeze_forecast` into `forecasts/`, committed and pushed to main before the first training job: (a) Û from `paper_frozen_14b_model()` at the matched budget, with the budget passed in the units that model expects (verified against `utility_model.py` and its tests); (b) rule picks: highest H, highest ρ, fixed HL, highest mixedness; (c) the full ranking of the five environments under (a); (d) which cell rule (§2.2 or §2.3) was used; (e) C.

## 4. Training and evaluation

- Budget: matched generated-action-token budget C per run = 32 × (Exp 25 groups per update × G) × median probe response length, fixed in the forecast file. Checkpoints and evaluation at C/2 and C.
- Seeds: 0, 1, 2 per environment → 15 runs, queued **seed-major** (all five environments at seed 0, then seed 1, then seed 2) on two lanes, so a hard stop leaves balanced waves.
- Held-out outcome: strict Lean-checked `kernel_binary` pass@1 on the 135 D-013 validation tasks × **16** samples at C/2 and C. U_e(C) = mean over seeds of pass@1(C) − gate pass@1. This replaces PLAN §5's ~1,000-task within-source panel (intentional single-scale deviation; the test split is never touched).

## 5. Pre-registered analysis and verdict rules

Resampling unit for every CI: D-013 validation `group_id` clusters (from the split manifest), resampled **paired across all runs**, crossed with seeds resampled independently per environment; 10,000 resamples, fixed RNG seed.

- **L1 (existence), on the four 2×2 cells at C:** statistic = spread = max_e U_e − min_e U_e. Test = exact permutation test of seed-run labels across the 4 × K runs (K = completed seeds). **PASS** if p < 0.05. **FAIL** if p ≥ 0.05 and the spread point estimate is below 3.7 pp (the paper's smallest cell spread). Otherwise **INCONCLUSIVE**.
- **L3 (coefficient transfer):** pairwise rank accuracy of Û vs observed U, primary over all 10 pairs of the 5 environments, secondary over the 6 pairs of the 2×2 cells, with the CI above. **PASS** if > 50% and the CI excludes 50%. **FAIL** if the point estimate ≤ 50%. Else **INCONCLUSIVE**. Also reported: Pearson r, Spearman ρ and Kendall τ-b between Û and U; top-1 regret of Eq. 7 vs the §3(b) rules and a random pick (expected regret).
- **Verdict on the main hypothesis (L2 primary), one label:**
  - L1 FAIL → "NOT SUPPORTED at 1.7B: environment choice does not move held-out Lean utility enough to forecast."
  - L1 PASS and L3 PASS → "SUPPORTED at a single scale (L1, L3); L2 cross-scale transfer UNTESTED."
  - L1 PASS and L3 FAIL → "REFUTED for coefficient transfer at 1.7B; L2 UNTESTED."
  - anything else → "INCONCLUSIVE", with the numbers. "(PARTIAL)" is appended if fewer than 3 seed waves reached C; fewer than 2 complete waves → "INCONCLUSIVE (PARTIAL)" regardless.
- L2's 8B clause (PLAN line 53: "the 8B test is scored and reported whatever its outcome") cannot apply: no 8B run exists in this experiment.
- Every number is reported with n, seeds, CI, metric, Lean-checked basis, and harness.

## 6. Compute, safety and end condition

- Host: skampere3 GPUs 5 and 7 only (shared). vLLM memory utilization 0.70 (≤ about 125 GiB of 180 GiB), leaving room for the co-tenant. Watchdog: if a GPU has < 10 GiB free or we OOM, back off 15 min and retry. Never signal a foreign PID. No other skampere GPU is used unless a fresh `nvidia-smi` shows it idle (< 1 GiB, 0%) twice, 60 s apart, and the agent-sync claim is updated first.
- Storage: `/lfs/skampere3/0/brando9/rl4cv_exp26/` (no AFS home, no `/tmp` for checkpoints).
- Estimated cost: probe about 3 GPU-h; training 15 runs at C = 32 updates-equivalent ≈ 15 × 3–5 B200-h (shared); evaluation about 10 GPU-h. Wall time about 2–3.5 days.
- **End condition:** all 15 runs evaluated at C and the analysis written, **or** hard stop Thu 12-17-2026 23:59 PST, after which whatever exists is analyzed as-is and labeled per §5.
- No paid API. QA only via Cursor CLI and Gemini via `agy` (carbon, high) under included usage.
