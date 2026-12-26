#!/bin/bash
# Stage the Lean 4.22 toolchain + Mathlib oleans on node-local disk (AT-4476): Lean mmaps ~9,500 olean files per process and on
# Lustre every page fault pays a layout-lock refresh from the MDS, so 32 concurrent scorers crawl when the MDS is busy.
# Idempotent and node-wide (flock); the `lake` shim uses the copy only once READY exists. usage: stage_lean_local.sh
G=/scratch/users/brando9/rl4cv_sherlock/grading
L=${RL4CV_LEAN_LOCAL:-/tmp/rl4cv_lean_local}
[ -f "$L/READY" ] && exit 0
exec 9>/tmp/rl4cv_lean_local.lock; flock 9
[ -f "$L/READY" ] && exit 0
T=$L.tmp.$$; rm -rf "$T"; mkdir -p "$T/pk"
for p in aesop batteries importGraph LeanSearchClient mathlib plausible proofwidgets Qq; do
  mkdir -p "$T/pk/$p"; cp -r "$G/lean_src/.lake/packages/$p/.lake/build/lib/lean" "$T/pk/$p/"
done
cp -r "$G/elan/toolchains/leanprover--lean4---v4.22.0" "$T/tc"
rm -rf "$L"; mv "$T" "$L"; touch "$L/READY"; echo "staged $L on $(hostname -s)"
