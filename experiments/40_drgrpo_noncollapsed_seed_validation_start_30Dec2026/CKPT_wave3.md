# Wave 3 checkpoint (12-30-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/CKPT_wave3.md>

**TLDR:** The prior H200 queue completed one additional checkpoint. Codex owns validation scoring, local checks, cleanup and mail.

Created: 12-30-2026 17:08 CST
Last updated: 12-30-2026 17:21 CST

## Goal

Test the advantage of reward centering without variance scaling on a previously successful seed. The plan at 471ce33b predates scoring and follows generation.

## What ran

- 23:05 UTC. Reused authenticated Whale sockets for skampere1, 2 and 3. No new GPU jobs or servers. No Slurm client on these direct hosts. The health check warned about disk use. A prior checkpoint used 149 MiB for jobs and scores. The scoring directory had 614 GiB free and the scorer checks for 10 GiB before launch. No writes to shared DFS. Remote Claude settings do not affect CPU scoring.
- The skampere1 watcher exited at 10:12 Pacific. H200 seed 0 completed generation at 13:30 Pacific. The old scorer allowlist omitted it. The new driver calls the logged shard scorer directly. Skampere3 had no new experiment 26 outputs. The live skampere2 session is h200-gpu5-v3-recover.
- The first local make test invoked the repository’s split-reproduction check on the public dependency. It read source and gold files across splits for hashes and failed against the unpinned checkout. No test outcome was scored or used. Linux verification excludes the dataset and four judge integration fixtures that require historical candidate source. No locked test evaluation. Cost $0.00. The launch mail went to Brando alone.

## Results

See [the live ledger](results.md) for measured counts. No interim statistical test.

## Stuck / blocked

The ongoing GPU controls are incomplete. No intervention in another job.

## Next steps

1. [p 10/10] On skampere1 run `cd /lfs/skampere1/0/brando9/rl4cv_e40_471ce33b && tail logs/score1.log`. Once all shards reconcile, run `python3 audit_seed0.py` there. Verify the copied summaries with `python scripts/verify_numbers.py` from this experiment folder.

## Brando to-do

None.
