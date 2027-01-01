# Experiment 43 · H41B fixed split of 16 draws (01-01-2027)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/43_h41b_fixed_split_coverage_start_01Jan2027/README.md>

**TLDR:** Evaluate whether an allocation across two reward-trained checkpoints covers more Lean 4 verification tasks at the same draw budget. The offline study is complete and the mixed policy missed the validation gate.

The locked [protocol](PROTOCOL.md) gives the hypothesis, selection rule and falsifier. The [results](results.md) report exact subset expectations for all 17 splits and held-out comparisons. The [aggregate output](coverage.json) records exact expected task counts as fractions and comparison intervals in percentage points.

Run from the repository root with Python 3.9 or newer. The script needs the two Experiment 42 reader files and the archived validation receipt blobs in local Git history. It uses the Python standard library and runs on one CPU thread.

```bash
E=experiments/43_h41b_fixed_split_coverage_start_01Jan2027
python3 -B "$E/analyze.py" | cmp - "$E/coverage.json"
python3 -B -m unittest discover -s "$E" -p test_analysis.py -v
```
