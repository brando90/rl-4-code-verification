#!/bin/bash
#SBATCH -J rl4cv_causal
#SBATCH -p gpu
#SBATCH -G 1
#SBATCH -C "GPU_SKU:H100_SXM5|GPU_SKU:L40S"
#SBATCH -c 16
#SBATCH --mem=96G
#SBATCH -t 16:00:00
#SBATCH --mail-type=END,FAIL
#SBATCH --mail-user=brando.science@gmail.com
#SBATCH -o /scratch/users/brando9/rl4cv_sherlock/e29_causal/logs/%x_%j.log
# Usage: sbatch -J <NAME> run_e29_causal.sbatch <TAG> <ARM:A|B> <SEED> <ADV_MODE> <MIN_THEOREMS>
set -uo pipefail
TAG=$1; ARM=$2; SEED=$3; ADV_MODE=$4; MIN_THM=$5

E20=$SCRATCH/rl4cv_sherlock/e20
E25=$E20/e25
E29=$SCRATCH/rl4cv_sherlock/e29_causal
B=$SCRATCH/rl4cv_sherlock/v4_validation
G=$SCRATCH/rl4cv_sherlock/grading
SIF=$SCRATCH/rl4cv_sherlock/containers/vllm-openai_v0.30.0.sif
VENV=$E20/venv_trl
MODEL=$E25/ckpt_fp16
RUNS=$E29/runs/$TAG
CACHE=$E29/cache/$TAG
mkdir -p "$RUNS" "$E29/logs" "$CACHE"/{flashinfer,vllm,triton,hf}
# AT-4476: node-local Lean/Mathlib copy; Lustre mmap page faults (layout refresh) starve 32 concurrent scorers
bash "$G/bin/stage_lean_local.sh" || echo "WARN: stage_lean_local failed; scoring uses the scratch copy"

for k in $(env | cut -d= -f1 | grep -E 'API_KEY|AUTH_TOKEN|ACCESS_TOKEN|BEARER_TOKEN|OAUTH_TOKEN' || true); do unset "$k"; done
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader

CL=/usr/local/cuda/compat:/usr/local/nvidia/lib64:/usr/local/cuda/lib64:/.singularity.d/libs
MPORT=$((29500 + (${SLURM_JOB_ID:-$$} % 10000)))
ENV="MASTER_PORT=$MPORT,PYTHONPATH=$E29/code:$E20/code:$G/rl4cv/src,VERIBENCH_ROOT=$B/rl4cv_gen/external/veribench,RL4CV_SRC=$G/rl4cv/src,E20_ROOT=$E20,E20_GRADING=$G,HF_HUB_OFFLINE=1,TOKENIZERS_PARALLELISM=false,OMP_NUM_THREADS=8,PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True,VLLM_WORKER_MULTIPROC_METHOD=spawn,VLLM_USE_FLASHINFER_SAMPLER=0,FLASHINFER_WORKSPACE_BASE=$CACHE/flashinfer,XDG_CACHE_HOME=$CACHE,VLLM_CACHE_ROOT=$CACHE/vllm,TRITON_CACHE_DIR=$CACHE/triton,HF_HOME=$CACHE/hf,LD_LIBRARY_PATH=$CL,PATH=$VENV/bin:$G/bin:/usr/local/bin:/usr/bin:/bin"

EXTRA=""
RUN_DIR="$RUNS/${ARM}_s${SEED}"
if [ -f "$RUN_DIR/state_latest/state.json" ]; then
  RES=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['model_dir'])" "$RUN_DIR/state_latest/state.json")
  echo "Resuming $TAG from $RES"
  EXTRA="$EXTRA --resume-model $RES"
fi

T0=$(date +%s)
echo "[$(date -Is)] START $TAG arm=$ARM seed=$SEED adv=$ADV_MODE min_thm=$MIN_THM host=$(hostname -s) job=${SLURM_JOB_ID:-local}"
apptainer exec --nv -B /scratch,/home/groups --env "$ENV" "$SIF" \
  python "$E29/code/train_e29.py" \
  --arm "$ARM" --seed "$SEED" --run-root "$RUNS" \
  --model "$MODEL" \
  --pack "$E20/phase0/train_pack" \
  --train-ids "$E20/phase0/ids/train_ids_sorted.txt" \
  --updates 48 --save-at 16,32,48 --full-state-every 8 \
  --dtype float16 --loss-scale 16384 --lr 5e-6 \
  --adv-mode "$ADV_MODE" --min-theorems "$MIN_THM" \
  --vllm-gpu-memory-utilization 0.45 --vllm-max-num-seqs 128 \
  --logit-chunk 2048 --score-shards 4 $EXTRA
rc=$?
echo "[$(date -Is)] END $TAG rc=$rc wall=$(( $(date +%s)-T0 ))s"
tail -3 "$RUN_DIR/log.jsonl" 2>/dev/null | cut -c1-400
exit $rc
