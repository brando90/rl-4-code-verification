# Experiment 28 protocol: Qwen3-4B Lean `ρ–H` probe (Phase 0 of the L2 cross-scale transfer test)

**Locked:** 12-23-2026 (prior to any generation, scoring, or outcome observation). Changes after lock go in a dated `AMENDMENTS.md`.

## 1. Scientific question and why this unlocks ICML 2027

In Experiment 26 (Qwen3-1.7B Lean SFT, `4.44%` validation strict pass@1), only `93/539` (`17.3%`) VeriBench V1 D-013 training tasks produced mixed `G=8` groups across three probes, leaving the natural `LH` and `LL` fallback quadrants with `ρ = 0` (requiring post-probe amendment A12). Moreover, Experiment 26 tests only a single scale (`1.7B`), leaving the repository's primary hypothesis **L2 (cross-scale form transfer)** untested.

Experiment 28 Phase 0 probes the existing **Qwen3-4B-Base Lean SFT** checkpoint (`expt_v26/runs/4b_s20260830/hf`, `8.98%` validation pass@1, `22.96%` pass@8, Sherlock, `no DT`) on the identical 539 D-013 training tasks under the exact Experiment 26 rollout sampler (`G = 8 × 3` independent probes, `12,936` responses + `1,080` validation gate check). This directly answers:

1. **Zero-signal boundary across scale:** Does doubling capability from 1.7B (`4.44%`) to 4B (`8.98%`) lift the mixed-task share enough to fill all four natural 2×2 quadrants (`HH, HL, LH, LL`) with `ρ > 0` without A12 padding?
2. **Second-scale `(ρ, H)` coordinates:** Measures `(ρ, H)` and Eq. 7 frozen forecasts at `4B` so Phase B (4B GRPO) can run as a prospectively frozen L2 cross-scale test.

## 2. Fixed inputs and pins

- **Start policy:** `$SCRATCH/rl4cv_sherlock/expt_v26/runs/4b_s20260830/hf` (`Qwen/Qwen3-4B-Base` @ `906bfd4b4dc7f14ee4320094d8b41684abff8539`, Exp 08 v26 seed `20260830`, `step 658`, `data_sha256 885d4ae2...`).
- **Dataset and split pins:** `veribench@1.3` D-013 train split (`539` tasks, `$SCRATCH/rl4cv_sherlock/e20/phase0/train_pack`) for probes; validation split (`135` tasks, `$SCRATCH/rl4cv_sherlock/v4_validation/run/validation_pack`) for the update-0 reproduction gate only. **The 222-task test split is sealed and never touched.**
- **Sampler (identical to Exp 26 & Exp 25):** vLLM `0.30.0` (`vllm-openai_v0.30.0.sif`), `--thinking on`, `--stop-token '<|im_end|>'`, `--temperature 0.6`, `--top-p 0.95`, `--top-k 20`, `--max-tokens 12288`, `G = 8` samples per task.
  - Validation gate: `135 × 8 = 1,080` cells, seed `91` (must reproduce Exp 08 v26 `97/1,080 = 8.98%` within `±2.0 pp`).
  - Train probes: `3` independent probes on all `539` train tasks (`4,312` cells each, `12,936` total), seeds `2801, 2802, 2803`.
- **Scoring:** Frozen VeriBench scorer (`59059a20`, `--skip-tc`, Lean 4.22.0, Mathlib `79e94a09`, `kernel_binary` with non-vacuity screen, `no DT`) on Sherlock `normal` CPU partition (`8` parallel array tasks per probe).
- **Metrics & cell construction:** Computed via `src/rl4cv/experience.py` (`ρ, H` per probe stage at `G = 8`, averaged across 3 stages, never merged into `G = 24`) and `src/rl4cv/cells.py` (primary `stage_a_bands` + `select_balanced_cells`; fallback median split on mixedness × admission; report whether all 4 natural quadrants have `ρ > 0` without A12 padding).

## 3. Pre-registered prospective predictions (frozen before launch)

Frozen in `forecasts/e28_probe_forecast_12-23-2026.json` via `rl4cv.forecast.freeze_forecast`:

1. **Gate reproduction:** Validation strict pass@1 (no DT) within `8.98% ± 2.0 pp` (`[6.98%, 10.98%]`).
2. **Mixed-task expansion:** Mixed train tasks across 3 × G=8 probes increase from `93/539` (`17.3%`, Exp 26 at 1.7B) to `[135, 260] / 539` (`25%–48%`) at 4B.
3. **Natural 2×2 quadrant positivity:** At least `3/4` (target `4/4`) natural fallback median-split quadrants have mean `ρ > 0` without A12 padding (vs `2/4` at 1.7B).
4. **Uniform-pool shift:** Uniform-pool `ρ_4B > ρ_1.7B` (`> 9.99`) and `H_4B > H_1.7B` (`> 0.135`).

## 4. Compute, safety, and stopping

- **Resources:** Sherlock `sanmi` account (`$0` paid API spend). `4` GPU jobs (`1× H100_SXM5` or `L40S`, 6 h wall for probes, 3 h for gate; ~5–8 GPU-hours total) + `32` `normal` CPU scoring array tasks (`10 h` wall for 539-task train shards, `3 h` for validation gate) + `1` terminal `afterany` collector packaging `$SCRATCH/rl4cv_sherlock/expt_28_probe_results.tgz`.
- **Notifications:** `#SBATCH --mail-type=END,FAIL --mail-user=brando.science@gmail.com` on every job (Trigger Rule 78).
- **Stop condition:** All 4 generations + 32 scoring tasks + collector finish, after which `results.md` is populated and Phase B (4B GRPO) cells/forecast are frozen.
