# Experiment 29: Formal Theory, 43,008-Rollout Counterfactual Replay, and Live Causal Dr.GRPO / Strict-Gated Interventions on GRPO Partial-Credit Hijacking

- **Experiment ID:** `29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Resolves Reviewer 2's #1 methodological objection against Experiment 25 (smooth vs. strict GRPO) — turning an empirical diagnosis of *GRPO group-normalized partial-credit hijacking* into (A) **7 machine-checked Lean 4 theorems (`0 sorry`, standard axioms only)**, (B) an **exact 43,008-rollout counterfactual energy audit** across all 7 Exp 25 runs, and (C) a **live causal Lean 4.22.0 GRPO intervention** on the exact collapsing seed (`B_s2`, Qwen3-1.7B SFT, `veribench@1.3`, `no DT`, `$0` API spend, D-013 test split sealed).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [lean/GRPOHijackingAndUtilityLaws.lean](lean/GRPOHijackingAndUtilityLaws.lean) (Lean 4.18.0, `0 sorry`, standard axioms only)
  - [scripts/verify_theorems_fraction.py](scripts/verify_theorems_fraction.py) + [results/e29a_fraction_check.json](results/e29a_fraction_check.json) (`2,101` exact `Fraction` assertions, `PASS`)
  - [scripts/replay_e29b.py](scripts/replay_e29b.py) + [results/e29b_replay_43008.json](results/e29b_replay_43008.json) (`43,008` rollouts, `768` groups/run × `7` runs)
  - [forecasts/e29_causal_forecast_12-23-2026.json](forecasts/e29_causal_forecast_12-23-2026.json) (`sha256: 75c0984e9130ee36a39efeffc90657b99dacead212f9d7798b66544aeff2bf42`)
  - [results.md](results.md)

## Headline Findings (12-23-2026)

1. **Exp 29A — Machine-Checked Lean 4 Theory (`0 sorry`, zero external libraries):** Proved generically over any linearly ordered field `F` (holding simultaneously over $\mathbb{R}$ and $\mathbb{Q}$):
   - **Std-GRPO Scale Invariance (`grpo_adv_l2_sq_eq_G`, `grpo_hijacking_scale_invariance`):** Any non-constant reward vector — including an all-fail nuisance vector scaled by arbitrary $\varepsilon \neq 0$ — produces exact squared $L_2$ advantage norm $\equiv G$, matching a genuine mixed binary proof group.
   - **Dr.GRPO Popoviciu Bound (`drgrpo_bounded_nuisance_l2_sq`):** Removing std division (`r - mean`) bounds all-fail nuisance $L_2^2$ energy on $[0, \varepsilon]^G$ by $\le G\varepsilon^2 / 4$ — a $\ge 4/\varepsilon^2$ energy cut (`1,600×` at $\varepsilon = 0.05$).
   - **Strict-Gated Smooth (`strict_gated_all_fail_zero`):** Gating smooth partial credit by $\mathbb{1}[\text{group has }\ge 1\text{ strict pass}]$ forces identically `0` advantage and `0` $L_2^2$ energy on every all-fail group.
   - **Starvation-Boundary Theorems (`linear_neg_slope_unbounded_starvation`, `michaelis_menten_bounds`, `michaelis_menten_starvation_limit`):** Any $c_0 - b\log\rho$ ($b > 0$) diverges past every upper bound $M$ as $\rho \to 0^+$, whereas $\rho/(\rho+\rho_0) \in [0, 1)$ vanishes below every $\delta > 0$.
2. **Exp 29B — Exact 43,008-Rollout Counterfactual Replay (`results/e29b_replay_43008.json`):**
   - Under `Std-GRPO`, all-fail groups inject **`87.39%` (`6.93×` all-fail:strict-mix)** of total squared advantage energy in collapsing `B_s2` (`3.82%` val) and **`80.08%` (`4.02×`)** in regressing `B_s3` (`15.65%` val), vs `63.01%` (`1.70×`) in `B_s0` and `56.19%` (`1.28×`) in `B_s1` (and `0.0%` in all `A_s0..s2`).
   - Counterfactually switching to **`Dr.GRPO`** cuts the all-fail:strict-mix energy ratio **`36.9×–113.5×`** (`B_s2`: `6.93× -> 0.163×`, `14.03%` share; `B_s3`: `4.02× -> 0.109×`, `9.84%`; `B_s0`: `2.19%`; `B_s1`: `1.12%`). **`Strict-Gated Smooth`** cuts all-fail energy to **`0.0%`** across every run.
3. **Exp 29C — Live Causal Intervention (`mercury1` GPUs `0` & `9`, RUNNING):**
   - `B_drgrpo_s2` (GPU 0, `tmux e29-drgrpo-s2`) and `B_strict_gated_s2` (GPU 9, `tmux e29-strictgated-s2`) launched cleanly on collapsing **seed 2** with identical `step_658`, `539` train tasks, smooth adapter, `fp16`, `lr=5e-6`, `48` updates, and SHA-256 frozen forecast `75c0984e...`.
