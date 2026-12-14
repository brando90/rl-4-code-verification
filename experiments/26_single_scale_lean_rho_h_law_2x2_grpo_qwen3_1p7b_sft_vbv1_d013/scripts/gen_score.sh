#!/bin/bash
# TLDR: Generate + strictly score one model on a task set (a generalization of Exp 25 eval_local.sh with a seed argument and any task count).
# usage: gen_score.sh <LABEL> <MODEL_DIR> <OUT_DIR> <GPU> <PACK> <IDS> <SEED> <SAMPLES> [GPU_UTIL=0.70]
set -uo pipefail
. "$(dirname "$0")/common.sh"
L=$1; MD=$2; O=$3; GPU=$4; PK=$5; ID=$6; SEED=$7; NS=$8; UTIL=${9:-0.70}
NT=$(grep -c . "$ID"); mkdir -p "$O/cache"
export CUDA_VISIBLE_DEVICES=$GPU HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=4 VLLM_WORKER_MULTIPROC_METHOD=spawn
export PYTHONPATH=$ROOT/grading/rl4cv/src RL4CV_SRC=$ROOT/grading/rl4cv/src
export XDG_CACHE_HOME=$O/cache VLLM_CACHE_ROOT=$O/cache/vllm TRITON_CACHE_DIR=$O/cache/triton VLLM_USE_FLASHINFER_SAMPLER=0
[ -s "$O/summary_e26_$L.json" ] && { echo "already scored"; exit 0; }
if [ ! -s "$O/raw.jsonl" ] || [ "$(wc -l < "$O/raw.jsonl")" -lt $((NT*NS)) ]; then
  $VENV/bin/python -m rl4cv.veribench.generate --pack "$PK" --task-ids "$ID" --model "$MD" --label "e26_$L" --samples "$NS" --thinking on --seed "$SEED" \
    --stop-token '<|im_end|>' --max-tokens 12288 --max-model-len 20480 --temperature 0.6 --top-p 0.95 --top-k 20 --batch 128 --tensor-parallel-size 1 \
    --gpu-memory-utilization "$UTIL" --out "$O/raw.jsonl" > "$O/gen.log" 2>&1 || { echo "generation failed rc=$?"; exit 3; }
fi
rm -rf "$O/jobs"; $VENV/bin/python -m rl4cv.veribench.jobs --gen "$O/raw.jsonl" --out-root "$O/jobs" --name "e26_$L" | tail -1
$VENV/bin/python "$ROOT/code/eval_score_jobs.py" --root "$ROOT" --jobs-root "$O/jobs" --name "e26_$L" --pack "$PK" --out "$O" --samples "$NS" --workers 16
