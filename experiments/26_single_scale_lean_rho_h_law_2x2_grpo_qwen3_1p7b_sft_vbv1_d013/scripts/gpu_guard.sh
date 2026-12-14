#!/bin/bash
# TLDR: Block until GPU $1 has at least $2 GiB free (default 60). Never touches other users' processes.
G=$1; NEED=${2:-60}
. "$(dirname "$0")/common.sh"
while :; do
  F=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $G | tr -d ' ')
  [ -n "$F" ] && [ "$F" -ge $((NEED*1024)) ] && exit 0
  past_deadline && exit 9
  log "gpu_guard: GPU $G has ${F} MiB free < ${NEED} GiB; sleeping 15 min"
  sleep 900
done
