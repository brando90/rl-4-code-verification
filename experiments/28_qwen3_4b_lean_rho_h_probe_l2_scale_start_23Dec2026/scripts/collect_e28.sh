#!/bin/bash
#SBATCH -J rl4cv_e28_collect
#SBATCH -p normal
#SBATCH -c 1
#SBATCH --mem=8G
#SBATCH -t 01:00:00
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com
# TLDR: Terminal collector (afterany): package Exp 28 timing, score summaries, per-task CSVs, and sacct receipt into $SCRATCH/rl4cv_sherlock/expt_28_probe_results.tgz.
set -uo pipefail
cd "${SLURM_SUBMIT_DIR:?}"
OUT=$SCRATCH/rl4cv_sherlock/expt_28_probe_results.tgz
ids=$(tail -n +2 jobs_e28.tsv | cut -f2 | grep -v "^${SLURM_JOB_ID}$" | paste -sd,)
sacct -j "$ids" -X -P --format=JobID,JobName%30,Partition,State,ExitCode,Elapsed,Start,End,NodeList,AllocTRES%60 > sacct_e28.txt 2>&1
{ for d in score/*/scores/*/; do [ -d "$d" ] && echo "$d $(ls "$d" | grep -c '^scsc_.*_per_task.csv')"; done; } > score_inventory.txt
files=$(ls -d jobs_e28.tsv sacct_e28.txt score_inventory.txt logs gen/*/timing.json gen/*/gpu.txt score/*/scores/*/*.json score/*/scores/*/*.csv score/logs 2>/dev/null)
tar czf "$OUT.tmp" $files && mv "$OUT.tmp" "$OUT"
sha256sum "$OUT" | tee "$OUT.sha256"
echo "collected $(echo $files | wc -w) paths; score CSVs: $(ls score/*/scores/*/scsc_*_per_task.csv 2>/dev/null | wc -l)/32"
