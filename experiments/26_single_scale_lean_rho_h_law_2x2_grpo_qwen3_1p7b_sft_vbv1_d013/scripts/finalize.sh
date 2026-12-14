#!/bin/bash
# TLDR: Runs automatically at the end of driver.sh (all jobs done, or hard stop): analysis per PROTOCOL v2 section 5, then commits the analysis output marked PRE-QA. Mega-QA (Cursor CLI + Gemini via agy) and filling RESULTS.md run from Brando's Mac afterwards, because Node-based CLIs hang on skampere3's /dfs (12-13-2026).
set -uo pipefail
. "$(dirname "$0")/common.sh"
log "finalize start"
$VENV/bin/python $X/analysis/analyze_e26.py $X $W/evals ${GROUPS_CSV:-} >> $LOG 2>&1 || log "analysis failed"
python3 - <<PY >> $X/STATUS.md
import json,pathlib
p=pathlib.Path("$X/analysis/out/results_e26.json")
print("\n## Finalize $(date '+%Y-%m-%d %H:%M %Z') (automatic, PRE-QA)\n")
print("Analysis output: analysis/out/results_e26.json. Verdict strings below are machine output and are NOT final until the mega-QA in RESULTS.md is done.\n")
if p.exists():
    d=json.loads(p.read_text())
    for h,v in d.items(): print(f"- {h}: {v.get('verdict', v.get('status'))}")
else: print("- analysis output missing; see logs/driver.log")
PY
touch $W/markers/finalized
(cd $REPO && git pull -q --rebase && git add -A "$X" && git commit -qm "Exp 26: automatic analysis output at end condition (PRE-QA, not yet a result)" && git push -q && git log --oneline -1 | tee -a $LOG)
log "finalize done"
