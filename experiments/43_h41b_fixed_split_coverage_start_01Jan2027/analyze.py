"""Estimate held-out strict validation coverage under a 16-draw H41B allocation."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import comb, lcm
from pathlib import Path
import random
from runpy import run_path
from statistics import quantiles
import sys


E42 = Path(__file__).resolve().parents[1] / "42_h41b_strict_draw_budget_start_01Jan2027"
READER_COMMIT = "597d37a1004abdd6c1a27d7a9acbf4ce099882de"
DRAWS = 16
ALLOCATIONS = tuple(range(DRAWS + 1))  # Index is the number of centered draws.
SUBSET_PAIRS = tuple(comb(DRAWS, k) * comb(DRAWS, DRAWS - k) for k in ALLOCATIONS)
UNIT = lcm(*SUBSET_PAIRS)
SCALES = tuple(UNIT // pairs for pairs in SUBSET_PAIRS)
REPLICATES = 20_000
SEED = 4301
BASELINES = {"all_centered": DRAWS, "all_standardized_gated": 0}


def archive_reader():
    """Load the unchanged sibling reader without shadowing an installed coverage module."""
    sys.path.insert(0, str(E42))
    try:
        return run_path(str(E42 / "coverage.py"))
    finally:
        sys.path.pop(0)


def task_scores(centered_successes, gated_successes):
    """Return exact coverage for every allocation in units of 1 / UNIT tasks."""
    return tuple(
        UNIT - scale * comb(DRAWS - centered_successes, k) * comb(DRAWS - gated_successes, DRAWS - k)
        for k, scale in zip(ALLOCATIONS, SCALES)
    )


def weighted_totals(group_scores, counts):
    return tuple(sum(score * count for score, count in zip(column, counts)) for column in zip(*group_scores))


def fold_allocations(group_scores, counts):
    """Choose once for each observed group ID, excluding its entire multiplicity."""
    totals = weighted_totals(group_scores, counts)
    for group, copies in enumerate(counts):
        if copies:
            omitted_scores = group_scores[group]
            # max keeps the first candidate on an exact tie.
            k = max(reversed(ALLOCATIONS), key=lambda k: totals[k] - copies * omitted_scores[k])
            yield group, k


def bootstrap(group_scores, sizes, replicates=REPLICATES):
    rng = random.Random(SEED)
    n_groups = len(group_scores)
    estimates = {name: [] for name in BASELINES}
    for _ in range(replicates):
        sampled = Counter(rng.randrange(n_groups) for _ in range(n_groups))
        counts = tuple(sampled[group] for group in range(n_groups))
        n_tasks = sum(size * count for size, count in zip(sizes, counts))
        selected = sum(group_scores[g][k] * counts[g] for g, k in fold_allocations(group_scores, counts))
        for name, k in BASELINES.items():
            pure = sum(row[k] * count for row, count in zip(group_scores, counts))
            estimates[name].append(100 * (selected - pure) / (n_tasks * UNIT))

    intervals = {}
    for name, values in estimates.items():
        cutpoints = quantiles(values, n=40, method="inclusive")
        intervals[name] = [cutpoints[0], cutpoints[-1]]
    return intervals


def measure(score, n_tasks):
    return {"expected_tasks": str(Fraction(score, UNIT)), "percent_or_pp": 100 * score / (UNIT * n_tasks)}


def compare(paired_scores, k, n_tasks):
    deltas = [row[selected] - row[k] for row, selected in paired_scores]
    return {
        "gain": measure(sum(max(delta, 0) for delta in deltas), n_tasks),
        "loss": measure(sum(max(-delta, 0) for delta in deltas), n_tasks),
        "net": measure(sum(deltas), n_tasks),
    }


def analyze():
    reader = archive_reader()
    centered, gated, groups, counts, _ = reader["load"]()
    paired_endpoints = reader["full_budget"](centered, gated)
    if paired_endpoints != {"both": 83, "centered_only": 23, "standardized_gated_only": 3, "neither": 26}:
        raise ValueError("Published H41B endpoints or union did not reproduce")

    task_groups = defaultdict(list)
    for task, group in groups.items():
        task_groups[group].append(task_scores(sum(centered[task]), sum(gated[task])))
    grouped = [task_groups[group] for group in sorted(task_groups)]
    group_scores = [tuple(map(sum, zip(*rows))) for rows in grouped]
    original_counts = (1,) * len(grouped)
    totals = weighted_totals(group_scores, original_counts)
    if (totals[DRAWS], totals[0]) != (106 * UNIT, 86 * UNIT) or max(totals) > 109 * UNIT:
        raise ValueError("Allocation scores disagree with pure endpoints or exceed the union ceiling")

    folds = dict(fold_allocations(group_scores, original_counts))
    allocations = Counter(folds.values())
    n_tasks = len(groups)
    paired_scores = [(row, k) for group, k in folds.items() for row in grouped[group]]
    intervals = bootstrap(group_scores, list(map(len, grouped)))
    return {
        "reader_commit": READER_COMMIT,
        "receipt_commit": reader["SOURCE"],
        "benchmark": "veribench@1.3",
        "split": "validation",
        "h41b_training_seed": 2,
        "tasks": n_tasks,
        "groups": len(grouped),
        "draws_per_task_per_arm": DRAWS,
        "receipt_accounting": counts,
        "pure_policy_overlap": paired_endpoints,
        "union_tasks": n_tasks - paired_endpoints["neither"],
        "panel_allocations": [
            {"centered_draws": k, "standardized_gated_draws": DRAWS - k, **measure(totals[k], n_tasks)}
            for k in ALLOCATIONS
        ],
        "held_out": {
            "allocation_group_counts": dict(allocations),
            "coverage": measure(sum(row[k] for row, k in paired_scores), n_tasks),
            "versus": {
                name: {**compare(paired_scores, k, n_tasks), "net_ci95_pp": intervals[name]}
                for name, k in BASELINES.items()
            },
        },
        "bootstrap": {"replicates": REPLICATES, "seed": SEED},
        "favor_mix_for_further_validation": (
            any(0 < k < DRAWS for k in allocations) and intervals["all_centered"][0] > 0
        ),
    }


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
