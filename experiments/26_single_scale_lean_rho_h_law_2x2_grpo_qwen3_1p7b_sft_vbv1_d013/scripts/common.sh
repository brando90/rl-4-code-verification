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
# A15 (12-23-2026): right-sized B200 vLLM pool & guard for shared GPUs 5/7 (still > A100 Exp 25's 28 GiB pool; prevents 110 GiB deadlock & wake-up OOMs)
export VLLM_UTIL=${VLLM_UTIL:-0.22}
export EVAL_UTIL=${EVAL_UTIL:-0.30}
export TRAIN_GUARD_GIB=${TRAIN_GUARD_GIB:-75}
export EVAL_GUARD_GIB=${EVAL_GUARD_GIB:-75}
export GUARD_SLEEP=${GUARD_SLEEP:-300}
# A15b (12-23-2026): pass frozen D-013 task_id->group_id manifest to analyze_e26.py for paired group_id cluster bootstrap
export GROUPS_CSV=${GROUPS_CSV:-$REPO/experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v1/results/split/vbv1_split_manifest.csv}
# AFS-free environment: tmux sessions lose the AFS token when the launching ssh session ends (12-13-2026)
export HOME=$W/home GH_CONFIG_DIR=/lfs/skampere3/0/brando9/.config/gh GIT_CONFIG_GLOBAL=$W/gitconfig
export PATH=/lfs/skampere3/0/brando9/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH
mkdir -p $HOME
# B200: FlashInfer JIT needs nvcc >= 12.8; use the system CUDA 12.8 toolkit (12.4 too old; venv cu13 nvcc/header mismatch)
export CUDA_HOME=/usr/local/cuda-12.8; export PATH=$CUDA_HOME/bin:$PATH
[ -f $GIT_CONFIG_GLOBAL ] || printf '[user]\n\tname = Brando Miranda\n\temail = brandojazz@gmail.com\n[credential "https://github.com"]\n\thelper = \n\thelper = !/lfs/skampere3/0/brando9/.local/bin/gh auth git-credential\n' > $GIT_CONFIG_GLOBAL
DEADLINE=$(date -d '2026-12-31 23:59:00 PST' +%s)  # A12: extended from 2026-12-17 23:59 PST after the owner approved resuming on 12-20-2026
LOG=$W/logs/driver.log
mkdir -p $W/logs $W/probes $W/runs $W/evals $W/claims $W/markers
ts(){ date '+%Y-%m-%d %H:%M:%S %Z'; }
log(){ echo "[$(ts)] $*" | tee -a $LOG; }
manifest(){ # manifest <stage> <event> [json-extra]
  printf '{"ts":"%s","host":"%s","stage":"%s","event":"%s"%s}\n' "$(date -Iseconds)" "$(hostname -s)" "$1" "$2" "${3:+,$3}" >> $X/manifest_runs.jsonl; }
past_deadline(){ [ "$(date +%s)" -ge "$DEADLINE" ]; }
all_jobs_done(){
  local s e
  for s in 0 1 2; do
    for e in LL LH HH HL UNI; do
      [ -f "$W/markers/job_${e}_s${s}.done" ] || return 1
    done
  done
  return 0
}
