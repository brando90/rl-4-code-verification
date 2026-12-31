# Wave 4 checkpoint (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/CKPT_wave4.md>

**TLDR:** Codex owns the training capacity check, CPU evaluation and single completion notice. No paid calls.

Created: 12-31-2026 00:09 CST
Last updated: 12-31-2026 00:52 CST

## Goal
Compare centering with standardization on four fresh seeds and check the separate H200 gating control.

## What ran
Wave 3 ended at 5896f668. On 12-31-2026 at 00:05 CST the existing Whale connection worked, cooldown zero. We checked all five direct hosts. All eight H200s were occupied, including the existing skampere2 GPU 5 queue h200-gpu5-v3-recover. No Slurm client there. Sherlock reported 61 queue entries and no H200 lines. The other direct hosts have A100, B200 or A4000 devices. The last 32 updates of the gated control took 7 h 40 min. No new GPU allocated. CPU budget up to 48 compiler workers on skampere1 with a disk headroom check. No DFS writes, no remote Claude. Codex owns recovery and mail. Cost ceiling $0.00.

## Results
H41B passed on the selected seed. Joint bounds were 143–159 and 48–55 of 270. The lower gap of 32.59 points had a 95% group interval of [23.90, 41.42]. H41A remains pending with 0/4 pairs. See [results.md](results.md).

## Stuck / blocked
No free matched training device. Prior controls are under their original owner. The [00:26 CST inventory](expt_v1/results/capacity.json) confirms at least one compute process per H200.

The [final inventory](expt_v1/results/capacity_final.json) at 00:48:17 CST preceded the 00:49:06 cutoff. All eight H200s were occupied. All Wave 4 CPU work had finished. There is no Wave 4 Slurm ID, GPU process or inference server. On skampere2 the pre-existing experiment 29 tmux session `h200-gpu5-v3-recover` had PID 1942170 in process group 2220723 and had logged update 11 of 48 for the gated seed-3 run. That independent queue remains with its owner. Do not count it as a fresh pair.

The next supervised session can check the original queue after the gateway check with this read-only command.

```bash
ssh brando9@skampere2.stanford.edu 'cd /lfs/skampere2/0/brando9/rl4cv_h200 && tail -1 e29/runs/B_strict_gated_s3/B_s3/log.jsonl && nvidia-smi'
```

See the [preflight and launch commands](expt_v1/cc.md#reproduce-the-run) for seeds 41–44. Run the preflight again when capacity changes. No scheduled retry.

## Next steps
1. [p 10/10] Run the preregistered four pairs in order when a matched H200 is free. See [the exact preflight and batch commands](expt_v1/cc.md#reproduce-the-run). Keep the seed-2 control separate. No Wave 4 Slurm job or training process exists to restart.
2. The raw CPU logs and validation receipts are in the private directory `skampere1:/lfs/skampere1/0/brando9/rl4cv_wave4_5896f668`. Verify the local snapshot with `python experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/scripts/verify_numbers.py`. The forecast digest uses canonical JSON.

## Brando to-do
None.

## Log
12-31-2026 00:09 CST -- Locked the plan before scoring. No repeat of Wave 3.

12-31-2026 00:20 CST -- bbd22fed frozen. CPU driver 1656190 on skampere1, timeout 2,900 seconds. No Slurm ID. A second CPU process audits the archived comparator. At most 42 scoring and six audit workers, direct and supervised. 599 GiB free locally, over 10 GiB required. No shared DFS writes.

12-31-2026 00:26 CST -- Pushed bbd22fed and 5bff30af. Matched the package versions, pack memberships and checkpoint and trainer hashes. The first preflight compared package metadata to the runtime Torch suffix. The corrected runtime version check passed. No training launched. 136/144 complete partitions.

12-31-2026 00:29 CST -- Archived strict and joint results reproduced. The control audit started from 18/18 complete partitions. Seven orphaned Lean children released after verified scorer timeouts. SNAP Slurm advertised no H200 devices.

12-31-2026 00:39 CST -- All 144 gated partitions complete. Driver exited at 00:35:50 and process group 1656189 was empty at 00:36. The pre-existing 16 Dr.GRPO partitions passed source and compiler checks. All 15 receipt hashes matched after transfer. A second implementation reproduced the counts and all five registered intervals. No model or inference server started.

12-31-2026 00:49 CST -- 00bbc38b and 5754ac86 on origin/main. Final CPU suite passed 1,499 tests and six subtests. Removed the isolated test tree. Stanford Claude Opus 5.5 made one supervised review. Addressed its four disclosure findings and verified the two non-target compiler failures against hashed logs. No changes to data, protocol, counts or intervals. The dated [Google Doc](https://docs.google.com/document/d/1TvlWon2UJFXfk8Ppk74wASK8TSEbsg3QHdgC83zgUJw/edit) includes both tables.

12-31-2026 00:52 CST -- [Verification](../../paper_latex/ICML_2027_RL4CV/qa/wave4_12-31-2026.md) complete. All 12 focused tests passed after review. Both main texts end on page 8. All 206 source comments resolved. No further cluster activity after the 00:48 inventory.

## Supervised review manifest

Codex supervises one read-only Light QA response on the Mac with the requested Stanford Claude subscription and its configured Opus 5.5, or Cursor Grok 4.7 High if unavailable. No keys, unattended schedule, retry loop or writes by the reviewer. The 12-30-2026 22:01 Pacific routing snapshot showed 96% of the Stanford five-hour window remaining. Weekly use was unreported. The current Wave 4 dispatch expressly names Stanford for this review. Keep personal and Vals Claude off. Bound the call to 480 seconds. The private transcript is `~/Documents/agent-reports/12-31-2026-rl4cv-wave4/review.jsonl`. Stop with `kill -TERM "$(cat "$HOME/Documents/agent-reports/12-31-2026-rl4cv-wave4/review.pid")"`. Include the outcome in the one completion notice to brando.science@gmail.com.
