# Wave 5 H41A offline verification (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/CKPT_wave5.md>

**TLDR:** The four registered H200 pairs remain pending. The offline checker validates all eight training and decode slots before any H41A outcome analysis. The last dated inventory showed eight occupied devices.

**Status as of 12-31-2026:** Offline implementation tested. H41A live execution and scoring are WIP.

## Scientific evidence

| Comparison | Evidence | Scope |
|---|---|---|
| H41A, fresh seeds 41–44 | 0/8 runs and 0/4 pairs in the supplied record. Paired gain unavailable. | The [preregistered](PREREG.md) readiness rule requires all four paired validation results. |
| H41B, selected seed 2 | Previously reported 143–159 versus 48–55 joint passes out of 270 on veribench@1.3 validation. The lower bound on the difference was +32.59 percentage points (95% task-group interval [23.90, 41.42]). | Centering versus standardization plus gating on one selected seed. [Wave 4 results](results.md) |

Wave 5 used the dated [final inventory](expt_v1/results/capacity_final.json) at 00:48:17 CST. All 8 H200s had a compute process, including GPU 5 at 0% utilization. The [ownership checkpoint](CKPT_wave4.md) records an existing experiment 29 seed-3 queue on GPU 5 under its original owner and no fresh Wave 4 trainer or Slurm job at cutoff. Current ownership, capacity and installed input files are unverified. The dated [training receipt](expt_v1/results/training.json) corroborates the pinned starting-weight and trainer hashes for that preflight. Its prompt digest pertains to seed 2. The 222-task test split remained sealed.

## Offline implementation

The [checker](scripts/check_pair_receipts.py) reads the pinned source at `6411b70970a5db3509e65facbbe77701d4b80c60`. It verifies the dated evidence and exposes the registered order, training draw limit of 6,144 and generated-token ceiling of 75,497,472 per arm. For an authorized local copy of the native launcher output, it requires all four artifact checksums, the matching manifest, all 48 updates, a complete rollout grid with the registered draw seeds, and every slot in the 135 × 16 validation decode grid. It compares training prompt hashes and task order between arms, compares system and user hashes on validation, and reports observed token sums and failure coverage. A saved failure, uncertain attempt, foreign slot or mismatch calls for reconciliation. The checker does not modify attempts or compute endpoint scores. Its receipt verification covers training and decoding. Strict and joint validation still require their registered evidence.

The [offline suite](../../tests/test_e41_wave5_offline.py) passed 37 tests covering the eight arms, one production-size grid, paired order, caps, gate limits, missing and altered receipts, both arm schedules and preservation of failed attempts. The launcher tests use synchronous fake children and synthetic NVIDIA command output. They exercise the control flow and argument wiring. Live process-group behavior, installed software and GPU telemetry were outside the test. The frozen shell can treat an empty result from a failed compute-process query as idle. Separately, its checksum skip can accept a shorter list of valid checksums. The checker rejects the shortened list. Carry both findings into the live eligibility decision.

From the repository root, the offline commands are:

```bash
E=experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026
python3 "$E/scripts/check_pair_receipts.py"
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_e41_wave5_offline.py
```

To check a local copy of the authorized H41A run tree, add `--runs /path/to/rl4cv_41_pairs` to the checker command. The receipt exit codes are 0 for all four matching training/decode pairs, 1 for missing slots and 2 for evidence requiring reconciliation. A zero exit code covers receipt consistency. The live hardware, owner lock and start-file attestations come from the supervised preflight.

## Remaining live gate

The coordinator can begin the next authorized live check with the original read-only commands below. The shell preflight checks the actual starting weight and trainer files and both task-list hashes. The inventory requires successful NVIDIA process and GPU queries. Confirm the H41A output root and owner lock before proceeding. Require an eligible skampere2 H200 with a successful empty compute-process query and strictly more than 140,000 MiB free. Preserve the existing seed-3 queue and any H41A partial attempts. Reconcile the launcher query-error behavior before using its idle result as live evidence. See the [frozen runbook](expt_v1/cc.md#reproduce-the-run) for the launch command after eligibility is established.

```bash
E=experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026
git show "6411b70970a5db3509e65facbbe77701d4b80c60:$E/scripts/run_pairs.sh" |
  ssh brando9@skampere2.stanford.edu 'bash -s -- --check'
git show "6411b70970a5db3509e65facbbe77701d4b80c60:$E/scripts/capacity.py" |
  ssh brando9@skampere2.stanford.edu 'python3 -'
```
