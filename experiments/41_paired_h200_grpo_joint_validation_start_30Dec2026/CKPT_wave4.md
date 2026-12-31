# Wave 4 checkpoint (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/CKPT_wave4.md>

**TLDR:** Codex owns the training capacity check, CPU evaluation and single completion notice. No paid calls.

Created: 12-31-2026 00:09 CST
Last updated: 12-31-2026 00:29 CST

## Goal
Compare centering with standardization on four fresh seeds and check the separate H200 gating control.

## What ran
Wave 3 ended at 5896f668. On 12-31-2026 at 00:05 CST the existing Whale connection worked, cooldown zero. We checked all five direct hosts. All eight H200s were occupied, including the existing skampere2 GPU 5 queue h200-gpu5-v3-recover. No Slurm client there. Sherlock reported 61 queue entries and no H200 lines. The other direct hosts have A100, B200 or A4000 devices. The last 32 updates of the gated control took 7 h 40 min. No new GPU allocated. CPU budget up to 48 compiler workers on skampere1 with a disk headroom check. No DFS writes, no remote Claude. Codex owns recovery and mail. Cost ceiling $0.00.

## Results
Archived strict grid reproduced. See [results.md](results.md).

## Stuck / blocked
No free matched training device. Prior controls are under their original owner. The [00:26 CST inventory](expt_v1/results/capacity.json) confirms at least one compute process per H200.

## Next steps
1. [p 10/10] Check `ssh brando9@skampere1.stanford.edu 'cd /lfs/skampere1/0/brando9/rl4cv_wave4_5896f668 && wc -l score.log && tail -3 dr.log'`. The forecast digest is over canonical JSON without the final newline. Use rl4cv.forecast.verify_forecast, not shasum on the serialized file.

## Brando to-do
None.

## Log
12-31-2026 00:09 CST -- Locked the plan before scoring. No repeat of Wave 3.

12-31-2026 00:20 CST -- bbd22fed frozen. CPU driver 1656190 on skampere1, timeout 2,900 seconds. No Slurm ID. A second CPU process audits the archived comparator. At most 42 scoring and six audit workers, direct and supervised. 599 GiB free locally, over 10 GiB required. No shared DFS writes.

12-31-2026 00:26 CST -- Pushed bbd22fed and 5bff30af. Matched the package versions, pack memberships and checkpoint and trainer hashes. The first preflight compared package metadata to the runtime Torch suffix. The corrected runtime version check passed. No training launched. 136/144 complete partitions.

12-31-2026 00:29 CST -- Archived strict and joint results reproduced. The control audit started from 18/18 complete partitions. Seven orphaned Lean children released after verified scorer timeouts. SNAP Slurm advertised no H200 devices.

## Supervised review manifest

Codex supervises one read-only Light QA response on the Mac with the requested Stanford Claude subscription and its configured Opus 5.5, or Cursor Grok 4.7 High if unavailable. No keys, unattended schedule, retry loop or writes by the reviewer. The 12-30-2026 22:01 Pacific routing snapshot showed 96% of the Stanford five-hour window remaining. Weekly use was unreported. The current Wave 4 dispatch expressly names Stanford for this review. Keep personal and Vals Claude off. Bound the call to 480 seconds. The private transcript is `~/Documents/agent-reports/12-31-2026-rl4cv-wave4/review.jsonl`. Stop with `kill -TERM "$(cat "$HOME/Documents/agent-reports/12-31-2026-rl4cv-wave4/review.pid")"`. Include the outcome in the one completion notice to brando.science@gmail.com.
