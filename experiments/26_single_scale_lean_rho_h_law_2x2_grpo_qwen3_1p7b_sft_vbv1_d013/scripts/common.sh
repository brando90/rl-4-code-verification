#!/bin/bash
# TLDR: Shared paths for Exp 26 on skampere3. Sourced by every Exp 26 script.
W=/lfs/skampere3/0/brando9/rl4cv_exp26          # work root (big outputs)
M=$W/mirror                                      # Exp 25 tree ported from skampere1 (port.sh)
REPO=$W/repo
X=$REPO/experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013
S1=/lfs/skampere1/0/brando9
export ROOT=$M/rl4cv_e25 VENV=$M/venv VERIBENCH_ROOT=$M/veribench
MODEL0=$M/step_658_float16
PACK_TRAIN=$M/pack_train539; IDS_TRAIN=$M/ids_train.txt
PACK_VAL=$M/pack_val; IDS_VAL=$M/ids_val.txt
GPUS=(5 7)
DEADLINE=$(date -d '2026-12-17 23:59:00 PST' +%s)
LOG=$W/logs/driver.log
mkdir -p $W/logs $W/probes $W/runs $W/evals $W/claims $W/markers
ts(){ date '+%Y-%m-%d %H:%M:%S %Z'; }
log(){ echo "[$(ts)] $*" | tee -a $LOG; }
manifest(){ # manifest <stage> <event> [json-extra]
  printf '{"ts":"%s","host":"%s","stage":"%s","event":"%s"%s}\n' "$(date -Iseconds)" "$(hostname -s)" "$1" "$2" "${3:+,$3}" >> $X/manifest_runs.jsonl; }
past_deadline(){ [ "$(date +%s)" -ge "$DEADLINE" ]; }
