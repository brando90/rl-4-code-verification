#!/bin/bash
#SBATCH -J rl4cv_e28_score
#SBATCH -p normal
#SBATCH -c 1
#SBATCH --mem=32G
#SBATCH --array=0-7
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com
# TLDR: Lean 4.22.0 strict scoring (frozen scorer 59059a20 --skip-tc, no DT) for one sample index k=0..7 of Exp 28.
# usage: sbatch -t <wall> score_probe_e28.sbatch <LABEL> <SPLIT:train|val>
set -uo pipefail
L=$1; SPLIT=$2; k=$SLURM_ARRAY_TASK_ID
G=$SCRATCH/rl4cv_sherlock/grading
B=$SCRATCH/rl4cv_sherlock/v4_validation
W=${SLURM_SUBMIT_DIR:?}/score
if [ "$SPLIT" = "train" ]; then
  PACK=$SCRATCH/rl4cv_sherlock/e20/phase0/train_pack
else
  PACK=$B/run/validation_pack
fi
type module >/dev/null 2>&1 || source /etc/profile >/dev/null 2>&1
module load python/3.12.1 >/dev/null 2>&1 || true
PY=$(command -v python3.12 || command -v python3)
n=${L}_s$k; o=$W/$L/scores/$n; c=$W/claims/$n; me=${SLURM_JOB_ID:-$$}
mkdir -p "$W/claims" "$W/logs" "$W/$L/scores"
[ -f "$o/scsc_${n}_${n}.json" ] && { echo "$n done-before"; exit 0; }
mkdir "$c" 2>/dev/null || { echo "$n claimed-by $(cat "$c/job" 2>/dev/null)"; exit 0; }
echo "$me" > "$c/job"
t=$W/$L/scores/.tmp_${n}_$me; rm -rf "$t"
t0=$(date +%s)
PYTHON=$PY "$G/score_sherlock.sh" "$W/$L/jobs/$n" "$PACK" "$t" > "$W/logs/$n.$me.log" 2>&1
rc=$?
if [ "$rc" = 0 ] && [ -f "$t/scsc_${n}_${n}.json" ]; then rm -rf "$o"; mv "$t" "$o"; fi
rm -rf "$c"
echo "$n rc=$rc $(( $(date +%s)-t0 ))s job=$me host=$(hostname -s)"
test -f "$o/scsc_${n}_${n}.json" || { echo "no score file for $n"; exit 1; }
