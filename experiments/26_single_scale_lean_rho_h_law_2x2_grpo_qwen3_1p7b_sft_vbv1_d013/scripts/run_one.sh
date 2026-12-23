#!/bin/bash
# TLDR: One Exp 26 job = train env $1 seed $2 on GPU $3 to the frozen token budget (resumable), then evaluate the C/2 and C checkpoints on validation 135 x 16, then prune intermediate checkpoints.
# A14: train_e26.py writes everything under $RUN/A_s$SEED/ (self.run = run_root / f"{arm}_s{seed}"), so all trainer outputs are read from TR=$RUN/A_s$SEED.
set -uo pipefail
. "$(dirname "$0")/common.sh"
ENV=$1; SEED=$2; GPU=$3; J=${ENV}_s${SEED}; RUN=$W/runs/$J; TR=$RUN/A_s$SEED
FC=$X/forecasts/e26_forecast.json
C=$(python3 -c "import json;print(json.load(open('$FC'))['budget_C_tokens'])")
mkdir -p $RUN
if [ ! -f $TR/BUDGET_DONE.json ]; then
  RES=""
  if [ -f $TR/state_latest/state.json ]; then
    MD=$(python3 -c "import json;print(json.load(open('$TR/state_latest/state.json'))['model_dir'])" 2>/dev/null)
    if [ -n "$MD" ] && [ -d "$MD" ] && [ -f $TR/state_latest/optimizer.pt ]; then RES="--resume-model $MD"
    else log "job $J: state_latest present but unusable (model_dir='$MD'); refusing to restart from scratch"; exit 7; fi
  fi
  bash $X/scripts/gpu_guard.sh $GPU ${TRAIN_GUARD_GIB:-75} || exit 9
  manifest "train_$J" start "\"gpu\":$GPU,\"budget\":$C"
  log "train $J on GPU $GPU (resume: ${RES:-none})"
  export CUDA_VISIBLE_DEVICES=$GPU MASTER_PORT=$((29500+GPU)) HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=8 VLLM_WORKER_MULTIPROC_METHOD=spawn
  export PYTHONPATH=$ROOT/code:$ROOT/grading/rl4cv/src RL4CV_SRC=$ROOT/grading/rl4cv/src E20_ROOT=$ROOT E20_GRADING=$ROOT/grading
  export XDG_CACHE_HOME=$RUN/cache VLLM_CACHE_ROOT=$RUN/cache/vllm TRITON_CACHE_DIR=$RUN/cache/triton VLLM_USE_FLASHINFER_SAMPLER=0
  # Exp 25 recipe (full_run6.sh): lr 5e-6, fp16, logit-chunk 1024, 128 seqs, full state every 8; A15 VLLM_UTIL default 0.22 on 180 GB B200 (~39 GiB > A100's 28 GiB)
  $VENV/bin/python $X/scripts/train_e26.py --arm A --seed $SEED --run-root $RUN --model $MODEL0 --pack $PACK_TRAIN --train-ids $X/cells/$ENV.txt \
    --updates 400 --token-budget $C --lr 5e-6 --dtype float16 --vllm-gpu-memory-utilization ${VLLM_UTIL:-0.22} --logit-chunk 1024 --vllm-max-num-seqs 128 \
    --save-at "" --full-state-every 8 $RES >> $RUN/train.log 2>&1 &
  echo $! > $RUN/train.pid; wait $!; RC=$?; rm -f $RUN/train.pid
  manifest "train_$J" end "\"rc\":$RC"
  [ -f $TR/BUDGET_DONE.json ] || { log "train $J rc=$RC without BUDGET_DONE"; exit 4; }
fi
for H in HALF BUDGET; do
  [ -f $TR/${H}_DONE.json ] || { log "job $J: $TR/${H}_DONE.json missing"; exit 5; }
  CK=$(python3 -c "import json;print(json.load(open('$TR/${H}_DONE.json'))['ckpt'])")
  [ -d $TR/$CK/model ] || { log "job $J: checkpoint $TR/$CK/model missing"; exit 5; }
  O=$W/evals/${J}_${H}
  [ -s $O/summary_e26_${J}_${H}.json ] && [ -s $O/rows.jsonl ] && continue
  bash $X/scripts/gpu_guard.sh $GPU ${EVAL_GUARD_GIB:-75} || exit 9
  manifest "eval_${J}_${H}" start "\"ckpt\":\"$CK\""
  bash $X/scripts/gen_score.sh ${J}_${H} $TR/$CK/model $O $GPU $PACK_VAL $IDS_VAL 91 16 ${EVAL_UTIL:-0.30} >> $O.log 2>&1
  $VENV/bin/python $X/scripts/collect_rows.py $O ${J}_${H} $ROOT/code >> $O.log 2>&1
  manifest "eval_${J}_${H}" end "\"summary\":$(cat $O/summary_e26_${J}_${H}.json 2>/dev/null | python3 -c 'import json,sys;d=json.load(sys.stdin);print(json.dumps({k:d[k] for k in ("strict_successes","cells","pass_at_1")}))' 2>/dev/null || echo null)"
done
# both evals must exist before the job counts as done (a failed eval is retried on the next pass instead of being marked done)
for H in HALF BUDGET; do
  { [ -s $W/evals/${J}_${H}/summary_e26_${J}_${H}.json ] && [ -s $W/evals/${J}_${H}/rows.jsonl ]; } || { log "job $J: eval ${H} produced no summary/rows; will retry"; exit 6; }
done
# prune: keep HALF and BUDGET checkpoints, drop the rest (optimizer state kept until the job is fully evaluated)
KEEP="$(python3 -c "import json;print(json.load(open('$TR/HALF_DONE.json'))['ckpt'], json.load(open('$TR/BUDGET_DONE.json'))['ckpt'])" 2>/dev/null || true)"
if [ -n "$KEEP" ]; then
  for d in "$TR"/ckpt_u*; do
    [ -e "$d" ] || continue
    case " $KEEP " in *" $(basename "$d") "*) ;; *) rm -rf "$d" ;; esac
  done
else
  log "job $J: could not read checkpoint names; skipping prune"
fi
rm -rf $TR/state_latest/optimizer.pt
touch $W/markers/job_$J.done; log "job $J done"
