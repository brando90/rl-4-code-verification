# Exp 26 live status

**Updated:** 12-13-2026 ~19:55 PST (Grok Bot executor). Times are PST.

- **Driver:** `scripts/driver.sh` in tmux `e26-driver` on skampere3, GPUs 5 and 7 only. Log: `/lfs/skampere3/0/brando9/rl4cv_exp26/logs/driver.log` (stdout in `driver.stdout`). Per-stage logs: `logs/gate.log`, `logs/probe{1,2,3}.log`, `runs/<ENV>_s<seed>/train.log`, `evals/<job>_{HALF,BUDGET}.log`. Stage events: `manifest_runs.jsonl`.
- **Stages:** port (DONE 19:30) → update-0 gate (expect 53/1,080 ± 1.5 pts) → 3 G=8 probes of 539 train tasks → cells + frozen forecast (committed before training) → 15 GRPO jobs, seed-major on 2 lanes → automatic `finalize.sh` (analysis, PRE-QA commit).
- **End condition:** all 15 jobs evaluated, or hard stop Thu 12-17-2026 23:59 PST (a watchdog kills only our trainer PIDs; partial results are analyzed and labeled).
- **Launch history (12-13):**
  - 18:02 first launch: port failed (nested rsync dest).
  - 18:09: port failed (tmux loses the Kerberos/AFS token after the ssh session ends). Fixed by running the port in a live ssh session and making the driver AFS-free.
  - 19:30: port done. Gate failed at 19:38: vLLM on B200 JIT-compiles FlashInfer kernels and the system nvcc 12.4 is too old. Fixed by setting CUDA_HOME to the venv's CUDA 13 toolkit.
  - Relaunched ~19:55.
- **Co-tenancy:** at 19:31, GPU 5 had another user's job (~80 GB, 99% util) and GPU 7 one (~13–37 GB). Stages start only when ≥ 140 GiB (generation) / 110 GiB (training) is free. Otherwise they wait in 10–15 minute steps.

## 2026-12-13 19:46:34 PST STOPPED

gate produced no summary (logs/gate.log)
