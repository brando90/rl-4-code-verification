# Experiment 40. Seed 0 on veribench@1.3 validation (12-30-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/results.md>

**Status:** RUNNING (started 12-30-2026, 23:04 UTC)
**Last updated:** 12-30-2026, 23:21 UTC

As of 12-30-2026 the prior queue finished generation after its watcher stopped. The [analysis lock](https://github.com/brando90/rl-4-code-verification/commit/471ce33b2433a2ff62c9be9ccfe2e686504f0731) predates scoring. [Frozen plan](PREREG.md).

| Phase | State | Evidence |
|---|---|---|
| Generation by earlier queue | DONE | 2,160 lines on disk |
| Training harvest | DONE | 48/48 updates, 6,144 rollouts, 14,936,821 generated tokens |
| Validation scoring and diagnostics | IN PROGRESS | 135 matched task IDs and prompt hashes, 16 candidate and 32 standard draws each |
| Paired inference | PENDING | 100 groups |

The [training receipt](expt_v1/results/training.json) shows 922/2,048 strict successes in updates 33–48. The maximum mismatch share was 0.1274% (1% limit). The trainer assigned zero to 24/6,144 unresolved training scores. These remain in the denominator.

**TLDR-end:** [rl-4-code-verification: Wave 3] Validation scoring is running on skampere1 CPUs.
