# Does removing group scaling help a successful seed? Experiment 40 (12-30-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md>

**Status:** COMPLETE
**Last updated:** 12-31-2026 00:16 UTC

**Seed 0 showed no clear strict improvement. Even its most favorable joint count, 123/270, fell below the standard run’s 130 observed passes.** On public veribench@1.3 validation the change was **+0.42 points, 95% interval [-3.69, +4.59], p=0.85702**. This is one training-seed pair on different hardware. We did not evaluate the 222 test tasks. The [file-access deviation](#recovery-and-file-access) is documented below.

[Analysis plan committed before scoring](https://github.com/brando90/rl-4-code-verification/blob/471ce33b2433a2ff62c9be9ccfe2e686504f0731/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/PREREG.md) · [Reproduction](README.md) · [Numbers](expt_v1/results/summary.json) · [Companion document](https://docs.google.com/document/d/1TvlWon2UJFXfk8Ppk74wASK8TSEbsg3QHdgC83zgUJw/edit)

## Evidence

| Phase | State | Measurement |
|---|---|---|
| Training harvest | DONE | 48/48 updates, 6,144 rollouts, 14,936,821 generated tokens |
| Logged scoring | DONE | 2,160/2,160 candidate draws, 4,320/4,320 archived comparator draws, zero missing |
| One paired test | DONE | 135 tasks in 100 groups. H40 did not meet the decision rule |
| Hidden behavior and proof dependence | DONE | 107/270 joint passes, bounds 107–123 of 270 |

## Primary comparison

Group relative policy optimization (GRPO) centers the rewards in each group, then divides by the group standard deviation. The Dr.GRPO variant here omits that division. We compared seed 0 because standard training already performed well. Selecting only seeds 2 and 3 after observing poor performance could make an ordinary rerun look like a rescue.

| Qwen3-1.7B at update 48 | Strict passes | 95% group bootstrap interval |
|---|---|---|
| [Standard, A100](expt_v1/results/standard.csv) | 2,154/4,320 (49.86%) | [41.69, 57.72]% |
| [Dr.GRPO, H200](expt_v1/results/dr.csv) | 1,086/2,160 (50.28%) | [42.18, 58.01]% |

Both arms used the same 135 prompts. A strict pass compiles, passes its examples and proves every stated theorem, with at least one required. We estimated pass@1 by averaging all draws per task (32 standard, 16 Dr.GRPO), then weighting tasks equally. No differential testing or formal specification coverage judging was used.

The paired change was +0.42 points, 95% interval [-3.69, +4.59], p=0.85702. We resampled 100 task groups with replacement 20,000 times. In 85,702/100,000 two-sided group sign flips the absolute sum was at least as large as observed. We added one to each count. This was the only planned inferential comparison (alpha 0.05). The test assumes symmetric group differences under the null. The interval conditions on these trained models and excludes seed variability.

Across Dr.GRPO seeds 0, 2 and 3, the strict mean was 57.55% (sample standard deviation 6.41 points). Counts were 1,086, 1,295, 1,348 out of 2,160 each. Seeds 2 and 3 are historical, selected failures. The original experiment 29 joint prediction still failed because gating missed its threshold.

## Descriptive checks

- The [compiler evidence](expt_v1/results/compiler.json) covers 4,323 logged invocations. The frozen scorer classified 7 initial-compile timeouts as failed compiles. All had a recorded score and stayed in the denominator. All source, setup and stream hashes for the finalized validation scores matched. The audit used 694 further Lean invocations. All 694 source snapshots matched their hashes. There were 123 expected proof failures after target erasure and four hidden-test evaluation errors.
- [Training](expt_v1/results/training.json) reached 922/2,048 strict passes during updates 33–48. The largest mismatch share was 0.1274% (1% limit). All 24 unresolved training scores received zero among 6,144 rollouts. There were no nonfinite parameter events. [Hashes](expt_v1/results/training.sha256)
- The candidate had 9/2,160 truncated draws. Of its strict files, 1/1,086 proved at least three theorems.
- [Audit](expt_v1/results/audit.csv) used draws 0 and 1 for every task. Of 270 slots, 134 passed strict verification (134 unique task/source pairs). Hidden tests applied in full to 116/134. Of those, 116 passed every check. Across all applicable checks, 1,446/1,446 passed. The remaining 18 had incomplete coverage. Four returned a hidden-test evaluation error and 14 returned partial results without an error. All 134 passed both erasure controls.
- Lean 4.22.0 checked the original and theorem-free erased controls first. Replacing the implementation with an uninterpreted constant broke proofs in 123/134 evaluable strict files. Eleven files remained provable after erasure. Proof dependence does not establish specification completeness.
- There were 107/270 joint passes (39.63%). Counting unknowns either way gives [39.63%, 45.56%]. Of 18 files without fully applicable hidden tests, two also survived erasure. Those two cannot pass the joint check, leaving 16 unknowns. Even the upper count of 123 is below the [historical standard run](../39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/results.md) with 130 observed passes plus two unmapped. These bounds reflect missing outcomes only. They do not quantify sampling uncertainty.

## Chronology and limitations

Generation finished on 12-30-2026 before registration. The prior watcher had already exited. The baseline was known. We committed the plan at `471ce33b` before scoring and did not change it. Hardware and token budgets differ. This comparison cannot identify the causal effect of scaling, establish performance on unseen test tasks or replace matched training replications.

**ICML 2027 disclosure.** Yes, the paper analyzes newly generated model data. This experiment locked the analysis after generation and before scoring. The plan is an internal dated record. No anonymous public URL is claimed.

## Recovery and file access

At 23:59 UTC on 12-30-2026 the CPU budget expired with 15 complete shards (2,025 draws). Draw index 14 lacked a final CSV. Its incomplete logs contained 124 finished initial compiles, two initial-compile timeouts and one interrupted kernel compilation. We preserved these records and retried this one shard under the infrastructure exception in the original plan. The [retry record](expt_v1/results/retry.json) records the source hashes of the 15 partition receipts. The [recovery script](scripts/recover_shard.py) uses the identical sources, public reference index, scoring code, limits and proof policy. It partitions the 135 tasks deterministically into 15 disjoint sets of nine and joins only the scorer's task rows. It takes no best-of-retry score. The other 15 shards are reused unchanged.

The frozen scoring CLI builds its lookup table by analyzing all 896 public Lean references before mapping the validation job. The local split check also read source and gold files across splits for hashing and failed against an unpinned checkout. **Protocol deviation.** Both operations read public files associated with the test split despite the plan’s no-access rule. No test prompt was sent to a model, no test prediction was scored, and no test outcome entered the analysis. The scoring panel was restricted to the hashed validation allowlist.

## Minute-45 handoff on 12-30-2026

At 23:48:46 UTC, skampere1 CPU driver PID 2994842 had written 9/16 complete shards. We archived all 1,215/2,160 finalized scores at that time in `/lfs/skampere1/0/brando9/rl4cv_e40_471ce33b/cutoff_20261230T234846Z.tar.gz`. The [snapshot](expt_v1/results/cutoff.json) records per-shard digests. Draw indices 1, 5, 8, 9, 10, 13, 14 had no final files yet. There was no interim estimate. Completion was tracked by exit notifications after the cutoff.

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

**TLDR-end:** [rl-4-code-verification: Wave 3] The two selected rescues do not establish a general benefit. Seed 0 failed the prespecified improvement rule. New paid API spend was $0.00.
