"""Test exact allocation scores, held-out group isolation and the archived analysis."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import comb
import os
from pathlib import Path
import random
import subprocess
import unittest

import analyze


def reference_scores(centered, gated):
    return tuple(
        1 - Fraction(comb(16 - centered, k), comb(16, k)) * Fraction(comb(16 - gated, 16 - k), comb(16, 16 - k))
        for k in range(17)
    )


class AllocationTests(unittest.TestCase):
    def test_all_17_scores_match_enumerated_subsets(self):
        centered = (1, 0, 0, 1) * 4
        gated = (0, 0, 0, 1) * 4
        for k, score in enumerate(analyze.task_scores(sum(centered), sum(gated))):
            failures = [
                sum(not any(row[i] for i in subset) for subset in combinations(range(16), draws))
                for row, draws in ((centered, k), (gated, 16 - k))
            ]
            expected = 1 - Fraction(failures[0] * failures[1], comb(16, k) * comb(16, 16 - k))
            self.assertEqual(Fraction(score, analyze.UNIT), expected, f"centered draws {k}")

    def test_empty_and_certain_success_rows(self):
        self.assertEqual(analyze.task_scores(0, 0), (0,) * 17)
        self.assertEqual(analyze.task_scores(16, 0), (0,) + (analyze.UNIT,) * 16)
        self.assertEqual(analyze.task_scores(0, 16), (analyze.UNIT,) * 16 + (0,))

    def test_exact_ties_choose_more_centered_draws(self):
        rows = [analyze.task_scores(0, 16), analyze.task_scores(0, 16)]
        self.assertEqual(dict(analyze.fold_allocations(rows, (1, 1))), {0: 15, 1: 15})
        self.assertEqual(dict(analyze.fold_allocations(rows, (2, 0))), {0: 16})

    def test_omits_every_copy_of_a_held_out_group(self):
        rows = [analyze.task_scores(1, 0), analyze.task_scores(0, 16)]
        self.assertEqual(dict(analyze.fold_allocations(rows, (1, 2))), {0: 15, 1: 16})
        # Keeping even one copy of group 1 in its own selection set would choose 15.
        totals = analyze.weighted_totals(rows, (1, 1))
        self.assertGreater(totals[15], totals[16])

    def test_gains_and_losses_are_paired_by_task(self):
        paired = [(analyze.task_scores(0, 1), 8), (analyze.task_scores(1, 0), 8)]
        result = analyze.compare(paired, 16, 2)
        self.assertEqual(result["gain"]["expected_tasks"], "1/2")
        self.assertEqual(result["loss"]["expected_tasks"], "1/2")
        self.assertEqual(result["net"]["expected_tasks"], "0")

    def test_bootstrap_reselects_on_paired_groups_with_task_weights(self):
        successes = [[(1, 0), (2, 1)], [(0, 16)], [(1, 2), (0, 1), (0, 2)]]
        sizes = list(map(len, successes))
        rows = [list(zip(*(analyze.task_scores(*pair) for pair in group))) for group in successes]
        actual = analyze.bootstrap([tuple(map(sum, row)) for row in rows], sizes, replicates=41)

        reference = [[reference_scores(*pair) for pair in group] for group in successes]
        estimates = [[], []]
        rng = random.Random(4301)
        for _ in range(41):
            draws = [rng.randrange(3) for _ in range(3)]
            selected = []
            for omitted in draws:
                training = [row for group in draws if group != omitted for row in reference[group]]
                scores = [(sum(row[k] for row in training), k) for k in range(17)]
                _, k = max(scores)
                selected.extend((row, k) for row in reference[omitted])
            for values, baseline in zip(estimates, (16, 0)):
                values.append(100 * sum(row[k] - row[baseline] for row, k in selected) / len(selected))

        # With 41 replicates and inclusive percentiles, indices 1 and 39 are exact.
        for name, values in zip(("all_centered", "all_standardized_gated"), estimates):
            values.sort()
            for observed, expected in zip(actual[name], (values[1], values[39])):
                self.assertAlmostEqual(observed, float(expected), places=12)


class ArchivedAnalysisTests(unittest.TestCase):
    def test_reader_files_match_handoff_commit(self):
        root = analyze.E42.parents[1]
        for filename in ("coverage.py", "receipts.py"):
            path = analyze.E42 / filename
            original = subprocess.check_output(
                ["git", "show", f"{analyze.READER_COMMIT}:{path.relative_to(root)}"], cwd=root,
                env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1"),
            )
            self.assertEqual(path.read_bytes(), original)

    def test_flagged_slots_stay_in_budget_as_failures(self):
        reader = analyze.archive_reader()
        fields = "task_id,group_id,k,strict,truncated,compiles,stated,proved,examples"
        rows = [fields, "t,g,0,1,1,1,1,1,1", "t,g,1,0,0,0,0,0,0"]
        rows.extend(f"t,g,{k},0,0,0,0,0,0" for k in range(2, 16))
        totals = {"strict": 1, "strict_first": 1, "truncated": 1, "timeouts": 1,
                  "timeouts_first": 1, "tasks_with_pass": 1}
        matrix, _, counts = reader["strict_matrix"]("\n".join(rows), {"t"}, {("t", 1)}, totals)
        self.assertEqual(matrix["t"], (0,) * 16)
        self.assertEqual(counts["truncated_archived_passes"], 1)
        self.assertEqual(counts["actual_strict_passes"], 0)

    def test_all_real_splits_and_folds_match_fraction_reference(self):
        reader = analyze.archive_reader()
        centered, gated, groups, counts, _ = reader["load"]()
        self.assertEqual(len(centered), 135)
        self.assertEqual(centered.keys(), gated.keys())
        self.assertTrue(all(len(row) == 16 for matrix in (centered, gated) for row in matrix.values()))
        self.assertEqual(len(set(groups.values())), 100)
        for arm, expected in (("dr", (1295, 24, 0)), ("gate", (489, 7, 7))):
            self.assertEqual(tuple(counts[arm][key] for key in ("actual_strict_passes", "truncated", "timeouts")), expected)

        reference = {task: reference_scores(sum(centered[task]), sum(gated[task])) for task in groups}
        expected_table = [sum(row[k] for row in reference.values()) for k in range(17)]
        recorded_table = self.recorded["panel_allocations"]
        self.assertEqual([row["centered_draws"] for row in recorded_table], list(range(17)))
        self.assertEqual([Fraction(row["expected_tasks"]) for row in recorded_table], expected_table)
        self.assertEqual((expected_table[16], expected_table[0]), (106, 86))
        self.assertEqual(sum(any(centered[task]) or any(gated[task]) for task in groups), 109)

        allocations = Counter()
        selected = []
        for omitted in set(groups.values()):
            selection = [scores for task, scores in reference.items() if groups[task] != omitted]
            _, k = max((sum(row[i] for row in selection), i) for i in range(17))
            allocations[str(k)] += 1
            selected.extend((scores, k) for task, scores in reference.items() if groups[task] == omitted)
        held_out = self.recorded["held_out"]
        self.assertEqual(len(selected), 135)
        self.assertEqual(held_out["allocation_group_counts"], allocations)
        self.assertEqual(Fraction(held_out["coverage"]["expected_tasks"]), sum(row[k] for row, k in selected))
        for name, baseline in (("all_centered", 16), ("all_standardized_gated", 0)):
            deltas = [row[k] - row[baseline] for row, k in selected]
            expected = (sum(max(x, 0) for x in deltas), sum(max(-x, 0) for x in deltas), sum(deltas))
            self.assertEqual(
                tuple(Fraction(held_out["versus"][name][key]["expected_tasks"]) for key in ("gain", "loss", "net")),
                expected,
            )

    @classmethod
    def setUpClass(cls):
        cls.recorded = json.loads(Path(__file__).with_name("coverage.json").read_text())

    def test_production_aggregate_matches_recorded_output(self):
        actual = json.loads(json.dumps(analyze.analyze()))
        self.assertEqual(actual, self.recorded)
        self.assertEqual(actual["held_out"]["allocation_group_counts"], {"16": 100})
        lower, upper = actual["held_out"]["versus"]["all_centered"]["net_ci95_pp"]
        self.assertLess(lower, 0)
        self.assertGreater(upper, 0)
        self.assertFalse(actual["favor_mix_for_further_validation"])
