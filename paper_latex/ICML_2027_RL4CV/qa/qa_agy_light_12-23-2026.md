**TLDR-start:** [rl-4-code-verification: ICML 2027 light QA] Adversarial read-only QA audit of the inline ICML 2027 paper, Experiment 25/26/28 protocols/audits/scripts, and Experiment 08 v28 Gemma-3 full-chain scripts (no tools called; truncation of the final 13,731 bytes noted below).

## Critical

1. **Exp 26 `driver.sh` + `gpu_guard.sh` multi-pass and finalization deadlock when GPU 7 stays occupied**
   - **Location:** `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/scripts/driver.sh:54-67`, `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/scripts/gpu_guard.sh:5-12`
   - **Offending text:**
     - `driver.sh:57`: `bash $SD/gpu_guard.sh $g ${TRAIN_GUARD_GIB:-75} || break`
     - `driver.sh:64-66`: `for pass in 1 2 3 4 5; do ... lane ${GPUS[0]} & L0=$!; sleep 60; lane ${GPUS[1]} & L1=$!; wait $L0 $L1`
   - **Why it is a real bug:** Per `AMENDMENTS.md:109`, GPU 7 has only `19.9 GiB` free (`< 75 GiB`). Sixty seconds after `L0` claims `LL_s0` on GPU 5, `L1` enters `lane 7`, sees `job_LL_s0.done` does not exist yet, and blocks inside `gpu_guard.sh 7 75` until `DEADLINE` (12-31-2026 23:59 PST). Because `wait $L0 $L1` waits for **both** lanes before starting `pass 2`, (a) any job that transiently fails on GPU 5 in pass 1 will **never be retried** (GPU 5 sits idle until `DEADLINE`, then `past_deadline && break` exits), and (b) even if GPU 5 completes all 15 jobs in pass 1, `L1` blocks `finalize.sh` from running until the Dec 31 deadline.
   - **Exact fix:** Put the multi-pass retry loop inside each `lane()` independently (remove the outer `for pass` barrier around `wait $L0 $L1`), skip already-claimed jobs (`[ -d $W/claims/${e}_s$s ] && continue`) before calling `gpu_guard.sh`, and have `gpu_guard.sh` (or `lane()`) exit `0` as soon as all 15 `job_*.done` markers exist.

2. **Factual numerical contradiction: Exp 25 `fp16` mismatch gate claimed `<= 0.14%` four times in the paper, but rollout audit measured `0.3837%`**
   - **Location:** `paper_latex/ICML_2027_RL4CV/body.tex:16`, `paper_latex/ICML_2027_RL4CV/sections/01_intro.tex:46`, `paper_latex/ICML_2027_RL4CV/sections/02_method.tex:57`, `paper_latex/ICML_2027_RL4CV/sections/04_reward_collapse.tex:4` vs `experiments/25_smooth_vs_strict_reward_grpo_qwen3_1p7b_sft_vbv1_3_d013/RESULTS_rollout_collapse_audit_12-23-2026.md:27`
   - **Offending text:**
     - `body.tex:16`: `whereas \texttt{fp16} with \texttt{fp32} master weights holds mismatch $\le 0.14\%$`
     - `sections/01_intro.tex:46`: `cuts mismatch below $0.14\%$ across $48$ updates (Exp~25)`
     - `sections/02_method.tex:57`: `remaining $\le 0.14\%$ across all 48-update Exp~25 runs`
     - `sections/04_reward_collapse.tex:4`: `\texttt{fp16} with mismatch $\le 0.14\%$`
     - Contradicted by `RESULTS_rollout_collapse_audit_12-23-2026.md:27`: `B_s2 reached ... the highest mismatch gate share (0.003837, still below the 0.01 abort limit)`
   - **Why it is a real mismatch:** `0.003837` is `0.3837%` (`2.7×` above the `<= 0.14%` ceiling stated across the abstract, intro, method, and Section 4). `qa/source_check.md:43` passed only because `experiments/25_.../results.md` still carries the stale `0.14%` figure.
   - **Exact fix:** Verify the per-run maximum gate share across all 7 Exp 25 runs, update `experiments/25_.../results.md` to match the audit (`<= 0.384%`, still `< 1%` abort limit; or report Arm A vs Arm B max separately), and update all four LaTeX statements and `% SRC:` lines accordingly.

3. **Exp 26 `run_one.sh` checkpoint pruning deletes ALL checkpoints when it logs `"skipping prune"`**
   - **Location:** `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/scripts/run_one.sh:48-50` (contradicting `AMENDMENTS.md:94`)
   - **Offending text:**
     ```bash
     KEEP="$(python3 -c "import json;print(json.load(open('$TR/HALF_DONE.json'))['ckpt'], json.load(open('$TR/BUDGET_DONE.json'))['ckpt'])")"
     [ -n "$KEEP" ] || { log "job $J: could not read checkpoint names; skipping prune"; KEEP="__none__"; }
     for d in $TR/ckpt_u*; do case " $KEEP " in *" $(basename $d) "*) ;; *) rm -rf "$d";; esac; done
     ```
   - **Why it is a real bug:** If reading `HALF_DONE.json`/`BUDGET_DONE.json` fails so `KEEP` is empty, line 49 logs `"skipping prune"` and sets `KEEP="__none__"`, then executes line 50 anyway. Because no checkpoint directory is named `__none__`, the `*) rm -rf "$d"` branch deletes **every** `ckpt_u*` directory including `HALF` and `BUDGET`.
   - **Exact fix:**
     ```bash
     if [ -n "$KEEP" ]; then
       for d in "$TR"/ckpt_u*; do
         [ -e "$d" ] || continue
         case " $KEEP " in *" $(basename "$d") "*) ;; *) rm -rf "$d" ;; esac
       done
     else
       log "job $J: could not read checkpoint names; skipping prune"
     fi
     ```

4. **Exp 26 `finalize.sh` / `common.sh` never set `GROUPS_CSV`, silently invalidating the paper's `group_id` cluster bootstrap claim**
   - **Location:** `experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/scripts/finalize.sh:6`, `common.sh:1-33`, `AMENDMENTS.md:10` vs `paper_latex/ICML_2027_RL4CV/sections/05_lean_2x2.tex:62`
   - **Offending text:**
     - `finalize.sh:6`: `$VENV/bin/python $X/analysis/analyze_e26.py $X $W/evals ${GROUPS_CSV:-} >> $LOG 2>&1 || log "analysis failed"`
     - `sections/05_lean_2x2.tex:62`: `Following the locked analysis script (\texttt{analyze\_e26.py}; paired \texttt{group\_id} cluster bootstrap crossed with seed resampling, $10{,}000$ draws)`
   - **Why it is a real mismatch/bug:** `GROUPS_CSV` is never defined in `common.sh`, `driver.sh`, or `finalize.sh`. Per `AMENDMENTS.md:10`, when `GROUPS_CSV` is omitted, `analyze_e26.py` silently falls back to task-level clusters instead of `group_id` clusters, contradicting the paper's stated inference method.
   - **Exact fix:** Export `GROUPS_CSV` in `common.sh` pointing to the frozen D-013 validation `task_id,group_id` CSV (and verify `[ -s "$GROUPS_CSV" ]` in `finalize.sh`), or explicitly document task-level clustering if no group mapping file exists.

5. **Audit-completeness and submission-readiness blockers (truncated Exp 28 payload + unresolved placeholders)**
   - **Location:** Prompt truncation at `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/results.md:27` (`<truncated 13731 bytes>`); `paper_latex/ICML_2027_RL4CV/generated/e26_numbers.tex:2,7-21,37-41`
   - **Offending text:**
     - Inline payload ends at `results.md (27 l <truncated 13731 bytes>`, omitting Exp 28's `results.md`, `forecasts/e28_probe_forecast_12-23-2026.json`, `scripts/{submit_e28.sh,gen_probe_e28.sbatch,score_probe_e28.sbatch,collect_e28.sh}`, and any files #25–37.
     - `generated/e26_numbers.tex:2`: `\newcommand{\EVerdict}{\PH{Verdict}}` (19 red `\PH{...}` macros active in abstract, Section 5, Table 3, and conclusion).
   - **Why it blocks PASS:** Exp 28's Slurm/shell scripts and forecast JSON were not present in the prompt and therefore were **not audited** (per no-tool constraint); additionally, the ICML PDF cannot be submitted while `\PH{...}` placeholders remain unresolved.
   - **Exact fix:** Re-run light QA on the truncated Exp 28 scripts/forecast/results separately, and regenerate `generated/e26_numbers.tex` once Exp 26 held-out evaluations complete.

---

## Major

1. **`Makefile` missing prerequisites and `finalize.sh` cross-polluting ICML figures**
   - **Location:** `paper_latex/ICML_2027_RL4CV/Makefile:14-17,21-22`, `experiments/26_.../scripts/finalize.sh:24-29`
   - **Offending text:**
     - `Makefile:14`: `generated/e26_numbers.tex:` (no prerequisites, not `.PHONY`)
     - `Makefile:21`: `$(FIGS): scripts/make_paper_figures.py`
     - `finalize.sh:27`: `cp "$P27/figures/"*.pdf "$ICML/figures/" 2>/dev/null || true`
   - **Why it is a real bug:** (a) Once `generated/e26_numbers.tex` exists, `make all` / `make macros` never re-runs `fill_e26_numbers.py` when `results_e26.json` updates; (b) `$(FIGS)` does not depend on `results_e26.json` or `e26_forecast.json`, so `finalize.sh`'s `make all` skips regenerating `fig_exp26_overview.pdf`; (c) `finalize.sh:27` copies Exp 27 PDFs into `$ICML/figures/` right before `git add -A "$ICML"`, polluting the ICML directory with Exp 27 artifacts.
   - **Exact fix:** Add `$(EXP26_DIR)/forecasts/e26_forecast.json $(wildcard $(EXP26_DIR)/analysis/out/results_e26.json)` as prerequisites to both `generated/e26_numbers.tex` and `$(FIGS)` (or mark `macros`/`figures` `.PHONY` with force rebuild), and delete `finalize.sh:27` (letting `make figures` build ICML's own figures via `$VENV/bin/python`).

2. **Abstract conflates held-out validation pass@1 with in-loop training strict rate in Exp 25**
   - **Location:** `paper_latex/ICML_2027_RL4CV/body.tex:16`
   - **Offending text:** `doubling conditional non-proving smooth reward ($+103\%$ to $+133\%$) while strict accuracy stalls ($3.82\%$) or regresses ($15.8\% \to 5.0\%$).`
   - **Why it is a real mismatch:** `3.82%` is `B_s2`'s **held-out validation** pass@1 at update 48 (`165/4,320`), whereas `15.8% -> 5.0%` is `B_s3`'s **in-loop training** strict rate across updates 9–16 vs 17–32 (`15.82% -> 4.98%`, ending at `15.65%` held-out validation pass@1). Putting both under `"strict accuracy"` without labels conflates training telemetry with held-out validation.
   - **Exact fix:** Rewrite to: `while held-out strict pass@1 stalls (\texttt{B\_s2}: $3.82\%$, $165/4{,}320$) or in-loop training strict rate regresses (\texttt{B\_s3}: $15.8\% \to 5.0\%$, ending at $15.65\%$ held-out val).`

3. **Arithmetic error in Exp 18c regret ratio (`2.4x` vs `2.6x`)**
   - **Location:** `paper_latex/ICML_2027_RL4CV/sections/03_cross_domain.tex:36,39`
   - **Offending text:** `top-1 regret $0.209$ ... ($0.197$)` (line 36); `top-1 regret $0.081$ ($2.4{\times}$ lower than Eq.~7).` (line 39)
   - **Why it is a real mismatch:** `0.209 / 0.081 = 2.58x` (`2.6x` lower than Eq. 7), whereas `0.197 / 0.081 = 2.43x` (`2.4x` lower than random).
   - **Exact fix:** Change `$2.4{\times}$ lower than Eq.~7` to `$2.6{\times}$ lower than Eq.~7 and $2.4{\times}$ lower than random`.

4. **Exp 26 Table 3 omits started run `HH_s0` while Section 5 text sums all 5 runs (`115` updates)**
   - **Location:** `paper_latex/ICML_2027_RL4CV/sections/05_lean_2x2.tex:43-44,49,56` vs `experiments/26_.../TELEMETRY_AUDIT_12-23-2026.md:11-15`
   - **Offending text:**
     - `sections/05_lean_2x2.tex:49`: `In-loop training telemetry across started runs (\texttt{HH\_s1} u44, \texttt{LH\_s0} u42, \texttt{LL\_s0} u18 complete, \texttt{UNI\_s0} u5)`
     - `sections/05_lean_2x2.tex:56`: `Live in-loop training telemetry across all $115$ completed updates`
   - **Why it is a real mismatch:** The 4 runs named in Table 3 total `44 + 42 + 18 + 5 = 109` updates; the `115` total in line 56 includes `HH_s0` (6 updates, 48 active groups, `29.06%` last-5 train strict, crashed pre-A13). Omitting `HH_s0` from Table 3 without disclosure makes `HH` show only the higher-scoring `HH_s1` (`78.6%`) and leaves the `109` vs `115` discrepancy unexplained.
   - **Exact fix:** Add a note in Table 3's caption: `(\texttt{HH\_s0} crashed at u7 pre-A13 after 6 updates, 48 active groups, 29.1\% train strict; included in the 115-update gate total)`.

5. **Overbroad scoping of Arm B all-fail group fractions (`64.5%–82.4%` and `195–211/256`)**
   - **Location:** `paper_latex/ICML_2027_RL4CV/body.tex:16`, `sections/01_intro.tex:47`, `sections/04_reward_collapse.tex:28,30`, `experiments/25_.../RESULTS_rollout_collapse_audit_12-23-2026.md:11,20-23`
   - **Offending text:**
     - `sections/04_reward_collapse.tex:28`: `In Arm~B, \textbf{$165$--$211 / 256$ groups ($64.5\%$--$82.4\%$)} contain \emph{zero} strict proofs`
     - `sections/04_reward_collapse.tex:30`: `In \texttt{B\_s2} and \texttt{B\_s3}, all-fail smooth-only groups stayed locked at $195$--$211/256$ ($76\%$--$82\%$)`
   - **Why it is a real mismatch:** In the audit table (`RESULTS_rollout_collapse_audit_12-23-2026.md:20-23`), escaping runs `B_s0` and `B_s1` drop to `86/256` (`33.6%`) and `68/256` (`26.6%`) in `u33–48`; `165–190/256` (`64.5%–74.2%`) holds in initial training (`u1–16`) across all 4 Arm B runs, and `165–211/256` (`64.5%–82.4%`) holds across all blocks of failing runs `B_s2`/`B_s3` (with `195–211/256` specifically in `u17–48`, since `B_s3` started at `165` and `B_s2` at `190` in `u1–16`).
   - **Exact fix:** Scope `165–190/256` (`64.5%–74.2%`) to early training (`u1–16`) across all Arm B runs and `165–211/256` (`64.5%–82.4%`) to failing runs `B_s2`/`B_s3` (and qualify `195–211/256` as `in u17–48`) across `body.tex:16`, `01_intro.tex:47`, `04_reward_collapse.tex:28,30`, and `RESULTS_rollout_collapse_audit_12-23-2026.md:11`.

6. **Broken GitHub `Doc link:` URLs (`brandomiranda` instead of `brando90`)**
   - **Location:** `experiments/26_.../TELEMETRY_AUDIT_12-23-2026.md:3`, `experiments/25_.../RESULTS_rollout_collapse_audit_12-23-2026.md:3`, `experiments/08_.../expt_v28_llama32_family/gemma_full_launch_12-23-2026.md:3`
   - **Offending text:** `https://github.com/brandomiranda/rl-4-code-verification/blob/main/...`
   - **Why it is a real bug:** The GitHub owner is `brando90` (cf. `experiments/28_.../README.md:3`), so all three links 404.
   - **Exact fix:** Replace `github.com/brandomiranda/` with `github.com/brando90/` in all three files.

---

## Minor

1. **Missing citations for key benchmarks, models, and systems**
   - **Location:** `paper_latex/ICML_2027_RL4CV/sections/02_method.tex:52`, `sections/03_cross_domain.tex:13,36,57,62`, `refs_anon.bib`, `refs_arxiv.bib`
   - **Offending text:** `vLLM`, `Reasoning Gym`, `Llama-3.2`, `Gemma-3`, `GINC-HMM`, and `2PL IRT` appear without citations (whereas `Qwen3` is cited via `\citep{qwen3}`).
   - **Exact fix:** Add verified BibTeX entries for vLLM, Reasoning Gym, Llama-3.2, Gemma-3, GINC-HMM, and IRT to both `refs_anon.bib` and `refs_arxiv.bib` and cite them on first mention.

2. **Missing update-block labels in Exp 25 tables and text-mode minus signs in Table 3**
   - **Location:** `paper_latex/ICML_2027_RL4CV/sections/04_reward_collapse.tex:43-44`, `sections/A_appendix.tex:42`, `sections/05_lean_2x2.tex:41,63-64`
   - **Offending text:**
     - `04_reward_collapse.tex:43-44`: `Trained` / `seqs/up` (omits `(u1--8$\to$33--48)`, unlike adjacent columns labeled `(u1--16$\to$33--48)`).
     - `A_appendix.tex:42`: `$P(\text{sm}{>}0\mid\text{st}{=}0)$` (omits `(u1--16$\to$33--48)`).
     - `05_lean_2x2.tex:41`: `Frozen math $\Uhat$ (pp) & \EUhatHH & ...` (renders `-7.51` in text mode with hyphens and lacks `+` on positive values); `05_lean_2x2.tex:63-64` mixes math-mode (`$\ELoneCI$`) and text-mode (`\ELthreeCI`) wrappers around generated macros.
   - **Exact fix:** Add the explicit block ranges to both table headers; wrap `\EUhat*` in math mode `$...$` (with explicit `+` for positive values in `fill_e26_numbers.py` or LaTeX); standardize math vs text mode for all generated macros in `05_lean_2x2.tex:63-64`.

3. **Minor metric/seed qualification & traceability gaps**
   - **Location:** `paper_latex/ICML_2027_RL4CV/sections/01_intro.tex:48`, `sections/03_cross_domain.tex:13`, `sections/05_lean_2x2.tex:69`, `sections/A_appendix.tex:73`
   - **Offending text:**
     - `05_lean_2x2.tex:69` & `A_appendix.tex:73`: `Qwen3-4B SFT checkpoint ($8.98\%$ val pass@1)` (unqualified vs Section 3's 2-seed pooled `8.84%`).
     - `01_intro.tex:48`: `At Qwen3-1.7B SFT ($4.44\%$ val pass@1)` (missing `48/1,080, no DT, gate`).
     - `03_cross_domain.tex:13`: `224/384 positive` and `regret ($0.93$ vs.\ $2.22$--$2.23$)` lack `% SRC:` backing (line 44's `% SRC` cites `law+alpha` `1.08`/`0.96`, not `0.93`).
   - **Exact fix:** Qualify `8.98%` as `(single seed s20260830, 97/1,080, no DT)` and `4.44%` as `(48/1,080, no DT, gate)`; add exact `% SRC:` comments for `224/384` and `0.93`.

4. **Double-blind anonymization audit & source-hygiene notes**
   - **Location:** `paper_latex/ICML_2027_RL4CV/body.tex:2-22`, `sections/02_method.tex:40`, `refs_anon.bib:4-5`
   - **Finding:** **Zero direct author, affiliation, username, hostname, or repo-URL leaks** appear in the compiled text of `00_main_icml2027.tex`, `body.tex`, `sections/*.tex`, or `refs_anon.bib`.
   - **Minor hygiene fixes:** Strip `% CS197 move ...` (Stanford course shorthand) comments from `body.tex` before any source release; replace internal decision ID `(D-013)` (`02_method.tex:40`) with plain prose; confirm `rhoh_parent` (`refs_anon.bib:4-5`) has no public de-anonymized preprint matching its verbatim title before ICML submission.

5. **Exp 08 v28 `submit.sh` guard/usage and Gemma-3 forecast JSON parity**
   - **Location:** `experiments/08_.../expt_v28_llama32_family/submit.sh:4-9,61`, `forecasts/gemma3_full_forecast_12-23-2026.json:1` vs `PROTOCOL.md:93`
   - **Offending text:** `submit.sh:9` (`MODE=${1:?smoke or full}`) omits `gemma-smoke|gemma-full`; `submit.sh:61` checks only `prepare_receipt.json` (would not catch running `gemma-full` inside the Llama directory); `PROTOCOL.md:93` prediction #5 (cross-family ordering) is omitted from `gemma3_full_forecast_12-23-2026.json`.
   - **Exact fix:** Update `submit.sh:6,9` usage text and add `test -f token_manifest_gemma3.jsonl && test -f data/tokens_gemma3.pt` at line 61; record prediction #5 in any future forecast freeze (do not edit an already-frozen forecast post-launch).

6. **Exp 28 `--thinking on` check (pending inspection of truncated `gen_probe_e28.sbatch`)**
   - **Location:** `experiments/28_qwen3_4b_lean_rho_h_probe_l2_scale_start_23Dec2026/PROTOCOL.md:18` vs `experiments/08_.../expt_v28_llama32_family/PROTOCOL.md:24`
   - **Offending text:** Exp 28 specifies `--thinking on`, while Exp 08 v28's protocol references Qwen3 SFT's empty think block (`No empty think block`).
   - **Exact fix:** Confirm `gen_probe_e28.sbatch` matches `expt_v26`'s exact `8.98%` validation generation flags (already gated by Exp 28's `8.98% ± 2.0 pp` update-0 validation check).

**TLDR-end:** [rl-4-code-verification: ICML 2027 light QA] Found 5 Critical (Exp 26 GPU-7 multi-pass/finalize deadlock, `0.14%` vs `0.3837%` Exp 25 mismatch contradiction, `run_one.sh` checkpoint-deleting prune bug, missing `GROUPS_CSV` breaking `group_id` bootstrap, plus truncated Exp 28 payload and 19 active `\PH{}` placeholders), 6 Major, and 6 Minor issues; zero direct double-blind leaks in compiled ICML text.
VERDICT: FAIL
