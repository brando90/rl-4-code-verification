#!/bin/bash
# TLDR: Terminal collector (afterany): tar every V28 receipt, step table, generation, score and log (no weights) into one
# $SCRATCH file, with a job-state table, whatever succeeded or failed.
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
OUT=${V28_OUT_TGZ:-$SCRATCH/rl4cv_sherlock/expt_v28_results.tgz}
TSV=${V28_JOBS_TSV:-jobs_v28.tsv}
SACCT=${V28_SACCT_TXT:-sacct_v28.txt}
ids=$(tail -n +2 "$TSV" | cut -f2 | grep -v "^${SLURM_JOB_ID}$" | paste -sd,)
sacct -j "$ids" -X -P --format=JobID,JobName%30,Partition,State,ExitCode,Elapsed,Start,End,NodeList,AllocTRES%60 > "$SACCT" 2>&1
{ for d in score/*/scores/*/; do [ -d "$d" ] && echo "$d $(ls $d | grep -c '^scsc_.*_per_task.csv')"; done; } > score_inventory.txt
files=$(ls -d prepare_receipt.json token_manifest_*.jsonl "$TSV" "$SACCT" score_inventory.txt logs \
  runs_smoke/*/identity.json runs_smoke/*/result.json runs_smoke/*/steps.csv runs/*/identity.json runs/*/result.json runs/*/steps.csv runs/*/progress.json runs/*/weights_manifest.json runs/*/hf/config.json \
  gen/*/raw.jsonl gen/*/timing.json gen/*/gpu.txt score/*/scores score/logs 2>/dev/null)
tar czf $OUT.tmp $files && mv $OUT.tmp $OUT
sha256sum $OUT | tee $OUT.sha256
echo "collected $(echo $files | wc -w) paths; runs complete: $(grep -l COMPLETE runs/*/result.json 2>/dev/null | wc -l)/6; score files: $(ls score/*/scores/*/scsc_*_per_task.csv 2>/dev/null | wc -l)/48"
