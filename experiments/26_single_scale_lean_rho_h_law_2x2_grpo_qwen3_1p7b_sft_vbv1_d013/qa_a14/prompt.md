Hey, I'm Brando. Please review a bug fix for my Exp 26 pipeline (GRPO runs on Lean). Read only, don't change anything, and be blunt and specific. Check paths carefully for seeds 0, 1 and 2.

## Bug
train_e26.py sets `self.run = Path(args.run_root) / f"{args.arm}_s{args.seed}"` and writes BUDGET_DONE.json, HALF_DONE.json, RUN_DONE, ckpt_uXXX/, state_latest/ there. run_one.sh calls it with `--arm A --seed $SEED --run-root $RUN` where RUN=runs/<ENV>_s<SEED>, so outputs land in runs/<ENV>_s<SEED>/A_s<SEED>/. But run_one.sh looked for BUDGET_DONE.json, state_latest and ckpts directly in runs/<ENV>_s<SEED>/. So LL_s0 finished training (rc=0, BUDGET_DONE under A_s0/) but run_one logged "rc=0 without BUDGET_DONE" and the job was released for retry; retries would retrain from scratch and no job marker would ever appear.

## Proposed fixed run_one.sh (full file)
```bash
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
  RES=""; [ -f $TR/state_latest/state.json ] && RES="--resume-model $(python3 -c "import json;print(json.load(open('$TR/state_latest/state.json'))['model_dir'])")"
  bash $X/scripts/gpu_guard.sh $GPU 110 || exit 9
  manifest "train_$J" start "\"gpu\":$GPU,\"budget\":$C"
  log "train $J on GPU $GPU (resume: ${RES:-none})"
  export CUDA_VISIBLE_DEVICES=$GPU MASTER_PORT=$((29500+GPU)) HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false OMP_NUM_THREADS=8 VLLM_WORKER_MULTIPROC_METHOD=spawn
  export PYTHONPATH=$ROOT/code:$ROOT/grading/rl4cv/src RL4CV_SRC=$ROOT/grading/rl4cv/src E20_ROOT=$ROOT E20_GRADING=$ROOT/grading
  export XDG_CACHE_HOME=$RUN/cache VLLM_CACHE_ROOT=$RUN/cache/vllm TRITON_CACHE_DIR=$RUN/cache/triton VLLM_USE_FLASHINFER_SAMPLER=0
  # Exp 25 recipe (full_run6.sh): lr 5e-6, fp16, vLLM 0.35, logit-chunk 1024, 128 seqs, full state every 8
  $VENV/bin/python $X/scripts/train_e26.py --arm A --seed $SEED --run-root $RUN --model $MODEL0 --pack $PACK_TRAIN --train-ids $X/cells/$ENV.txt \
    --updates 400 --token-budget $C --lr 5e-6 --dtype float16 --vllm-gpu-memory-utilization ${VLLM_UTIL:-0.35} --logit-chunk 1024 --vllm-max-num-seqs 128 \
    --save-at "" --full-state-every 8 $RES >> $RUN/train.log 2>&1 &
  echo $! > $RUN/train.pid; wait $!; RC=$?
  manifest "train_$J" end "\"rc\":$RC"
  [ -f $TR/BUDGET_DONE.json ] || { log "train $J rc=$RC without BUDGET_DONE"; exit 4; }
fi
for H in HALF BUDGET; do
  [ -f $TR/${H}_DONE.json ] || { log "job $J: $TR/${H}_DONE.json missing"; exit 5; }
  CK=$(python3 -c "import json;print(json.load(open('$TR/${H}_DONE.json'))['ckpt'])")
  [ -d $TR/$CK/model ] || { log "job $J: checkpoint $TR/$CK/model missing"; exit 5; }
  O=$W/evals/${J}_${H}
  [ -s $O/summary_e26_${J}_${H}.json ] && continue
  bash $X/scripts/gpu_guard.sh $GPU 130 || exit 9
  manifest "eval_${J}_${H}" start "\"ckpt\":\"$CK\""
  bash $X/scripts/gen_score.sh ${J}_${H} $TR/$CK/model $O $GPU $PACK_VAL $IDS_VAL 91 16 0.70 >> $O.log 2>&1
  $VENV/bin/python $X/scripts/collect_rows.py $O ${J}_${H} $ROOT/code >> $O.log 2>&1
  manifest "eval_${J}_${H}" end "\"summary\":$(cat $O/summary_e26_${J}_${H}.json 2>/dev/null | python3 -c 'import json,sys;d=json.load(sys.stdin);print(json.dumps({k:d[k] for k in ("strict_successes","cells","pass_at_1")}))' 2>/dev/null || echo null)"
done
# both evals must exist before the job counts as done (a failed eval is retried on the next pass instead of being marked done)
for H in HALF BUDGET; do
  [ -s $W/evals/${J}_${H}/summary_e26_${J}_${H}.json ] || { log "job $J: eval ${H} produced no summary; will retry"; exit 6; }
done
# prune: keep HALF and BUDGET checkpoints, drop the rest (optimizer state kept until the job is fully evaluated)
KEEP="$(python3 -c "import json;print(json.load(open('$TR/HALF_DONE.json'))['ckpt'], json.load(open('$TR/BUDGET_DONE.json'))['ckpt'])")"
for d in $TR/ckpt_u*; do case " $KEEP " in *" $(basename $d) "*) ;; *) rm -rf "$d";; esac; done
rm -rf $TR/state_latest/optimizer.pt
touch $W/markers/job_$J.done; log "job $J done"
```

## driver.sh
```bash
#!/bin/bash
# TLDR: Exp 26 end-to-end driver (idempotent; marker files skip finished stages): port -> update-0 gate -> 3 probes -> cells + frozen forecast (committed before training) -> 15 seed-major GRPO jobs on 2 lanes (GPUs 5, 7) -> finalize. Hard stop 2026-12-31 23:59 PST (A12; was 2026-12-17 23:59 PST).
set -uo pipefail
. "$(dirname "$0")/common.sh"
SD=$X/scripts
log "driver start (pid $$)"; manifest driver start "\"pid\":$$"
gitpush(){ (cd $REPO && git add -A "$X" && { git commit -qm "$1" || true; } && git pull -q --rebase && git push -q && git log --oneline -1 | tee -a $LOG) || log "git push failed: $1"; }
fail(){ log "STOP: $*"; manifest driver stop "\"reason\":\"$*\""; printf '\n## %s STOPPED\n\n%s\n' "$(ts)" "$*" >> $X/STATUS.md; gitpush "Exp 26: driver stopped: $*"; exit 2; }

(cd $REPO && git push --dry-run -q) >> $LOG 2>&1 || fail "git push not possible from this session (credential helper)"
[ -f $W/markers/port.done ] || fail "port not done: run scripts/port.sh in a live ssh session first (needs a Kerberos ticket)"
# [ -f $W/markers/port.done ] || bash $SD/port.sh || fail "port from skampere1 failed (see logs/port.log)"
$VENV/bin/python $SD/make_train_e26.py $ROOT/code/train_e25.py $SD/train_e26.py >> $LOG 2>&1 || fail "train_e26 patch failed"

# Gate: update-0 validation of step_658, expect 53/1080 +- 1.5 pts (37..69)
if [ ! -f $W/markers/gate.done ]; then
  GG=""; [ "$(wc -l < $W/evals/gate_u0/raw.jsonl 2>/dev/null || echo 0)" -ge 1080 ] && GG=${GPUS[0]}; while [ -z "$GG" ]; do for g in "${GPUS[@]}"; do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits -i $g | tr -d ' '); [ "$f" -ge 133120 ] && { GG=$g; break; }; done; [ -z "$GG" ] && { past_deadline && fail deadline; log "gate: no lane GPU with 130 GiB free; sleeping 10 min"; sleep 600; }; done
  manifest gate start "\"gpu\":$GG"; bash $SD/gen_score.sh gate_u0 $MODEL0 $W/evals/gate_u0 $GG $PACK_VAL $IDS_VAL 91 8 0.70 >> $W/logs/gate.log 2>&1
  GS=$W/evals/gate_u0/summary_e26_gate_u0.json; [ -s $GS ] || fail "gate produced no summary (logs/gate.log)"
  N=$(python3 -c "import json;print(json.load(open('$GS'))['strict_successes'])"); C=$(python3 -c "import json;print(json.load(open('$GS'))['cells'])")
  manifest gate end "\"strict\":$N,\"cells\":$C"; cp $GS $X/gate_u0_summary.json
  { [ "$C" -eq 1080 ] && [ "$N" -ge 37 ] && [ "$N" -le 69 ]; } || fail "gate not reproduced: $N/$C (expected 53/1080 +- 1.5 pts)"
  touch $W/markers/gate.done; log "gate OK $N/$C"
fi

# Probes: three independent G=8 probes of all 539 train tasks, Exp 25 sampler, seeds 2601..2603
probe(){ local s=$1 g=$2; [ -s $W/probes/p$s/rows.jsonl ] && return 0
  bash $SD/gpu_guard.sh $g 130 || return 9; manifest probe_$s start "\"gpu\":$g"
  bash $SD/gen_score.sh probe$s $MODEL0 $W/probes/p$s $g $PACK_TRAIN $IDS_TRAIN $((2600+s)) 8 0.70 >> $W/logs/probe$s.log 2>&1
  $VENV/bin/python $SD/collect_rows.py $W/probes/p$s probe$s $ROOT/code >> $W/logs/probe$s.log 2>&1; manifest probe_$s end; }
export -f probe 2>/dev/null
if [ ! -f $W/markers/probes.done ]; then
  ( probe 1 ${GPUS[0]}; probe 3 ${GPUS[0]} ) & P1=$!
  ( probe 2 ${GPUS[1]} ) & P2=$!
  wait $P1 $P2
  for s in 1 2 3; do [ -s $W/probes/p$s/rows.jsonl ] || fail "probe $s missing rows (logs/probe$s.log)"; done
  touch $W/markers/probes.done; log "probes done"
fi

# Cells + frozen forecast, committed and pushed before any training
if [ ! -f $X/forecasts/e26_forecast.json ]; then
  PYTHONPATH=$REPO/src:$ROOT/grading/rl4cv/src $VENV/bin/python $SD/cells_forecast.py $W/probes/p1 $W/probes/p2 $W/probes/p3 $IDS_TRAIN $X $X/gate_u0_summary.json >> $LOG 2>&1 || fail "cells/forecast failed"
  manifest forecast frozen; gitpush "Exp 26: frozen forecast before training (cells, rho/H, Eq. 7 U_hat, budget C)"
fi
grep -q "Exp 26: frozen forecast" <(cd $REPO && git log --oneline -20) || fail "frozen forecast not on main; refusing to train"

# Training: seed-major queue, two lanes, atomic mkdir claims
JOBS=(); for s in 0 1 2; do for e in HH HL LH LL UNI; do JOBS+=("$e:$s"); done; done
lane(){ local g=$1
  for j in "${JOBS[@]}"; do e=${j%:*}; s=${j#*:}
    [ -f $W/markers/job_${e}_s$s.done ] && continue
    mkdir $W/claims/${e}_s$s 2>/dev/null || continue
    past_deadline && { rmdir $W/claims/${e}_s$s; break; }
    bash $SD/run_one.sh $e $s $g || { log "job ${e}_s$s failed on GPU $g; releasing claim for retry"; rmdir $W/claims/${e}_s$s; sleep 600; }
  done; }
# deadline watchdog: at the hard stop, kill only our own trainer processes (pidfiles we wrote)
( while ! past_deadline; do sleep 300; done; for f in $W/runs/*/train.pid; do kill $(cat $f) 2>/dev/null; done; log "hard stop reached: killed our trainers" ) & WD=$!
for pass in 1 2; do  # second pass retries jobs whose claims were released after a failure
  lane ${GPUS[0]} & L0=$!; sleep 120; lane ${GPUS[1]} & L1=$!; wait $L0 $L1
  past_deadline && break
done
kill $WD 2>/dev/null
log "lanes finished"; manifest lanes end
bash $SD/finalize.sh
```

## finalize.sh
```bash
#!/bin/bash
# TLDR: Runs automatically at the end of driver.sh (all jobs done, or hard stop): analysis per PROTOCOL v2 section 5, then commits the analysis output marked PRE-QA. Mega-QA (Cursor CLI + Gemini via agy) and filling RESULTS.md run from Brando's Mac afterwards, because Node-based CLIs hang on skampere3's /dfs (12-13-2026).
set -uo pipefail
. "$(dirname "$0")/common.sh"
log "finalize start"
$VENV/bin/python $X/analysis/analyze_e26.py $X $W/evals ${GROUPS_CSV:-} >> $LOG 2>&1 || log "analysis failed"
python3 - <<PY >> $X/STATUS.md
import json,pathlib
p=pathlib.Path("$X/analysis/out/results_e26.json")
print("\n## Finalize $(date '+%Y-%m-%d %H:%M %Z') (automatic, PRE-QA)\n")
print("Analysis output: analysis/out/results_e26.json. Verdict strings below are machine output and are NOT final until the mega-QA in RESULTS.md is done.\n")
if p.exists():
    d=json.loads(p.read_text())
    for h,v in d.items(): print(f"- {h}: {v.get('verdict', v.get('status'))}")
else: print("- analysis output missing; see logs/driver.log")
PY
P27=$REPO/experiments/27_tech_report_draft
if [ -d "$P27" ]; then  # Exp 27 paper: drop Exp 26 numbers + figures into the draft and rebuild the PDF (PRE-QA)
  (cd "$P27" && python3 scripts/fill_e26_numbers.py "$X" && { python3 scripts/make_figures.py "$X" || log "figures failed (matplotlib?)"; } \
   && pdflatex -interaction=nonstopmode main.tex && bibtex main && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex; \
   rm -f main.aux main.log main.out main.blg main.bbl) >> $LOG 2>&1 || log "paper fill failed"
fi
touch $W/markers/finalized
(cd $REPO && git add -A "$X" "$P27" && git commit -qm "Exp 26: automatic analysis output at end condition (PRE-QA, not yet a result)" ; git pull -q --rebase && git push -q && git log --oneline -1 | tee -a $LOG)
log "finalize done"
```

## analyze_e26.py (head)
```python
"""TLDR: Exp 26 PROTOCOL v2 section 5 analysis: L1 (exact permutation test of the 2x2 spread), L3 (pairwise rank accuracy of the frozen Eq. 7 forecast, 10 and 6 pairs), correlations, regrets, cluster bootstrap CIs, verdict label.
usage: python analyze_e26.py <exp_dir> <evals_dir> [groups_csv with task_id,group_id]
"""
import csv, itertools, json, math, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

X, EV = Path(sys.argv[1]), Path(sys.argv[2])
fc = json.loads((X / "forecasts" / "e26_forecast.json").read_text())
gate = fc["gate"]["strict_successes"] / fc["gate"]["cells"]
envs, cells4 = ["HH", "HL", "LH", "LL", "UNI"], ["HH", "HL", "LH", "LL"]
U_hat = fc["paper_frozen_14b_U_hat"]
group_of = {}
if len(sys.argv) > 3 and Path(sys.argv[3]).exists():
    for r in csv.DictReader(open(sys.argv[3])):
        group_of[r["task_id"]] = r["group_id"]

def load(env, seed, h):
    p = EV / f"{env}_s{seed}_{h}" / "rows.jsonl"
    if not p.exists(): return None
    per = defaultdict(list)
    for l in open(p):
        r = json.loads(l); per[r["task_id"]].append(r["reward"])
    return {t: float(np.mean(v)) for t, v in per.items()}

def analyze(h):
    runs = {e: {s: load(e, s, h) for s in range(3)} for e in envs}
    runs = {e: {s: v for s, v in d.items() if v is not None} for e, d in runs.items()}
    K = min(len(runs[e]) for e in envs)
    complete_seeds = sorted(set.intersection(*[set(runs[e]) for e in envs])) if K else []
    if len(complete_seeds) < 1: return {"budget_point": h, "status": "no complete seed wave"}
    tasks = sorted(set.intersection(*[set(runs[e][s]) for e in envs for s in complete_seeds]))
    clusters = defaultdict(list)
    for t in tasks: clusters[group_of.get(t, t)].append(t)
```

## train_e26.py excerpts
```python
63:        self.run = Path(args.run_root) / f"{args.arm}_s{args.seed}"
73:        model_dir = make_dtype_dir(args.resume_model or args.model, self.run / f"model_{args.dtype}", args.dtype)
132:        if args.resume_model:
150:        if not self.args.resume_model:
443:            latest = self.run / "state_latest"
451:        latest = self.run / "state_latest"
464:        print(f"resumed at update {self.state['update']}", flush=True)
553:                (self.run / "HALF_DONE.json").write_text(json.dumps({"update": update, "gen_tokens": self.state["e26_gen_tokens"], "ckpt": f"ckpt_u{update:03d}"}) + "\n")
557:                (self.run / "BUDGET_DONE.json").write_text(json.dumps({"update": update, "gen_tokens": self.state["e26_gen_tokens"], "budget": a.token_budget, "ckpt": f"ckpt_u{update:03d}"}) + "\n")
564:        (self.run / "RUN_DONE").write_text(json.dumps(self.state) + "\n")
582:    ap.add_argument("--resume-model", default=None, help="model dir of the latest full-state checkpoint to resume from")
```

## Questions
1. Does the fixed run_one.sh read/write the right directory for seeds 0, 1, 2 (A_s0, A_s1, A_s2)? Any remaining path bug?
2. Resume: state_latest/state.json holds "model_dir". Is passing it via --resume-model correct, and does it work when the run crashed mid-way (e.g. OOM at update 42)? Any risk that a retry restarts from scratch or corrupts state?
3. Completed run LL_s0: will it skip training and go straight to eval, then job marker?
4. Eval: checkpoint path TR/$CK/model, eval output evals/<J>_<H>/summary..., is anything else wrong? Is requiring both eval summaries before the done marker right?
5. Prune step: safe? Could it delete a checkpoint needed later (resume, eval)?
6. driver.sh / finalize.sh / analyze_e26.py: any path assumptions on runs/<job>/ vs runs/<job>/A_s*/ that break?
7. Anything else that would stop markers/finalized from appearing?
Give a verdict: APPROVE, or APPROVE WITH FIXES (list exact fixes), or REJECT. Keep it under 500 words.
