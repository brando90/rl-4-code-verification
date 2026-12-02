# Ranked next experiments given the SNAP GPU bottleneck — 12-01-2026 (1 Dec 2026)

**Doc link:** https://github.com/brando90/rl-4-code-verification/blob/main/docs/qa_12-01-2026/next_experiments_12-01-2026.md

**As of:** 12-01-2026 (1 Dec 2026). **Harness and model (this planning analysis):** Antigravity CLI (`agy`), Gemini 4 Carbon (high effort), CPU-only analysis of committed `main` (`a27c62cd`), zero model calls.

**TLDR:** On 12-01-2026 all 24 GPUs across `skampere1` (8× A100-80GB), `skampere2` (8× H200), and `skampere3` (8× B200) are occupied, and Vals Valkyrie login is expired. While SNAP GPUs are full, `lethan3` and `emxia18` can clear the CPU/Lean blockers on `02B v2` and `07 Phase B` (`0 GPU-h`), and Sherlock Slurm (`gpu` partition, 1× H100 per job) can run the already smoke-verified **Experiment 08 v28 Gemma-3 SFT replicate (~25–30 H100-h)** or the **Experiment 20 v2 fp16 prompt-selection pilot (~12–17 GPU-h)** without touching SNAP. As SNAP GPUs free up, single- to four-GPU openings should go to **02B v2 (~18–42 GPU-h, once Lean references pass)** and — only if Brando wants a 4-vs-4 cohort — **Experiment 25 `A_s3` (~11–13 A100-h)**, while the first full 8-GPU exclusive node on `skampere3` or `skampere2` goes immediately to **R1 Experiment 08 v3 14B rungs (~32–56 B200/H200-h)**.

---

## 1. Summary ranking table (as of 12-01-2026)

Ranked Probability Score (RPS), cross-entropy (CE), and total variation distance (TVD) do not apply to prospective compute scheduling; every experiment row names its target metric, Lean-check basis, differential-testing (`DT` / `no DT`) tag, harness, model, GPU-hours, and `[p N/10]` priority.

| Rank | Priority | Experiment folder & run | Hardware slot needed | Est. GPU-hours | Ready to launch once GPUs free? | Primary metric, DT tag, harness & model |
|---:|---|---|---|---:|---|---|
| **0 (now)** | `[p 9/10]` | CPU/Lean unblocking + Exp 25 rollout-stall audit (`02B v2` refs, `07` `D_gold`, `25` logs) | **0 GPUs** (CPU + Lean 4.22.0 / Docker) | `0 GPU-h` | **Yes, today** | Lean 4.22.0 kernel axiom check (`no DT`) & `D_gold` controls (`DT`); deterministic CPU |
| **1** | `[p 9/10]` | `experiments/02_rho_h_guided_lean_env_design_eval_vbv1_3_metrics` — **02B v2 prospective 2×2 Lean `ρ–H` check** | 1–4 free GPUs (`skampere3` B200 → `skampere2` H200 → `skampere1` A100) | `18–42 GPU-h` | **Needs Lean ref proofs + 1-GPU mismatch probe + forecast freeze first** | Within-source Lean `kernel_binary` pass@1 (`no DT`); GRPO trainer + vLLM, `Qwen/Qwen3-1.7B-Base` |
| **2** | `[p 8/10]` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test` (`expt_v3`) — **R1 four 14B validation rungs** | **8× exclusive B200 (`skampere3`) or 8× exclusive H200 (`skampere2`)**; no A100 | `32–56 B200/H200-h` (`4–7 wall-h × 8`) | **Yes, immediately** once `admit_node == true` | `veribench@1.3` validation `kernel_binary` pass@1 & pass@8 (`no DT`); NeMo RL 0.4.0 TP=8 + vLLM, `Qwen3-14B-Base` |
| **3** | `[p 8/10]` | `experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test` (`expt_v28_llama32_family`) — **Gemma-3 1B & 4B full SFT replicate** | **Sherlock Slurm `1× H100 80 GB`** per array job (`>= 128 GB` host RAM for 4B) | `25–30 H100-h` | **Yes on Sherlock** after locking Gemma full-chain addendum & forecast | `veribench@1.3` D-013 validation `kernel_binary` pass@1 & pass@8 (`no DT`); PyTorch `train_v28.py` (`HostAdamW`) + vLLM 0.30, `gemma-3-1b-pt` & `gemma-3-4b-pt` |
| **4** | `[p 7/10]` | `experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013` — **Exp 20 v2 `fp16` smoke + 16-update strict pilot (`{A, C, S}`)** | 1 GPU per trajectory (Sherlock H100 or SNAP A100/H200) | `12–17 GPU-h` (`55–130 GPU-h` only if pilot passes) | **Yes** once `expt_v2/PROTOCOL.md` & forecast lock (`Phase 0` 539 items already frozen) | `veribench@1.3` D-013 validation `kernel_binary` strict pass@1 (`no DT`); TRL 1.16 `fp16` GRPO + vLLM, `Qwen3-1.7B` Lean SFT |
| **5** | `[p 6/10]` | `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013` — **Balancing strict seed `A_s3` (or 2.5 GPU-h `ckpt_u008` fork probe)** | 1 exclusive A100-80GB (`skampere1`) or H200 (`skampere2`) | `11–13 A100-h` (`2.5 A100-h` for fork probe) | **Needs Brando's yes** + dated sensitivity addendum | `veribench@1.3` D-013 validation `kernel_binary` strict pass@1 (`no DT`); `train_e25.py` `fp16` + vLLM, `Qwen3-1.7B` Lean SFT |
| **6** | `[p 5/10]` | `experiments/13_irt_scsc_factor_guided_vs_direct_pass1_rl_sft_qwen3_vbv1_d013` (`expt_v4`) & `experiments/03_rl_on_never_solved_lean_prompts_binary_vs_dense_reward_eval_vbv1` | `13 v4`: 1–2 idle SNAP GPUs; `03`: B200s after R2 | `13 v4`: `50–83 GPU-h`; `03`: `~90 B200-h` | `13 v4`: implemented, lower priority after Exp 25; `03`: blocked on R2 `02A` | Lean `kernel_binary` / factored reward (`no DT`), `Qwen3-4B` (`13 v4`) / `Qwen3-1.7B & 4B` (`03`) |

---

## 2. Detailed specifications: GPU-hours, protocol freezes, and failure modes

### Rank 0 (run now, `0 GPU-h`): CPU & Lean work while SNAP GPUs are 24/24 busy

1. **R2 Lean 4.22.0 reference-proof repair (`lethan3`, `0 GPU-h`):** Repair or replace the `16/24` `sorry`-bearing and `2/24` compile-failing (`verina_basic_9`, `verina_basic_49`) tasks in `experiments/02_rho_h_guided_lean_env_design_eval_vbv1_3_metrics`, verifying allowed kernel axioms (`{propext, Classical.choice, Quot.sound}`), non-vacuity, VeriBench `veribench@1.3` 5-gram decontamination, and dual-family top-tier review (Trigger Rule 43).
2. **Experiment 25 CPU rollout-collapse audit (`ub9sc`, `0 GPU-h`):** Before spending GPU-hours on `A_s3`, inspect the saved `rollouts.jsonl` and `state.json` on `skampere1` (`/lfs/skampere1/0/brando9/at3558/` and `/dfs/scratch1/brando9/at2925/`) across updates 7–24 of `B_s2` (3.82%) and `B_s3` (15.65%) versus `B_s0` (49.86%), `B_s1` (50.23%), and `A_s0..s2` to check whether mid-run `state_latest` resumes, reward-zero group starvation (`0.15` active-group share in updates 25–48 of `B_s3` vs `0.42–0.51` in `B_s0/s1`), or smooth partial-credit local optima caused the stall.
3. **R4 CPU/Docker `D_gold` adapters (`emxia18`, `0 GPU-h`):** Expand `experiments/07_scs4c_vs_pass1_swebench_across_models` real `D_gold` controls (`DT`) from `1/731` toward the `>= 658/731` Phase B gate while waiting on Brando's `valkyrie login` refresh.

---

### Rank 1 (`[p 9/10]`): Experiment 02B v2 — Prospective 2×2 Lean `ρ–H` forecast check (`experiments/02_rho_h_guided_lean_env_design_eval_vbv1_3_metrics/phase_b_prospective_2x2_forecast_check/expt_v2`)

- **Why ranked #1 for 1–4 GPU openings:** Directly tests the central thesis of the repository (`CLAUDE.md` — whether the pre-RL `ρ–H` environment-utility law predicts held-out Lean RL gain across environment designs) and needs only 1 GPU per `Qwen3-1.7B-Base` trajectory rather than an 8-GPU node.
- **Estimated GPU-hours:** **18–42 GPU-h total** (`~1–2 GPU-h` for the 1-GPU dtype log-probability mismatch + Lean-throughput baseline and pre-RL `G = 8` probes; `~16–28 B200/H200 GPU-h` or `~30–40 A100-80GB GPU-h` for `2 environments (full_file, theorem_completion) × 2 seeds × 64 optimizer updates` plus held-out evaluation).
- **What `PROTOCOL.md` / `production_config_11-27-2026.json` must freeze before launch:**
  1. Per-task Lean 4.22.0 (`ba2cbbf0...`) acceptance receipt for all 24 external tasks (allowed axioms only, non-vacuity pass, exact-hash and word-5-gram clean against `veribench@1.3`, dual-family reference sign-off per Trigger Rule 43).
  2. Verified `Qwen/Qwen3-1.7B-Base` @ `ea980cb0a6c2ae4b936e82123acc929f1cec04c1` weights SHA-256 (`6df85b39...`, no VeriBench SFT checkpoint).
  3. Concrete GRPO `training_entrypoint`, group size (`G = 8`), response/rollout token caps, learning rate, seed integers, truncated importance-sampling cap, and precision (`bf16` if measured in-loop mismatch `<= 1%`, else `fp16` with `fp32` master weights + static loss scaling per `docs/HEURISTICS.md` rules 1–2).
  4. Measured pre-RL `ρ` and `H` for both `full_file` and `theorem_completion`, plus a Lean-appropriate standardizer (`paper_frozen_14b_model` is OpenR1-Math and is explicitly rejected by `forecast_freeze_11-27-2026.py`).
  5. Prospective forecast JSON (predicted winning condition and pass@1 gain difference) frozen via `forecast_freeze_11-27-2026.py --commit-freeze` (`rl4cv.forecast.freeze_forecast`) before any RL update runs, and `validate_production_config_11-27-2026.py` exiting `0`.
- **What could make it fail:**
  - **Zero-signal cold start (`q_mixed = 0`):** Public `Qwen3-1.7B-Base` without a Lean SFT warm start had `0.000` `kernel_binary` mixed-group share on VeriBench V1 in Experiment 05; if both `full_file` and `theorem_completion` yield near-zero `kernel_binary` successes on VERINA, `ρ ≈ 0` in both conditions and neither trajectory learns.
  - **Rollout/trainer log-probability mismatch (`> 1%`)** if `bf16` is used without the `fp16` fallback measured in Experiments 21–24 (`6.1%` mismatch in `bf16` vs `0.11%` in `fp16`).
  - **Response-length cap collapse** (cf. the paper's 1.7B LH collapse to 86.8% cap hits) or Lean 4.22.0 scorer `/tmp` space exhaustion.

---

### Rank 2 (`[p 8/10]`): R1 — Experiment 08 v3 four Qwen3-14B-Base validation rungs (`experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v3`)

- **Why ranked #2 overall (and #1 the instant an 8-GPU node clears):** Zero scientific or code blockers remain (`r1_14b_oom_fix_launch_plan_11-27-2026.md`, D-114). Completing `v3_E_14b_f0p5`, `v3_E_14b_f1p0`, `v3_R_14b_f0p5`, and `v3_R_14b_f1p0` (`4,320` entries) finishes the `17,280`-entry 4-scale SFT continuation matrix (`1.7B, 4B, 8B, 14B`) and unlocks scoring of the frozen `expt_v3` 14B forecast.
- **Estimated GPU-hours:** **32–56 B200/H200 GPU-h** (`~4–7 wall-hours × 8 exclusive GPUs` on `skampere3` 8× B200 or `skampere2` 8× H200: NeMo RL 0.4.0 TP=8 training through steps `335 -> 667` for condition E and `334 -> 658` for condition R, plus `4 × 1,080` single-call vLLM validation generations at 12,288-token cap; CPU Lean scoring).
- **What `PROTOCOL.md` must freeze before launch:**
  - `expt_v3/PROTOCOL.md` (locked 10-15-2026) and `results/forecast_assessment_v3.json` are **already locked and stay untouched** (VeriBench task pin `c11b99ba`, frozen scorer `59059a20` `--skip-tc`, non-vacuity screen, `no DT`, test split unopened).
  - Pre-launch receipts required by `r1_14b_oom_fix_launch_plan_11-27-2026.md`: SHA-256 match of start weights `ckpt/14B/hf/step_658`, `inventory.json` and `admission.json` with `admit_node == true` (`free_mib >= 163840` on all 8 B200s or `>= 122880` on all 8 H200s, `used_mib == 0`, zero foreign compute PIDs), `/lfs/$(hostname -s)/0/$USER/rl4cv_e08_v3_r1_14b` free-disk check, `agent_sync_claim.txt`, `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, and byte-identical NeMo YAML (`bf16`, global batch 2, microbatch 1, 16,384 cap, TP=8, `activation_checkpointing: true`, `cpu_offload: false`, seed `20260830`).
- **What could make it fail:**
  - **Foreign process arriving mid-segment on a leased GPU** (the exact cause of the 10-17-2026 step-184 OOM when a 130.69 GiB foreign process landed on `skampere3`; because `checkpointing.save_period: 1000000`, a watchdog stop before step 335 loses the partial segment and restarts from `step_658`).
  - **Disk-full failure on `skampere3`:** `/lfs/skampere3/0` was 99% full (`870G` free of `84T`) on 11-29-2026 (`24cc68ec`), while four 14B exports + NeMo distributed checkpoints need ~200+ GB.
  - **Non-upper-bound activation spike on H200:** the 73.18 GiB/rank planning peak (`memory_estimate_is_upper_bound: false`) has ample margin on 180 GB B200 (~106 GiB margin) and ~67 GiB margin on 140 GB H200.

---

### Rank 3 (`[p 8/10]`): Cheaper non-SNAP evidence — Experiment 08 v28 Gemma-3 1B & 4B full SFT replicate on Sherlock (`experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family`)

- **Why ranked #3 (best immediate GPU run while `skampere1/2/3` are 24/24 busy):** Runs on **Sherlock Slurm (`gpu` partition, 1× H100 80 GB per job, `$0` API)**, completely bypassing the SNAP bottleneck! On 11-30-2026 (`3e7ae6fc`, `b9497d3a`, `gemma_smoke_results_11-30-2026.md`), both `gemma-3-1b-pt` (24.8 GiB peak) and `gemma-3-4b-pt` (47.97 GiB GPU peak, 107/128 GB host RSS with `HostAdamW` + chunked `lm_head` loss + processor-file export fix) passed worst-case 17,221-token training and vLLM 0.30 generation smokes. Extends the matched Lean SFT cross-family comparison from two families (Qwen3, Llama-3.2) to three (Gemma-3).
- **Estimated GPU-hours:** **25–30 H100 GPU-h** (`3 seeds × ~1.5 h` for `gemma-3-1b-pt` + `3 seeds × ~5 h` for `gemma-3-4b-pt` SDPA + `6 × ~1–1.5 h` vLLM validation generation on 135 tasks × 8 attempts = `6,480` entries; Lean 4.22.0 scoring runs on Sherlock `normal` CPU partition).
- **What `PROTOCOL.md` must freeze before launch:**
  1. Dated Gemma-3 full-chain lock addendum in `expt_v28_llama32_family/PROTOCOL.md` (without editing the locked Llama-3.2 sections) fixing: `unsloth/gemma-3-1b-pt` @ `34a98bf3eaecc08c699516f625eb5e56e4c5d99d` and `unsloth/gemma-3-4b-pt` @ `52aba93981c6ad7712b030eb6dd496ece1d279d6`, all `1,315` SFT training examples retained (settling the smoke note's 1,315 vs 1,313 question), `V28_ATTN=sdpa`, `HostAdamW` + `>= 128 GB` host RAM request for 4B, `preprocessor_config.json` & `processor_config.json` copy into 4B exports, `prepare_receipt.json` pinning `train_v28.py` SHA-256, `veribench@1.3` pins (`c11b99ba`, `59059a20` `--skip-tc`, D-109 logged scorer), seeds `20260830–20260832`, and Slurm mail flags (`--mail-type=END,FAIL` to `brando.science@gmail.com` per Trigger Rule 78).
  2. Prospective forecast frozen with `rl4cv.forecast.freeze_forecast` (1B and 4B validation pass@1 / pass@8 ranges, `4B − 1B > 0`, ordering relative to Qwen3 and Llama-3.2).
- **What could make it fail:**
  - **Host RAM OOM on 4B (`107 GB` of `128 GB` used in smoke)** if Slurm allocates `< 128 GB` system memory or Python multiprocessing duplicates buffers (request `160–192 GB` host RAM for 4B jobs to add headroom).
  - **1B floor effect (`< 0.5%` pass@1)** if `gemma-3-1b-pt` lacks sufficient Lean/code pretraining.
  - **Sherlock queue wait** behind existing `gpu` jobs (`54133409_[0-11]` was pending at the 11-29 check).

---

### Rank 4 (`[p 7/10]`): Cheaper high-evidence RL test — Experiment 20 v2 `fp16` prompt-selection pilot (`experiments/20_irt_ability_matched_prompt_selection_grpo_strict_vs_smooth_qwen3_1p7b_sft_vbv1_d013`)

- **Why ranked #4:** Phase 0a and Phase 0b are **already completed and committed** (`4,312` strict train-split rollouts scored, `G0 PASS` with `AUC = 0.9313 [0.9093, 0.9519]`, `539` item parameters frozen in `expt_v1/`). Experiment 20 only halted on 10-21-2026 because `bf16` failed the 1% log-probability mismatch gate (`2.62%`), a technical blocker now solved by the `fp16` recipe (`0.06%–0.14%` mismatch in Experiments 23–25). Given Experiment 25's negative result on smooth reward, a **strict-reward-only 16-update gated pilot (`{A uniform, C IRT-online, S pass-rate filter}`)** tests whether online difficulty/IRT prompt selection increases active GRPO groups (`>= 1.5×`) at minimal single-GPU cost on Sherlock or SNAP.
- **Estimated GPU-hours:** **12–17 GPU-h** for the gated stage (`~2 GPU-h` 2-update `fp16` smoke + `~10–15 GPU-h` for `3 conditions × 1 seed × 16 updates`). Only if the pilot gate passes: **~55–65 GPU-h** for a 4-condition strict-only main run (`{A, C, S, E} × 2 seeds × 48 updates` + validation evals) or **~110–130 GPU-h** for the full 6-condition `2×3` cross with smooth reward `{B, D}`.
- **What `expt_v2/PROTOCOL.md` must freeze before launch:**
  1. New `expt_v2/PROTOCOL.md` (preserving `expt_v1`'s failed-gate receipt intact) locking `fp16` generation + trainer precision (`fp32` master weights, static loss scale `16384`, truncated importance sampling cap `2.0`, 1% per-update mismatch abort), `partial_credit_fixedpath.py` if `{B, D}` are included, reuse of `expt_v1`'s frozen 539-item 2PL parameter file (verified SHA-256), `veribench@1.3` pins (`c11b99ba`, `59059a20` `--skip-tc`, D-109 logged scorer), and pilot stop gates (`A < 50%` active groups and `C >= 1.5× A` over 16 updates).
  2. Prospective forecast frozen with `rl4cv.forecast.freeze_forecast` for `C − A` and `C − S` on D-013 validation strict pass@1.
- **What could make it fail:**
  - **IRT adds nothing beyond scalar pass-rate filtering (`C ≈ S` or `C ≈ E`):** Experiment 19 already showed task-feature `AUC = 0.954` beat IRT `0.862` for predicting mixed groups; `C` may beat uniform `A` while tying `S`/`E` (`H3` null).
  - **Uniform `A` active-group share rises above `50%` mid-training** (as seen in Experiment 25 seeds where strict successes jumped from ~6/128 to ~55/128), tripping the pilot ceiling gate.
  - **Seed variance** if only 2 seeds per condition are run (Experiment 25 `A` seeds spanned `37.34%` to `61.06%`).

---

### Rank 5 (`[p 6/10]`): Experiment 25 balancing seed `A_s3` (`experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013`)

- **Why ranked #5 (optional sensitivity, behind 02B v2, R1, Gemma-3, and Exp 20 v2):** Experiment 25's pre-registered question (`H1: B − A >= +1.5 pp` with lower CI `> 0`) is already decisively negative at both 3A-vs-3B (`−16.25 pp [−19.17, −13.28]`) and 3A-vs-4B (`−21.00 pp [−24.29, −17.73]`). Adding `A_s3` (`--arm A --seed 3`) restores symmetry (`4A vs 4B`) and checks whether strict reward A ever stalls below 20% like `B_s2` (3.82%) and `B_s3` (15.65%). A **2.5 A100-h 12-update fork diagnostic** from `B_s3`'s `ckpt_u008` with two fresh sampler seeds is an even cheaper option if the goal is solely understanding why `B_s3` stalled after update 18.
- **Estimated GPU-hours:** **11–13 A100-80GB GPU-h** (`~9.5–11 h` for 48 GRPO updates + `~1.5 h` for `u016`/`u032` 8-sample and `u048` 32-sample vLLM evaluations; CPU Lean scoring). Requires Brando's explicit budget sign-off above the original `PROTOCOL.md` §7 75 A100-h training cap.
- **What an `A_s3` sensitivity addendum must freeze before launch:**
  1. Dated sensitivity addendum (do **not** edit locked `PROTOCOL.md`) fixing `--arm A --seed 3`, start checkpoint `step_658_float16` (`8c15ea5d...`), `fp16` (`fp32` master weights, loss scale `16384`, 1% mismatch gate), `/dfs/scratch1/brando9/` checkpoint path, `/lfs`-backed scorer temp directory (preventing `B_s3`'s `/tmp` `ENOSPC`), **exclusive single GPU** during evaluation so vLLM uses the locked `0.85` memory fraction (not `B_s3`'s `0.55` fallback), and `analyze_e25.py --seeds-a 0,1,2,3 --seeds-b 0,1,2,3` (seed `20261021`, 10,000 draws + exact 70-split 4-vs-4 permutation test).
  2. Frozen forecast (`rl4cv.forecast.freeze_forecast`) predicting `P(A_s3 < 20%)` and 4-vs-4 `B − A`.
- **What could make it fail (crucial combinatorial limit):**
  - **Even if `A_s3` reaches `100%`, a 4-vs-4 permutation test on run means CANNOT reach `p < 0.05`, one-sided or two-sided.** With `A_s3 = 100%` and the actual `B = {3.82, 15.65, 49.86, 50.23}` (mean `29.89%`, `B - A = -33.27` points), five of the 70 splits have a B-group mean at most `29.89%`: `{A_s0, A_s1, B_s2, B_s3}` (`27.77%`), `{A_s0, A_s2, B_s2, B_s3}` (`29.47%`), `{A_s0, B_s0, B_s2, B_s3}` (`26.67%`), `{A_s0, B_s1, B_s2, B_s3}` (`26.76%`) and the actual split (`29.89%`). That is a floor of `5/70 = 0.0714` one-sided and `10/70 = 0.1429` two-sided, and any lower `A_s3` only raises it (enumerated over all 70 splits for `A_s3` from `0` to `100`). Thus `A_s3` can restore design symmetry and estimate `A`'s stall rate, **not** produce `p < 0.05` on a 4-vs-4 run-mean permutation test.
  - Foreign-user GPU contention forcing mid-run `state_latest` resumes (breaking single-stream RNG continuity).

---

### Rank 6 (`[p 5/10]`): Defer until upstream or higher-leverage runs finish — Experiment 13 v4 (`expt_v4`) and R3 Experiment 03

- **`experiments/13_irt_scsc_factor_guided_vs_direct_pass1_rl_sft_qwen3_vbv1_d013/expt_v4` (`50–83 GPU-h`: `~5–8 GPU-h` `T1 + G0`, `~45–75 GPU-h` `PILOT30` across `{A strict, B factored, P start-density placebo}` on `Qwen3-4B`):** Protocol and Amendments `V4-A1..A4` (`admission_dispatch8.json`, SHA-256 `9209a408...`) are already frozen and CPU-verified. However, its scientific question (factored smooth reward vs strict reward) just received a negative 7-trajectory answer at 1.7B in Experiment 25; run `13 v4` (`T1 -> G0` first, ~6 GPU-h) only if testing whether 4B scale + start-density placebo `P` reverses the 1.7B finding. Failure modes: sustained-idle 60s lease refusals on busy SNAP GPUs (`120`-retry cap), 1% uncertified-token A4 abort, or repeating `v3`'s flat reward (`0.010 -> 0.008`, failing the `+0.02` gate).
- **`experiments/03_rl_on_never_solved_lean_prompts_binary_vs_dense_reward_eval_vbv1` (`~90 B200 GPU-h` across 18 trajectories):** Strictly blocked until R2 (`02A` warm start and 32-sample probes isolating `K = 0` bucket `Z`) finishes, `proof_fraction_feedback1` + multi-turn rollout support land in `src/rl4cv/rewards.py`, `PROTOCOL.md` and pre-RL `ρ_A(Z)=0, ρ_B(Z), ρ_C(Z)` forecasts freeze, and Valkyrie login is refreshed if endpoint `vb103_judge` FSC is scored. Failure modes: reward hacking under `proof_fraction` (stating fewer/trivial obligations, guarded by `FSC(B) >= FSC(A) - 0.05`) and context-cap blowup on turn-2 compiler diagnostics.

**TLDR-end:** [rl4cv: ranked next experiments 12-01-2026] Run `0 GPU-h` CPU/Lean prep (`02B v2` VERINA proof repairs, `25` stall log audit, `07` `D_gold` controls) and Sherlock H100 single-GPU runs (`08 v28` Gemma-3 SFT ~25–30 GPU-h; `20 v2` fp16 prompt-selection pilot ~12–17 GPU-h) now; when SNAP frees up, send 1–4 GPUs to `02B v2` (~18–42 GPU-h) and the first exclusive 8× B200/H200 node to `R1` 14B rungs (~32–56 GPU-h), noting that an `Exp 25` `A_s3` seed (~11–13 A100-h) balances seeds without being able to push 4-vs-4 run-mean permutation below `p = 0.0857`.
