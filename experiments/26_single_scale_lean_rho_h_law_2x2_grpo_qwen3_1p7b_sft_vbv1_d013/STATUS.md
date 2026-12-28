# Exp 26 live status

**Updated:** 12-13-2026 20:15 PST (Grok Bot executor). Times are PST.

- **Driver:** `scripts/driver.sh` in tmux `e26-driver` on skampere3, GPUs 5 and 7 only. Log: `/lfs/skampere3/0/brando9/rl4cv_exp26/logs/driver.log` (stdout in `driver.stdout`). Per-stage logs: `logs/gate.log`, `logs/probe{1,2,3}.log`, `runs/<ENV>_s<seed>/train.log`, `evals/<job>_{HALF,BUDGET}.log`. Stage events: `manifest_runs.jsonl`.
- **Stages:** port (DONE 19:30) → update-0 gate (expect 53/1,080 ± 1.5 pts) → 3 G=8 probes of 539 train tasks → cells + frozen forecast (committed before training) → 15 GRPO jobs, seed-major on 2 lanes → automatic `finalize.sh` (analysis, PRE-QA commit).
- **End condition:** all 15 jobs evaluated, or hard stop Thu 12-17-2026 23:59 PST (a watchdog kills only our trainer PIDs; partial results are analyzed and labeled).
- **Launch history (12-13):**
  - 18:02 first launch: port failed (nested rsync dest).
  - 18:09: port failed (tmux loses the Kerberos/AFS token after the ssh session ends). Fixed by running the port in a live ssh session and making the driver AFS-free.
  - 19:30: port done. Gate failed at 19:38: vLLM on B200 JIT-compiles FlashInfer kernels and the system nvcc 12.4 is too old. The venv's CUDA 13 nvcc then failed on a header mismatch. Fixed with the system CUDA 12.8 toolkit (`CUDA_HOME=/usr/local/cuda-12.8`).
  - 20:06: relaunched (driver pid 1708019) with a 130 GiB generation threshold (vLLM at 0.70 needs about 128 GiB). Gate generation running on GPU 5.
  - 20:08–20:12: smoke test of `train_e26.py` on GPU 7 (16 tasks, 1 update, 2 groups, 512 tokens, no save): PASS. Generation, Lean scoring and the Exp 20 mismatch gate (0.002 ≤ 0.01) all work on B200. 0 trained sequences, as expected with no mixed groups at 512 tokens. Log: `logs/smoke_train.log`.
- **Co-tenancy:** at 19:31, GPU 5 had another user's job (~80 GB, 99% util) and GPU 7 one (~13–37 GB). Stages start only when ≥ 140 GiB (generation) / 110 GiB (training) is free. Otherwise they wait in 10–15 minute steps.

## 2026-12-13 19:46:34 PST STOPPED

gate produced no summary (logs/gate.log)

## Expected timeline (estimates, PST; co-tenant GPU use can delay any stage)

- Gate done about 21:00–21:30 12-13. Probes (3 × 4,312 generations + Lean scoring) done about 01:00–03:00 12-14. Then the frozen forecast commit, then the first GRPO jobs.
- 15 jobs at C = 32 Exp-25-update equivalents: about 3–4.5 B200-h each plus about 40 min of evaluation, 2 lanes → about 30–40 h.
- Expected finish about 12-15 10:00–18:00 PST, well before the 12-17 23:59 hard stop. `finalize.sh` runs automatically when the lanes finish.

## 2026-12-13 20:39:29 PST STOPPED

gate not reproduced: 0/1080 (expected 53/1080 +- 1.5 pts)

## 2026-12-13 22:36 PST gate re-score (scorer fix A9)

Gate stop at 20:39 PST (0/1,080) was a broken lake wrapper path from the skampere1 port (see AMENDMENTS A9). Wrappers fixed; the driver was relaunched at 22:36 PST to re-score the same 1,080 gate completions, then continue to probes.

## 2026-12-13 23:27 PST gate PASSED after scorer fix

Re-scored update-0 gate (same 1,080 completions, seed 91): **48/1,080 = 4.44% strict pass@1**, inside the pre-registered 37-69 band (reference 53/1,080; Exp 25 fresh fp16 replay 46/1,080). Gate passed at 2026-12-13 23:22 PST; driver moved on to the three G=8 probes on the 539 train tasks.

## 2026-12-13 23:37 PST probes running

Probe 1 (GPU 5) and probe 2 (GPU 7) are generating G=8 rollouts on the 539 train tasks (384/4,312 rows each at 23:36 PST, about 2.5 h per probe); probe 3 follows on the first free lane. Next: cells + frozen forecast (committed before training), then 15 GRPO jobs. Estimate: probes done about 03:00-05:00 PST 12-14; training starts after; end condition unchanged (all 15 evaluated or hard stop Thu 12-17 23:59 PST). Exp 27 paper hooks are in finalize.sh.

## 2026-12-14 09:55 PST: BLOCKED, skampere3 unreachable (infrastructure outage, not an experiment failure)

**State at last contact (12-13 23:36 PST):** gate passed 48/1,080; probes 1 and 2 generating on GPUs 5 and 7 (384/4,312 rows each); no frozen forecast and no training run exist yet. The last commit is `032f5ace` (23:37). Nothing after that is on git, so probe progress since 23:36 is unknown. No training reward-signal check has been possible: the scorer-bug risk (0 mixed groups) is still open.

**Findings 12-14 09:37-09:55 PST (from the Mac via whale, Kerberos ticket valid, delegation on):**
- skampere3 (172.24.75.251): ping 100% loss from whale, TCP port 22 closed. It was already down at the 09:05 watch run.
- skampere1, skampere2, mercury1, mercury2: sshd banner and GSSAPI auth succeed, then the session never produces output (150 s test, `true` hangs). Existing mux masters on the Mac are stale for the same reason. The shared `snap_reconnect` cooldown (4 failures, about 18 min left) was respected and not bypassed.
- ampere*, blackwell1, turing*, hyperturing*, rambo: `pam_slurm_adopt` denies login without a Slurm job; whale has no `sinfo/sbatch`. ilc has no GPU. These are not usable for this job.
- Whale itself and AFS are healthy. `/lfs/skampere3` and `/lfs/skampere1` are node-local disks (not visible from whale; no `/dfs/scratch*/brando9`), so the venv port, step_658 copy, gate `raw.jsonl` (1,080 completions) and partial probes are only on those nodes.
- The Mac has no GPU and about 7 GiB free disk, so it cannot run Exp 26 (vLLM 1.7B, 12k-token rollouts, 15 GRPO runs). No Sherlock, FarmShare, Cursor cloud or paid credits were used or will be.

**No relaunch was possible.** A relaunch needs a login on a GPU node that has the venv and checkpoint (or skampere1 to port them from). Both are blocked right now.

**Recovery plan when a node answers (idempotent driver):**
1. `ssh skampere3`, then `ls /lfs/skampere3/0/brando9/rl4cv_exp26/markers` (`port.done`, `gate.done` should exist) and `wc -l probes/p*/raw.jsonl`.
2. If skampere3 rebooted, tmux `e26-driver` is gone. Check `nvidia-smi` for co-tenant jobs first, then `tmux new -d -s e26-driver "bash <exp>/scripts/driver.sh >> $W/logs/driver.log 2>&1"`. The gate is skipped by its marker. Probe generation resumes only if its script reuses `raw.jsonl`; otherwise it restarts (about 2.5 h per probe).
3. Right after the first GRPO job starts, check its log for nonzero trained sequences and mixed groups (the open scorer-fix risk).
4. If skampere3 is gone for good, fall back to skampere1 (needs `port.sh` from skampere1's `rl4cv_e25` tree) and claim it in agent-sync first.

**Watch routine paths are unchanged** (host skampere3, work dir `/lfs/skampere3/0/brando9/rl4cv_exp26`, tmux `e26-driver`, log `logs/driver.log`). No new host was used. The routine should report "node down" and not "run failed".

## 2026-12-14 16:12 PST: RESUMED on skampere3 after the reboot (15:51 PST)

skampere3 is back. State found: markers `port.done`, `gate.done`; probes 1 and 2 scored (rows.jsonl present); probe 3 generated (4,312 raw rows) but unscored; `runs/` empty. tmux `e26-driver` was recreated at 16:11 (pid 1051406, `scripts/driver.sh`, log `logs/driver.log`); `job_watcher` untouched. Probe 3 is re-scoring from its raw rows (CPU Lean checking, no new generation); next stages are cells + frozen forecast (committed before training), then 15 GRPO jobs on lanes GPU 5 and GPU 7 (GPUs 0, 1, 3, 6 are held by other users; GPUs 5 and 7 have >130 GiB free, GPU 5 shares with a co-tenant). First attempt at 16:09 stopped at the push preflight because my gh-api commits had put origin ahead of this clone; fixed by resetting the clone to origin/main (manifest and gate summary kept). Same host, same work dir, same paths for the watch routine.

## 2026-12-14 19:24:21 PST STOPPED

cells/forecast failed

## HALTED 12-14-2026 20:30 PST — owner decision needed (see AMENDMENTS A11)
Driver stopped at 19:24 (`rho = 0 for LH`). Diagnosis: only 93/539 train tasks are ever mixed; the LH and LL median-split quadrants contain none, so rho = 0 there, and PROTOCOL 2.6's "next hash-ranked candidate set" cannot fix it (undefined, and any in-quadrant replacement is still zero). Mega-QA (agy/Gemini + codex): not fully determined; every fix is a design change; stop and ask. Nothing frozen, no runs, no GPU use. tmux e26-driver stays down. Options: (f) padded mixed-support cells, donor swap, mixed-only cells, drop LH/LL, rho floor, re-probe, or close INCONCLUSIVE; see A11.

## RESUMED 12-20-2026 ~16:30 PST — post-probe amendment A12 (owner approved 16:20 PST)
A12 padded mixed-support cells implemented in `cells_forecast.py` (dry run: all 5 envs mean rho > 0, 104 prompts each). Hard stop extended to 12-31-2026 23:59 PST. Next: freeze forecast via driver, launch tmux e26-driver. GPUs 5 and 7 are occupied by other users' jobs (~48-50 GiB free each); training needs 110 GiB free, so lanes will wait in gpu_guard until memory frees. Results are "post-probe amended (A12)".

## 12-20-2026 16:26 PST — forecast frozen, driver waiting for GPU memory
tmux e26-driver started 16:23:33 PST. Forecast frozen and pushed: commit 34eb6d6f (`forecasts/e26_forecast.json`, sha256 0611a3c4..., cell rule A12_padded_mixed_support_post_probe, C = 18,391,040 tokens). Lanes claimed HH_s0 (GPU 5) and HL_s0 (GPU 7) and are in gpu_guard: GPUs 5 and 7 have ~47-49 GiB free (other users' jobs), training needs 110 GiB free. No GRPO step has run yet, so no reward check is available. Watchdog hard stop 12-31-2026 23:59 PST.

## 12-21-2026 ~02:40 PST — HH_s0 crash at update 7 fixed (A13)
Cause: a task repeated inside update 7 (prompt permutation wraps after 96 of 104 prompts), which collides in the one-trial-per-task scoring job dir. Fixed in train_e26.py and make_train_e26.py (A13). HH_s0 has no checkpoint (state saved every 8 updates), so its retry restarts from update 0. No driver restart needed: the next job launch reads the patched train_e26.py.

## 12-22-2026 ~10:40 CST — A14 run_one.sh path fix prepared and pushed, NOT deployed
`run_one.sh` now reads trainer outputs from `runs/<job>/A_s<seed>/` (A14), with the QA fixes. Blocked from skampere3: Mac cannot reach the Kerberos KDCs and the SNAP reconnect cooldown is active. Still to do on skampere3: inspect runs/LL_s0, LH_s0, UNI_s0 and the OOM logs; deploy run_one.sh by copy-then-mv; check stale claims; restart e26-driver if needed; confirm LL_s0 goes straight to eval.

## 12-23-2026 ~00:50 CST — A14 + A15 deployed on skampere3; driver unblocked & restarted
- Live audit confirmed `LL_s0` 100% trained (`u18`, `19.29M` tokens, `HALF=ckpt_u009`, `BUDGET=ckpt_u018`, `GATE pass=true`), `LH_s0` 79% trained (`state_latest` `u40`, `14.23M` tokens, `HALF=ckpt_u016`), and `HH_s1` 43% trained (`state_latest` `u40`, `7.49M` tokens).
- Diagnosed 26-h `gpu_guard` deadlock (`rschaef` holds `75.9 GiB` on GPU 5 → max `104.3 GiB` free < `110 GiB` guard) and co-tenant `cumem_allocator.cpp:163` wake-up OOMs. Applied A15 (`VLLM_UTIL=0.22`, `EVAL_UTIL=0.30`, `TRAIN_GUARD_GIB=75`, `EVAL_GUARD_GIB=75`, `GUARD_SLEEP=300`, `LL LH HH HL UNI` seed-major order, full-history forecast check, stale-claim startup cleanup), reaped 43 `PPID=1` orphaned `brando9` `lean` processes, moved `HH_s0/A_s0/jobs/u007*` aside per A13, synced `skampere3` repo to `origin/main`, and restarted `tmux e26-driver`.
- Still strictly GPUs 5 & 7 on `skampere3`; zero foreign PIDs touched; hard stop remains 12-31-2026 23:59 PST.

## 12-23-2026 06:32 PST — First held-out Exp 26 cell (`LL_s0`) 100% evaluated (`no DT`, `veribench@1.3`, post-probe amended A12)
- **`LL_s0_HALF` (`ckpt_u009`, `C/2`):** `60 / 2,160 = 2.78%` strict pass@1 (`0` unscored across all 16 samples × 135 val tasks; `16` pass@16 tasks; truncation `24.21%` vs `18.43%` at `gate_u0`). Paired 100-`group_id`-cluster bootstrap delta vs `gate_u0` (`48 / 1,080 = 4.44%`): **`-1.67 pp [-3.26, -0.18]`** (95% CI strictly below zero).
- **`LL_s0_BUDGET` (`ckpt_u018`, `C = 19.29M` tok):** `67 / 2,160 = 3.10%` strict pass@1 (`0` unscored; `20` pass@16 tasks; truncation `24.26%`, `6,208.9` mean tok/cell). Paired 100-`group_id`-cluster bootstrap delta vs `gate_u0`: **`-1.34 pp [-2.81, +0.00]`**, missing frozen math Eq. 7's `#1` forecast (`+10.70 pp`) by **`-12.04 pp`**.
- Driver `e26-driver` remains alive on `skampere3` waiting on the `75 GiB` co-tenant memory guard on GPUs 5 & 7 before resuming `LH_s0` (`79.1%`, `u40`) and `HH_s1` (`43.2%`, `u40`). Full L1/L3 verdict still awaits all 5 cells across waves.

## 12-25-2026 — All 5 Exp 26 Environments Held-Out Evaluated (`10,800` Primary Cells, `0` Unscored, `no DT`, Post-Probe Amended A12)
- **Full report:** [RESULTS_5CELL_HELDOUT_12-25-2026.md](RESULTS_5CELL_HELDOUT_12-25-2026.md) (JSONs: [results/e26_5cell_analysis_12-25-2026.json](results/e26_5cell_analysis_12-25-2026.json), [results/e26_5cell_hidden_behavioral_12-25-2026.json](results/e26_5cell_hidden_behavioral_12-25-2026.json)).
- **`skampere3` newly completed full-budget cells (`100% C`, `2,160` cells each, `0` unscored):**
  - `HL_s0_HALF`: `22 / 2,160 = 1.02%` (`-3.43 pp [-5.51, -1.55]`, `p=0.0004`); **`HL_s0_BUDGET` (Eq. 7 `#2`, `+4.60 pp`):** **`24 / 2,160 = 1.11%`** (`-3.33 pp [-5.42, -1.46]`, `p=0.0007`, error `-7.93 pp`).
  - `UNI_s0_HALF`: `115 / 2,160 = 5.32%` (`+0.88 pp [-0.40, +2.21]`, `p=0.221`); **`UNI_s0_BUDGET` (Eq. 7 `#3`, `-4.71 pp`):** **`122 / 2,160 = 5.65%`** (`+1.20 pp [-0.45, +2.94]`, `p=0.198`).
- **`skampere1`/`mercury2` newly scored high-signal mid-budget cells (`2,160` cells each, `0` unscored, `fp16` seed 91):**
  - **`LH_s0_u40` (`77.4% C`, Eq. 7 `#4`, `-6.31 pp`):** **`1,114 / 2,160 = 51.57%`** (`+47.13 pp [+39.65, +54.27]`, `p=0.0001`, `97/135` pass@16, `100% >= 3` thm, `1,489/1,489` hidden tests = `44.81%` end-to-end).
  - **`HH_s1_u40` (`40.7% C`, Eq. 7 `#5`, `-7.51 pp`):** **`1,014 / 2,160 = 46.94%`** (`+42.50 pp [+35.26, +49.85]`, `p=0.0001`, `96/135` pass@16, `100% >= 3` thm, `1,178/1,178` hidden tests = `32.96%` end-to-end).
- **Wave-0 5-cell L1 & L3 verdicts:** L1 spread (`LH - HL`) = **`+50.46 pp [+42.23, +58.43]` (`p=0.0001`)**; L3 10-pair rank accuracy = **`2/10 (20%, τ=-0.60, ρ_s=-0.80)` for Frozen Math Eq. 7** vs. **`8/10 (80%, τ=+0.60, ρ_s=+0.80, r=+0.856)` for prospectively frozen $S_{\mathrm{MM}}(\rho_0{=}2)$**. Unseen hidden behavioral tests pass `2,977 / 2,977 (100.0%, 0 fail)` across all 5 cells (`+44.44 pp` L1 hidden spread).
- **Complete 5-cell matched-`~C/2` (`40.7%–50.0% C`) readout (`10,800` cells, `0` unscored):** `LH_s0_HALF_u16` (`50.0% C`) scored **`392 / 2,160 = 18.15%`** (`+13.70 pp [+9.28, +18.43]`, `p=0.0001`, `57/135` pass@16, `100% >=3` thm), yielding exact ordering **`HH (46.94%) > LH (18.15%) > UNI (5.32%) > LL (2.78%) > HL (1.02%)`** (`HH - LH = +28.80 pp [+22.81, +34.95], p=0.0001`; L1 `+45.93 pp [+37.82, +54.00], p=0.0001`; Frozen Math Eq. 7 **`1/10 (10%, τ=-0.80, ρ_s=-0.90)`** vs. Frozen $S_{\mathrm{MM}}$ **`9/10 (90%, τ=+0.80, ρ_s=+0.90, r=+0.970)`**).
- **Active continuation:** `tmux e26-driver` running cleanly on `skampere3` GPUs 5 & 7 (`LH_s0` reached `u48` at `80.5%` train strict, `gate = 0.0614%`; Wave-1 `LL_s1` completed `u1–2` with `0` active groups / `0/128` strict, replicating `LL_s0` starvation); 2nd-seed `HH_s0_u24` (`45.9% C`) and `B_strict_gated_s2_{u16,u24}` generating on `mercury2`.

## 12-27-2026 ~06:40 PST — HH_s0 gate abort; finish without HH_s0 (A16)
13 jobs done and evaluated; UNI_s2 training on GPU 5; HH_s0 aborted at update 26 by the mismatch gate (6 aborts, retries exhausted). Consensus: do not change the gate, finish without HH_s0, verdict on seeds 1 and 2 labeled (PARTIAL). See A16.

## 12-27-2026 — Full 13-Run Identical-B200 Analysis, A16 `[0%, 100%]` Bounds & Complete Hidden Audit
- **Full report:** [RESULTS_5CELL_HELDOUT_12-27-2026.md](RESULTS_5CELL_HELDOUT_12-27-2026.md) ([results/e26_5cell_analysis_12-27-2026.json](results/e26_5cell_analysis_12-27-2026.json), [results/e26_m2_hidden_behavioral_merged_12-27-2026.json](results/e26_m2_hidden_behavioral_merged_12-27-2026.json)).
- **13/14 identical-B200 `100% C` runs (`28,080` val cells, `0` unscored, `706` unique updates all `<= 0.1630%`):** `LH` `60.79%` (3s, SD `2.62 pp`) > `HH` `47.55%` (2s, SD `18.01 pp`) > `UNI` `34.65%` (2s, bistable `5.65%`/`63.66%`) > `LL` `3.83%` (3s, SD `0.66 pp`) > `HL` `3.60%` (3s, SD `3.25 pp`). L1 spread `+57.19 pp [+49.28, +64.82]`; all-13 ANOVA $F(4,8)=7.457$ (`p=0.0083`, perm `p_F=0.0099`, range perm `p=0.1847`, staying `p<=0.0313` / `p_F<=0.0389` across the entire `HH_s0` `[0%, 100%]` sensitivity range); Eq. 7 inverted `2/10` ($\tau=-0.60, r=-0.915$) vs. $H$/$S_{\mathrm{MM}}$ `8/10` ($\tau=+0.60$; `5/6` prospective). Reconciled `HH_s0_u24` token count = `6.0011M` (`32.6% C`). Formal A16 2-wave `4×2` exact range permutation (`105` partitions, floor `3/105=0.0286`) gives `p = 20/105 = 0.1905` (`p_F = 6/105 = 0.0571`), leaving formal L1 `INCONCLUSIVE (PARTIAL)` and L3 guaranteed `FAIL`.
- **Complete 15-checkpoint hidden behavioral audit:** `13,236 / 13,237` (`99.9924%`, `1` genuine fail on `HH_s1_BUDGET`) across `29,062` theorems (`0` trivial `: True`), lifting grand deduplicated repository totals to **`26,192 / 26,193` (`99.9962%`)** across **`26` conditions** and **`71,541` theorems** across **`25` post-RL checkpoints**. `UNI_s2` actively finishing on GPU 5 (`u29+`, `13.33M/18.39M` tok).

## Finalize 2026-12-27 15:13 PST (automatic, PRE-QA)

Analysis output: analysis/out/results_e26.json. Verdict strings below are machine output and are NOT final until the mega-QA in RESULTS.md is done.

- BUDGET: INCONCLUSIVE (PARTIAL)
- HALF: INCONCLUSIVE (PARTIAL)

## 12-27-2026 ~19:15 PST — FINAL: Exp 26 concluded after mega-QA

- Runs: 14/15 completed and evaluated at HALF and C. `UNI_s2` finished training 11:31 PST; `UNI_s2_HALF` 151/2,160 = 6.99%, `UNI_s2_BUDGET` 1,342/2,160 = 62.13%. HH_s0 aborted at update 26 by the mismatch gate (A16). Complete seed waves: seeds 1 and 2.
- Automatic finalize 15:13 PST (PRE-QA) wrote `analysis/out/results_e26.json` in node commit `171e98be`; its push failed on a rebase conflict with origin/main `5f4481ee`. The node outputs were preserved in `/lfs/skampere3/0/brando9/rl4cv_exp26/preserve_1227/`, and `171e98be` was merged into origin/main as `c88c1462`, keeping both STATUS histories. The node repo itself was not modified.
- Verification: `analyze_e26.py` rerun on the preserved eval rows reproduces `results_e26.json` exactly.
- **Final verdict (post-probe amended (A12), PARTIAL, HH_s0 missing): INCONCLUSIVE (PARTIAL)** at BUDGET and HALF. L1 INCONCLUSIVE (2×2 spread 57.08 pp, p = 20/105 = 0.1905 at C; 42.38 pp, p = 0.2857 at C/2). L3 FAIL (3/10 at C, 1/10 at C/2). L2 UNTESTED. Details in [RESULTS.md](RESULTS.md).
- Mega-QA (round-robin): GitHub Copilot (gpt-6-luna), Vals Claude (Opus), Gemini 4 Carbon high via agy. All APPROVE-WITH-FIXES; fixes applied (RESULTS.md QA log).
- Data note: official `LH_s0_HALF` rows have sample index 11 unscored for all 135 tasks, so rows give 359/2,160 = 16.62%; the 12-25 line `392/2,160 = 18.15%` was an off-host mercury2 preview. Seed 0, not in the official analysis.
- No new experiment started (Brando, 12-20-2026: do just 1 important experiment).
