# Experiment 29 Results: Formal Lean 4 Proofs, 43,008-Rollout Counterfactual Replay, and Live Causal Intervention

- **Date:** 12-23-2026
- **Benchmark:** `veribench@1.3` (D-013 `539` train / `135` validation; `222` test split strictly sealed; `no DT`)
- **API Spend:** `$0.00`

---

## Part 29A — Machine-Checked Lean 4 Theorems (`0 sorry`) & Exact `Fraction` Verification

- **Lean source:** [lean/GRPOHijackingAndUtilityLaws.lean](lean/GRPOHijackingAndUtilityLaws.lean)
- **Compiler receipt:** Lean `4.18.0` (`lean` CLI), exit code `0`, zero warnings, zero `sorryAx`, zero external library dependencies (`10` machine-checked theorems, upgraded 12-25-2026 to formalize the explicit boolean existence predicate `anyStrict` / `strictGateIndicator` $\mathbb{1}[\exists i,\, \text{strict}_i=1]$ for both all-fail zeroing and strict-mixed signal preservation).
- **Numerical companion:** [scripts/verify_theorems_fraction.py](scripts/verify_theorems_fraction.py) → [results/e29a_fraction_check.json](results/e29a_fraction_check.json) (`2,601` exact rational `fractions.Fraction` assertions across all `10` theorems, `0` failures).

| Theorem (`RL4CV.Theory.*`) | Statement (generic over any partially ordered field `F`) | Lean 4 Axioms |
|---|---|---|
| `grpo_adv_l2_sq_eq_G` | For any non-constant reward vector $r \in F^G$, $\sum_{i=1}^G ((r_i - \bar r)/\sigma)^2 = G$. | `[propext]` |
| `grpo_hijacking_scale_invariance` | Scaling an all-fail nuisance vector by any $\varepsilon \neq 0$ yields exact GRPO $L_2^2$ norm $= G$, identical to a mixed binary proof group. | `[propext, Quot.sound]` |
| `drgrpo_bounded_nuisance_l2_sq` | Popoviciu bound: for $r_i \in [0, \varepsilon]$, unnormalized Dr.GRPO satisfies $\sum_{i=1}^G (r_i - \bar r)^2 \le G\varepsilon^2 / 4$ (relative nuisance-to-signal energy ratio $\le \varepsilon^2 / (4\sigma_{\text{mix}}^2)$ vs.\ $1$ in Std-GRPO). | `[propext, Quot.sound]` |
| `strict_gated_all_fail_zero` | Over the explicit boolean indicator `strictGateIndicator s` ($\mathbb{1}[\exists i, s_i=\text{true}]$), whenever $\forall i, s_i=\text{false}$, `strictGatedReward s r_smooth` has identically $0$ advantage and $0$ $L_2^2$ energy. | `[propext, Quot.sound]` |
| `strict_gated_mixed_preserves_smooth` | Whenever $\exists i, s_i=\text{true}$, `strictGatedReward s r_smooth = r_smooth` identically, preserving both Dr.GRPO and Std-GRPO advantages on strict-passing groups. | `[Quot.sound]` |
| `linear_neg_slope_unbounded_starvation` | For any $c_0, M \in F$ and $b > 0$, $\exists t$ such that $c_0 - b t > M$ (linear $-b\log\rho$ coordinate diverges past every bound as $\log\rho \to -\infty$). | `[propext]` |
| `michaelis_menten_bounds` | For $\rho \ge 0, \rho_0 > 0$, $0 \le \rho/(\rho + \rho_0) < 1$. | `[propext]` |
| `michaelis_menten_starvation_limit` | For every $\delta > 0, \rho_0 > 0$, $\exists \rho^* > 0$ such that $\forall 0 \le \rho \le \rho^*$, $\rho/(\rho + \rho_0) \le \delta$ (vanishes cleanly at starvation). | `[propext]` |
| `eps_grpo_l2_sq_eq` | Exact energy identity for additive $\varepsilon$-stabilized GRPO: $\sum_i ((r_i - \bar r)/(\sigma + \varepsilon))^2 = G(\sigma/(\sigma + \varepsilon))^2$ (Exp 36). | `[propext, Quot.sound]` |
| `eps_grpo_hijacking_lower_bound` | Whenever $0 \le \varepsilon \le c\sigma$, $\varepsilon$-stabilized GRPO retains $\ge G/(1+c)^2$ hijacking energy (`> 99.5%` under `trl`/`verl` $\varepsilon=10^{-4}$, Exp 36). | `[propext, Quot.sound]` |

---

## Part 29B — Exact 43,008-Rollout Counterfactual Advantage-Energy Replay

- **Source script:** [scripts/replay_e29b.py](scripts/replay_e29b.py)
- **Raw artifact:** [results/e29b_replay_43008.json](results/e29b_replay_43008.json)
- **Scope:** All `768` deduplicated groups (`6,144` rollouts/run × `7` Exp 25 runs = `43,008` rollouts total). Each entry shows the exact percentage of total squared $L_2$ advantage energy coming from **all-fail groups** ($\text{strict} = 0$ for all $G=8$ rollouts) and the **all-fail : strict-mixed energy ratio**.

| Run | Arm | Val u48 strict (`no DT`) | `Std-GRPO` all-fail share (ratio) | **`Dr.GRPO` all-fail share (ratio)** | `Floor-Std(0.25)` all-fail share (ratio) | **`Strict-Gated` all-fail share** | Dr.GRPO ratio cut |
|---|---|---:|---:|---:|---:|---:|---:|
| `A_s0` | Strict | `37.34%` | `0.00%` (`0.000×`) | `0.00%` (`0.000×`) | `0.00%` (`0.000×`) | `0.00%` | — |
| `A_s1` | Strict | `54.26%` | `0.00%` (`0.000×`) | `0.00%` (`0.000×`) | `0.00%` (`0.000×`) | `0.00%` | — |
| `A_s2` | Strict | `61.06%` | `0.00%` (`0.000×`) | `0.00%` (`0.000×`) | `0.00%` (`0.000×`) | `0.00%` | — |
| `B_s0` | Smooth (escaped) | `49.86%` | `63.01%` (`1.703×`) | **`2.19%` (`0.022×`)** | `4.72%` (`0.050×`) | **`0.00%`** | **`76.0×`** |
| `B_s1` | Smooth (escaped) | `50.23%` | `56.19%` (`1.283×`) | **`1.12%` (`0.011×`)** | `2.55%` (`0.026×`) | **`0.00%`** | **`113.5×`** |
| `B_s2` | Smooth (**COLLAPSED**) | **`3.82%`** | **`87.39%` (`6.930×`)** | **`14.03%` (`0.163×`)** | `28.52%` (`0.399×`) | **`0.00%`** | **`42.5×`** |
| `B_s3` | Smooth (**REGRESSED**) | **`15.65%`** | **`80.08%` (`4.021×`)** | **`9.84%` (`0.109×`)** | `19.22%` (`0.238×`) | **`0.00%`** | **`36.9×`** |

**Key quantitative insight:** Under `Std-GRPO`, collapsing `B_s2` spent **`6.93×`** more squared advantage energy optimizing non-proving failures than genuine strict-mixed proof groups (`87.39%` of total update energy); `B_s3` spent **`4.02×`** (`80.08%`). Simply removing per-group variance division (`Dr.GRPO`) cuts the nuisance-to-proof energy ratio **`36.9×–113.5×`**, and `Strict-Gated Smooth` eliminates all-fail gradient injection identically (`0.00%`).

---

## Part 29C — Live Causal Lean 4.22.0 GRPO Interventions on Collapsing Seeds `2` and `3` (`mercury1` + Sherlock)

- **Frozen prospective forecast:** [forecasts/e29_causal_forecast_12-23-2026.json](forecasts/e29_causal_forecast_12-23-2026.json) (`sha256: 75c0984e9130ee36a39efeffc90657b99dacead212f9d7798b66544aeff2bf42`)
- **Active live runs (updated 12-25-2026, `fp16`, `lr=5e-6`, `step_658`, `539` train tasks, smooth declaration adapter, `48` updates, `--save-at 16,32,48`, `--full-state-every 8`, `$0.00` API spend, `no DT`, test split sealed):**
  - **`B_strict_gated_s2` (`mercury1` GPU 9, RTX A4000, `tmux e29-strictgated-s2`; machine receipt [results/e29c_bsg_s2_receipt_12-25-2026.json](results/e29c_bsg_s2_receipt_12-25-2026.json)):** **33 updates COMPLETED (`4,352` rollouts logged through `u34`; `ckpt_u008`, `ckpt_u016`, `ckpt_u024`, `ckpt_u032` saved; actively training `u34..u48`)!** Complete mechanistic contrast vs.\ collapsing `Std-GRPO B_s2` on the same seed `2`:
    - **All-fail smooth inflation eliminated mechanistically:** `trained_seqs` stayed strictly bounded at `7.0–20.0 / 128` (`0` all-fail groups ever trained vs. `111–116 / 128` in `Std-GRPO B_s2`); `grad_norm` stayed `0.0160–0.0426` (`10×` lower than `B_s2`'s `0.4323`); `max_gate_share = 0.0910%` (`11×` below `1%`); and conditional partial credit on failures **fell `-41%` to `-53%`** (`E[smooth | strict=0]`: `0.0371` in `u1–8` → `0.0186` `u9–16` → `0.0175` `u17–24` → `0.0218` `u25–33`), directly reversing `Std-GRPO B_s2`'s `+103%` smooth inflation (`0.0459 → 0.0934`).
    - **Honest mid-run warning (NOT yet rescued through `u33`):** `train strict`: `4.10%` (`u1–8`, `20/128` active groups, `trunc=20.7%`) → `3.32%` (`u9–16`, `16/128`, truncation spike `54.2%`, `8,047` tok) → **`1.37%` trough** (`u17–24`, `7/128`, `43.4%`) → **`3.99%`** (`u25–33`, `16/144`, `trunc=29.1%`, `5,705` tok; still at baseline `4.26%`, NOT meeting the `>= 25%` held-out rescue threshold). Held-out validation evaluations of `ckpt_u016`/`ckpt_u024` are active on `mercury2` while `u34..u48` continues.
  - **`B_drgrpo_s2` & `B_drgrpo_s3` (LIVE on `skampere2` H200 GPU 2, `tmux h200-exp29-exp38`; plus Sherlock Slurm `56856532`/`56856535`/`56856536`):** Dedicated 143 GiB H200 queue launched `12-25-2026` running `B_drgrpo_s2` → Exp 38 `A_bf16_s2` → `B_drgrpo_s3` (`48` updates + held-out `u48` eval each) to directly test whether unnormalized `Dr.GRPO` rescues collapsing seeds `2` and `3` where `B_strict_gated_s2` remained stalled through `u33`.
  - **Sherlock 16 h TIMEOUT and resume (12-26-2026):** Jobs `56856532` (`B_drgrpo_s2`, `19`/`48` updates, `state_latest` = `u16`; not resubmitted, same arm and seed is on `skampere2`), `56856535` (`B_drgrpo_s3`, `26` updates logged, `state_latest` = `u24`) and `56856536` (`B_strict_gated_s3`, `23` updates logged, `state_latest` = `u16`) all hit the `16:00:00` limit (`TIMEOUT`, exit `0`). **Cause:** `16` h is too short for `48` updates; Lean scoring took `245–4,254` s per update (about `37–42` min per update on average, so about `30–35` h for all `48`). Not OOM and not a hang. **Zero-CPU observation:** Slurm mail for `56856535` showed `0.00%` CPU efficiency and `0 MB` memory, but its log shows updates `1–26` ran normally, so that is an accounting artifact, not a failed start. Updates after the last `state_latest` (`u25–26` for `s3` drgrpo, `u17–23` for `s3` strict-gated) are not checkpointed and will be redone. **Resubmitted 12-26-2026 04:49 PST** (same `run_e29_causal.sbatch`, which resumes from `state_latest` by itself; gpu partition `MaxTime` = `2-00:00:00`, so `-t 2-00:00:00`; Slurm mail to both addresses): `e29-drgrpo-s3` = job `57127319` (resumes at `u24`, `24` updates left) and `e29-stgate-s3` = job `57127322` (resumes at `u16`, `32` updates left); both PENDING at submit.
- **Pre-registered success criterion:** Causal interventions prevent the `B_s2` (`3.82%`) / `B_s3` (`15.65%`) collapse under `Std-GRPO`, reaching held-out validation strict pass@1 `>= 25.0%` at update 48 (`no DT`, `veribench@1.3`) while holding conditional all-fail smooth reward inflation `< +50%` and `fp16` mismatch gate `<= 1.0%`.
