# Exp 26 amendments (dated, before any outcome)

**12-13-2026 ~18:30 PST, before any probe or training (Grok Bot executor):**

1. **Coding agent.** The Cursor CLI and agy on skampere3 cannot start: their Node runtime under `/dfs/scratch0` hangs (`node --version` timed out at 45 s; 12-13 17:31–17:45 PST). Per Brando's fallback rule, the pipeline is plain scripts in `scripts/` written by the Grok Bot executor, and QA runs from Brando's Mac. `finalize.sh` therefore commits the analysis output marked PRE-QA, and the mega-QA plus the RESULTS.md fill happen from the Mac afterwards.
2. **Port.** The Exp 25 tree (code, Lean grading tree, venv, packs, ids, VeriBench root, `step_658_float16`) is copied from skampere1 `/lfs` to `/lfs/skampere3/0/brando9/rl4cv_exp26/mirror` (`scripts/port.sh`). The update-0 gate (53/1,080 ± 1.5 pts) is the check that the port is faithful. Nothing trains if it fails.
3. **Training vLLM memory.** Training uses Exp 25's recipe exactly (`full_run6.sh`: lr 5e-6, fp16, vLLM memory utilization 0.35, logit-chunk 1024, 128 seqs). 0.70 applies only to generation-only stages (gate, probes, evals). Colocated vLLM at 0.70 plus training would not fit next to the co-tenant. This replaces PROTOCOL §1(iii)'s 0.70 for training.
4. **Budget stop.** `train_e26.py` stops at the first update whose cumulative generated tokens reach C, and checkpoints at the first update reaching C/2. It does not trim the last update. One update is about 1/32 of C (16 groups × 8 × the median length), so the overshoot is about ≤ 3–5% (within PROTOCOL's ±5%). The exact tokens are recorded in `HALF_DONE.json` / `BUDGET_DONE.json`.
5. **Fallback tie-breaks (§2.3).** Mixedness ties are broken by higher pooled success, then a stable hash. Admission ties are broken by shorter mean generated length, then a stable hash. The fallback does not re-balance mean starting success; it is recorded per cell in the forecast.
6. **Bootstrap cluster unit.** `analyze_e26.py` resamples validation `group_id` clusters when a `task_id,group_id` CSV is supplied (`GROUPS_CSV`), and otherwise falls back to task-level clusters (labeled in the output as `cluster_unit`).
7. **Probe seeds** 2601, 2602, 2603. **Evaluation:** seed 91 (Exp 25's frozen evaluation sampler), 16 samples.
8. **Gate GPU guard:** a stage starts only when the GPU has ≥ 140 GiB free (training ≥ 110 GiB). Otherwise it waits in 15-minute steps.

## A9 (12-13-2026 22:36 PST): gate 0/1,080 was a scorer-port bug, not a model result

The first gate (20:39 PST) reported 0/1,080 strict and the driver stopped as designed. Root cause: the mirrored grading wrappers
`mirror/rl4cv_e25/grading/bin/{lake,lean}` hard-coded the skampere1 toolchain path
(`/lfs/skampere1/0/brando9/rl4cv_e25/grading/elan/...`), which does not exist on skampere3, so every `lake env lean` call
failed with "No such file or directory" (compiler_diagnostics/*/stderr.log) and all 135 tasks were scored `agent_compiles=False`.
The generations themselves were normal (882/1,080 with Lean file blocks; 199 hit the 12,288-token cap).
Fix: rewrote both wrappers to the skampere3 mirror toolchain (Lean 4.22.0; originals kept as `*.skampere1.bak`), verified a
real compile of a gate solution (Mathlib loads; genuine elaboration errors in 10.7 s). The broken scoring outputs were moved
to `evals/gate_u0/failed_scoring_broken_lake_wrapper_12-13-2026/`; the same 1,080 completions (`raw.jsonl`, seed 91) are
re-scored unchanged, so the gate remains a pure reproduction check with the same 37-69 acceptance band.
The 12-13 smoke test's 0 trained sequences were also consistent with this bug (all rewards 0), so trainer Lean rewards are
re-verified by the first job's mixed-group count.
Driver tweak (A9b): if `evals/gate_u0/raw.jsonl` already holds all 1,080 completions, the gate skips the GPU-memory wait
(re-scoring is CPU-only Lean checking); probes/training keep the unchanged GPU guard.

## A10 (12-14-2026 09:55 PST): infrastructure outage, no relaunch

skampere3 went off the network between 23:37 PST (last commit) and 09:05 PST. skampere1/2 and mercury1/2 accept ssh authentication but never open a shell. No other GPU node is reachable without a Slurm allocation that does not exist. Exp 26 is paused at the probe stage with no frozen forecast and no training run, so no outcome-dependent choice has been made. Protocol, seeds, cells and verdict rules are unchanged. If the work moves to another node, add its host, GPUs and work dir here and in STATUS.md before relaunching.

## A11 — PROTOCOL 2.6 cannot be executed; run HALTED before freezing (12-14-2026 20:30 PST)

**Finding (probe data only, nothing frozen, no training started).** The primary rule failed at every n (empty HL stage-A pool), so the §2.3 fallback median split ran: n_cell = 104, quadrants HH 165 / HL 104 / LH 104 / LL 166. Over the 3 probes only 93 of 539 train tasks (17.3%) are ever mixed (mixedness 1.0: 49, 0.67: 25, 0.33: 19); the other 446 tasks had 0 successes in all 24 samples (no all-success tasks). Mixed tasks per quadrant: HH 89, HL 4, **LH 0, LL 0**. Measured rho (probe 1/2/3): HH 49.4/44.6/52.3; HL 1.01/0.66/1.11 (H 0.038/0.010/0.019); LH 0/0/0; LL 0/0/0; UNI 11.8/7.9/10.3. The driver stopped at LH (5704d637); LL would have stopped next.

**Why §2.6 is not executable.** §2.6 says an environment with rho = 0 is "replaced by the next hash-ranked candidate set before freezing". "Candidate set" is undefined. Under the natural reading (next hash window inside the same quadrant) the replacement has rho = 0 again, because the whole LH and LL quadrants contain no mixed prompt; LH has exactly n_cell = 104 members, so there is no next window at all, and LL has one more window, also zero. Any cell with rho > 0 must contain some of the 93 mixed prompts, so any repair has to move prompts across the signal boundary, drop cells, floor log rho, or re-probe. Each of these changes the pre-registered design (cell definition, Eq. 7, or probe regime), which §2.6 does not cover.

**Mega-QA (12-14-2026 ~20:15 PST, round-robin pick agy/Gemini, second reviewer stanford-codex via codexd-su; logs in `qa/`).** Both reviewers: §2.6 is not fully determined; every workable fix is a design change; do not apply silently; recommended action is stop before freezing and have the owner decide. Reviewer-proposed repair, if approved: (f) padded mixed-support cells (agy): split the 93 mixed tasks across the four cells by admission x mixedness, pad each cell to n_cell = 104 with hash-ranked disjoint zero-signal tasks from the matching admission half, UNI unchanged, label results "post-probe amended". Codex's variant: donor swap across the signal boundary preserving admission side. Mixed-only cells (<= 23 per cell) break the n_cell >= 24 floor; dropping LH/LL leaves 3 environments (min exact one-sided permutation p = 1/6, L1 cannot pass at 0.05); a rho floor changes the frozen Eq. 7; re-probing breaks the 3 x G=8 design and costs GPU time.

**Action taken.** No cell was replaced, nothing was frozen, no run launched. Verdict if closed unamended: INCONCLUSIVE, design infeasible before training; L1/L3 untested (not an L1 fail, not a coefficient-transfer refutation); L2 untested. Owner decision needed: approve an amended allocation (e.g. option f) with explicit population, allocation rule, positivity check and verdict caveats, or close.
