# Experiment 25 — status of `job-1ca3e7a2` (arm B seed 3) on 11-29-2026

**Doc link:** https://github.com/brando90/rl-4-code-verification/blob/main/experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/job_1ca3e7a2_status_11-29-2026.md

**TLDR:** `job-1ca3e7a2` is **stopped**, not running, and it did **not** write `RUN_DONE`. It is the AT-3558 fourth seed of arm B (`train_e25.py --arm B --seed 3`, log `B_s3`) on skampere1 GPU 3. The 12-hour wrapper exited **124** at 22:49 America/Los_Angeles on 11-25-2026. The only durable checkpoint is `ckpt_u008`. The log later records updates 9–12, but `state.json` still says `update=8` and `ckpt_u016`–`ckpt_u048` are empty. No evaluations ran. A fourth B seed was **not** launched or resumed. Experiment 25 remains final at three seeds per arm unless Brando asks otherwise.

Checked 11-29-2026 20:59 America/Los_Angeles on skampere1. No live `train_e25` / `full_run6.sh` / `job-1ca3e7a2` process. Nothing was killed.

## Receipt

| Field | Value |
|---|---|
| Host path | `/lfs/skampere1/0/brando9/at3558/` and checkpoints `/lfs/skampere1/0/brando9/at3558_ckpt/B_s3/` |
| Command | `bash /lfs/skampere1/0/brando9/at3558/full_run6.sh` |
| PID | 1280593 (dead) |
| Started | 2026-11-25 10:49:51 America/Los_Angeles (`started=1795632591`) |
| Exit | **124** written 11-25 22:49 (the 12-hour `timeout` wrapper) |
| `RUN_DONE` / `ABORT.json` | absent |
| Durable checkpoint | only `ckpt_u008/DONE` at 11-25 20:23:35 America/Los_Angeles (file body `2026-11-26T04:23:35Z`) |
| `state.json` | `arm=B`, `seed=3`, `update=8`, `generated_rollouts=1024`, `gpu_seconds=26298.02`, `model_dir=.../ckpt_u008/model` (mtime 11-25 20:23:35) |
| Evals | none (`evals/` has only an empty `locks/`; no `summary_eval_*.json`) |

## What the log shows (`full/B_s3.log`, 586 lines, last write 11-25 22:47:53 America/Los_Angeles)

1. First start completed updates 1–2, then died with `CUDA Error: out of memory` in vLLM `wake_up(tags=["kv_cache"])`.
2. `B_s3.attempts` lists tries 1–11 from 10:49 through 13:02, all with `resume=''`. Tries 2–11 failed at startup: free memory on `cuda:0` was 20.31–26.8 GiB, below the 0.35 utilization request (27.74 GiB), because other processes were on the GPU.
3. A later successful start in the same 12-hour job logged updates 1–12 (second-pass update 8 at log line 801, then 9–12 at lines 806–809). Update 12: 6 active groups, 22 strict successes, 225,926 generated tokens, 2,464 s. The durable store was not advanced past `ckpt_u008` / `state.json` update 8. The job then hit the 12-hour cap.

The 11-25 19:54 inventory that saw "last completed update 6" was mid-run; the job continued after that check.

## Decision

Do not start another B seed and do not rerun `full_run6.sh` without Brando's yes. The three-seed experiment-25 result (B minus A −16.25 points) stands. If a fourth seed is wanted later, this job is an incomplete resume candidate from `ckpt_u008` / `state_latest`, not a finished seed.

**TLDR-end:** [rl4cv: Exp 25 job-1ca3e7a2] Stopped with timeout exit 124; only update-8 checkpoint; no RUN_DONE and no evals; no fourth seed launched.
