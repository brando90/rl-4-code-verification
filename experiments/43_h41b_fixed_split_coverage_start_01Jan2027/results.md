# Wave 7 H41B fixed-split validation results (01-01-2027)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/43_h41b_fixed_split_coverage_start_01Jan2027/results.md>

**TLDR:** Every fold selected 16 centered draws, covering 106/135 validation tasks. The paired 95% interval for the selection rule's gain over all-centered was [−2.56, +0.65] percentage points. Keep all-centered as the reference policy for further validation.

## Held-out decision

On veribench@1.3 validation, each of the 100 folds selected one allocation on 99 groups, scored the omitted group, and contributed its tasks to the pooled result. The split was **16 centered and 0 standardized plus gated in 100/100 folds**. Pooled strict coverage was **106/135 tasks (78.52%)**. The table reports gains and losses as positive expected task counts, with percentage points in parentheses. Net is gains minus losses. [Preregistration committed before measurement](https://github.com/brando90/rl-4-code-verification/commit/025927a99656e10b0c7fdd44402ebf2cb1ccadc6)

| Comparator | Comparator coverage | Task gains (pp) | Task losses (pp) | Net tasks (pp) | Paired 95% interval for net (pp) |
|---|---:|---:|---:|---:|---:|
| All centered | 106/135 (78.52%) | 0 (0.00) | 0 (0.00) | 0 (0.00) | [−2.56, +0.65] |
| All standardized plus gated | 86/135 (63.70%) | 23 (17.04) | 3 (2.22) | +20 (+14.81) | [+6.49, +22.46] |

The positive-gain claim failed on this panel, and the lower paired bound was below zero. Favor a mixed policy for further validation only if the held-out lower bound exceeds zero percentage points and a mixed allocation is selected. The 20,000 paired bootstrap resamples used seed 4301 and reran selection. They excluded every copy of the held-out group ID and weighted its score by its sampled multiplicity. The interval can span zero even though the original folds all chose the same allocation, because resampling changes the groups used for selection and can change the chosen split. [Aggregate output](coverage.json)

## All 17 allocations on the full archive

For each task we multiplied the exact probabilities of sampling zero passing draws in the two arms, then took the complement. Subsets are uniform without replacement within each arm and independently sampled across arms. Scores are expected tasks covered out of 135. Allocation selection uses exact arithmetic and resolves ties in favor of more centered draws. The best mixed split on the full panel was **15 centered and 1 standardized plus gated**, with **105.8828125 expected tasks**, or **0.1171875 fewer tasks** than all-centered (−0.0868 percentage points). [Exact fractions](coverage.json)

| Centered draws | Standardized plus gated draws | Expected tasks | Coverage |
|---:|---:|---:|---:|
| 0 | 16 | 86.0000 | 63.7037% |
| 1 | 15 | 97.2617 | 72.0457% |
| 2 | 14 | 100.4353 | 74.3965% |
| 3 | 13 | 102.1227 | 75.6465% |
| 4 | 12 | 103.1791 | 76.4290% |
| 5 | 11 | 103.8747 | 76.9442% |
| 6 | 10 | 104.3483 | 77.2950% |
| 7 | 9 | 104.6806 | 77.5412% |
| 8 | 8 | 104.9227 | 77.7205% |
| 9 | 7 | 105.1083 | 77.8580% |
| 10 | 6 | 105.2603 | 77.9706% |
| 11 | 5 | 105.3939 | 78.0696% |
| 12 | 4 | 105.5189 | 78.1621% |
| 13 | 3 | 105.6407 | 78.2523% |
| 14 | 2 | 105.7620 | 78.3422% |
| 15 | 1 | 105.8828 | 78.4317% |
| 16 | 0 | 106.0000 | 78.5185% |

## Inputs, checks and limits

Experiment 42's validation-only reader at `597d37a1004abdd6c1a27d7a9acbf4ce099882de` rebuilt two complete 135 × 16 binary matrices from the allowlisted receipts pinned at `8d329738421f8a2af78b967beb36d0557be48f8c`. All 24 centered and 7 standardized-plus-gated truncations, and all 0 and 7 respective compiler timeouts, stayed in the budget as failures. Strict passes totaled 1,295 and 489 per 2,160 draw slots. The published endpoints reproduced exactly. Both arms covered 83 tasks, centering alone covered 23, standardization plus gating alone covered 3, and neither covered 26. The verified union ceiling was **109/135 tasks (80.74%)**. [Experiment 42 reader](../42_h41b_strict_draw_budget_start_01Jan2027/coverage.py) · [Published endpoints](../42_h41b_strict_draw_budget_start_01Jan2027/results.md)

This reanalysis uses two archived checkpoints from a selected seed and an exposed validation panel. The interval describes group composition and allocation reselection on that archive. Generalization to fresh seeds or draws and coverage on outcomes requiring joint behavioral and proof-dependence evidence remain unmeasured. Input scope was limited to the H41B validation receipts. H41A, train and the sealed test were excluded.

**All 10 targeted tests passed.** The tests compare all 17 probabilities against subset enumeration, compare all real allocations and held-out folds against independent fraction calculations, exercise flag handling and duplicate group exclusion, check a direct paired-bootstrap reference on synthetic data, and reproduce the committed aggregate. [Analysis](analyze.py) · [Tests](test_analysis.py)

```bash
E=experiments/43_h41b_fixed_split_coverage_start_01Jan2027
python3 -B "$E/analyze.py" | cmp - "$E/coverage.json"
python3 -B -m unittest discover -s "$E" -p test_analysis.py -v
```
