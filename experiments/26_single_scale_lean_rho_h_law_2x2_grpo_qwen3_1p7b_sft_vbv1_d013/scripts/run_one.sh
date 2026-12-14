#!/bin/bash
# TLDR: One Exp 26 job = train env $1 seed $2 on GPU $3 to the frozen token budget (resumable), then evaluate the C/2 and C checkpoints on validation 135 x 16, then prune intermediate checkpoints.
set -uo pipefail
. "$(dirname "$0")/common.sh"
ENV=$1; SEED=$2; GPU=$3; J=${ENV}_s${SEED}; RUN=$W/runs/$J
FC=$X/forecasts/e26_forecast.json
C=$(python3 -c "import json;print(json.load(open('$FC'))['budget_C_tokens'])")
mkdir -p $RUN
if [ ! -f $RUN/BUDGET_DONE.json ]; then
  RES=""; [ -f $RUN/state_latest/state.json ] && RES="--resume-model $(python3 -c "import json;print(json.load(open('$RUN/state_latest/state.json'))['model_dir'])")"
  bash $X/scripts/gpu_guard.sh $GPU 110 || exit 9
  manifest "train_$J" start "\"gpu\":$GPU,\"budget\":$C"
  log "train $J on GPU $GPU (resume: ${RES:-none})"
  export CUDA_VISIBLE_DEVICES=$GPU MASTER_PORT=$((29500+GPU)) HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=8 VLLM_WORKER_MULTIPROC_METHOD=spawn
  export PYTHONPATH=$ROOT/code:$ROOT/grading/rl4cv/src RL4CV_SRC=$ROOT/grading/rl4cv/src E20_ROOT=$ROOT E20_GRADING=$ROOT/grading
  export XDG_CACHE_HOME=$RUN/cache VLLM_CACHE_ROOT=$RUN/cache/vllm TRITON_CACHE_DIR=$RUN/cache/triton VLLM_USE_FLASHINFER_SAMPLER=0
  # Exp 25 recipe (full_run6.sh): lr 5e-6, fp16, vLLM 0.35, logit-chunk 1024, 128 seqs, full state every 8
  $VENV/bin/python $X/scripts/train_e26.py --arm A --seed $SEED --run-root $RUN --model $MODEL0 --pack $PACK_TRAIN --train-ids $X/cells/$ENV.txt \
    --updates 400 --token-budget $C --lr 5e-6 --dtype float16 --vllm-gpu-memory-utilization 0.35 --logit-chunk 1024 --vllm-max-num-seqs 128 \
    --save-at "" --full-state-every 8 $RES >> $RUN/train.log 2>&1 &
  echo $! > $RUN/train.pid; wait $!; RC=$?
  manifest "train_$J" end "\"rc\":$RC"
  [ -f $RUN/BUDGET_DONE.json ] || { log "train $J rc=$RC without BUDGET_DONE"; exit 4; }
fi
for H in HALF BUDGET; do
  CK=$(python3 -c "import json;print(json.load(open('$RUN/${H}_DONE.json'))['ckpt'])")
  O=$W/evals/${J}_${H}
  [ -s $O/summary_e26_${J}_${H}.json ] && continue
  bash $X/scripts/gpu_guard.sh $GPU 140 || exit 9
  manifest "eval_${J}_${H}" start "\"ckpt\":\"$CK\""
  bash $X/scripts/gen_score.sh ${J}_${H} $RUN/$CK/model $O $GPU $PACK_VAL $IDS_VAL 91 16 0.70 >> $O.log 2>&1
  $VENV/bin/python $X/scripts/collect_rows.py $O ${J}_${H} $ROOT/code >> $O.log 2>&1
  manifest "eval_${J}_${H}" end "\"summary\":$(cat $O/summary_e26_${J}_${H}.json 2>/dev/null | python3 -c 'import json,sys;d=json.load(sys.stdin);print(json.dumps({k:d[k] for k in ("strict_successes","cells","pass_at_1")}))' 2>/dev/null || echo null)"
done
# prune: keep HALF and BUDGET checkpoints, drop the rest (optimizer state kept until the job is fully evaluated)
KEEP="$(python3 -c "import json;print(json.load(open('$RUN/HALF_DONE.json'))['ckpt'], json.load(open('$RUN/BUDGET_DONE.json'))['ckpt'])")"
for d in $RUN/ckpt_u*; do case " $KEEP " in *" $(basename $d) "*) ;; *) rm -rf "$d";; esac; done
[ -s $W/evals/${J}_BUDGET/summary_e26_${J}_BUDGET.json ] && rm -rf $RUN/state_latest/optimizer.pt
touch $W/markers/job_$J.done; log "job $J done"
