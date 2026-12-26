#!/bin/bash
# The `lake env lean` shim installed as $G/bin/lake on Sherlock (AT-4476, 2026-12-26): uses the node-local copy when
# stage_lean_local.sh has staged it, else the scratch copy (the original behaviour; original kept as lake.orig_at4476).
if [ "$1" != env ] || [ "$2" != lean ]; then echo "unsupported lake invocation: $*" >&2; exit 2; fi
shift 2
L=${RL4CV_LEAN_LOCAL:-/tmp/rl4cv_lean_local}
if [ -f "$L/READY" ]; then
  LP=""; for p in aesop batteries importGraph LeanSearchClient mathlib plausible proofwidgets Qq; do LP="$LP$L/pk/$p/lean:"; done
  export LEAN_PATH="${LP%:}"
  exec "$L/tc/bin/lean" -j 1 "$@"
fi
export LEAN_PATH="<the original scratch LEAN_PATH: grading/lean_src/.lake/packages/{aesop,batteries,importGraph,LeanSearchClient,mathlib,plausible,proofwidgets,Qq}/.lake/build/lib/lean>"
exec "<grading>/elan/toolchains/leanprover--lean4---v4.22.0/bin/lean" -j 1 "$@"
