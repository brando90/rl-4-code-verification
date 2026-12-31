# Experiment 40. Seed 0 on veribench@1.3 validation (12-30-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md>

**Status:** RUNNING (started 12-30-2026, 23:04 UTC)
**Last updated:** 12-30-2026, 18:13 CST

As of 12-30-2026 the prior queue finished generation after its watcher stopped. The [analysis lock](https://github.com/brando90/rl-4-code-verification/commit/471ce33b2433a2ff62c9be9ccfe2e686504f0731) predates scoring. [Frozen plan](PREREG.md).

| Phase | State | Evidence |
|---|---|---|
| Generation by earlier queue | DONE | 2,160 lines on disk |
| Training harvest | DONE | 48/48 updates, 6,144 rollouts, 14,936,821 generated tokens |
| Validation scoring | DONE | All 2,160 candidate and 4,320 historical scores reconciled. All nine archived digests matched. |
| Behavior and erasure | IN PROGRESS | First two draws on 135 tasks |
| Paired inference | PENDING | 100 groups |

The [training receipt](expt_v1/results/training.json) shows 922/2,048 strict successes in updates 33–48. The maximum mismatch share was 0.1274% (1% limit). The trainer assigned zero to 24/6,144 unresolved training scores. These remain in the denominator.

## Recovery and file access

At 23:59 UTC on 12-30-2026 the CPU budget expired with 15 complete shards (2,025 draws). Draw index 14 lacked a final CSV. Its incomplete logs contained 124 finished initial compiles, two initial-compile timeouts and one interrupted kernel compilation. We preserved these records and retried this one shard under the infrastructure exception in the original plan. The [recovery script](scripts/recover_shard.py) uses the identical sources, public reference index, scoring code, limits and proof policy. It partitions the 135 tasks deterministically into 15 disjoint sets of nine and joins only the scorer's task rows. It takes no best-of-retry score. The other 15 shards are reused unchanged.

The frozen scoring CLI builds its lookup table by analyzing all 896 public Lean references before mapping the validation job. The local split check also read source and gold files across splits for hashing. Thus public files associated with the test split were read. No test prompt was sent to a model, no test prediction was scored, and no test outcome entered the analysis. The scoring panel was restricted to the hashed validation allowlist.

## Minute-45 handoff on 12-30-2026

At 23:48:46 UTC, skampere1 CPU driver PID 2994842 had written 9/16 complete shards. We archived all 1,215/2,160 finalized scores at that time in `/lfs/skampere1/0/brando9/rl4cv_e40_471ce33b/cutoff_20261230T234846Z.tar.gz`. The [snapshot](expt_v1/results/cutoff.json) records per-shard digests. Draw indices 1, 5, 8, 9, 10, 13, 14 had no final files yet. There was no interim estimate. The driver and audit report completion through exit notifications. No further polling.

On skampere2 GPU 5 the existing `h200-gpu5-v3-recover` session (pane PID 2220723, trainer PID 1629496) was running the H200 gated seed 2. These are direct processes without Slurm IDs. There was no completed new validation run for the following controls.

| Arm | Latest logged update / 48 | Last saved checkpoint |
|---|---|---|
| `B_strict_gated_s2_h200` | 20 | u016 |
| `B_strict_gated_s3` | 12 | u008 |
| `A_bf16_s1` | 5 | None |

From the repository root, check the existing continuation without starting a new worker. Run the following for each unfinished arm when its checkpoint is ready. This summarizes training only.

```bash
script=$(echo experiments/29_*/scripts/harvest_e29c_live.py)
for arm in B_strict_gated_s2_h200/B_s2 B_strict_gated_s3/B_s3 A_bf16_s1/A_s1
do
  ssh brando9@skampere2.stanford.edu "cd /lfs/skampere2/0/brando9/rl4cv_h200 && python3 - e29/runs/$arm/log.jsonl" < "$script"
done
```

On skampere1 use `cd /lfs/skampere1/0/brando9/rl4cv_e40_471ce33b && tail logs/score1.log logs/audit.log` to inspect the seed-0 scoring and diagnostic records. The old watcher has exited. No restart or duplicate training is needed.

**TLDR-end:** [rl-4-code-verification: Wave 3] All validation scores reconciled. The proof audit follows.
