# Joint validation on matched H200 hardware (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md>

**Status:** RUNNING (started 12-31-2026 00:04 CST)
**Last updated:** 12-31-2026 00:09 CST

The [protocol](PREREG.md) excludes the test split. The release check confirmed veribench@1.3 on main at 055833c155. CPU scoring has not started.

| Phase | State | Coverage |
|---|---|---|
| Fresh standard and centered training | BLOCKED | 0/4 pairs. No idle H200 on skampere2 |
| Historical H200 gated seed 2 | DONE, generation only | 2,160/2,160 responses from the earlier queue |
| Validation scoring and joint endpoint | PENDING | No new results |

**TLDR-end:** [rl-4-code-verification: Wave 4] The seed-2 check cannot replace the four fresh pairs.
