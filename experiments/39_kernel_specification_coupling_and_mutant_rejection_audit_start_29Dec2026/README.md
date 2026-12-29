# Experiment 39: Kernel-Verified Specification Coupling, Semantic Non-Vacuity, and Implementation-Erasure Audit (`veribench@1.3`, `no DT`)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026/README.md>

**TLDR:** Pre-registered (`PREREG.md`), `$0.00`, 100% Lean 4.22.0 kernel-verified audit measuring whether RLVR-trained Lean 4 policies' proved theorems genuinely specify the gold-matched target implementation (failing kernel verification when the target implementation body is erased to an uninterpreted `axiom`) versus remaining specification-decoupled (helper-only or tautological), across all `28` unique validation conditions (`gate_u0`, Exp 25, Exp 26, Exp 29C + token-matched `B_strict_gated_s2_u24`, Exp 38) plus `135` validation gold-reference positive controls and `10` synthetic negative controls. Strictly D-013 `135`-task validation split only (`222`-task test split strictly sealed; zero LLM judge calls).

- **Start date:** `12-29-2026`
- **Status:** Pre-registered & frozen (`PREREG.md`, `PROTOCOL.md`, SHA-256 forecast) prior to execution.
- **Benchmark & Split:** Public `veribench@1.3`, D-013 `135`-task validation split (`100` `group_id`s); `222`-task test split strictly sealed; `no DT`; `$0.00` API spend.
- **How this tests the project goal:** Directly tests whether high-signal Lean RL environments (`LH`/`HH`/`UNI`, Exp 26) and `Dr.GRPO` smooth-reward rescues (Exp 29C) produce genuine **target-coupled formal specifications** — not merely executable implementations paired with decoupled or helper-only theorems — without violating D-102/D-108 judge restrictions.
- **Files:**
  - [PREREG.md](PREREG.md) — ICML 2027 pre-registration, anonymous OSF/AsPredicted draft, and ICML form answer (committed before execution).
  - [PROTOCOL.md](PROTOCOL.md) — Exact Lean 4.22.0 double-controlled kernel erasure rules, AST taxonomy, positive/negative controls, and statistical analysis plan.
  - [forecasts/e39_spec_coupling_forecast_12-29-2026.json](forecasts/e39_spec_coupling_forecast_12-29-2026.json) — SHA-256-frozen pre-execution hypotheses and decision criteria.
  - [scripts/spec_coupling_core.py](scripts/spec_coupling_core.py) — Deterministic Lean 4 source rewriting (`B0`, `M1_notheorems`, `M1_target`, `M1_all`) and semantic AST classifier.
  - [scripts/run_e39_spec_coupling.py](scripts/run_e39_spec_coupling.py) — Parallel Lean 4.22.0 kernel runner and statistical analyzer for `skampere1`.
  - [results.md](results.md) — Live results log (populated strictly after pre-registration commit and execution).
