# Wave 4 checkpoint (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/CKPT_wave4.md>

**TLDR:** Codex owns the training capacity check, CPU evaluation and single completion notice. No paid calls.

Created: 12-31-2026 00:09 CST
Last updated: 12-31-2026 00:20 CST

## Goal
Compare centering with standardization on four fresh seeds and check the separate H200 gating control.

## What ran
Wave 3 ended at 5896f668. On 12-31-2026 at 00:05 CST the existing Whale connection worked, cooldown zero. We checked all five direct hosts. All eight H200s were occupied, including the existing skampere2 GPU 5 queue h200-gpu5-v3-recover. No Slurm client there. Sherlock reported 61 queue entries and no H200 lines. The other direct hosts have A100, B200 or A4000 devices. The last 32 updates of the gated control took 7 h 40 min. No new GPU allocated. CPU budget up to 48 compiler workers on skampere1 with a disk headroom check. No DFS writes, no remote Claude. Codex owns recovery and mail. Cost ceiling $0.00.

## Results
Archived strict grid reproduced. See [results.md](results.md).

## Stuck / blocked
No free matched training device. Prior controls are under their original owner.

## Next steps
1. [p 10/10] Check `ssh brando9@skampere1.stanford.edu 'cd /lfs/skampere1/0/brando9/rl4cv_wave4_5896f668 && wc -l score.log && tail -3 dr.log'`. The forecast digest is over canonical JSON without the final newline. Use rl4cv.forecast.verify_forecast, not shasum on the serialized file.

## Brando to-do
None.

## Log
12-31-2026 00:09 CST -- Locked the plan before scoring. No repeat of Wave 3.

12-31-2026 00:20 CST -- bbd22fed frozen. CPU driver 1656190 on skampere1, timeout 2,900 seconds. No Slurm ID. A second CPU process audits the archived comparator. At most 42 scoring and six audit workers, direct and supervised. 599 GiB free locally, over 10 GiB required. No shared DFS writes.
