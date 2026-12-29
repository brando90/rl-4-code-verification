# Pre-Registration: Experiment 39 — Kernel-Verified Specification Coupling & Implementation-Erasure Audit in Lean 4 RLVR (`12-29-2026`)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/PREREG.md>

**TLDR:** Pre-registered before execution on `12-29-2026` (Scientific Rigor 12 / ICML 2027 anti-p-hacking compliance). Locks all hypotheses (`H39-1`–`H39-4`), exact Lean 4.22.0 kernel erasure rules, positive/negative controls, endpoints, statistical tests, and Holm-Bonferroni corrections prior to running `scripts/run_e39_spec_coupling.py` on the `29`-checkpoint validation corpus (`$0.00`, `veribench@1.3`, `135`-task validation split only; `222`-task test split sealed).

---

## 1. Pre-Registration Metadata

- **Registration Date:** `12-29-2026` (committed to `brando90/rl-4-code-verification` `origin/main` strictly prior to execution; immutable pre-execution commit SHA recorded in `results.md`).
- **Frozen Forecast Artifact:** `forecasts/e39_spec_coupling_forecast_12-29-2026.json` (`sha256: ab5e54b09eccc6bdcc1414672a6f91765ab8a5ac07416deaa92bf56855135a63`).
- **Execution Environment:** Deterministic Lean `4.22.0` + Mathlib kernel (`/lfs/skampere1/0/brando90/rl4cv_e25/grading/lean_src`), Python `3.12`, frozen `adapter_v2.py` (Exp 12 v2), `0` LLM calls, `$0.00` spend, temperature/decoding N/A (zero new model generations; evaluates existing frozen validation rollouts from `gate_u0`, Exp 25, Exp 26, Exp 29C, and Exp 38).
- **Data Integrity:** Strictly D-013 `135`-task validation split (`100` `group_id`s). Zero access to the sealed `222`-task test split.

---

## 2. Pre-Registered Hypotheses & Decision Criteria

| ID | Hypothesis | Exact Metric & Denominator | Primary Statistical Test & Multiple-Comparison Correction | Confirmation Criterion |
|---|---|---|---|---|
| **H39-1** | **Kernel Erasure Control Validity:** The double-controlled Lean `4.22.0` `axiom`-erasure harness (`B0 == 0 ∧ M1_notheorems == 0`) detects genuine formal specifications on gold references while having zero false positives on tautological/decoupled controls. | Evaluable gold validation files (`<= 135`) and synthetic negative controls (`10`). | Exact binomial proportion + `CP95`; Fisher exact test (gold vs. negative controls), Holm-Bonferroni across `H39-1..H39-4` (`m=4`, familywise $\alpha=0.05$). | Gold `TCR >= 80.0%` AND synthetic negative-control `TCR == 0/10 (0.0%)` AND Holm-adjusted Fisher $p_{\text{Holm4}} < 0.05$. |
| **H39-2** | **Seed-Level Specification-Coupling Bifurcation (Executable-vs-Spec Gap):** Among escaping high-signal RL checkpoints (`strict >= 30%`, `15` checkpoints) that achieve `~99.98%` hidden behavioral pass, conditional `TARGET_COUPLED` rate bifurcates sharply by seed (range `>= 40.0 pp`). | All kernel-evaluable strict-passing `k in {0, 1}` files across the `15` escaping checkpoints (`strict >= 30%`). | Monte-Carlo Pearson $\chi^2$ homogeneity test (`10,000` perms) across the `15` escaping checkpoints; Holm-Bonferroni (`m=4`). | Observed `max(TCR) - min(TCR) >= 40.0 pp` AND $p_{\text{Holm4}} < 0.05$. |
| **H39-3** | **Survival of Exp 26 Environment Selection & Exp 29C `Dr.GRPO` Rescue Under Target-Coupled Verified Pass@1 (`TCVP@1`):** (a) Across the `14` completed identical-B200 Exp 26 runs, high-signal cells still beat starved `LL`/`HL` on `TCVP@1` with `H`/`S_MM` outperforming inverted Eq. 7; (b) `B_drgrpo_s3` (and pooled `Dr.GRPO`) significantly exceeds `gate_u0` on `TCVP@1`, while token-matched `B_strict_gated_s2_u24` (`20.79M` tok) fails to lift strict pass@1 (`3.80%`) or `TCVP@1`. | (a) `14` identical-B200 Exp 26 runs (`270` cells/run); (b) `B_drgrpo_s2`, `B_drgrpo_s3`, `B_strict_gated_s2_u48`, `B_strict_gated_s2_u24` vs. `gate_u0`. | (a) Run-level one-way ANOVA $F(4,9)$ + `50,000`-draw permutation $p_F$ + pairwise concordance; (b) `100`-`group_id` paired cluster-bootstrap 95% CI + paired permutation $p$-value; Holm-Bonferroni (`m=4`). | **(a)** High-signal mean (`LH`/`HH`/`UNI`) > starved mean (`LL`/`HL`) by `>= +10.0 pp` AND $p_{F,\text{Holm4}} < 0.05$ AND `H`/`S_MM` concordance `> Eq. 7`; **(b)** `B_drgrpo_s3` `TCVP@1` beats `gate_u0` with $p_{\text{Holm4}} < 0.05$. (If `B_drgrpo_s2` collapses on `TCVP@1` while `B_drgrpo_s3` rises, report that exact bifurcation verbatim as **PARTIAL / SEED-DEPENDENT**.) |
| **H39-4** | **Decoupled-Proof Mechanism Decomposition:** Among `TARGET_DECOUPLED` files (passing `M1_target`), quantify exact shares of `HELPER_ONLY_COUPLED` (failing `M1_all`) vs. `COMPLETELY_DECOUPLED` (passing `M1_all`), plus AST tautology/ground-test rates. | All `TARGET_DECOUPLED` files across all `29` checkpoints (`k in {0, 1}`). | Exact Clopper-Pearson 95% CIs + exact binomial test comparing `HELPER_ONLY_COUPLED` vs. `COMPLETELY_DECOUPLED` (`m=4` Holm). | Descriptive + inferential classification; zero directional bias required — report exact observed shares verbatim regardless of whether helper-only or completely decoupled dominates. |

---

## 3. Ready-to-Paste Anonymous OSF / AsPredicted Pre-Registration Draft

> **Title:** Kernel-Verified Specification Coupling and Implementation-Erasure Audit in Lean 4 Reinforcement Learning with Verifiable Rewards (RLVR)
>
> **1. Data collection / existing data status:** This study performs a new, pre-registered deterministic Lean 4.22.0 kernel audit on existing frozen validation rollouts (`135` validation tasks from public `veribench@1.3`, `k in {0, 1}` = `270` cells/checkpoint across `28` post-RL checkpoints plus `1,080` pre-RL baseline cells, `135` gold reference files, and `10` synthetic negative-control files). No kernel implementation-erasure or mutant-rejection outcome has been computed or inspected prior to locking this pre-registration. The `222`-task test split remains strictly sealed and unopened.
>
> **2. Research question & hypotheses:** Under kernel-binary Lean 4 RLVR (`--skip-tc`), policies achieve `50%–64%` strict pass@1 and `99.98%` unseen behavioral unit-test accuracy, yet differ sharply in theorem count and target-definition naming. We test whether their proved theorems semantically depend on the target implementation (`M1_target`: replacing the gold-matched target `def` with an uninterpreted `axiom` breaks at least one theorem proof while an `M1_notheorems` elaboration control compiles cleanly): (H1) gold positive controls exceed `80%` coupling and synthetic negative controls score `0/10`; (H2) escaping RL seeds (`strict >= 30%`) bifurcate by `>= 40 pp` in target-coupling rate (Monte-Carlo $\chi^2$, `10,000` perms); (H3) Exp 26 environment selection (`14` runs, 5 cells, run-level permutation ANOVA) and `Dr.GRPO` rescue (`100`-group paired cluster bootstrap/permutation vs. pre-RL baseline) are re-evaluated on joint end-to-end target-coupled verified pass@1 (`TCVP@1`); (H4) decoupled files are decomposed via `M1_all` into helper-only vs. completely implementation-decoupled proofs.
>
> **3. Dependent variables:** (a) Conditional target-coupling rate (`TCR`) among kernel-evaluable files (`B0 == 0 ∧ M1_notheorems == 0`), with full-manifest `[0, 1]` bounds for unevaluable/unmapped cells; (b) End-to-end target-coupled verified pass@1 (`TCVP@1 = strict ∧ hidden_pass ∧ TARGET_COUPLED`); (c) `HELPER_ONLY_COUPLED` vs. `COMPLETELY_DECOUPLED` shares; (d) Full-corpus AST theorem taxonomy (direct target ref, transitive call-graph ref, reflexive tautology, ground concrete test).
>
> **4. Statistical analyses & multiple comparisons:** Exact Clopper-Pearson 95% CIs, `100`-`group_id` cluster bootstrap (`10,000` resamples), exact/Monte-Carlo permutation tests (`10,000–50,000` draws), and Holm-Bonferroni correction across the `m=4` pre-registered primary tests at familywise $\alpha = 0.05$. All unevaluable cells stay in declared denominators and are never dropped or imputed as zero.
>
> **5. Exclusions & stopping rule:** Zero post-hoc exclusions; all `29` declared checkpoints, `135` gold controls, and `10` synthetic controls run to completion deterministically (`$0.00` API spend, Lean `4.22.0`). Any unexpected protocol change is logged as a dated post-registration amendment.

---

## 4. Accurate ICML 2027 Pre-Registration Form Answer

- **Were any experimental analyses pre-registered?** **Yes (partially / prospectively per study phase).** All primary empirical phases in this paper — the Lean $2\times 2$ environment-utility test (Exp 26, locked `12-13-2026` with dated amendments A9–A16 explicitly disclosed), the cross-family `bf16`/`fp16` matrix and exact-`fp32` ablation (Exps 32, 35), the downstream `bf16` RLVR causal run (Exp 38), the `Dr.GRPO` / `Strict-Gated` causal rescue runs (Exp 29C), the hidden behavioral audit (Exp 30), and the Lean 4.22.0 kernel specification-coupling audit (Exp 39, locked `12-29-2026` in `PREREG.md` before execution) — were locked in timestamped git commits with SHA-256-frozen prospective forecasts prior to running their respective analyses. Post-hoc exploratory analyses (e.g., all-14 Exp 26 ANOVA alongside the pre-registered A16 2-wave `INCONCLUSIVE (PARTIAL)` verdict, and seed-3 post-hoc addition in Exp 25) are explicitly labeled as exploratory/post-hoc throughout the manuscript.
