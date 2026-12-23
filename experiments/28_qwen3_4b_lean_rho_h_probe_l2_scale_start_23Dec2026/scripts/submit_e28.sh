#!/usr/bin/env bash
# TLDR: Submit Exp 28 Phase 0 (Qwen3-4B SFT validation gate + 3xG=8 train probes on 539 tasks + 32 CPU Lean scoring tasks + collector) on Sherlock.
set -euo pipefail
cd "$(dirname "$0")"
T=jobs_e28.tsv
test ! -e "$T" || { echo "Existing receipt $T: inspect before resubmitting." >&2; exit 2; }
mkdir -p logs gen score
# Preflight checks before spending any allocation
MODEL=$SCRATCH/rl4cv_sherlock/expt_v26/runs/4b_s20260830/hf
PACK_TR=$SCRATCH/rl4cv_sherlock/e20/phase0/train_pack
PACK_VA=$SCRATCH/rl4cv_sherlock/v4_validation/run/validation_pack
IDS_TR=$SCRATCH/rl4cv_sherlock/v4_validation/rl4cv_gen/experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split/vbv1_train_task_ids.txt
IDS_VA=$SCRATCH/rl4cv_sherlock/v4_validation/rl4cv_gen/experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split/vbv1_validation_task_ids.txt
for p in "$MODEL/config.json" "$PACK_TR" "$PACK_VA" "$IDS_TR" "$IDS_VA"; do
  test -e "$p" || { echo "MISSING preflight input: $p" >&2; exit 3; }
done
MAIL=(--mail-type=END,FAIL --mail-user=brando.science@gmail.com)
DEP=(--kill-on-invalid-dep=yes)
sb() { sbatch --parsable --account=sanmi -D "$PWD" "${MAIL[@]}" "$@"; }
rec() { printf '%s\t%s\n' "$1" "$2" >> "$T"; }
printf 'phase\tjob_id\n' > "$T"
ALL=""
# 1. Update-0 validation gate (135 x 8, seed 91)
G0=$(sb -t 03:00:00 -J rl4cv-e28-gen-gate -o "$PWD/logs/%x_%j.out" gen_probe_e28.sbatch e28_gate_val 91 val); rec gen_gate_val "$G0"
S0=$(sb -t 03:00:00 --dependency="afterok:$G0" "${DEP[@]}" -J rl4cv-e28-sc-gate -o "$PWD/logs/%x_%A_%a.out" score_probe_e28.sbatch e28_gate_val val); rec score_gate_val "$S0"
ALL="$ALL:$G0:$S0"
# 2. Three independent G=8 probes on all 539 train tasks (seeds 2801..2803)
for idx in 1 2 3; do
  SEED=$((2800 + idx))
  LBL=e28_probe${idx}
  GP=$(sb -t 08:00:00 -J "rl4cv-e28-gen-p${idx}" -o "$PWD/logs/%x_%j.out" gen_probe_e28.sbatch "$LBL" "$SEED" train); rec "gen_probe${idx}" "$GP"
  SP=$(sb -t 12:00:00 --dependency="afterok:$GP" "${DEP[@]}" -J "rl4cv-e28-sc-p${idx}" -o "$PWD/logs/%x_%A_%a.out" score_probe_e28.sbatch "$LBL" train); rec "score_probe${idx}" "$SP"
  ALL="$ALL:$GP:$SP"
done
COL=$(sb --dependency="afterany${ALL}" -J rl4cv-e28-collect -o "$PWD/logs/%x_%j.out" collect_e28.sh); rec collect "$COL"
cat "$T"
squeue -u "$USER" -o '%.10i %.28j %.9P %.8T %.20R' | grep -E 'JOBID|rl4cv-e28' || true
