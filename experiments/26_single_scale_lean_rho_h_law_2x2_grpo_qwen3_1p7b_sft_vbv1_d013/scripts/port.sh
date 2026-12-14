#!/bin/bash
# TLDR: Port the working Exp 25 tree (code, Lean grading tree, venv, packs, ids, VeriBench root, step_658 weights) from skampere1 /lfs to skampere3 /lfs, dereferencing symlinks. Idempotent (rsync).
set -uo pipefail
. "$(dirname "$0")/common.sh"
mkdir -p $M
SSHO="ssh -o BatchMode=yes -o UserKnownHostsFile=/lfs/skampere3/0/brando9/rl4cv_exp26/known_hosts -o StrictHostKeyChecking=accept-new"
R1(){ $SSHO skampere1.stanford.edu "$@"; }
res(){ R1 "readlink -f $1"; }
PULL(){ log "port: $1 -> $2"; mkdir -p "$(dirname "${2%/}")"; rsync -aL --info=stats1 -e "$SSHO" "skampere1.stanford.edu:$1" "$2" >> $W/logs/port.log 2>&1 && rc=0 || rc=$?; [ $rc -eq 0 ] || [ $rc -eq 23 ] || { log "port: FAILED $1 rc=$rc"; return 1; }; [ $rc -eq 0 ] || log "port: rc=23 (dangling symlinks skipped) $1"; }
set -e
PULL "$S1/rl4cv_e25/code/" $M/rl4cv_e25/code/
PULL "$S1/rl4cv_e25/grading/" $M/rl4cv_e25/grading/
PULL "$(res $S1/rl4cv_e25/ckpt/step_658_float16)/" $MODEL0/
PULL "$(res $S1/at1787/data/rl4cv_e08/pack_train539)/" $PACK_TRAIN/
PULL "$(res $S1/at1787/data/rl4cv_e23_fp16_smoke/ids_train.txt)" $IDS_TRAIN
PULL "$(res $S1/rl4cv_e08/pack_views/validation)/" $PACK_VAL/
PULL "$(res $S1/rl4cv_e08/sft_v3/inputs/vbv1_validation_task_ids.txt)" $IDS_VAL
PULL "$(res $S1/rl4cv_e20/external/veribench)/" $VERIBENCH_ROOT/
# venv: keep symlinks, then repoint the base interpreter if it is not visible on skampere3
VSRC=$(res $S1/rl4cv_e23_fp16_smoke/venv)
log "port: venv $VSRC"; mkdir -p $VENV; rsync -a -e "$SSHO" "skampere1.stanford.edu:$VSRC/" $VENV/ >> $W/logs/port.log 2>&1
HOME_PY=$(sed -n 's/^home = //p' $VENV/pyvenv.cfg)
if [ ! -x "$HOME_PY/python3" ] || [[ "$(readlink -f "$HOME_PY")" == /afs/* ]]; then
  BASE=$(dirname "$HOME_PY"); PULL "$BASE/" $M/basepy/
  sed -i "s#^home = .*#home = $M/basepy/bin#" $VENV/pyvenv.cfg
  for f in python python3; do [ -L $VENV/bin/$f ] && ln -sfn $M/basepy/bin/$(basename "$(readlink $VENV/bin/$f)") $VENV/bin/$f; done
fi
# venv console scripts / .pth files that hardcode the skampere1 venv path
grep -rl "$VSRC" $VENV/bin $VENV/lib/python3*/site-packages/*.pth 2>/dev/null | xargs -r sed -i "s#$VSRC#$VENV#g"
$VENV/bin/python -c "import torch,vllm,trl;print('torch',torch.__version__,'cuda',torch.version.cuda,'vllm',vllm.__version__,'trl',trl.__version__)" | tee -a $LOG
(cd $MODEL0 && [ -f SHA256SUMS ] && sha256sum -c SHA256SUMS | tail -3 | tee -a $LOG) || log "port: no SHA256SUMS in model dir"
touch $W/markers/port.done; log "port: done"
