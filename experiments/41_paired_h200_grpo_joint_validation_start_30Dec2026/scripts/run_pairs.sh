#!/usr/bin/env bash
# TLDR: Run the four preassigned pairs in order on a single empty skampere2 H200, stopping at the first failure.
set -euo pipefail
umask 077
H=/lfs/skampere2/0/brando9/rl4cv_h200
OUT=/lfs/skampere2/0/brando9/rl4cv_41_pairs
T=$H/e29/trainer
PY=$H/venv/bin/python
export CUDA_VISIBLE_DEVICES=""
[[ $(hostname -s) == skampere2 ]]
cd "$H"
sha256sum -c - <<'HASH'
8c15ea5d7ad75642a3159f2a883d0e7453b4b466604c6b7cfead0efed48cfff7  ckpt/step_658/pytorch_model.bin
87598e19f2944455077aeabd572af8f52456e16d0354d7102e39dbd663bfaa88  e29/trainer/train_e29.py
03c4167cb086f37a86369e79115ff17035ac85bf6e3533e91a1a6c5c0e4b81c6  e25/data/rl4cv_e23_fp16_smoke/ids_train.txt
666d6d6b31cb3f736d8ca0eee625ff5ad5ea31efa7e0ce3a10c350091848c84d  ids_val.txt
HASH
export CUDA_HOME=/usr/local/cuda-12.8
export PATH="$CUDA_HOME/bin:$H/e25/grading/bin:$PATH"
export HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=8 VLLM_WORKER_MULTIPROC_METHOD=spawn
export RL4CV_SRC=$H/e25/grading/rl4cv/src PYTHONPATH=$T:$H/e25/grading/rl4cv/src
export VERIBENCH_ROOT=$H/e25/data/rl4cv_e20/external/veribench
export E20_ROOT=$H/e25 E20_GRADING=$H/e25/grading VLLM_USE_FLASHINFER_SAMPLER=0
"$PY" - <<'PY'
from importlib.metadata import version
from pathlib import Path
import torch
for k,v in {"vllm":"0.30.0","torch":"2.13.0+cu130","transformers":"5.17.0","trl":"1.16.0"}.items():
    actual = torch.__version__ if k == "torch" else version(k)
    if actual != v:
        raise RuntimeError((k,actual))
for name,pack,n in [("e25/data/rl4cv_e23_fp16_smoke/ids_train.txt","e25/data/rl4cv_e08/pack_train539",539),
                    ("ids_val.txt","pack_val",135)]:
    ids=set(Path(name).read_text().splitlines())
    if len(ids)!=n or ids!={p.name for p in Path(pack).iterdir() if (p/"task.toml").is_file()}:
        raise RuntimeError(pack)
print("Matched software and both pack inventories.")
PY
nvidia-smi --query-gpu=index,name,uuid,memory.used,utilization.gpu --format=csv
if command -v squeue >/dev/null; then squeue -u "$USER"; else echo "No Slurm client on direct host"; fi
if [[ ${1:-} == --check ]]; then exit 0; fi
gpu=${1:?Provide one verified free H200 index, or --check for inventory only}
[[ $gpu =~ ^[0-7]$ ]]
uuid=$(nvidia-smi -i "$gpu" --query-gpu=uuid --format=csv,noheader)
idle() {
    [[ $(nvidia-smi -i "$uuid" --query-gpu=name --format=csv,noheader) == 'NVIDIA H200' ]] &&
    [[ -z $(nvidia-smi -i "$uuid" --query-compute-apps=pid --format=csv,noheader) ]] &&
    [[ $(nvidia-smi -i "$uuid" --query-gpu=memory.free --format=csv,noheader,nounits) -gt 140000 ]]
}
idle || { echo "Device occupied" >&2; exit 2; }
mkdir -p "$OUT"
exec 9>"$OUT/owner.lock"
flock -n 9
export CUDA_VISIBLE_DEVICES=$uuid MASTER_PORT=$((29780+gpu))
owner=
cleanup() {
    if [[ -n $owner ]]; then
        kill -TERM -- "-$owner" 2>/dev/null || true
        for i in {1..15}; do kill -0 -- "-$owner" 2>/dev/null || break; sleep 1; done
        kill -KILL -- "-$owner" 2>/dev/null || true
        wait "$owner" 2>/dev/null || true
        owner=
    fi
    nvidia-smi -i "$uuid"
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP
run_batch() {
    idle || { echo "Device occupied" >&2; exit 2; }
    setsid "$@" &
    owner=$!
    wait "$owner"
    cleanup
}
for seed in 41 42 43 44; do
    order=(std_grpo drgrpo)
    if (( seed % 2 == 0 )); then order=(drgrpo std_grpo); fi
    for mode in "${order[@]}"; do
        code=std
        if [[ $mode == drgrpo ]]; then code=ctr; fi
        root="$OUT/$code"
        run="$root/B_s$seed"
        if [[ -f "$run/verified.sha256" ]]; then (cd "$run" && sha256sum -c verified.sha256); continue; fi
        # Never replace failed or partially completed attempts in place.
        [[ ! -e $run ]] || { echo "Retain and reconcile $run" >&2; exit 3; }
        mkdir -p "$run/cache"
        export XDG_CACHE_HOME="$run/cache" VLLM_CACHE_ROOT="$run/cache/vllm" TRITON_CACHE_DIR="$run/cache/triton"
        run_batch "$PY" "$T/train_e29.py" --arm B --adv-mode "$mode" --seed "$seed" \
          --run-root "$root" --model "$H/ckpt/step_658" --pack "$H/e25/data/rl4cv_e08/pack_train539" \
          --train-ids "$H/e25/data/rl4cv_e23_fp16_smoke/ids_train.txt" --updates 48 --groups-per-update 16 \
          --lr 5e-6 --dtype float16 --loss-scale 16384 --gate-share 0.01 --max-new-tokens 12288 \
          --vllm-gpu-memory-utilization 0.25 --logit-chunk 512 --vllm-max-num-seqs 128 \
          --save-at 16,32,48 --full-state-every 8 >"$run/train.log" 2>&1
        [[ -f $run/RUN_DONE && -d $run/ckpt_u048/model ]]
        run_batch "$PY" -m rl4cv.veribench.generate --pack "$H/pack_val" --task-ids "$H/ids_val.txt" \
          --model "$run/ckpt_u048/model" --label "E41_${code}_s${seed}_u48" --samples 16 --thinking on \
          --seed 91 --stop-token '<|im_end|>' --max-tokens 12288 --max-model-len 20480 --temperature 0.6 \
          --top-p 0.95 --top-k 20 --batch 128 --tensor-parallel-size 1 --gpu-memory-utilization 0.30 \
          --out "$run/raw.jsonl" >"$run/generate.log" 2>&1
        [[ $(wc -l < "$run/raw.jsonl") -eq 2160 ]]
        (cd "$run" && sha256sum log.jsonl rollouts.jsonl raw.jsonl ckpt_u048/model/model.safetensors >verified.sha256)
    done
done
