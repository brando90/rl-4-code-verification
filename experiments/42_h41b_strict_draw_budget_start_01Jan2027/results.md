# Wave 6 H41B draw-budget results (01-01-2027)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/42_h41b_strict_draw_budget_start_01Jan2027/results.md>

**TLDR:** The centered arm's strict task-coverage lead fell from 39.26 percentage points at the first draw to 14.81 at 16 draws. The exact uniform-subset expectation shows a similar decline, from 37.31 to 14.81 points.

## Scientific evidence

**As of 01-01-2027:** Both strict matrices are complete for veribench@1.3 validation, with 135 tasks × 16 draws per arm and 100 matched groups. The [protocol](PROTOCOL.md) was committed at `eefe2dfc` before these curves were computed. The historical results and full-budget marginals were already known. The analysis verified the strict receipt hashes and validation allowlist at `8d329738421f8a2af78b967beb36d0557be48f8c`, checked both arms' task-group mappings, and ordered each row by the archived draw index.

An arm covers a task if at least one of its selected draws passes the strict check. A strict pass requires compilation, a passing example, and at least one stated theorem with all stated theorems kernel-proved. The draw totals were 1,295/2,160 for centering and 489/2,160 for standardization plus gating. The matrix retained all 24 versus 7 truncations and all 0 versus 7 initial compile timeouts as failures, with no changes to archived verdicts. The first two draws had 159 versus 55 strict passes out of 270 slots.

| Draws per task | First k centered | First k standardized and gated | First-k gap, points | Expected centered | Expected standardized and gated | Expected gap, points | First-k gap minus expected gap, points |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 79/135 (58.52%) | 26/135 (19.26%) | 39.26 [29.10, 49.29] | 59.95% | 22.64% | 37.31 [31.79, 43.07] | 1.94 [−6.98, 10.14] |
| 2 | 88/135 (65.19%) | 44/135 (32.59%) | 32.59 [23.70, 41.84] | 67.57% | 34.63% | 32.94 [27.34, 38.96] | −0.35 [−7.50, 6.51] |
| 4 | 97/135 (71.85%) | 65/135 (48.15%) | 23.70 [16.44, 31.43] | 72.42% | 46.51% | 25.91 [20.03, 32.23] | −2.20 [−7.08, 2.81] |
| 8 | 102/135 (75.56%) | 73/135 (54.07%) | 21.48 [13.77, 29.55] | 75.71% | 55.95% | 19.76 [13.54, 26.55] | 1.72 [−2.55, 6.15] |
| 16 | 106/135 (78.52%) | 86/135 (63.70%) | 14.81 [7.64, 22.56] | 78.52% | 63.70% | 14.81 [7.64, 22.56] | 0.00 [0.00, 0.00] |

Expectations average each task's exact coverage probability under a uniformly selected k-subset of its 16 archived draws, without replacement. Brackets show pointwise 95% percentile intervals from 20,000 paired resamples of the 100 groups, ordered by group ID before resampling and weighted by the resampled task count. [Aggregate output](coverage.json) contains the exact proportions and intervals for individual arms.

From 1 to 16 draws the first-k gap narrowed by 24.44 points, and the uniform-subset gap narrowed by 22.50 points. Every interval for the first-k gap minus the expected gap includes zero. At 16 draws, **83 tasks passed under both arms, 23 under centering only, 3 under standardization plus gating only, and 26 under neither**. Together, the arms covered 109/135 tasks. Centering covered 106/135 and standardization plus gating covered 86/135, a paired difference of 20/135. At this budget the only subset contains all draws, so both coverage definitions agree exactly.

The original joint endpoint is per draw and also requires that all behavioral checks apply and pass and that erasing the implementation breaks proof checking with passing controls. On the first two draw indices it had bounded totals of **143–159 versus 48–55 joint passes out of 270 slots**. The strict curves give no joint coverage estimates at any budget.

The intervals describe task-group resampling uncertainty conditional on the two archived checkpoints. The seed was chosen following an earlier failure. The arms use the same hardware model and change both scaling and gating. The archived runs differ in realized training tokens and restart history, and the original starting-weight file digest was not recorded in their manifests. Seed-to-seed variation, generalization to new draws and a gating-only effect remain unmeasured. H41A uses ordinary standardization versus centering on four fresh seeds and has a separate readiness rule. [H41B source report](../41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md)

## Implementation tests

[The wrapper](guard_launcher.py) renders the digest-checked frozen launcher with fail-closed GPU query handling and a verified skip. Device admission requires a successful empty compute-process query before acquiring the owner lock and again before each child. Before skipping a run, the wrapper requires a matching `RUN_DONE` record and no `ABORT.json`. It checks that the receipt files and all four artifacts are regular files within the run directory. It validates the four distinct manifest entries and checks their digests using the original manifest bytes. Any failure stops the sequence for reconciliation. The [Experiment 41 checker](../41_paired_h200_grpo_joint_validation_start_30Dec2026/scripts/check_pair_receipts.py) separately verifies the full training and decode records. Read-only mode requires a successful inventory and prints UUIDs of occupied devices without process IDs. The pinned launcher supplies the training and decode commands, start-file and software checks, lock, run order, and existing process cleanup.

**53 Experiment 42 tests passed**, comprising 17 coverage and receipt tests and 36 launcher tests. The launcher fixtures independently cover query failures at admission and between training and decode, the strict memory boundary, owner lock failure, 20 invalid completion cases, all eight valid skip slots and the frozen pair order. They use synchronous fake children. Live NVIDIA behavior, process-group cleanup and the owner lock on the target host remain unverified. [Test file](../../tests/test_e42_wave6_offline.py)

## H41A remaining live gate

**WIP:** The latest authorized inventory in the supplied receipts, as of 12-31-2026 00:48:17 CST, showed compute processes on 8/8 devices and 0/4 fresh pairs. There is no current host observation in this analysis. The next coordinator command is read-only. Set `H41A_SSH` to the coordinator's existing skampere2 SSH destination and run from the repository root.

```bash
E=experiments/42_h41b_strict_draw_budget_start_01Jan2027
payload=$(python3 -B "$E/guard_launcher.py") &&
  printf '%s\n' "$payload" | ssh "$H41A_SSH" 'bash -s -- --check'
```

Before a supervised launch, require an eligible skampere2 NVIDIA H200, a successful empty compute-process query, strictly more than 140,000 MiB free, the pinned preflight and the registered output root and owner lock. Preserve the existing queue and reconcile any partial attempts. The readiness decision still requires all four paired validation results for seeds 41–44. [Wave 5 dated checkpoint](../41_paired_h200_grpo_joint_validation_start_30Dec2026/CKPT_wave5.md) · [Frozen H41A protocol](../41_paired_h200_grpo_joint_validation_start_30Dec2026/PREREG.md)
