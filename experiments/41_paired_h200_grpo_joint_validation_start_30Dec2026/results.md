# Joint validation on matched H200 hardware (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md>

**Status:** RUNNING (started 12-31-2026 00:04 CST)
**Last updated:** 12-31-2026 00:29 CST

The [protocol](PREREG.md) excludes the test split. The release check confirmed veribench@1.3 on main at 055833c155. The plan was committed at [bbd22fed](https://github.com/brando90/rl-4-code-verification/commit/bbd22fed8ad9d24be5b59d0475f333d3f0828fe4) before new scoring. The earlier queue generated the control before this plan.

| Phase | State | Coverage |
|---|---|---|
| Fresh standard and centered training | BLOCKED | 0/4 pairs. No idle H200 on skampere2 |
| Historical H200 gated seed 2 | DONE, generation only | 2,160/2,160 responses from the earlier queue |
| Archived Dr.GRPO | DONE | Reproduced 1,295/2,160 strict. Joint bounds 143–159/270 after 777 probe calls |
| New H200 control | IN PROGRESS | 140/144 scored partitions (2,100/2,160 draws) at 00:29 CST. Both audit indices complete for strict scores. No interim rate |

## Primary comparison

As of 12-31-2026 00:26 CST, [all eight H200s were in use](expt_v1/results/capacity.json). The fresh comparison has 0/8 runs and 0/4 pairs. Each arm has a fixed cap of 6,144 training draws and 75,497,472 generated tokens. Each would use 2,160 validation draws and 270 joint checks. There is no paired estimate, interval or p-value. The [launcher](scripts/run_pairs.sh) passed its read-only preflight on skampere2. We left the earlier seed-3 trainer alone.

## Training and scoring checks

As of 12-31-2026 00:20 CST, the [training records](expt_v1/results/training.json) show 48/48 updates on each arm, the same 539 prompt hashes and the same Qwen3-1.7B supervised starting checkpoint on skampere2. Each run generated 6,144 retained training draws. The gate run resumed from update 16. We used the last log row and last 128 draws per update, retaining 48 of 50 logged updates for gating and all 48 for centering. Two superseded update records do not add training replicates.

| Seed 2 on NVIDIA H200 | Center only (Dr.GRPO) | Standardize and gate |
|---|---:|---:|
| Generated training tokens | 13,331,147 | 21,087,309 |
| Unresolved training scores | 44/6,144 | 92/6,144 |
| Maximum token mismatch in one update | 0.1218% | 0.9772% |
| Updates over the 1% limit | 0/48 | 0/48 |
| Peak gradient norm | 0.1231 | 1.1187 |

Both use vLLM 0.30.0, PyTorch 2.13.0+cu130, Transformers 5.17.0 and TRL 1.16.0. The host trainer at 87598e19 differs from the tracked version in port defaults, an unused mode alias and the absence of the optional theorem floor (disabled in the tracked recipe). The previous appendix called 0.0737 the maximum gradient norm. It is the last eight-update mean. The maximum was 0.1231. Both training histories were already complete. We did not rerun baseline fitting or one-batch overfitting.

The CPU scorer checked both 135 × 16 grids, matching system and user prompt hashes. It materialized a validation-only index after checking all 135 reference files against the split manifest. The frozen scoring script receives both this index and a partition of the validation pack. The joint audit reconstructs tests from those same files. Each partition contains 15 tasks at one draw index. The 600-second initial compile limit is unchanged.

**TLDR-end:** [rl-4-code-verification: Wave 4] The seed-2 check cannot replace the four fresh pairs.
