# Independent `agy` QA & Honest ICML 2027 Readiness Audit (`12-26-2026`)

- **Reviewer:** Independent `agy` CLI (`gemini-4-neon`, `--effort high`, strictly read-only, `1 model, 1 stage`, `$0.00` billed API spend)
- **Baseline Compared Against:** [agy_icml2027_readiness_audit_12-25-2026.md](agy_icml2027_readiness_audit_12-25-2026.md) (commit `bad636a1`)
- **Initial Part A Verdict:** `FAIL_FIX_REQUIRED` (`6 [MAJOR]`, `5 [MINOR]` defects; `0 [CRITICAL]` receipt errors — grand deduplicated totals `19,538/19,538` hidden tests across `19` conditions & `58,751` theorems across `18` checkpoints verified exact)
- **Post-Fix Status (`12-26-2026`):** **ALL `11 / 11` technical, mathematical, rounding, anonymity, and prose defects FIXED and deterministically re-verified** (`make icml arxiv check`, `verify_icml_submission.py` `SUBMISSION_CHECK_PASSED` incl. `\brl4cv\b` anonymity guard, `100%` Type-1 fonts, `0` Overfull/Undefined, `0` missing `% SRC:`). Remaining empirical work (`HH_s2` Wave-2 completion, `B_drgrpo_s3`/`B_strict_gated_s3` seed-3 completion, Exp 28 4B OOM audit + L2 GRPO, and one-time 222-task sealed test evaluation) is honestly documented as active/future work.

## Defect Reconciliation Table (`11 / 11` Addressed)

| # | Severity | Catch | Resolution Applied (`12-26-2026`) |
|---:|---|---|---|
| 1 | `[MAJOR]` | Faulty Cauchy–Schwarz attribution, dangling ref, and logical non-sequitur on $\rho \ge 1.453\,H$ in `05_lean_2x2.tex` | **FIXED:** Removed dangling ref & Cauchy–Schwarz; replaced with exact $\sum m_p^2 \ge m_{\min}\sum m_p$ ($m_{\min}=1/(G-1)$) bound + true 3-domain empirical tie explanation (RG $\rho\ge 131.6\gg 2$, Math 14B $\rho_0<2.487$, Lean A12 co-ordering). |
| 2 | `[MAJOR]` | Exp 26 update-count contradiction (`140u`/`66u`/`32u` vs `144u`/`71u`/`37u`) | **FIXED:** Audited deduplicated `log.jsonl` across all 9 B200 runs (`HH_s1 140u/4,640`, `LH 66–107u/3,880–5,064`, `UNI_s0 32u/768`, `UNI_s1 58u/2,240`, `HL 19–26u/64–96`, `LL 18–19u/8–16`; `2.5×–7.8×` / `3.7×–7.8×` vs `LL`, `40×–633×` seqs); reconciled across `RESULTS_5CELL_HELDOUT_12-26-2026.md`, `tab:e26`, and all `.tex` sections. |
| 3 | `[MAJOR]` | Overclaiming `"prove a double dissociation"` on $n=1$ cross-GPU seed 2 + unqualified task-cluster CI in Sec 5 | **FIXED:** Changed `"prove"` to `"demonstrate a seed-2 causal double dissociation"` throughout; disclosed H200 vs RTX A4000 hardware in Sec 4 & Limitations; qualified Sec 5 CIs/p-values explicitly as task-cluster (excluding seed variance; `HH` $n=1$). |
| 4 | `[MAJOR]` | Rounding-from-rounded arithmetic in 4 Exp 26 pooled means/SDs | **FIXED:** Fixed `analyze_e26_5cell.py` & `e26_5cell_analysis_12-26-2026.json` to compute from exact integer fractions (`LH 59.31%`, SD `0.72 pp`; `UNI 34.65%`; `HL` SD `4.35 pp`) and updated all tables/prose so every subtraction reconciles to `0.00 pp`. |
| 5 | `[MAJOR]` | Double-blind hygiene (`rl4cv.experience` and internal filenames in visible text) | **FIXED:** Scrubbed `rl4cv.experience`, `train_e25/26/29.py`, `loss_e20.py`, `run_e34.py`, `envs_18a.jsonl`, raw receipt JSON filenames, and `.lean` filename from visible TeX prose; added `\brl4cv\b` to `verify_icml_submission.py`. |
| 6 | `[MAJOR]` | Live mid-run tickers in main text & 7-line Related Work stub | **FIXED:** Removed live mid-run tickers (`u8`, `u15`, `Exp 33 u26 OOM`, `Gemma-3 active`) from main-body text (deferred cleanly to Appendix/Limitations), re-scoped Table 1 `L2` label honestly, and expanded Related Work into 3 structured themes within the strict 8-page limit. |
| 7 | `[MINOR]` | Unreferenced `tab:e26`, `eq:rhoH`, `eq:eq7`, `eq:mm_gate`, `app:fp16`, `app:e25`, `app:e26` | **FIXED:** Added explicit `\cref{...}` references for every one of these labels in main text. |
| 8 | `[MINOR]` | Unverified `<= 0.118%` Exp 26 gate share vs stale `0.0945%` `% SRC:` | **FIXED:** Audited all 9 completed B200 `log.jsonl` files (`485` unique updates): true max is **`0.1630%`** (`UNI_s1`; other 8 runs `0.0686%–0.1179%`); logged in `RESULTS_5CELL_HELDOUT_12-26-2026.md` and updated Sec 2.3 + `% SRC:` anchor. |
| 9 | `[MINOR]` | Silent baseline switch (`4.26%` Exp 25 vs `4.44%` seed-91 `gate_u0`) | **FIXED:** Added explicit one-clause clarification in Sec 4 & Appendix A.4. |
| 10 | `[MINOR]` | Ambiguous `+0.476` length correlation in `tab:context` + mixed-budget hidden row in `tab:e26` | **FIXED:** Labeled `+0.476` explicitly as `post-RL rollout length`; updated `tab:e26` hidden row label to `Hidden beh. (fn. †‡)` noting `HH u40` (`41% C`) and Wave-0 `UNI_s0`/`HL_s0`. |
| 11 | `[MINOR]` | Dense lab-notebook shorthand in Abstract | **FIXED:** Tightened and de-jargoned Abstract in `body.tex` (`0` internal IDs, clean scientific prose). |

---

## Verbatim Independent `agy` QA Report (`12-26-2026`)

**TLDR-start:** [rl-4-code-verification: ICML 2027 QA audit] Execute a strictly read-only independent International Conference on Machine Learning (ICML) 2027 quality assurance (QA) audit and Senior Area Chair (SAC) / Award Committee readiness assessment of `/tmp/icml_qa_bundle_12-26-2026.txt`.
Below is a strictly read-only International Conference on Machine Learning (ICML) 2027 quality assurance (QA) audit and Senior Area Chair (SAC) / Award Committee assessment based exclusively on [icml_qa_bundle_12-26-2026.txt](file:///tmp/icml_qa_bundle_12-26-2026.txt) (no files modified).

Acronyms used below: reinforcement learning with verifiable rewards (RLVR), Group Relative Policy Optimization (GRPO), Done Right GRPO (Dr.GRPO), Decoupled Clip and Dynamic Sampling Policy Optimization (DAPO), Reasoning Gym (RG), Markov decision process (MDP), supervised fine-tuning (SFT), Item Response Theory (IRT), area under the receiver operating characteristic curve (AUC), Expected Calibration Error (ECE), confidence interval (CI), standard deviation (SD), percentage points (pp), out of memory (OOM), scaled dot-product attention (SDPA), Compute Unified Device Architecture (CUDA), virtual Large Language Model serving engine (vLLM), Secure Hash Algorithm 256-bit (SHA-256), differential testing (DT), not statistically significant (NS), Area Chair (AC), 16-bit brain floating point (`bf16`), 16-bit half-precision floating point (`fp16`), and 32-bit floating point (`fp32`).

---

## PART A — STRICT SCIENTIFIC, NUMERICAL & REVIEWER-2 QA AUDIT

### 1. Verification of Headline Numbers Against Bundle Receipts

All primary sums, proportions, differences, and grand deduplicated totals were independently recomputed against the receipts in [icml_qa_bundle_12-26-2026.txt](file:///tmp/icml_qa_bundle_12-26-2026.txt):

- **Grand deduplicated totals — VERIFIED EXACT:**
  - Hidden behavioral tests: Experiment 30 (`590+808+1143+1600+1749+1559+1474+130+430 = 9,483` across 9 conditions) $+$ Experiment 26 (`1675+1760+220+14+76+170+1178+1489 = 6,582` across 8 checkpoints) $-$ `76` overlapping `LL_s0` $k{\in}\{0,1\}$ tests $+$ Experiments 29C/38 (`1687+309+1553 = 3,549` across 3 checkpoints) $=$ **`19,538 / 19,538`** across `9 + (8 - 1) + 3 =` **`19` unique conditions**.
  - Post-RL audited theorems: Experiment 30 (`36,026` across 7 Experiment 25 runs) $+$ Experiment 26 (`3876+3939+731+253+511+574+3042+3346 = 16,272` across 8 checkpoints) $+$ Experiments 29C/38 (`2586+709+3158 = 6,453` across 3 checkpoints) $=$ **`58,751` theorems** across `7 + 8 + 3 =` **`18` post-RL checkpoints** (`0` trivial `: True`).
- **Experiment 29C (`48` updates, seed 2) — VERIFIED EXACT:** `B_drgrpo_s2` `1,295/2,160 = 59.9537%` (`59.95%`, `+56.13 pp` vs. `B_s2` `165/4,320 = 3.8194%`, `+55.51 pp` vs. `gate_u0` `48/1,080 = 4.4444%`, `143/270 = 52.96%` hidden end-to-end, `1,687/1,687` hidden tests, $\mathbb{E}[\text{sm}\mid\text{st}{=}0]$ `0.0370 -> 0.0552` $= +49.19\% \to +49.2\%$); `B_strict_gated_s2` `168/2,160 = 7.7778%` (`7.78%`, `+3.33 pp` vs. `gate_u0`, `-52.18 pp` vs. `Dr.GRPO`, `35.47/13.33 = 2.66x` tokens, `309/309` hidden tests, `21/270 = 7.78%` hidden end-to-end).
- **Experiment 38 (`A_bf16_s2`, `48` updates) — VERIFIED EXACT:** `48/48` gate failures, peak `3.8855%` (`3.89%`), `1,179/2,160 = 54.5833%` (`54.58%`, `+50.14 pp` vs. `gate_u0`, `-6.48 pp` vs. `A_s2` `2,638/4,320 = 61.0648%`), `1,553/1,553` hidden tests, `132/270 = 48.89%` hidden end-to-end, `40.14%` $\ge 3$ theorems.
- **Experiment 33 (`A_rich3_s2`, `26` updates) — VERIFIED EXACT:** `26/48` updates (`13.50M` tokens), `max_gate = 0.1098%` (`0.11%`), block strict rates `5.47% -> 7.81% -> 3.91%`, `0/256` in `u25–26` before external GPU-2 OOM at `u27`.
- **Experiment 26 (`9`-run identical-B200 matrix) — MOSTLY VERIFIED, WITH TWO CONCRETE DISCREPANCIES (Defects #2 and #4 below):**
  - Exact total cells (`9 * 2,160 = 19,440`), `HH - LL = +56.53 pp`, `LH - LL = +55.56 pp`, pooled deltas vs. `gate_u0` (`+55.83`, `+54.86`, `+30.21`, `-0.25`, `-0.69`), `10/10` ($\tau=+1.00$) vs. `0/10` ($\tau=-1.00$), Pearson $r$ (`-0.9311` Equation 7, `+0.9197` $H$, `+0.9079` $S_{\mathrm{MM}}$, `+0.8167` $\rho$), and budget-matched Equation 7 errors all verify to $\le 0.02$ pp.
  - **HOWEVER**, four pooled cell means/SDs (`LH` `59.30%` / `SD 0.71`, `UNI` `34.66%`, `HL` `SD 4.36`) were computed from *2-decimal rounded* run rates rather than exact integer counts (Defect #4), update counts contradict each other between `tab:e26` and prose (Defect #2), and `<= 0.118%` max mismatch in Section 2.3 has no 12-26-2026 receipt in the bundle (Defect #6).
- **Other supporting receipts (`Exp 16/17/18c/20/24/25/28/30/31/32/34/35/36/37`) — VERIFIED** against embedded `% SRC:` lines (Exp 32 geometric-mean reduction `112.19x` from 4-dp printed rates vs. `112.22x` unrounded; Exp 36 ratio cuts `1.01x`, `16.72x`, `42.46x`; Exp 37 2-domain normalized regret `0.1016` vs. `0.2275` $= 2.24\times$ and `0.4357` $= 4.29\times$; Exp 28 `(410+428+433)/12,936 = 9.83%`, `10.00/4.4444 = 2.25x`). Note that pre-12-26 full `results.md` files for Exps 16–25/28/30–32/34–37 are not included in the bundle beyond `% SRC:` excerpts, so those numbers are verified only for internal arithmetic consistency and against embedded `% SRC:` quotes.

---

### 2. Concrete Defects Found (Classified by Severity)

#### `[MAJOR]` Defects (Must Fix Before Submission)

1. **`[MAJOR]` — Mathematical Misattribution, Logical Non-Sequitur, and Dangling Reference on $\rho \ge 1.453\,H$**
   - **Location:** `sections/05_lean_2x2.tex` ([bundle line 409](file:///tmp/icml_qa_bundle_12-26-2026.txt#L409))
   - **Quoted text:** *"As noted above, under bounded-length binary rewards ($G{=}8, L_{\max}{=}12{,}288$), Cauchy--Schwarz gives $\rho \ge 1.453\,H$, so $H$-only matches $S_{\mathrm{MM}}$ identically across all three empirical domains while $S_{\mathrm{MM}}$ acts as a starvation safeguard when lengths are unbounded."*
   - **Why it is wrong (3 errors in 1 sentence):**
     1. *Dangling reference:* $\rho \ge 1.453\,H$ is never introduced earlier in the paper.
     2. *Wrong inequality:* The constant $10^6 (1/7)/(8 \cdot 12{,}288) = 1.4532$ follows from the elementary bound $\sum_p m_p^2 \ge m_{\min}\sum_p m_p$ (with $m_{\min} = 1/(G-1) = 1/7$ for any admitted binary group) plus $T_{\text{tot}} \le n G L_{\max}$, **not** Cauchy--Schwarz (which bounds $H \le k_{\text{active}}/n$).
     3. *Logical non-sequitur ("so $H$-only matches $S_{\mathrm{MM}}$ identically"):* $\rho \ge 1.453\,H$ does **not** force $S_{\mathrm{MM}}(\rho, H) = \frac{\rho}{\rho+2}H$ to preserve $H$'s ordering. Counterexample: $(H=0.20, \rho=0.50 \ge 0.29)$ yields $S_{\mathrm{MM}}=0.040$, while $(H=0.15, \rho=20 \ge 0.22)$ yields $S_{\mathrm{MM}}=0.136 > 0.040$—reversing $H$ while obeying $\rho \ge 1.453\,H$. Even in Math 14B, $S_{\mathrm{MM}}$ disagrees with $H$ as soon as $\rho_0 > 2.487$. The actual reasons $H$ and $S_{\mathrm{MM}}(\rho_0=2)$ tie empirically are domain-specific: RG has $\rho \ge 131.6 \gg 2$, Math 14B has $\rho_0 = 2 < \rho_0^* = 2.487$, and Lean Exp 26's post-probe amendment A12 co-orders $\rho$ and $H$ identically.
   - **Exact fix:** Remove `"As noted above"` and `"Cauchy--Schwarz"` and replace the logical leap with the true derivation and domain-specific explanation: state that under bounded length $L_{\max}=12{,}288$ and $G=8$, $\sum m_p^2 \ge m_{\min}\sum m_p$ ($m_{\min}=1/(G-1)$) yields $\rho \ge 1.453\,H$, preventing extreme $\rho \to 0$ collapse at high $H$; separately state that $H$-only and $S_{\mathrm{MM}}(\rho_0=2)$ tie empirically because $\rho \gg 2$ in RG, $\rho_0 < \rho_0^*=2.487$ in Math 14B, and A12 co-orders $\rho$ and $H$ in Lean.

2. **`[MAJOR]` — Direct Internal Contradiction in Experiment 26 Update Counts (`tab:e26` vs. Section 5 Prose and Receipt)**
   - **Location:** `sections/05_lean_2x2.tex` `tab:e26` ([lines 389–390](file:///tmp/icml_qa_bundle_12-26-2026.txt#L389-L390)) vs. Finding (3) prose ([line 410](file:///tmp/icml_qa_bundle_12-26-2026.txt#L410)), mirrored in `RESULTS_5CELL_HELDOUT_12-26-2026.md` ([lines 953–957](file:///tmp/icml_qa_bundle_12-26-2026.txt#L953-L957) vs. [line 971](file:///tmp/icml_qa_bundle_12-26-2026.txt#L971))
   - **Quoted text:** `tab:e26` lists `HH_s1` as **`140u`**, `LH_s0` as **`66u`**, `LH_s1` as **`107u`**, `HL` as `19u`/`26u`, `LL` as `18u`/`19u`. Two paragraphs later, Finding (3) writes: *"(\texttt{HH\_s1} $144$u/$4{,}864$ seqs, \texttt{LH} $71$--$107$u/$4{,}232$--$5{,}088$ seqs vs.\ \texttt{HL}/\texttt{LL} $18$--$26$u/$8$--$64$ seqs)"* (and the receipt prose says `HL 19–27u`).
   - **Why it is wrong:** Readers see `140u` and `66u` in the table and `144u` and `71--107u` in prose immediately below with zero explanation (presumably evaluated `BUDGET` checkpoint step vs. total logged run updates).
   - **Exact fix:** Standardize on one definition (evaluated `BUDGET` checkpoint update counts `140u`, `66u–107u`, `18u–26u`, giving `3.7x–7.8x` updates) or explicitly label both (`ckpt u140 / total 144u`, `ckpt u66 / total 71u`).

3. **`[MAJOR]` — Overclaimed Statistical / Causal Certainty (`"prove"`, Unqualified Task-Cluster CIs, Undisclosed Cross-GPU Split in Exp 29C)**
   - **Location:**
     - `body.tex` ([line 10](file:///tmp/icml_qa_bundle_12-26-2026.txt#L10)), `sections/01_intro.tex` ([line 82](file:///tmp/icml_qa_bundle_12-26-2026.txt#L82)), `sections/04_reward_collapse.tex` ([line 314](file:///tmp/icml_qa_bundle_12-26-2026.txt#L314)), `sections/06_related_limits.tex` ([line 442](file:///tmp/icml_qa_bundle_12-26-2026.txt#L442)): *"prove a double dissociation"*.
     - `sections/05_lean_2x2.tex` ([line 407](file:///tmp/icml_qa_bundle_12-26-2026.txt#L407)): *"beats \texttt{LL} ($3.75\%$, SD $0.92$ pp) by \textbf{$+56.53$ pp} ($[+48.18, +64.73]$, $p{=}0.0001$)"*.
   - **Why it is wrong:**
     1. In Experiment 29C, the live double dissociation (`B_drgrpo_s2` `59.95%` vs. `B_strict_gated_s2` `7.78%`) is **$n=1$ seed** AND ran on **different GPU architectures** (`H200` vs. `RTX A4000`)—a hardware difference omitted from Section 4 and hidden in Appendix A.4 ([line 551](file:///tmp/icml_qa_bundle_12-26-2026.txt#L551)). Claiming to *"prove"* a double dissociation on $n=1$ cross-GPU run is an overclaim.
     2. In Section 5 Finding (1), `HH` has $n=1$ seed (`HH_s1`), yet `$[+48.18, +64.73]$, $p{=}0.0001$` is reported without explicitly qualifying in prose that it is a **task-cluster-only** CI/p-value excluding seed variance (especially glaring next to `UNI`'s `41.02 pp` seed SD).
   - **Exact fix:** Replace `"prove a double dissociation"` with `"demonstrate a seed-2 causal double dissociation (replicating on seed 3)"` (or finish seed 3 before submission); disclose the H200 vs. RTX A4000 hardware difference in Section 4; explicitly qualify Section 5's CIs/p-values as `(task-cluster 95% CI, excluding seed variance; HH n=1)`.

4. **`[MAJOR]` — Rounding-from-Rounded Arithmetic Errors in Headline Experiment 26 Pooled Means and Seed SDs**
   - **Location:** `sections/01_intro.tex` ([line 83](file:///tmp/icml_qa_bundle_12-26-2026.txt#L83)), `sections/05_lean_2x2.tex` ([lines 391, 407](file:///tmp/icml_qa_bundle_12-26-2026.txt#L391)), `RESULTS_5CELL_HELDOUT_12-26-2026.md` ([lines 954–956, 964–965](file:///tmp/icml_qa_bundle_12-26-2026.txt#L954-L956))
   - **Exact discrepancy:** Because each run has `2,160` cells (step `0.0463%`), each 2-dp rate maps uniquely to an integer numerator (`LH_s0 = 1,292/2,160`, `LH_s1 = 1,270/2,160`, `UNI_s0 = 122/2,160`, `UNI_s1 = 1,375/2,160`, `HL_s0 = 24/2,160`, `HL_s1 = 157/2,160`). Computing directly from exact fractions vs. 2-dp rounded percentages gives four mismatches:
     - `LH` pooled mean: exact `2,562/4,320 = 59.3056%` $\to$ **`59.31%`** (paper prints **`59.30%`** via banker's rounding of `(59.81+58.80)/2 = 59.305`).
     - `LH` seed SD (`ddof=1`): exact `|1,292-1,270|/2,160 * 100 / sqrt(2) = 0.7202 pp` $\to$ **`0.72 pp`** (paper prints **`0.71 pp`** from `|59.81-58.80|/sqrt(2) = 0.714`).
     - `UNI` pooled mean: exact `1,497/4,320 = 34.6528%` $\to$ **`34.65%`** (paper prints **`34.66%`** from `(5.65+63.66)/2 = 34.655`).
     - `HL` seed SD (`ddof=1`): exact `|157-24|/2,160 * 100 / sqrt(2) = 4.3539 pp` $\to$ **`4.35 pp`** (paper prints **`4.36 pp`** from `|7.27-1.11|/sqrt(2) = 4.356`).
     - Because the pooled *deltas* (`LH - LL = +55.56 pp`, `UNI - gate = +30.21 pp`) used unrounded counts, the table currently violates visible subtraction (`59.30 - 3.75 = 55.55 != 55.56`; `34.66 - 4.44 = 30.22 != 30.21`).
   - **Exact fix:** Recompute pooled means and seed SDs from raw counts in `analyze_e26_5cell.py` and update `59.30% -> 59.31%`, `0.71 -> 0.72 pp`, `34.66% -> 34.65%`, and `4.36 -> 4.35 pp` across Table 1, Intro, Section 5, `tab:e26`, and `tab:app_e26_5cell`.

5. **`[MAJOR]` — Double-Blind Anonymity Hygiene Risks (Internal Package Slug + Unstripped `% SRC:` Comments)**
   - **Location:**
     - Visible text: `sections/02_method.tex` ([line 97](file:///tmp/icml_qa_bundle_12-26-2026.txt#L97)): `\texttt{rl4cv.experience}`, plus internal scripts/filenames (`train_e25.py`, `train_e26.py`, `train_e29.py`, `loss_e20.py`, `run_e34.py`, `envs_18a.jsonl`, `PROTOCOL.md`, `step_658`, `e29c_bdrgrpo_s2_full48_receipt.json`, `GRPOHijackingAndUtilityLaws.lean`).
     - Comments in all `.tex` files: dozens of `% SRC: experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/...` lines exposing internal project/teacher/split IDs (`d013`, `opus55`, `astra`).
     - `refs_anon.bib`: **CLEAN** (zero author leaks; `rhoh_parent` and `veribench_release` are anonymized; `Miranda Zhao` in `vericoding` is an actual author of arXiv:2509.22908). No `Stanford`, `SNAP`, `Sherlock`, `skampere`, or `Brando` appears in visible text (`"snaps both engines"` in Appendix A.7 is the English verb).
   - **Exact fix:** Remove `\texttt{rl4cv.experience}` and all internal filenames from visible prose (refer to "our probe calculator," "our GRPO trainer," etc.), and ensure the submission build script strips all `% SRC:` comments if LaTeX source is ever uploaded.

6. **`[MAJOR]` — Unfinished/Provisional/Live Runs & Stub Related Work Still Inside Main 8-Page Paper**
   - **Location:** `sections/01_intro.tex` (`tab:levels`, [lines 56–65](file:///tmp/icml_qa_bundle_12-26-2026.txt#L56-L65)), `sections/03_cross_domain.tex` ([line 254](file:///tmp/icml_qa_bundle_12-26-2026.txt#L254)), `sections/04_reward_collapse.tex` ([lines 315, 325](file:///tmp/icml_qa_bundle_12-26-2026.txt#L315)), `sections/05_lean_2x2.tex` ([lines 372, 416–417](file:///tmp/icml_qa_bundle_12-26-2026.txt#L372)), `sections/06_related_limits.tex` ([lines 428–432](file:///tmp/icml_qa_bundle_12-26-2026.txt#L428-L432)).
   - **Why it is a submission killer:** Main-body Table 1 explicitly lists `L1` as `INCONCLUSIVE (PARTIAL)` and `L2` (its declared "primary goal") as `Untested`; Sections 3–5 report live mid-run tickers (`Wave-2 LL_s2/LH_s2 at u8`, `B_drgrpo_s3 at u9--15`, `Exp 33 paused at u26 before shared-GPU OOM`, `Gemma-3 continues`, `Exp 28 provisional before OOM audit`); and Related Work is 7 lines long.
   - **Exact fix:** Remove all incomplete/live/provisional threads from the main body before submission, re-scope Table 1 to completed claims, and expand Related Work to a proper scholarly section covering RLVR prompt selection/curriculum, GRPO normalization/reward hacking, and train-inference precision mismatch.

#### `[MINOR]` Defects

7. **`[MINOR]` — Centerpiece Table `tab:e26` Never Referenced in Text (Plus Unused Equation/Appendix Labels)**
   - **Location:** `sections/05_lean_2x2.tex` ([line 398](file:///tmp/icml_qa_bundle_12-26-2026.txt#L398)) defines `\label{tab:e26}`, which is never cited via `\cref{tab:e26}` or `\ref{tab:e26}` anywhere in the manuscript. Likewise, `eq:rhoH`, `eq:eq7`, `eq:mm_gate`, `app:fp16`, `app:e25`, `app:e26` have zero references.
   - **Exact fix:** Cite `\cref{tab:e26}` in Section 5's opening results sentence and cite equations/appendix subsections where discussed.

8. **`[MINOR]` — Unverified `<= 0.118%` Gate Share vs. Stale `% SRC:` Receipt (`0.0945%`)**
   - **Location:** `sections/02_method.tex` ([line 148](file:///tmp/icml_qa_bundle_12-26-2026.txt#L148)) states `and $\le 0.118\%$ across all completed Exp~26 B200 runs`, while its `% SRC:` line immediately below cites `max_gate_share <= 0.000945` (`0.0945%`) and `RESULTS_5CELL_HELDOUT_12-26-2026.md` does not report `max_gate_share` for the 9 B200 runs.
   - **Exact fix:** Log per-run `max_gate_share` for all 9 B200 runs in the Experiment 26 receipt and update the `% SRC:` anchor to verify `0.118%`.

9. **`[MINOR]` — Silent Baseline Switch (`4.26%` vs. `4.44%`) Across Experiment 25 vs. Experiments 29C/38**
   - **Location:** `sections/02_method.tex` ([line 138](file:///tmp/icml_qa_bundle_12-26-2026.txt#L138)) and `sections/04_reward_collapse.tex` ([lines 264, 269](file:///tmp/icml_qa_bundle_12-26-2026.txt#L264)) use `4.26%` (`46/1,080`) as Experiment 25's update-0 baseline, whereas Experiments 29C and 38 (`sections/04_reward_collapse.tex` [line 315](file:///tmp/icml_qa_bundle_12-26-2026.txt#L315), `A_appendix.tex` [lines 550, 695](file:///tmp/icml_qa_bundle_12-26-2026.txt#L550)) compute all `Delta vs. gate` values (`+55.51`, `+3.33`, `+50.14 pp`) against Experiment 26's `gate_u0 = 4.44%` (`48/1,080`)—causing `59.95 - 4.26 = 55.69 != 55.51` to look wrong to an attentive reader.
   - **Exact fix:** Add a one-clause parenthetical stating that paired validation-gate deltas in Experiments 26, 29C, and 38 reference the seed-91 `gate_u0` baseline (`48/1,080 = 4.44%`), while Experiment 25's fresh baseline was `46/1,080 = 4.26%`.

10. **`[MINOR]` — Ambiguous Length Correlation in `tab:context` (`+0.476`) & Mixed-Budget Hidden Row in `tab:e26`**
    - **Location:** `sections/03_cross_domain.tex` `tab:context` ([line 185](file:///tmp/icml_qa_bundle_12-26-2026.txt#L185)) lists `length confound +0.476 [-0.07, +0.83]` without stating whether it is pre-RL or post-RL length (right before warning about post-RL collider bias). In `sections/05_lean_2x2.tex` `tab:e26` ([line 394](file:///tmp/icml_qa_bundle_12-26-2026.txt#L394)), under column header `Quantity (all 100% C on B200)`, the hidden-behavioral row inserts `HH u40` (`32.96%†`) and Wave-0-only `UNI_s0` (`6.30%‡`, omitting `UNI_s1` `63.66%`) and `HL_s0` (`0.37%‡`).
    - **Exact fix:** Label `+0.476` explicitly as pre-RL or post-RL length; run hidden behavioral audits on `HH_s1_BUDGET`, `UNI_s1_BUDGET`, and `HL_s1_BUDGET` (or move non-`100% C` hidden rows out of `tab:e26`).

11. **`[MINOR]` — Persistent Lab-Notebook Shorthand in Abstract & Intro**
    - **Location:** `body.tex` ([lines 5–12](file:///tmp/icml_qa_bundle_12-26-2026.txt#L5-L12)), `sections/01_intro.tex` ([lines 80–84](file:///tmp/icml_qa_bundle_12-26-2026.txt#L80-L84)) still pack dense internal shorthand (`Eq. 7`, `Holm NS`, `3/3`, `2/4`, `9/10 runs toward two complete waves`, `Exp 18c`, `Exp 16 toy`, `A11/A12`, `u9--15`).
    - **Exact fix:** Rewrite the Abstract into clean, self-contained 175–200-word scientific prose free of internal experiment numbers and amendment codes.

### Overall Part A QA Verdict: **`FAIL_FIX_REQUIRED`**
The underlying experimental receipts are remarkably coherent and the grand deduplicated totals (`19,538/19,538` and `58,751`) check out to the exact integer, **but** six `[MAJOR]` defects—specifically the faulty Cauchy–Schwarz non-sequitur in Section 5, the `140u`/`66u` vs. `144u`/`71u` update-count contradiction, four rounding-from-rounded pooled Exp 26 means/SDs, overclaiming `"prove"` on a single-seed cross-GPU intervention, `rl4cv` / `% SRC:` anonymity hygiene, and live/unfinished runs in the main body—must be fixed before any submission.

---

## PART B — BRUTALLY HONEST ICML 2027 & BEST PAPER AWARD ASSESSMENT (12-26-2026 vs. 12-25-2026)

### 1. Explicit Delta Against the 12-25-2026 SAC Baseline (`bad636a1`: Reject/Weak Reject, 10–20% Accept, 0% Award)

| Prior 12-25-2026 SAC Blocker | Status Today (12-26-2026) | Honest Evidence Assessment |
|---|---|---|
| **1. Exp 29C causal rescue (`B_strict_gated_s2` u33 stall landmine)** | **Substantially advanced, PARTIALLY CLOSED** | Massive scientific win: `B_drgrpo_s2` jumped from `3.82%` to **`59.95%`** (`52.96%` hidden e2e) while `B_strict_gated_s2` ended at **`7.78%`** (`2.66x` tokens), turning a red flag into a genuine double dissociation. **Still open:** single seed (`n=1`; `B_drgrpo_s3` only at `u15/48`, `B_strict_gated_s3` incomplete) AND cross-GPU (`H200` vs. `RTX A4000`). |
| **2. Exp 26 multi-seed uniform-host `100% C` + `UNI` diagnosis + sealed test** | **Substantially advanced, PARTIALLY CLOSED** | Huge progress: all **9** `100% C` runs (`19,440` cells) ran/evaluated on the **identical B200 host**; `LH` (`SD 0.72 pp`) and `LL` (`SD 0.92 pp`) replicated tightly; `UNI` bistability (`5.65%` vs. `63.66%`) and the `4x–8x` token-to-update loop are cleanly solved; `10/10` vs. `0/10` holds at both `50% C` and `100% C`. **Still open:** `HH` is `n=1` (`9/10` runs $\implies$ still `INCONCLUSIVE (PARTIAL)`), A12 collinearity is permanent at 1.7B, `HH_s1_BUDGET`/`UNI_s1_BUDGET` lack hidden tests, and the **222-task sealed test split is still unopened**. |
| **3. Manuscript / story surgery (Abstract, Lean tautologies, $S_{\mathrm{MM}}$ honesty, bloat, Related Work)** | **PARTIALLY CLOSED** | **Fixed:** Demoted the "10 Lean 4 theorems" appropriately to scalar identities; fixed RG post-treatment collider bias (honestly reporting Holm NS at $n=16$); explicitly acknowledged $H$-only ties $S_{\mathrm{MM}}$. **Still open:** Lab-notebook Abstract/Intro, unfinished/live runs across Table 1 & Sections 3–5, 7-line Related Work stub, unpublished ICLR Eq. 7 framing, and new Cauchy–Schwarz non-sequitur. |
| **4. L2 cross-scale transfer at 4B (Exp 28 GRPO) with true $(\rho, H)$ decoupling** | **STILL OPEN (0% closed)** | Unchanged since 12-25-2026: `10.00%` gate and `12,936` train probes remain **provisional** due to unaudited `15/24` Slurm OOM kills; zero 4B GRPO has run; Table 1 still calls L2 `"Untested (primary goal)"`. |
| **5. Downstream `bf16` vs. `fp16` RLVR impact (Exp 38)** | **PARTIALLY CLOSED (nuanced result)** | Completed `A_bf16_s2` (`48/48` gate failures, peak `3.89%`) and showed DAPO clipping (`is_cap=2.0`) keeps final strict pass@1 robust at **`54.58%`** (`-6.48 pp` vs. `fp16` `A_s2`, inside Arm A's `[37.34%, 61.06%]`). Scientifically admirable, though still `n=1` and proves `bf16` is *not* a catastrophic pass@1 killer under DAPO clipping—reinforcing that Section 2.3 should be kept tight rather than oversold. |

**Net delta in 24 hours:** This was an extraordinary 24-hour execution sprint. Two of the most dangerous scientific liabilities from 12-25-2026 (the `B_strict_gated_s2` stall and the single-seed mixed-GPU/mixed-budget Exp 26 + `UNI` mystery) transformed into the two strongest empirical mechanisms in the paper. However, because the manuscript still presents half-finished runs and leaves `L1` `INCONCLUSIVE` and `L2` `Untested` in Table 1, the paper has moved from **"clear Reject"** to **"borderline Weak Reject with high upside"**—not yet across the Accept bar.

---

### 2. Calibrated ICML 2027 Scores & Probabilities

| Scenario | Score (/10) | Expected OpenReview Profile (1–6 scale, 4 rev.) | Accept | Spotlight | Oral | Best / Outstanding Paper |
|---|---:|---|---:|---:|---:|---:|
| **Baseline 12-25-2026 (`bad636a1`)** | 2.5–3.0 | `2, 3, 3, 4` | 10%–20% | 0% | 0% | 0% |
| **(a) Submitted TODAY (12-26-2026) as-is** | **4.5 / 10** | **`3, 3, 4, 4`** (mean `~3.4`) | **25%–35%** | **1%–2%** | **< 0.5%** | **0%** |
| **(b1) 2 weeks out: multi-seed closure + sealed test + full manuscript surgery (no 4B L2)** | **7.0 / 10** | **`4, 4, 5, 5`** (mean `~4.5`) | **75%–85%** | **10%–18%** | **1%–3%** | **< 0.2%** |
| **(b2) 3–4 weeks out: (b1) + clean 4B L2 GRPO with decoupled $(\rho, H)$ cells** | **8.0 / 10** | **`4, 5, 5, 5/6`** (mean `~5.0`) | **85%–92%** | **25%–38%** | **6%–12%** | **1%–2%** |

**Why TODAY as-is still leans Reject (~25%–35% Accept):** ICML ACs treat `"INCONCLUSIVE (PARTIAL)"`, `"Untested (primary goal)"`, `"paused at u26"`, `"live at u15"`, and `"provisional before OOM audit"` in a main manuscript as automatic grounds to say *"promising results, please finish your active experiments and resubmit."* Reviewer 2 will also hammer the single-seed cross-GPU Exp 29C, the unopened 222-task test set, the 7-line Related Work, and the Section 5 Cauchy–Schwarz error.

---

### 3. Top 3 Highest-Leverage Remaining Actions & Realistic Award Ceiling

1. **`[p 10/10]` — Close Multi-Seed Replication & Open the Sealed 222-Task Test Split Once (Mandatory for Indisputable Accept)**
   - Finish `HH_s2` (plus remaining Wave 2 runs) to exit `INCONCLUSIVE (PARTIAL)` and report formal seed-level permutation inference across all 5 environments.
   - Finish `B_drgrpo_s3` and `B_strict_gated_s3` through `u48` + held-out validation so the `Dr.GRPO` vs. `Strict-Gated` double dissociation replicates across **both** collapsing seeds (`n=2`) and removes the H200-vs-A4000 cross-GPU confound.
   - Run hidden behavioral audits on `HH_s1_BUDGET` and `UNI_s1_BUDGET`, then run **one final evaluation of locked headline checkpoints on the 222-task sealed `veribench@1.3` test split** so an ICML paper actually reports held-out test results.

2. **`[p 10/10]` — Fix All Part A QA Defects & Execute Ruthless Manuscript/Framing Surgery (Mandatory for Indisputable Accept)**
   - Strip every unfinished/live/tangential thread from the 8-page main body (remove `Gemma-3 active`, `Exp 20 IRT`, `Exp 33 u26 OOM`, `u8`/`u15` tickers, and `Exp 28 provisional` unless 4B GRPO completes); re-scope Table 1 so **every declared goal in the paper is 100% completed**.
   - Fix all 11 Part A defects: replace the Section 5 Cauchy–Schwarz non-sequitur, reconcile `140u`/`66u` vs. `144u`/`71u`, fix the 4 rounded-from-rounded Exp 26 means/SDs (`59.31%`, `0.72 pp`, `34.65%`, `4.35 pp`), add `\cref{tab:e26}`, verify `0.118%`, clarify `4.26%` vs. `4.44%`, scrub `\texttt{rl4cv.experience}` and `% SRC:` comments, rewrite the Abstract in clean 175-word prose, and expand Related Work from 7 lines to ~0.5 pages.
   - Reframe the paper's motivation around **general sparse-verification RLVR dynamics** (environment signal-coverage / token-amplification cliffs + scale-proportional advantage shaping + precision gating), positioning Eq. 7 as one instantiated baseline rather than centering the whole paper on an unpublished ICLR 2027 companion manuscript.

3. **`[p 9/10]` — Clear the Exp 28 4B OOM Audit & Run 4B L2 Cross-Scale GRPO with Decoupled $(\rho, H)$ Cells (The Spotlight / Oral Lever)**
   - Audit and clear the `15/24` Slurm OOM tasks in Exp 28 Phase 0; leverage Qwen3-4B's `2.25x` stronger baseline (`10.00%`) to build **natural, non-collinear $(\rho, H)$ cells** (avoiding A12's 2-mixed-task starvation collapse so `H_only`, `rho_only`, and $S_{\mathrm{MM}}$ can actually be separated empirically); and run 4B GRPO to genuinely test cross-scale L2 transfer (`1.7B -> 4B`). *(Decision rule: if 4B GRPO cannot finish cleanly in time, cut L2 from the paper's goals completely rather than shipping a provisional probe.)*

**Candid Realistic Award Ceiling:** Under the current *"Where Do Eq. 7 Utility Laws Break?"* framing, the realistic ceiling—even after all pending runs finish cleanly—is **`Strong Accept / Spotlight`** (not Best Paper; **< 0.2%** award odds without 4B L2, **~1%–2%** even with 4B L2). ICML Outstanding Papers almost never go to boundary audits anchored to an unpublished companion paper's linear formula. Your two most genuinely original, community-changing mechanisms are **(1) the `Dr.GRPO` vs. `Strict-Gated` vs. `Std-GRPO` double dissociation under sparse partial-credit rewards** and **(2) the `4x–8x` fixed-token-budget update-amplification cliff**. Even unified cleanly across 1.7B + 4B with multi-seed closure and the sealed test set, **Spotlight / borderline Oral** is the honest, high-achievement ceiling.

**TLDR-end:** [rl-4-code-verification: ICML 2027 QA audit] Completed a strictly read-only audit of [icml_qa_bundle_12-26-2026.txt](file:///tmp/icml_qa_bundle_12-26-2026.txt): grand deduplicated totals (`19,538/19,538` hidden tests, `58,751` theorems) and Exps 29C/38/33 receipts verify, but Part A verdict is `FAIL_FIX_REQUIRED` due to 6 `[MAJOR]` defects (Section 5 Cauchy–Schwarz non-sequitur, Exp 26 update-count contradiction, 4 rounding-from-rounded Exp 26 means/SDs, overclaiming `"prove"` on single-seed cross-GPU Exp 29C, `rl4cv`/`% SRC:` anonymity hygiene, and live/unfinished threads + 7-line Related Work). Readiness improved meaningfully from 12-25-2026 (`10%–20%` Accept) to `25%–35%` Accept (`4.5/10`) today as-is, rising to `75%–92%` Accept (`7.0–8.0/10`, realistic ceiling `Strong Accept / Spotlight`, not Best Paper) after multi-seed/sealed-test closure, manuscript surgery, and optional 4B L2 GRPO.
