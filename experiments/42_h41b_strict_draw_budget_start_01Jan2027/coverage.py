"""Rebuild both H41B strict matrices and report only aggregate draw-budget outcomes."""

from collections import Counter, defaultdict
import csv
from fractions import Fraction
import io
import json
from math import comb
import random

from receipts import SOURCE, RESULTS, VALIDATION_IDS, blob, checked

DRAWS = 16
BUDGETS = (1, 2, 4, 8, 16)
REPLICATES = 20_000
BOOTSTRAP_SEED = 4101
ARMS = ("dr", "gate")
METRICS = (
    "prefix_dr", "prefix_gate", "uniform_dr", "uniform_gate",
    "prefix_delta", "uniform_delta", "prefix_minus_uniform_delta",
)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def strict_matrix(data, tasks, timeouts, totals):
    """Return task-indexed binary rows, group assignments and flag accounting."""
    tasks = set(tasks)
    cells = {}
    archived_covered = set()
    groups = {}
    counts = Counter()
    for row in csv.DictReader(io.StringIO(data)):
        task, draw = row["task_id"], int(row["k"])
        key = (task, draw)
        require(task in tasks and 0 <= draw < DRAWS and key not in cells,
                "Foreign or duplicate strict slot")
        group = row["group_id"]
        require(group and groups.setdefault(task, group) == group, "Inconsistent task group")
        require(all(row[field] in ("0", "1") for field in ("strict", "truncated", "compiles")),
                "Missing or nonbinary strict receipt")
        archived = int(row["strict"])
        truncated = row["truncated"] == "1"
        timeout = key in timeouts
        stated, proved, examples = (int(row[field]) for field in ("stated", "proved", "examples"))
        require(0 <= proved <= stated and examples >= 0, "Invalid compiler counts")
        require(archived == int(row["compiles"] == "1" and examples > 0 and stated == proved > 0),
                "Archived strict verdict disagrees with its receipt")
        if archived:
            archived_covered.add(task)
        counts.update(
            strict=archived,
            strict_first=archived if draw < 2 else 0,
            truncated=int(truncated),
            timeouts=int(timeout),
            timeouts_first=int(timeout and draw < 2),
            truncated_archived_passes=int(truncated and archived),
        )
        require(not (timeout and archived), "Archived timeout was scored as a pass")
        cells[key] = int(archived and not (truncated or timeout))

    require(len(cells) == len(tasks) * DRAWS, "Incomplete strict matrix")
    require(timeouts <= cells.keys(), "Foreign timeout slot")
    matrix = {task: tuple(cells[task, k] for k in range(DRAWS)) for task in tasks}
    for field in ("strict", "strict_first", "truncated", "timeouts", "timeouts_first"):
        require(counts[field] == totals[field], f"Archived {field} total mismatch")
    counts["archived_tasks_with_pass"] = totals["tasks_with_pass"]
    require(len(archived_covered) == totals["tasks_with_pass"], "Archived covered-task total mismatch")
    counts["actual_strict_passes"] = sum(map(sum, matrix.values()))
    return matrix, groups, dict(counts)


def load():
    tasks_raw = checked(
        blob(VALIDATION_IDS), "666d6d6b31cb3f736d8ca0eee625ff5ad5ea31efa7e0ce3a10c350091848c84d"
    ).decode().splitlines()
    tasks = sorted(set(tasks_raw))
    require(len(tasks) == len(tasks_raw) == 135, "Invalid validation allowlist")

    ledger = {}
    for line in blob(f"{RESULTS}/receipts.sha256").decode().splitlines():
        digest, name = line.split("  ", 1)
        require(name not in ledger, "Duplicate receipt digest")
        ledger[name] = digest

    def read(name):
        return checked(blob(f"{RESULTS}/{name}"), ledger[name])

    summary = json.loads(blob(f"{RESULTS}/summary.json"))
    centered_compiles = json.loads(read("dr/compiles.json"))
    require(len(centered_compiles) == DRAWS and all(not shard["timeouts"] for shard in centered_compiles.values()),
            "Unexpected centered compiler timeout evidence")
    gated_timeouts = json.loads(read("decode.json"))["gate_timeouts"]
    require(all(row["stage"] == "initial_compile" and row["seconds"] == 600 for row in gated_timeouts),
            "Unexpected gated timeout stage or time limit")
    require(len({row["call"] for row in gated_timeouts}) == len(gated_timeouts), "Duplicate timeout call")
    timeout_slots = {(row["task_id"], row["k"]) for row in gated_timeouts}
    require(len(timeout_slots) == len(gated_timeouts), "Duplicate timeout slot")

    dr, dr_groups, dr_counts = strict_matrix(read("dr/strict.csv").decode(), tasks, set(), summary["dr"])
    gate, gate_groups, gate_counts = strict_matrix(
        read("gate/strict.csv").decode(), tasks, timeout_slots, summary["gate"]
    )
    require(dr_groups == gate_groups and len(set(dr_groups.values())) == 100, "Validation groups mismatch")
    joint = {arm: [summary[arm]["lower"], summary[arm]["upper"]] for arm in ARMS}
    return dr, gate, dr_groups, {"dr": dr_counts, "gate": gate_counts}, joint


def favorable_subsets(successes, k):
    return comb(DRAWS, k) - comb(DRAWS - successes, k)


def paired_numerators(dr, gate):
    """Scale both prefix outcomes by the subset denominator to keep all sums exact."""
    for k in BUDGETS:
        subsets = comb(DRAWS, k)
        prefix_dr = subsets * any(dr[:k])
        prefix_gate = subsets * any(gate[:k])
        uniform_dr = favorable_subsets(sum(dr), k)
        uniform_gate = favorable_subsets(sum(gate), k)
        prefix_delta = prefix_dr - prefix_gate
        uniform_delta = uniform_dr - uniform_gate
        yield (prefix_dr, prefix_gate, uniform_dr, uniform_gate,
               prefix_delta, uniform_delta, prefix_delta - uniform_delta)


def percentile(sorted_values, q):
    index = q * (len(sorted_values) - 1)
    lower = int(index)
    return sorted_values[lower] + (index - lower) * (
        sorted_values[min(lower + 1, len(sorted_values) - 1)] - sorted_values[lower]
    )


def bootstrap(dr, gate, groups, replicates=REPLICATES):
    ordered_groups = sorted(set(groups.values()))
    sizes = Counter(groups.values())
    grouped = defaultdict(lambda: [0] * (len(METRICS) * len(BUDGETS)))
    for task, group in groups.items():
        index = 0
        for row in paired_numerators(dr[task], gate[task]):
            for value in row:
                grouped[group][index] += value
                index += 1

    columns = tuple(zip(*(grouped[group] for group in ordered_groups)))
    widths = tuple(comb(DRAWS, k) for k in BUDGETS for _ in METRICS)
    intervals = [[] for _ in columns]
    rng = random.Random(BOOTSTRAP_SEED)
    group_count = len(ordered_groups)
    group_sizes = [sizes[group] for group in ordered_groups]
    for _ in range(replicates):
        multiplicities = Counter(rng.randrange(group_count) for _ in range(group_count))
        drawn = tuple(multiplicities.items())
        n = sum(group_sizes[group] * count for group, count in drawn)
        for values, width, estimates in zip(columns, widths, intervals):
            total = sum(values[group] * count for group, count in drawn)
            estimates.append(100 * total / (n * width))

    table = {}
    for budget_index, k in enumerate(BUDGETS):
        table[k] = {}
        for metric_index, name in enumerate(METRICS):
            j = budget_index * len(METRICS) + metric_index
            total = sum(columns[j])
            width = widths[j]
            exact = Fraction(total, len(groups) * width)
            values = sorted(intervals[j])
            table[k][name] = {
                "pct_or_pp": 100 * float(exact),
                "exact_share": str(exact),
                "ci95_pct_or_pp": [percentile(values, 0.025), percentile(values, 0.975)],
            }
            if name in ("prefix_dr", "prefix_gate"):
                table[k][name]["covered_tasks"] = total // width
    return table


def full_budget(dr, gate):
    pairs = Counter((any(dr[task]), any(gate[task])) for task in dr)
    return {
        "both": pairs[True, True],
        "centered_only": pairs[True, False],
        "standardized_gated_only": pairs[False, True],
        "neither": pairs[False, False],
    }


def analyze():
    dr, gate, groups, counts, joint = load()
    return {
        "source": SOURCE,
        "benchmark": "veribench@1.3",
        "split": "validation",
        "h41b_training_seed": 2,
        "tasks": len(groups),
        "groups": len(set(groups.values())),
        "draws_per_task_per_arm": DRAWS,
        "bootstrap": {"replicates": REPLICATES, "seed": BOOTSTRAP_SEED},
        "receipt_accounting": counts,
        "strict_task_coverage": bootstrap(dr, gate, groups),
        "full_budget_paired_counts": full_budget(dr, gate),
        "archived_joint": {"draw_slots_per_arm": 270, "pass_bounds": joint},
    }


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2, sort_keys=True))
