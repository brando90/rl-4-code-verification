# Wave 6 strict validation coverage and launcher guards (01-01-2027)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/42_h41b_strict_draw_budget_start_01Jan2027/README.md>

**TLDR:** Reproduce the strict coverage curves for the selected H41B seed and render the separate H41A launcher with two local guard repairs.

**As of 01-01-2027:** The retrospective analysis and synthetic launcher checks are complete. H41A live eligibility and execution are WIP.

## Reproduce offline

Run these from the repository root. The analysis uses Python 3's standard library and the pinned local Git objects. The launcher renderer requires Bash for syntax checking. The tests use pytest and GNU `sha256sum` for verified artifact checks against synthetic files.

```bash
E=experiments/42_h41b_strict_draw_budget_start_01Jan2027
python3 -B "$E/coverage.py" | diff - "$E/coverage.json"
python3 -B "$E/guard_launcher.py" >/dev/null
PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider tests/test_e42_wave6_offline.py
```

[Protocol](PROTOCOL.md) · [Results and remaining gate](results.md) · [Aggregate output](coverage.json)
