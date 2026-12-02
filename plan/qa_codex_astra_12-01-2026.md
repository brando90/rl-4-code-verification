# Self-contained read-only QA prompt for Codex GPT-6.2-Astra Ultra — 12-01-2026 (1 Dec 2026)

**Doc link:** https://github.com/brando90/rl-4-code-verification/blob/main/plan/qa_codex_astra_12-01-2026.md

**As of:** 12-01-2026 (1 Dec 2026).

**TLDR:** Copy-paste read-only Stage-1 reviewer prompt in Brando Miranda's voice for Codex `gpt-6.2-astra` (`ultra` effort, bounded 3-stage QA: reviewer → builder → outcome) checking the 12-01-2026 files, the R1–R6 register against the repo, and every calculation in the Experiment 25 pooled 3A-vs-4B analysis (`results_11-30-2026.md`).

**Suggested model + effort + harness (outside prompt per Rule 36):** Codex CLI (`codex`), model `gpt-6.2-astra` (or `gpt-6-astra` if `gpt-6.2-astra` aliases there on host; report exact model ID used), reasoning effort `ultra`, read-only pass (no file edits, no git commits, `$0` API keys — subscription CLI only).

---

## Copy-paste prompt (Brando's voice)

```markdown
I want a read-only Stage-1 QA review of my repo `rl-4-code-verification` (current directory, branch `main`). ("ub9sc" and "ub9" mean ultimate brando9 scalable coworker, the assistant that works for me, Brando Miranda.)

Follow these rules strictly:
- Read `CLAUDE.md` and `AGENTS.md` first and obey every rule in them.
- Stay strictly READ-ONLY in Stage 1: do NOT write, edit, or delete any file in or outside the working tree; do NOT run `git commit`, `git push`, `git checkout`, or touch branches.
- Before any shell or Python command, run `unset OPENAI_API_KEY ANTHROPIC_API_KEY GEMINI_API_KEY XAI_API_KEY` and `export CUDA_VISIBLE_DEVICES=""` (`PYTHONDONTWRITEBYTECODE=1` so no `.pyc` files are written).
- No GPU jobs, no network model calls, never print secrets, and never copy meeting-note or transcript text anywhere.
- Three stages max (reviewer, builder, outcome):
  1. **Stage 1 — Reviewer (you, read-only):** execute deterministic CPU checks in memory (`python3 -B -c ...`), audit every claim and number below against committed files and git commits, and report `VERDICT: PASS` or `VERDICT: FAIL` with ranked findings (`CRITICAL / HIGH / MEDIUM / LOW`, `file:line`, claimed vs recomputed value).
  2. **Stage 2 — Builder (`ub9sc`, only if Stage 1 finds real bugs):** verifies each finding against source artifacts, edits the files on `main`, and reruns deterministic CPU checks (no automatic re-review loop).
  3. **Stage 3 — Outcome:** writes the final `PASS / FIXED / BLOCKED` outcome and SHA-256 manifest; stop after Stage 3 (three stages max).

Verify all three areas below from raw repo evidence:

1. **New 12-01-2026 files, hashes, and repo hygiene:**
   - Check `plan/STAGE1_DONE_12-01-2026.md` and verify `sha256sum` on every created file:
     - `docs/NEXT_STEPS_12-01-2026.md`
     - `experiments/14_irt_2pl_ability_vs_heldout_pass1_forecast_swebench_verified_164_systems/results_portability_check_12-01-2026.md`
     - `docs/qa_12-01-2026/make_test_summary_12-01-2026.md`, `docs/qa_12-01-2026/make_test_12-01-2026.log`, and `docs/qa_12-01-2026/make_test_strict_dev_12-01-2026.log` (confirm exact passed/failed/skipped/error counts, first error lines, and whether each failure is truly environment-only vs a real code defect)
     - `docs/qa_12-01-2026/next_experiments_12-01-2026.md`
     - `plan/qa_opus55_12-01-2026.md` and `plan/qa_codex_astra_12-01-2026.md`
   - Confirm `docs/NEXT_STEPS_11-26-2026.md` has zero diff (`git diff -- docs/NEXT_STEPS_11-26-2026.md`), and no `PROTOCOL.md`, frozen forecast JSON, or historical scored CSV/JSON was touched (`git status --short`).
   - Check `12-01-2026` / `1 Dec 2026` dating in every filename and top header, `# Title` + `**Doc link:**` + `**TLDR:**` + `**TLDR-end:**` compliance, `veribench@1.3` naming, and harness + model + `DT`/`no DT` tags on every result.

2. **Register claims (`docs/NEXT_STEPS_12-01-2026.md`), Exp 14 portability, and next-experiments math:**
   - Verify every commit hash (`9b9c02ff`, `3133e5ff`, `7f88b93e`, `24cc68ec`, `3e7ae6fc`, `b9497d3a`, `1bc4faa4`, `a27c62cd`), archive tags (`archive/claude-admiring-heisenberg-eok3j4-11-26-2026`, `archive/ub9-valkyrie-hosted-migration-11-26-2026`), and `docs/DECISIONS.md` (`D-113`, `D-114`).
   - Verify R1–R6 one by one against their source files: what changed since 11-26, exact blocker, launch gate, and single next action + owner (including R1 `4/8` B200s and `0/8` H200s in `admission.json`; R2 `ea980cb0...` SHA-256 `6df85b39...`, `22/24` Lean 4.22.0 compile pass, `16/24` `sorry` references; R3 `proof_fraction_feedback1` + R2 dependency; R4 `1/731` real `D_gold` control + expired Valkyrie login; R5 `B_s3` completion; R6 SNAP inventory rule).
   - Verify `results_portability_check_12-01-2026.md` against `expt_v1/analyze_e14.py` (`reproduce_e07_h2`), `AMENDMENT_stop_rule_numpy_pin_11-27-2026.md`, and `expt_v1/stop_rule_amendment_11-27-2026.py` (including why `stop_rule_amendment_11-27-2026.py` enforces `mode="exact"` when `numpy_version == "2.2.6"` and how `NPY_DISABLE_CPU_FEATURES="AVX512F"` restores `-0.012138953190928725`).
   - Audit `docs/qa_12-01-2026/next_experiments_12-01-2026.md`: check GPU-hour arithmetic, frozen-protocol requirements against each experiment's `PROTOCOL.md`, and the 4-vs-4 permutation p-value lower-bound proof (`>= 6/70 = 0.0857` two-sided when `B_s0, B_s1 > A_s0`).

3. **Bit-level verification of Experiment 25 pooled 3A-vs-4B analysis (`experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/expt_v1/results/full_run_at3558/results_11-30-2026.md` and `results.md`):**
   - Run `python3 -B` against `expt_v1/code/analyze_e25.py` and the committed JSON/CSV/log files (`summary_eval_B_s3_u016.json`, `summary_eval_B_s3_u032.json`, `summary_eval_B_s3_u048.json`, `B_s3_log.jsonl`, `B_s3.attempts`, `analysis_e25_A012_B0123.json`, `per_task_u48_A012_B0123.csv`, `recount.txt`, `stats_extra.txt`, `stall_check_B_s3_out.txt`, plus seeds 0–2 in `full_run_at1788/` and `full_run_at2925/`):
     - Confirm every cell of the 7-run `u48` table (`strict %`, `cells / 4320`, `compile rate`, `stated theorems / cell`), plus `B_s3` `u16` (`78/1080 = 7.22%`), `u32` (`87/1080 = 8.06%`), `truncated_rate` (`0.53%` -> `0.5%`), and rescored-6 vs other-26 sample means (`22.3` vs `20.8`).
     - Recompute the 7 run means (`A`: `50.89`, sample SD `12.2`; `B`: `29.89`, sample SD `23.8`; `B − A = -21.00`), exact 3-vs-4 permutation (`35` splits, `10/35` two-sided `p = 0.286`, `5/35` one-sided `0.143`, min two-sided `2/35 = 0.057`), and post-hoc `< 20%` hypergeometric (`6/21 = 0.2857`).
     - Re-run or verify the 10,000-draw D-013 task-group bootstrap (`seed 20261021`) for 3A-vs-4B (`u16` `-2.85 [-4.35, -1.42]`, `u32` `-5.68 [-8.45, -2.97]`, `u48` `A` `50.89 [43.55, 57.84]`, `B` `29.89 [24.75, 34.91]`, `B − A` `-21.00 [-24.29, -17.73]`, and all four Goodhart audit contrasts: compile `-21.1`, stated theorems `+1.59`, honest theorems `-0.21`, truncated `-0.7`) AND confirm `--seeds 0,1,2` still reproduces `-16.25 [-19.17, -13.28]`.
     - Check `B_s3_log.jsonl` deduplicated by last entry per update: 6-update strict-success means (`8.3, 17.5, 14.5, 6.2, 6.2, 6.5, 13.0, 13.5`), smooth reward range, active-group fractions (`1-8: 0.19`, `9-24: 0.23`, `25-48: 0.15`), and resumed updates 9–12 consistency (`23, 19, 28, 22` vs `22, 18, 27, 22`).

Start your reply with `VERDICT: PASS` or `VERDICT: FAIL`, give exact `file:line` citations and numbers for every finding, and finish with `TLDR-end: [rl4cv: codex astra QA 12-01-2026] ...`.
```

**TLDR-end:** [rl4cv: codex astra QA prompt 12-01-2026] Self-contained read-only Stage-1 QA prompt in Brando's voice for Codex `gpt-6.2-astra` (`ultra`) checking the 12-01-2026 deliverables, R1–R6 register evidence, and Experiment 25's 3A-vs-4B numbers under a 3-stage max workflow.
