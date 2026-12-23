#!/bin/bash
# TLDR: Runs automatically at the end of driver.sh (all jobs done, or hard stop): analysis per PROTOCOL v2 section 5, then commits the analysis output marked PRE-QA. Mega-QA (Cursor CLI + Gemini via agy) and filling RESULTS.md run from Brando's Mac afterwards, because Node-based CLIs hang on skampere3's /dfs (12-13-2026).
set -uo pipefail
. "$(dirname "$0")/common.sh"
log "finalize start"
[ -s "${GROUPS_CSV:-}" ] || log "WARNING: GROUPS_CSV missing at '${GROUPS_CSV:-}' (analyze_e26.py would fall back to task-level clusters)"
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
P27=$REPO/experiments/27_tech_report_draft
ICML=$REPO/paper_latex/ICML_2027_RL4CV
if [ -d "$P27" ]; then  # Exp 27 paper: drop Exp 26 numbers + figures into the draft and rebuild the PDF (PRE-QA)
  (cd "$P27" && python3 scripts/fill_e26_numbers.py "$X" && { python3 scripts/make_figures.py "$X" || log "figures failed (matplotlib?)"; } \
   && pdflatex -interaction=nonstopmode main.tex && bibtex main && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex; \
   rm -f main.aux main.log main.out main.blg main.bbl) >> $LOG 2>&1 || log "paper fill failed"
fi
if [ -d "$ICML" ] && [ -f "$P27/generated/e26_numbers.tex" ]; then
  mkdir -p "$ICML/generated" "$ICML/figures"
  cp "$P27/generated/e26_numbers.tex" "$ICML/generated/e26_numbers.tex"
  (cd "$ICML" && make PYTHON="$VENV/bin/python" -B figures && make PYTHON="$VENV/bin/python" all) >> $LOG 2>&1 || log "ICML paper rebuild failed"
fi
touch $W/markers/finalized
(cd $REPO && git add -A "$X" "$P27" "$ICML" 2>/dev/null; git commit -qm "Exp 26: automatic analysis output at end condition (PRE-QA, not yet a result)" || true; git pull -q --rebase && git push -q && git log --oneline -1 | tee -a $LOG)
log "finalize done"
