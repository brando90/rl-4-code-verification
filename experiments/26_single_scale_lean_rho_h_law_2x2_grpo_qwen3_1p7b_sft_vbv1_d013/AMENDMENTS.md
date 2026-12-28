# Exp 26 amendments (dated, before any outcome)

**12-13-2026 ~18:30 PST, before any probe or training (Grok Bot executor):**

1. **Coding agent.** The Cursor CLI and agy on skampere3 cannot start: their Node runtime under `/dfs/scratch0` hangs (`node --version` timed out at 45 s; 12-13 17:31–17:45 PST). Per Brando's fallback rule, the pipeline is plain scripts in `scripts/` written by the Grok Bot executor, and QA runs from Brando's Mac. `finalize.sh` therefore commits the analysis output marked PRE-QA, and the mega-QA plus the RESULTS.md fill happen from the Mac afterwards.
2. **Port.** The Exp 25 tree (code, Lean grading tree, venv, packs, ids, VeriBench root, `step_658_float16`) is copied from skampere1 `/lfs` to `/lfs/skampere3/0/brando9/rl4cv_exp26/mirror` (`scripts/port.sh`). The update-0 gate (53/1,080 ± 1.5 pts) is the check that the port is faithful. Nothing trains if it fails.
3. **Training vLLM memory.** Training uses Exp 25's recipe exactly (`full_run6.sh`: lr 5e-6, fp16, vLLM memory utilization 0.35, logit-chunk 1024, 128 seqs). 0.70 applies only to generation-only stages (gate, probes, evals). Colocated vLLM at 0.70 plus training would not fit next to the co-tenant. This replaces PROTOCOL §1(iii)'s 0.70 for training.
4. **Budget stop.** `train_e26.py` stops at the first update whose cumulative generated tokens reach C, and checkpoints at the first update reaching C/2. It does not trim the last update. One update is about 1/32 of C (16 groups × 8 × the median length), so the overshoot is about ≤ 3–5% (within PROTOCOL's ±5%). The exact tokens are recorded in `HALF_DONE.json` / `BUDGET_DONE.json`.
5. **Fallback tie-breaks (§2.3).** Mixedness ties are broken by higher pooled success, then a stable hash. Admission ties are broken by shorter mean generated length, then a stable hash. The fallback does not re-balance mean starting success; it is recorded per cell in the forecast.
6. **Bootstrap cluster unit.** `analyze_e26.py` resamples validation `group_id` clusters when a `task_id,group_id` CSV is supplied (`GROUPS_CSV`), and otherwise falls back to task-level clusters (labeled in the output as `cluster_unit`).
7. **Probe seeds** 2601, 2602, 2603. **Evaluation:** seed 91 (Exp 25's frozen evaluation sampler), 16 samples.
8. **Gate GPU guard:** a stage starts only when the GPU has ≥ 140 GiB free (training ≥ 110 GiB). Otherwise it waits in 15-minute steps.

## A9 (12-13-2026 22:36 PST): gate 0/1,080 was a scorer-port bug, not a model result

The first gate (20:39 PST) reported 0/1,080 strict and the driver stopped as designed. Root cause: the mirrored grading wrappers
`mirror/rl4cv_e25/grading/bin/{lake,lean}` hard-coded the skampere1 toolchain path
(`/lfs/skampere1/0/brando9/rl4cv_e25/grading/elan/...`), which does not exist on skampere3, so every `lake env lean` call
failed with "No such file or directory" (compiler_diagnostics/*/stderr.log) and all 135 tasks were scored `agent_compiles=False`.
The generations themselves were normal (882/1,080 with Lean file blocks; 199 hit the 12,288-token cap).
Fix: rewrote both wrappers to the skampere3 mirror toolchain (Lean 4.22.0; originals kept as `*.skampere1.bak`), verified a
real compile of a gate solution (Mathlib loads; genuine elaboration errors in 10.7 s). The broken scoring outputs were moved
to `evals/gate_u0/failed_scoring_broken_lake_wrapper_12-13-2026/`; the same 1,080 completions (`raw.jsonl`, seed 91) are
re-scored unchanged, so the gate remains a pure reproduction check with the same 37-69 acceptance band.
The 12-13 smoke test's 0 trained sequences were also consistent with this bug (all rewards 0), so trainer Lean rewards are
re-verified by the first job's mixed-group count.
Driver tweak (A9b): if `evals/gate_u0/raw.jsonl` already holds all 1,080 completions, the gate skips the GPU-memory wait
(re-scoring is CPU-only Lean checking); probes/training keep the unchanged GPU guard.

## A10 (12-14-2026 09:55 PST): infrastructure outage, no relaunch

skampere3 went off the network between 23:37 PST (last commit) and 09:05 PST. skampere1/2 and mercury1/2 accept ssh authentication but never open a shell. No other GPU node is reachable without a Slurm allocation that does not exist. Exp 26 is paused at the probe stage with no frozen forecast and no training run, so no outcome-dependent choice has been made. Protocol, seeds, cells and verdict rules are unchanged. If the work moves to another node, add its host, GPUs and work dir here and in STATUS.md before relaunching.

## A11 — PROTOCOL 2.6 cannot be executed; run HALTED before freezing (12-14-2026 20:30 PST)

**Finding (probe data only, nothing frozen, no training started).** The primary rule failed at every n (empty HL stage-A pool), so the §2.3 fallback median split ran: n_cell = 104, quadrants HH 165 / HL 104 / LH 104 / LL 166. Over the 3 probes only 93 of 539 train tasks (17.3%) are ever mixed (mixedness 1.0: 49, 0.67: 25, 0.33: 19); the other 446 tasks had 0 successes in all 24 samples (no all-success tasks). Mixed tasks per quadrant: HH 89, HL 4, **LH 0, LL 0**. Measured rho (probe 1/2/3): HH 49.4/44.6/52.3; HL 1.01/0.66/1.11 (H 0.038/0.010/0.019); LH 0/0/0; LL 0/0/0; UNI 11.8/7.9/10.3. The driver stopped at LH (5704d637); LL would have stopped next.

**Why §2.6 is not executable.** §2.6 says an environment with rho = 0 is "replaced by the next hash-ranked candidate set before freezing". "Candidate set" is undefined. Under the natural reading (next hash window inside the same quadrant) the replacement has rho = 0 again, because the whole LH and LL quadrants contain no mixed prompt; LH has exactly n_cell = 104 members, so there is no next window at all, and LL has one more window, also zero. Any cell with rho > 0 must contain some of the 93 mixed prompts, so any repair has to move prompts across the signal boundary, drop cells, floor log rho, or re-probe. Each of these changes the pre-registered design (cell definition, Eq. 7, or probe regime), which §2.6 does not cover.

**Mega-QA (12-14-2026 ~20:15 PST, round-robin pick agy/Gemini, second reviewer stanford-codex via codexd-su; logs in `qa/`).** Both reviewers: §2.6 is not fully determined; every workable fix is a design change; do not apply silently; recommended action is stop before freezing and have the owner decide. Reviewer-proposed repair, if approved: (f) padded mixed-support cells (agy): split the 93 mixed tasks across the four cells by admission x mixedness, pad each cell to n_cell = 104 with hash-ranked disjoint zero-signal tasks from the matching admission half, UNI unchanged, label results "post-probe amended". Codex's variant: donor swap across the signal boundary preserving admission side. Mixed-only cells (<= 23 per cell) break the n_cell >= 24 floor; dropping LH/LL leaves 3 environments (min exact one-sided permutation p = 1/6, L1 cannot pass at 0.05); a rho floor changes the frozen Eq. 7; re-probing breaks the 3 x G=8 design and costs GPU time.

**Action taken.** No cell was replaced, nothing was frozen, no run launched. Verdict if closed unamended: INCONCLUSIVE, design infeasible before training; L1/L3 untested (not an L1 fail, not a coefficient-transfer refutation); L2 untested. Owner decision needed: approve an amended allocation (e.g. option f) with explicit population, allocation rule, positivity check and verdict caveats, or close.

## A12 (12-20-2026, ~16:30 PST): POST-PROBE AMENDMENT — padded mixed-support cells (option f); hard stop extended

**Authorization.** Brando approved proceeding on 12-20-2026 16:20 PST ("I approve next set of experiments. Go! qa too at the end."). This resolves the A11 halt. It is a post-probe amendment: the cells are rebuilt from the already-collected probe data, before any training and before any outcome exists. All results must be labeled "post-probe amended (A12)".

**Why.** See A11: the §2.3 fallback median split left LH and LL with rho = 0 (no mixed prompt in those quadrants), and §2.6's "next hash-ranked candidate set" is undefined and cannot produce rho > 0 inside those quadrants. Option (f) (padded mixed-support cells) was the repair proposed in the A11 mega-QA.

**Rule (mechanical, implemented in `scripts/cells_forecast.py`).** Applied only if the fallback ran and at least one fallback cell has mean rho = 0.
1. Admission halves are the fallback's: all 539 tasks ordered by (-admission, mean generated length, stable_hash(t,"adm")); high-admission = first 269.
2. Mixed task = pooled mixedness > 0 (93 tasks: 89 high-admission, 4 low-admission).
3. Within each admission side, order the mixed tasks by (-mixedness, -pooled success, stable_hash(t,"sig")); the first floor(m/2) go to the high-signal cell (HH / HL), the rest to the low-signal cell (LH / LL). Result: HH 44, LH 45, HL 2, LL 2 mixed tasks.
4. Pad each cell to n_cell = 104 with zero-signal tasks (mixedness = 0) from the same admission half, ordered by stable_hash(t,"a12pad"), assigned in the order HH, LH, HL, LL without reuse. Padding: HH 60, LH 59, HL 102, LL 102.
5. UNI unchanged: stable_hash(t,"uni") draw of 104 from all 539.
6. The four cells are disjoint; every cell has 104 prompts. The original fallback cells and their rho are stored in the frozen forecast under `a12_amendment`.

**Deviation from the QA sketch.** Gemini's sketch assumed the mixed tasks split 47/46 by admission and 35/35/12/11 across cells. The real split is 89/4, so the low-admission cells hold only 2 mixed tasks each.

**Measured (dry run, probe data only; rho and H per probe stage at G=8, mean over the 3 stages):**

| env | prompts (mixed) | rho p1/p2/p3 (mean) | H p1/p2/p3 (mean) |
|---|---|---|---|
| HH | 104 (44) | 55.96/56.16/55.62 (55.91) | 0.398/0.403/0.402 (0.401) |
| HL | 104 (2) | 0.487/0.651/1.089 (0.742) | 0.019/0.010/0.019 (0.016) |
| LH | 104 (45) | 20.89/17.18/23.26 (20.44) | 0.214/0.194/0.258 (0.222) |
| LL | 104 (2) | 0.537/0.000/0.000 (0.179) | 0.019/0.000/0.000 (0.006) |
| UNI | 104 (20) | 11.76/7.93/10.27 (9.99) | 0.149/0.108/0.149 (0.135) |

All five mean rho > 0, so log rho is defined. Caveat: LL has rho = 0 on probes 2 and 3; only its mean is positive. Of the 4 low-admission mixed tasks only one is mixed in probe 2, so no split of them gives HL and LL positive rho on every stage. The low-admission side carries almost no signal, so HL vs LL differ only weakly (H 0.016 vs 0.006), and the 2x2 signal contrast is strong only on the high-admission side. Eq. 7 frozen 14B Û ranking: LL > HL > UNI > LH > HH (the low-rho cells are forecast highest).

**Verdict caveats.** Results test Eq. 7 on constructed mixed-density cells, not on the protocol's median-split quadrants. The verdict text must say "post-probe amended (A12)" and disclose that the natural LH/LL quadrants had rho = 0 at 1.7B.

**Hard stop.** The protocol hard stop Thu 12-17-2026 23:59 PST had passed while the run was halted. Extended to **Thu 12-31-2026 23:59 PST** in `scripts/common.sh` (`DEADLINE`), so the driver and watchdog do not abort at once. Protocol §6 text is left as the historical record; this amendment governs.

## A13 (12-21-2026 ~02:40 PST): HH_s0 crashed at update 7 with FileExistsError in job materialization; scoring job dirs made duplicate-task-safe

**Symptom.** HH_s0 (GPU 5) started 00:53 PST, completed updates 1-6, and exited rc=1 at 02:00:46 PST while scoring update 7: `FileExistsError .../jobs/u007b0c0_s0/security_set__security_6858__vulnerabilities__106_unsafefragmentation/verifier`. The driver released the claim for retry. No STOP line.

**Root cause.** Not a leftover from a retry or a concurrent lane: the partial `u007b0c0_s0` directory was created at 02:00:42 by the same scoring call that crashed, and no other lane was training. The trainer draws 16 prompt groups per update from a seeded permutation of the cell (104 prompts). After 6 updates 96 prompts are used, so update 7 takes the last 8 of one permutation plus the first 8 of the next, and a task can repeat inside that update. A scoring job directory holds one trial per task (`materialize_jobs` writes `<job>/<task_id>/verifier`, and the scorer indexes results by task directory), so the second copy of a repeated task collides. Replaying the sampler (seed 0) shows repeated tasks at updates 7 (2 repeats) and 20 (1 repeat) for every cell, for the seeds checked. So every run would crash at update 7. The retry name logic (`u007b0r...`) only handles a job directory left by an earlier attempt; it cannot help here.

**Fix.** `scripts/train_e26.py` `score()`: within each shard, rows are split into parts so that no part contains the same (sample_idx, task) twice; the first part keeps the old job names (`<name>c<c>_s<k>`), later parts use `<name>c<c>d<d>_s<k>`. Each row remembers its job, and the score lookup uses it. Updates without a repeat behave exactly as before. `scripts/make_train_e26.py` applies the same patch, because the driver regenerates `train_e26.py` from Exp 25's trainer at every start. Checked: regenerated file is identical to the patched one; a synthetic shard with a repeated task fails before the fix and materializes into two job dirs after it.

**Resume.** Full training state is saved every 8 updates, and the crash was in update 7, so no checkpoint of HH_s0 exists. HH_s0 must restart from update 0 when it is retried (second pass of the lanes). Updates 1-6 outputs (jobs, scores, rollouts, logs) stay on disk; the partial `u007*` directory is moved aside to a backup, not deleted. Later runs get the fix from the start.

## A14 (12-22-2026, ~10:40 CST): run_one.sh looked for trainer outputs in the wrong directory (prepared, NOT yet deployed to skampere3)

**Bug (reported by the watcher, 12-21 14:11 PST).** `train_e26.py` sets `self.run = Path(args.run_root) / f"{args.arm}_s{args.seed}"`. `run_one.sh` calls it with `--arm A --seed $SEED --run-root $RUN` (`RUN = runs/<ENV>_s<SEED>`), so the trainer writes `BUDGET_DONE.json`, `HALF_DONE.json`, `RUN_DONE`, `ckpt_u*/` and `state_latest/` into `runs/<ENV>_s<SEED>/A_s<SEED>/`. The subdirectory is `A_s0`, `A_s1` or `A_s2` depending on the seed. `run_one.sh` looked for `BUDGET_DONE.json` and `state_latest` directly in `runs/<ENV>_s<SEED>/`, and built eval checkpoint paths from there. So a finished training run (LL_s0, rc=0) was logged as "rc=0 without BUDGET_DONE", the claim was released, a retry would retrain from scratch, and no `job_*.done` marker or `markers/finalized` could appear. Resume after a crash could never find `state_latest` either.

**Fix (`scripts/run_one.sh`).** `TR=$RUN/A_s$SEED` is used for `BUDGET_DONE.json`, `HALF_DONE.json`, `state_latest/state.json`, the checkpoint directories (`$TR/$CK/model`) and pruning. Also, from the QA review:
- Resume refuses to silently restart from scratch if `state_latest/state.json` exists but is unusable (exit 7).
- An eval counts as present only if both `summary_e26_*.json` and `rows.jsonl` exist (analysis reads `rows.jsonl`).
- Both evals must have summary and rows before `job_<J>.done` is written; otherwise the job exits 6 and is retried.
- Prune is skipped if the checkpoint names cannot be read.
- `train.pid` is removed after the trainer exits, so the deadline watchdog cannot signal a recycled PID.
- `--vllm-gpu-memory-utilization` now reads `${VLLM_UTIL:-0.35}`; the default is unchanged.

**Not changed.** `driver.sh`, `finalize.sh` and `analyze_e26.py` do not read `runs/<job>/A_s*`: the driver reads only `runs/*/train.pid`, and finalize/analysis read `evals/`.

**QA.** Round-robin picked stanford-codex (`codexd-su`), which failed with "workspace is out of credits". Failover picks: agy (Gemini) and personal-claude (`clauded`). Both returned APPROVE WITH FIXES; the fixes above were applied. Reviewer notes not acted on: `driver.sh` checks only the last 20 commits for the frozen-forecast commit (harmless while few commits follow it); stale `claims/` after a killed driver; deploy `run_one.sh` by copy-then-`mv` so a running bash does not read a half-written script.

**Deployment status.** Not deployed. On 12-22 the Mac could not reach the CS.STANFORD.EDU KDCs (`kinit`: unable to reach any KDC), the Kerberos ticket expired 12-21 19:20 PST, and the shared SNAP reconnect cooldown was active. The skampere3 state (runs, OOM logs of LH_s0 and UNI_s0, GPU memory) was not inspected in this session. The LH_s0 / UNI_s0 vLLM CUDA OOM cause is therefore not diagnosed and vLLM memory settings are unchanged.

## A15 (12-23-2026 ~00:45 CST): deploy A14 on skampere3, diagnose & fix 26-hour `gpu_guard` deadlock + vLLM wake-up OOMs, reap 43 orphaned `lean` processes

**Diagnosis (live inspection on `skampere3`, 12-23-2026 ~00:35 CST):**
1. **Saved training progress rescued by A14:** `LL_s0` already completed 100% of training on 12-21 13:23 PST (`update 18`, `19,286,539 / 18,391,040` tokens, `HALF_DONE = ckpt_u009`, `BUDGET_DONE = ckpt_u018`, `GATE pass=true`, `max_gate_share = 0.000686`, zero active groups in updates 10–18); `LH_s0` reached `u42` (`14,549,457` tokens, `79.1%`, `HALF_DONE = ckpt_u016`, `state_latest` at `u40` with `14,230,351` tokens); `HH_s1` reached `u44` (`7,942,872` tokens, `43.2%`, `state_latest` at `u40` with `7,487,135` tokens). `HH_s0` (u7 pre-A13) and `UNI_s0` (u5) had no `state_latest` and restart cleanly from update 0 (`HH_s0/A_s0/jobs/u007*` moved aside to `jobs_u007_a13_backup/` per A13).
2. **All three OOMs (`LH_s0`, `UNI_s0`, `HH_s1`) were co-tenant wake-up OOMs (`cumem_allocator.cpp:163`):** when vLLM woke from sleep mode requesting `0.35 * 178.35 GiB = 62.4 GiB`, transient co-tenant jobs (`~27–31 GiB`) alongside long-running `rschaef` (`75.9 GiB`) pushed total GPU 5 usage over 178.35 GiB.
3. **26-hour `gpu_guard` mathematical deadlock:** `rschaef` held `75,852 MiB` continuously on GPU 5 (`driver.log` logged `106,764 MiB free < 110 GiB` every 15 min for 24+ h), while GPU 7 held `jwang400` (`86.7 GiB`, 7 days) + `rschaef` (`75.9 GiB`), leaving `19.9 GiB` free. Thus neither lane could ever clear the `110 GiB` (train) or `130 GiB` (eval) guard.
4. **43 orphaned `lean` processes:** 43 `brando9`-owned `lean` processes with `PPID = 1` (35–42 h old from prior crashed trainer scoring calls) were burning 43 CPU cores on `skampere3`.

**Fixes (strictly operational; GPUs 5 & 7 only per PROTOCOL §6; model weights, dtype `float16`, lr `5e-6`, sampler `T=0.6, top_p=0.95, top_k=20`, seeds, budget `C`, cells, and scoring unchanged):**
- **Right-sized B200 vLLM memory pools (`scripts/common.sh`, `scripts/run_one.sh`, `scripts/gpu_guard.sh`):** `VLLM_UTIL` lowered from `0.35` (`62.4 GiB`) → **`0.22`** (`39.2 GiB`, still 11.2 GiB larger than Exp 25's proven 80 GB A100 setting of `0.35 × 80 = 28.0 GiB`, bringing peak training footprint from `~74 GiB` down to `~50 GiB`); `EVAL_UTIL` lowered from `0.70` → **`0.30`** (`53.5 GiB` on B200, nearly 2× A100's pool); `TRAIN_GUARD_GIB = 75`, `EVAL_GUARD_GIB = 75`, `GUARD_SLEEP = 300` s. Fits inside GPU 5's `104.3 GiB` free headroom with ~25–50 GiB margin against transient co-tenant jobs.
- **Driver hardening (`scripts/driver.sh`, `scripts/finalize.sh`):** (i) frozen-forecast check searches full git log (`git log --grep="Exp 26: frozen forecast" -n 1`) instead of `-20` (fixing A14 QA note); (ii) clears stale `claims/` at driver startup only when no `train_e26.py`/`gen_score.sh` process is running; (iii) intra-wave job order `LL LH HH HL UNI` (still strictly seed-major `0, 1, 2`) so already-trained `LL_s0` evaluates immediately and 77%-done `LH_s0` finishes first; (iv) `for pass in 1 2 3 4 5` with 180 s retry backoff; (v) `finalize.sh` also propagates generated macros/figures to `paper_latex/ICML_2027_RL4CV/` when present.
- **Orphan cleanup on `skampere3`:** reaped only confirmed `brando9`-owned `lean` processes with `PPID = 1`; zero foreign PIDs touched.
- **Manifest preservation:** merged the 10 uncommitted 12-21 `skampere3` training events into `manifest_runs.jsonl` before syncing `skampere3`'s repo clone to `origin/main`.

## A15b (12-23-2026 ~01:15 CST): operational bugfixes from `agy` Light QA (`driver.sh`, `gpu_guard.sh`, `run_one.sh`, `common.sh`, `finalize.sh`)

Fixes four operational bugs identified by `agy` Light QA (`paper_latex/ICML_2027_RL4CV/qa/qa_agy_light_12-23-2026.md`; zero change to weights, sampler, budget `C`, cells, or scoring):
1. **GPU-7 deadlock fix (`scripts/driver.sh`, `scripts/gpu_guard.sh`, `scripts/common.sh`):** Moved the 5-pass retry loop inside each `lane()` independently (removing the outer `wait $L0 $L1` barrier), skipped already-claimed jobs before calling `gpu_guard.sh`, and added `all_jobs_done()` checked by both `gpu_guard.sh` and `lane()` so an occupied sibling GPU (GPU 7) never blocks retries on GPU 5 or delays `finalize.sh` until the Dec 31 deadline.
2. **Checkpoint-prune safety fix (`scripts/run_one.sh`):** Wrapped the `ckpt_u*` deletion loop in `if [ -n "$KEEP" ]; then ... else log ...; fi` so an empty/unreadable `KEEP` genuinely skips pruning instead of matching `KEEP="__none__"` and deleting every checkpoint.
3. **Paired `group_id` cluster bootstrap wiring (`scripts/common.sh`, `scripts/finalize.sh`):** Exported `GROUPS_CSV=$REPO/experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split/vbv1_split_manifest.csv` and verified `[ -s "$GROUPS_CSV" ]` before calling `analyze_e26.py`, eliminating silent fallback to task-level clusters.
4. **ICML figure rebuild isolation (`scripts/finalize.sh`):** Removed stray `cp "$P27/figures/"*.pdf "$ICML/figures/"` and forced `make PYTHON="$VENV/bin/python" -B figures && make PYTHON="$VENV/bin/python" all` so `paper_latex/ICML_2027_RL4CV/` rebuilds its own figures and macros cleanly on `skampere3`.

## A16 (12-27-2026 ~06:40 PST): HH_s0 aborted by the trainer/sampler log-prob mismatch gate; finish without HH_s0 (QA consensus)

**What happened.** HH_s0 aborted at update 26 with `ABORT.json`: "mismatch share 0.01094 > 0.01", no optimizer step. The gate compares the trainer's recomputed token log-probs with the vLLM sampling log-probs; gate_share is the share of tokens with |delta| > 0.05 plus tokens outside the truncated support, and the run aborts before the optimizer step if it exceeds `--gate-share` (default 0.01, inherited from the Exp 25 / Exp 20 recipe; not named in PROTOCOL.md). The gate_share of HH_s0 rose steadily: about 0.0009 (updates 1-8), 0.0048 (u20), 0.0080 (u24), 0.0090 (u25), 0.0108 (u26). The first abort was on 12-23 14:11 PST in an uninterrupted run from update 0, so it is not caused by resuming. Every later retry resumed from ckpt_u024, repeated update 25 (gate 0.00899 each time) and aborted at update 26 (0.0106-0.0112). All other finished runs have max gate_share <= 0.0016, so the drift is specific to the HH seed-0 trajectory. It is a real gate stop, not a stale file or resume artifact; the underlying numerical cause is not identified.

**Decision.** The gate and threshold are part of the frozen recipe, so they are not changed. No restart from scratch (same seed, same drift expected), no earlier-checkpoint resume, no imputation.

**QA (round-robin: grok-ultra failed with a settings/model check error; reviewers were agy/Gemini and vals-codex).** Both: the abort is a legitimate correctness stop; finish without HH_s0; keep the gate; optionally report HH_s0's ckpt_u024 only as a descriptive partial point. Codex notes the existing held-out eval of HH_s0 ckpt_u024 (298/2160 = 13.8%) and says to reconcile its token count with the 6.0M estimate.

**Consequence.** Seeds 1 and 2 are complete waves once UNI_s2 finishes (all 5 environments). Seed 0 lacks HH, so it is not a complete wave. The analysis uses seeds 1 and 2 and labels the verdict "(PARTIAL)". `finalize.sh` runs after the lanes finish their passes regardless of HH_s0. Results stay "post-probe amended (A12)".

## A17 (12-27-2026 ~19:15 PST): finalization record — no change to the analysis or verdict rules

Not a design change. Records the close-out of Exp 26.
- End condition reached: lanes finished 12-27-2026 15:13 PST; 14/15 runs evaluated; HH_s0 missing per A16. Automatic finalize output `analysis/out/results_e26.json` (node commit `171e98be`) merged into main as `c88c1462`.
- Final verdict after results-stage mega-QA (Copilot gpt-6-luna, Vals Claude Opus, Gemini 4 Carbon high; all APPROVE-WITH-FIXES): **INCONCLUSIVE (PARTIAL)**, post-probe amended (A12), PARTIAL, HH_s0 missing, L2 UNTESTED. L1 INCONCLUSIVE; L3 FAIL (component).
- Labeling fixes only: p reported as 20/105 = 0.1905; A12 disclosure that natural LH/LL quadrants had ρ = 0; amendment timing (A16 post-hoc); forecast source (paper frozen 14B math coefficients); HH_s0 missing-not-at-random caveat; HALF statistics alongside BUDGET; PRE-QA tags replaced by the QA record.
- HH_s0 `ckpt_u024` token count: 6,001,082 (32.6% of C); the earlier 8.443M double-counted the pre-A13 crashed attempt.
