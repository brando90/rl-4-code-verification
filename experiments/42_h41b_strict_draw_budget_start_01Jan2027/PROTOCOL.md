# H41B strict coverage by draw budget (01-01-2027)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/42_h41b_strict_draw_budget_start_01Jan2027/PROTOCOL.md>

**TLDR:** Compare fixed-prefix and uniform-subset strict validation coverage for the two archived H41B seed-2 arms across five draw budgets.

**As of 01-01-2027:** This protocol precedes Wave 6 coverage calculations. The H41B scores, full-budget marginals and separate joint results were already known. This is a retrospective descriptive analysis without a new readiness criterion or a confirmatory test.

## Inputs and accounting

Use commit `8d329738421f8a2af78b967beb36d0557be48f8c` and the dated experiment 41 receipts for veribench@1.3. Read only the validation allowlist, the two strict score grids, their timeout receipts and the published aggregate summary. Verify receipt hashes against the pinned ledger where available. Use the task-group assignments in the strict receipts and require agreement across arms, 135 distinct validation tasks, 100 groups and exactly one scored binary outcome for every task and draw index 0–15 within each arm. Missing, foreign, duplicate or inconsistent slots block reporting.

Use the archived strict verdict (compilation, at least one passing example and at least one stated theorem with every stated theorem kernel-proved). Keep truncated responses and initial compiler timeouts as failures in occupied slots. Check the historical strict totals, first-two-draw strict totals, truncation and timeout counts, and full-budget task totals. Report any difference between the archived verdicts and the explicit treatment of these failure flags. The result contains aggregate counts and rates only.

## Estimands and uncertainty

For k = 1, 2, 4, 8, 16, count the share of the 135 tasks with at least one strict pass among draw indices 0 through k−1. Compare this with the mean per-task expected coverage under a uniformly sampled k-subset without replacement of its 16 archived draws. For a task with s successes, its exact probability is 1 − C(16−s, k)/C(16, k), with C(n, k) = 0 when k > n. The subset expectation needs no independent or identically distributed draws. It describes a finite archive at fixed checkpoints and does not measure new draws. For example, one pass at index 15 gives first-two coverage zero and expected two-draw coverage 2/16. Both definitions coincide for each task at k = 16.

Report both arms, differences (centered minus standardized and gated) and the prefix gap minus the expected gap. Pair by task before aggregating. Resample the 100 groups with replacement 20,000 times with Python's `random.Random(4101)`, using one sequence of sampled groups across arms, budgets and metrics. Divide by the number of tasks in the sampled groups, including repeats. Report pointwise 2.5th and 97.5th percentile intervals with linear interpolation, conditional on these checkpoints and treating validation groups as resampling units. These intervals express sensitivity to group composition. They omit training-seed and checkpoint uncertainty, and carry no simultaneous or confirmatory interpretation.

At k = 16 report both covered, centered only, standardized and gated only, and neither. Also describe the change in each paired gap from k = 1 to 16. Joint success requires additional behavior and proof-dependence evidence and was audited only on indices 0 and 1. Its prior per-draw bounds are separate from strict task coverage. The arms differ in scaling and gating, and seed 2 was selected following a failure. H41A is a separate fresh-seed comparison.
