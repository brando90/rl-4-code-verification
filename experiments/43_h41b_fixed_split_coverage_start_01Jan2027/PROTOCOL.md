# H41B fixed split of 16 draws (01-01-2027)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/43_h41b_fixed_split_coverage_start_01Jan2027/PROTOCOL.md>

**TLDR:** Test whether allocating some of the 16 draws to standardization plus gating improves strict task coverage over using all 16 draws from centering on the archived H41B validation panel.

## Question and decision

Can one task-independent allocation of 16 draws between the two H41B seed-2 methods improve expected coverage? Favor a mixed policy for further validation only if the lower endpoint of its two-sided 95% paired group bootstrap interval for the held-out difference from all-centered is strictly positive. A lower endpoint at or below zero, or selection of all-centered in every original fold, fails this gate. A nonpositive held-out point estimate falsifies a positive gain on this panel. A data or implementation check failure blocks the result. All-standardized-and-gated is the second comparator.

## Data and estimand

Use Experiment 42's validation-only `load()` reader from project commit `597d37a1004abdd6c1a27d7a9acbf4ce099882de`, which reads pinned local artifacts from `8d329738421f8a2af78b967beb36d0557be48f8c`. Rebuild both veribench@1.3 H41B validation matrices (135 tasks × 16 draws per arm, 100 shared groups). Keep timeouts and truncations as failures. Use only the authorized H41B validation receipts. H41A, train and the sealed test are outside scope. Verify the published pure endpoints, 106 centered and 86 standardized and gated, and the 109-task union ceiling before estimating the policy. The panel and endpoints were previously exposed. This is a retrospective reanalysis.

For each task with `s_c` and `s_g` strict passes in the respective arms, evaluate all 17 integer allocations `k` centered and `16 − k` standardized and gated. Expected coverage is

```
1 − [C(16 − s_c, k) / C(16, k)] × [C(16 − s_g, 16 − k) / C(16, 16 − k)].
```

The two uniformly sampled subsets are independent across arms and sampled without replacement within each arm. `C(n, k) = 0` when `k > n`. No independence of strict outcomes across draws is needed for this finite-archive expectation. Score each task equally. Use exact arithmetic for selection and break every tie toward more centered draws. Show all 17 full-panel expectations for description. In each of 100 folds, choose a single allocation on 99 groups and apply it to all tasks in the omitted group. Pool held-out expectations over the 135 tasks and report the fold allocation counts. Against each pure policy, sum the positive and negative parts of the paired task differences separately, reporting gains, losses as positive magnitudes, and their net in expected tasks and percentage points.

## Uncertainty

Use 20,000 paired resamples of 100 groups with replacement, sampled by `random.Random(4301)` on sorted group IDs. Rerun selection for each sampled group ID using the multiplicities of the other IDs and excluding every copy of that held-out ID. Score the held-out group with its full multiplicity and divide each pooled estimate by the resampled task count, including repeats. An empty selection set has equal scores for all allocations and follows the usual tie rule. Report linearly interpolated 2.5th and 97.5th percentiles for held-out paired net differences from both pure policies. These intervals are conditional on the archived draws and checkpoints and reflect task-group composition and reselection. They do not estimate variation over training seeds or fresh model draws.
