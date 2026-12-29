# Experiment 39: Kernel-Verified Specification Coupling, Semantic Non-Vacuity, and Implementation-Erasure Audit (`veribench@1.3`, `no DT`)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/README.md>

**TLDR:** Pre-registered (`PREREG.md`, frozen at `9527ca3c`), `$0.00`, 100% Lean 4.22.0 kernel-verified audit measuring **proof sensitivity to implementation erasure**—whether RLVR-trained Lean 4 policies' proved theorems fail kernel verification when the gold-matched target implementation body is erased to an uninterpreted `axiom` (necessary computational body-dependence, not standalone semantic completeness/FSC) versus remaining specification-decoupled (helper-only or tautological)—across all `29` unique validation conditions (`gate_u0`, Exp 25, Exp 26, Exp 29C + `B_strict_gated_s2_u24` at `20.79M` tok, Exp 38) plus `135` validation gold-reference positive controls and `10` synthetic negative controls. Strictly D-013 `135`-task validation split only (`222`-task test split strictly sealed; zero LLM judge calls).

- **Start date:** `12-29-2026`
- **Status:** **COMPLETE (`12-29-2026`)**, pre-registered at `9527ca3c` prior to execution, executed on `skampere1` (`2,724` unique strict files + `135` gold + `10` neg controls; `$0.00` spend), and dual-family QA-reconciled (`postqa_audit_e39.py` -> `results/e39_postqa_audit_receipt.json`).
- **Benchmark & Split:** Public `veribench@1.3`, D-013 `135`-task validation split (`100` `group_id`s); `222`-task test split strictly sealed; `no DT`; `$0.00` API spend.
- **How this tests the project goal:** Directly tests whether high-signal Lean RL environments (`LH`/`HH`/`UNI`, Exp 26) and `Dr.GRPO` smooth-reward rescues (Exp 29C) produce proofs sensitive to erasing the target implementation body—catching implementation-agnostic and indirect-reflexivity specification hacks without violating D-102/D-108 judge restrictions.
- **Files:**
  - [PREREG.md](PREREG.md) — ICML 2027 pre-registration, anonymous OSF/AsPredicted draft, and ICML form answer (committed before execution at `9527ca3c`).
  - [PROTOCOL.md](PROTOCOL.md) — Exact Lean 4.22.0 double-controlled kernel erasure rules, AST taxonomy, positive/negative controls, statistical analysis plan, and dated `12-29-2026` `M1_all` post-registration erratum.
  - [forecasts/e39_spec_coupling_forecast_12-29-2026.json](forecasts/e39_spec_coupling_forecast_12-29-2026.json) — SHA-256-frozen pre-execution hypotheses and decision criteria (`sha256: ab5e54b09eccc6bd`).
  - [scripts/spec_coupling_core.py](scripts/spec_coupling_core.py) — Deterministic Lean 4 source rewriting (`B0`, `M1_notheorems`, `M1_target`, `M1_all`) and semantic AST classifier.
  - [scripts/run_e39_spec_coupling.py](scripts/run_e39_spec_coupling.py) — Parallel Lean 4.22.0 kernel runner and statistical analyzer for `skampere1`.
  - [scripts/postqa_audit_e39.py](scripts/postqa_audit_e39.py) — Reproducible post-QA forensic audit script (timeouts, `M1_all` literal vs. semantic reconciliation, direct `100`-group paired contrasts, and per-declaration AST wrapper/`by change` audit across all `27,999` full-split strict files).
  - [results/e39_results.json](results/e39_results.json) & [results/e39_postqa_audit_receipt.json](results/e39_postqa_audit_receipt.json) — Primary machine-readable receipts.
  - [results.md](results.md) — Verified results log and post-QA reconciliation.
