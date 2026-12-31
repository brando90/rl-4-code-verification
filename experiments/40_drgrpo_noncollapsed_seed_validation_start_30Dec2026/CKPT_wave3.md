# Wave 3 checkpoint (12-30-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/CKPT_wave3.md>

**TLDR:** The prior H200 queue completed one additional checkpoint. Codex owns validation scoring, local checks, cleanup and mail.

Created: 12-30-2026 17:08 CST
Last updated: 12-30-2026 18:01 CST

## Goal

Test the advantage of reward centering without variance scaling on a previously successful seed. The plan at 471ce33b predates scoring and follows generation.

## What ran

- 23:05 UTC. Reused authenticated Whale sockets for skampere1, 2 and 3. No new GPU jobs or servers. No Slurm client on these direct hosts. The health check warned about disk use. A prior checkpoint used 149 MiB for jobs and scores. The scoring directory had 614 GiB free and the scorer checks for 10 GiB before launch. No writes to shared DFS. Remote Claude settings do not affect CPU scoring.
- The skampere1 watcher exited at 10:12 Pacific. H200 seed 0 completed generation at 13:30 Pacific. The old scorer allowlist omitted it. The new driver calls the logged shard scorer directly. Skampere3 had no new experiment 26 outputs. The live skampere2 session is h200-gpu5-v3-recover.
- The first local make test invoked the repository’s split-reproduction check on the public dependency. It read source and gold files across splits for hashes and failed against the unpinned checkout. No test outcome was scored or used. Linux verification excludes the dataset and four judge integration fixtures that require historical candidate source. No locked test evaluation. Cost $0.00. The launch mail went to Brando alone.

- The scoring process is skampere1 PID 2994842 in `/lfs/skampere1/0/brando9/rl4cv_e40_471ce33b`. The outer CPU budget was extended from 30 minutes to a fixed 23:59 UTC deadline with an exit listener. A second listener starts the bounded hidden and erasure audit after all validation receipts reconcile. The compiler limits and statistical plan are unchanged.
- The isolated Linux test run passed 1,491 tests with 23 skipped and four excluded. The four new local experiment checks passed, including the stream-integrity test. The final isolated run included the new test. It passed 1,492 tests and six subtests with 23 skipped, four excluded and four warnings. The Linux transcript is archived under `logs/pytest_linux.log`. The temporary Linux test checkout was removed.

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

## Results

See [the live ledger](results.md) for measured counts. No interim statistical test.

## Stuck / blocked

The ongoing GPU controls are incomplete. No intervention in another job.

## Next steps

1. [p 10/10] On skampere1 run `cd /lfs/skampere1/0/brando9/rl4cv_e40_471ce33b && tail logs/score1.log`. After the listener exits check `logs/audit.log` and `python3 check_receipts.py` there. Do not start a second audit. Verify the copied summaries with `python scripts/verify_numbers.py` from this experiment folder.

## Brando to-do

None.

## One supervised review

| Purpose | Owner and route | Host and schedule | End and stop | Transcript and notification |
|---|---|---|---|---|
| Read-only Light QA of the Wave 3 receipts and manuscript | Codex, included Cursor account, Grok 4.7 High fallback. The shared Claude hold includes Stanford. | Local Mac, once after the report is built, 12-30-2026 | One response or 360 seconds. Stop this invocation with the command below. No retries. | Private local log as below. Report the outcome to Brando only in the single run completion email. |

The log directory is `~/Documents/agent-reports/12-30-2026-rl4cv-wave3`. The stream is `light-qa.jsonl`. While the review is in progress, stop it with `kill -TERM "$(cat "$HOME/Documents/agent-reports/12-30-2026-rl4cv-wave3/reviewer.pid")"`.
