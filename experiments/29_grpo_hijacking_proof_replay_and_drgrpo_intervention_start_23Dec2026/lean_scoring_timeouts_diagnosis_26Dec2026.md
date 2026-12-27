# Exp 29C s3 Lean scoring timeouts (`unresolved_measurement`): cause and fix (12-26-2026)

## Symptom
- `B_drgrpo_s3`: from `u23` on, almost every rollout `unresolved_measurement` (`u25–u31`: 124–128 of 128), scoring capped at ~3,608 s, `0` active groups at `u27–31`, `trained_sequences = 0` (the 7 updates were no-ops). Healthy updates (`u1–22`) scored in ~170–220 s.
- `B_strict_gated_s3`: `32–94` of 128 unresolved on most of `u17–u25`, with clean updates in between (`u21`, `u22`), i.e. bursty, not tied to a node (the job ran on `sh04-01n12`, then `sh04-11n10`; `B_drgrpo_s3` ran on `sh04-07n12` both times).
- Unresolved rollouts are unmeasured, not reward 0: the trainer drops those groups, so an affected update trains on fewer groups (or none).

## Cause (measured on the live job 57127319, node `sh04-07n12`, 12-26 11:25–11:56)
- Each scorer is `lean -j 1 --run DeclarationProbe.lean <solution.lean>` (called through the `lake env lean` shim, `nice -n 10`, per-task timeout 900 s in `partial_credit_e20.py`). One update runs `8 × 4` shards = 32 Lean processes at once.
- Each Lean process memory-maps ~9,500 `.olean` files (Mathlib closure, 4.3 GB; toolchain 1.9 GB) from Lustre `/scratch`. All 32 sat in kernel state `D` (`wait_on_page_bit_killable`, `ll_layout_refresh`, `cl_sync_io_wait`), with system CPU ~10× user CPU (`stime 2094` vs `utime 196` ticks) and ~1 MB/s read progress per process: the page faults on Lustre mmaps, each paying a layout-lock refresh RPC to the metadata server, were the bottleneck, not CPU, RAM (job cgroup 75 of 96 GB, no OOM) or plain read bandwidth (a cold sequential read of 139 MB of oleans took 0.6 s on another node).
- It depends on how busy the shared Lustre metadata service is, so it comes and goes across nodes and hours (which is why the same node was fine at `u1–22` and `u19–25` of the stgate arm was bursty), and it is not specific to one node.
- A plain `import Mathlib` check on the compute node with the staged local copy took 48 s while 32 stuck scorers were still loading the node; the same test from Lustre did not finish in 240 s on an idle node (that node's 1 CPU / 2 GB cgroup makes the number unreliable; the 32 stuck live processes are the evidence).

## Fix (applied 12-26-2026 ~11:55 PST)
- `scripts/sherlock/stage_lean_local.sh`: copies toolchain + Mathlib oleans (6.3 GB, ~63 s) to node-local `/tmp/rl4cv_lean_local` once per node (flock, READY flag).
- `scripts/sherlock/lake_shim_node_local.sh`: the `lake env lean` shim uses that copy when READY exists, else falls back to the scratch copy. Original shim kept on Sherlock as `grading/bin/lake.orig_at4476`; the batch script (`run_e29_causal.sbatch`, original kept as `.orig_AT4476`) calls the staging script before training. Every Exp 29 / 33 Sherlock job now gets it.

## Rerun
- Cancelled `57127319` (`B_drgrpo_s3`) and `57127322` (`B_strict_gated_s3`) at 11:57 (before the next `state_latest` write; both `state_latest` = `u24`) and resubmitted `57151247` / `57151248` (`-t 2-00:00:00`, resume from `state_latest` = `u24`, same sampler RNG so the same batches as the first attempt).
- Not rewound further than `u24`: `ckpt_u008/u016` hold weights only (optimizer state exists only for `state_latest`). `u23–u24` of drgrpo (63 and 30 of 128 unresolved) and `u17–u24` of stgate had reduced group counts; treat them as partly measured. Log lines after `u24` of the cancelled attempts stay in `log.jsonl` / `rollouts.jsonl` (backups `*.bak_AT4476_before_resubmit`) and are superseded by the resumed lines (same convention as the earlier resume).

## Verification of the fix on the resumed runs (12-26-2026 16:08 PST)
- `B_strict_gated_s3` (`57151248`, node `sh04-11n10`, started 12:47, log line 1: `staged /tmp/rl4cv_lean_local on sh04-11n10`): resumed from `u24`, now at `u41` (`ckpt_u032`, `ckpt_u040` written). Per-update `score_seconds` / `unresolved` from `B_s3/log.jsonl` (resumed lines, last of each update number):
  - `u25`: 1,571 s, 1 unresolved (first update after resume: slower than the rest, but it scored; the cancelled attempt had 2,766 s and 94 unresolved on the same update). The reason it was slower is not determined (a cold node-local page cache is the likely one, not measured).
  - `u26–u41`: 118–166 s each, 0–2 unresolved (15 of 16 updates have 0 or 1; `u26` has 2), active groups 2–8, `trained_sequences` 32–48. Updates take ~460–840 s in total.
  - No process in state `D` on the node at 16:08 (`ps` count 0), node load ~20.
- `B_drgrpo_s3` (`57151247`) is still PENDING (Slurm start estimate 22:27 PST, priority 282118); it is not verified yet. Not resubmitted.

## Final state of `B_strict_gated_s3` (`57151248`, 12-26-2026 17:18 PST)
- Finished the planned run: `COMPLETED`, exit `0:0`, `04:30:34` on `sh04-11n10` (ended 17:17:43; `--updates 48` in `run_e29_causal.sbatch`). Not early: `u48` is in `log.jsonl`, `ckpt_u048` and `RUN_DONE` exist, the log ends `END B_strict_gated_s3 rc=0`, and `GATE {"updates": 56, "max_gate_share": 0.000845, "pass": true}` (56 = log lines; 48 distinct updates, 8 repeated by the resume).
- The memory/CPU stats are not a failure sign: no OOM, `MaxRSS` ~96 GB is the batch step's peak (request 96 G) and the job exited cleanly; low CPU efficiency (14%) is the generate + Lean-scoring wait pattern.
- Updates with unresolved rollouts (`unresolved > 0`, last log line per update, `u1–u48`): 29 of 48 updates, 977 of 6,144 rollouts (15.9%); unresolved rollouts are unmeasured, not reward 0.
  - `u1–u25` (Lustre-stall era, before the node-local fix): 22 updates affected; 14 of them with >= 30 of 128 unresolved (`u3, 5, 6, 8, 9, 13, 14, 16, 17, 18, 19, 20, 23, 24`; `u14, 16, 17, 18, 20` have 93-94); `u19` had 0 active groups (no training).
  - `u26–u48` (after the fix): 7 updates affected, each with 1-2 unresolved (`u26, 27, 29, 40, 42, 44, 47`). `u45` scored slowly once (1,547 s, 0 unresolved, 3 active groups); all other `u26–u48` updates scored in 118-166 s.
- Final `u48`: `mean_strict` 0.266, `mean_smooth` 0.307, 6 of 16 groups active.
- Still open: `B_drgrpo_s3` (`57151247`) pending (AT-4482). Both s3 arms are comparable only on `u26+` cleanly measured updates; `u1–u25` of stgate-s3 are partly measured.

## Verification of the fix on `B_drgrpo_s3` (`57151247`, 12-26-2026 23:03 PST)
- Started 21:33:02 on `sh04-11n10` (Slurm had estimated 22:27; it started earlier than that, not resubmitted). Log line 1: `staged /tmp/rl4cv_lean_local on sh04-11n10`; `READY` flag, `pk`, `tc` present in `/tmp/rl4cv_lean_local`. At 23:02 no process in state `D`, node load ~17-22. Running at `u39`, `ckpt_u032` written.
- Per-update `score_seconds` / unresolved from `B_s3/log.jsonl` (last line per update; resumed lines are `u25+`):
  - `u25-u39` (15 updates): 144-204 s each; `unresolved` is 0 for 14 of 15 and 2 for `u30` (11 active groups). No slow first update this time (`u25`: 144 s, 0 unresolved, vs 1,571 s on stgate-s3).
  - Active groups per update 5-12 (`u25` 5, `u35` 12); trained groups are back.
  - For contrast, the cancelled attempt: `u23` 1,892 s with 63 unresolved and `u24` 2,479 s with 30 unresolved (those two lines are from before the resubmit; the resumed run did not redo them).
- Conclusion: the node-local staging fixes the Lustre-mmap stall on both s3 arms; no stuck-process fix was needed. Remaining caveat: `u23-u24` of this arm are partly measured (63 and 30 of 128 unresolved).

## Final state of `B_drgrpo_s3` (`57151247`, 12-26-2026 23:55 PST)
- Finished the planned run: `COMPLETED`, exit `0:0`, `02:10:17` on `sh04-11n10` (started 21:33:02, ended 23:43:19; resumed at `u24`, `--updates 48` in `run_e29_causal.sbatch`). Not early: `u48` is in `log.jsonl` (48 distinct updates), `ckpt_u048` and `RUN_DONE` exist, the log ends `END B_drgrpo_s3 rc=0 wall=7744s`, and `GATE {"updates": 57, "max_gate_share": 0.001745, "pass": true}` (57 = log lines; 48 distinct updates, 9 repeated by the resume).
- Memory: no OOM and no kill (0 matches for oom / out of memory / killed in the log). `MaxRSS` of the batch step is 100,638,172 KB = 96.0 GiB, 99.98% of the 96 G request; the job still exited cleanly, so it ran right at the limit. Flag: a larger batch or longer generation could tip it into an OOM kill; the same request ran stgate-s3 cleanly.
- Final `u48`: `mean_strict` 0.5078 (65 strict successes of 128), `mean_smooth` 0.5357, 7 of 16 groups active, 0 unresolved. For comparison `u24` (last pre-resume update) was 0.188 / 0.213 and `u1` 0.062 / 0.111.
- Active groups: `u1–u25` 0–6 (`u8` had 0, so no training; `u3, 6, 7, 10, 12, 17` had 1); `u26–u48` 5–12 (`u35` 12, `u30` 11, `u38` 11; `u42–u44` and `u46` 5–6).
- Updates with unresolved rollouts (`unresolved > 0`, last log line per update, `u1–u48`): 23 of 48 updates, 526 of 6,144 rollouts (8.6%); unresolved rollouts are unmeasured, not reward 0.
  - `u1–u25` (before the node-local fix): 18 updates, 520 rollouts. 9 of them with >= 30 of 128 unresolved (`u3` 32, `u6` 32, `u8` 65, `u9` 62, `u12` 62, `u15` 64, `u17` 96, `u23` 63, `u24` 30). The other 9 have 1–3. 14 updates (`u2, 3, 6, 8, 9, 10, 12, 13, 14, 15, 16, 17, 23, 24`) took more than 600 s to score, up to 2,761 s (`u17`).
  - `u26–u48` (after the fix): 5 updates, 6 rollouts (`u30` 2; `u40, 41, 45, 46` 1 each). No update scored in more than 600 s.
  - The first Exp 29C attempt's `u25–u31` lines (124–128 of 128 unresolved) were superseded by the resume and are not in these counts.
- Both s3 arms are now done. `B_strict_gated_s3`: 977 of 6,144 unresolved (29 updates); `B_drgrpo_s3`: 526 of 6,144 (23 updates). Compare them cleanly only on `u26–u48`; `u1–u25` of both are partly measured, drgrpo `u8` (0 active groups) and `u17` (96 unresolved) most of all.
