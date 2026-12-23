# Experiment 29 Results: Formal Lean 4 Proofs, 43,008-Rollout Counterfactual Replay, and Live Causal Intervention

- **Date:** 12-23-2026
- **Benchmark:** `veribench@1.3` (D-013 `539` train / `135` validation; `222` test split strictly sealed; `no DT`)
- **API Spend:** `$0.00`

---

## Part 29A — Machine-Checked Lean 4 Theorems (`0 sorry`) & Exact `Fraction` Verification

- **Lean source:** [lean/GRPOHijackingAndUtilityLaws.lean](lean/GRPOHijackingAndUtilityLaws.lean)
- **Compiler receipt:** Lean `4.18.0` (`lean` CLI), exit code `0`, zero warnings, zero `sorryAx`, zero external library dependencies.
- **Numerical companion:** [scripts/verify_theorems_fraction.py](scripts/verify_theorems_fraction.py) → [results/e29a_fraction_check.json](results/e29a_fraction_check.json) (`2,401` exact rational `fractions.Fraction` assertions across all `9` theorems, `0` failures).

| Theorem (`RL4CV.Theory.*`) | Statement (generic over any partially ordered field `F`) | Lean 4 Axioms |
|---|---|---|
| `grpo_adv_l2_sq_eq_G` | For any non-constant reward vector $r \in F^G$, $\sum_{i=1}^G ((r_i - \bar r)/\sigma)^2 = G$. | `[propext]` |
| `grpo_hijacking_scale_invariance` | Scaling an all-fail nuisance vector by any $\varepsilon \neq 0$ yields exact GRPO $L_2^2$ norm $= G$, identical to a mixed binary proof group. | `[propext, Quot.sound]` |
| `drgrpo_bounded_nuisance_l2_sq` | Popoviciu bound: for $r_i \in [0, \varepsilon]$, unnormalized Dr.GRPO satisfies $\sum_{i=1}^G (r_i - \bar r)^2 \le G\varepsilon^2 / 4$ (relative nuisance-to-signal energy ratio $\le \varepsilon^2 / (4\sigma_{\text{mix}}^2)$ vs.\ $1$ in Std-GRPO). | `[propext, Quot.sound]` |
| `strict_gated_all_fail_zero` | Gating an all-fail group's smooth reward vector by $0$ (representing $\mathbb{1}[\exists i,\text{strict}_i=1]=0$) yields identically $0$ advantage and $0$ $L_2^2$ energy. | `[propext, Quot.sound]` |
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
- **Active live runs (12-23-2026, `fp16`, `lr=5e-6`, `step_658`, `539` train tasks, smooth declaration adapter, `48` updates, `--save-at 16,32,48`, `$0.00` API spend, `no DT`, test split sealed):**
  - **`B_strict_gated_s2` (`mercury1` GPU 9, RTX A4000, `tmux e29-strictgated-s2`):** **Update 1 COMPLETED CLEANLY** — `active_groups = 3`, `trained_sequences = 24` (zero all-fail groups trained, vs. `111/128` in `Std-GRPO` `B_s2`), `strict_successes = 5`, `train_gate_share = 0.000707` (`0.0707%`, `14×` below the `1.0%` gate), `train_nonfinite_params_after_step = 0`, `train_grad_norm = 0.0428`, `train_is_mean = 0.9963`; actively running Update 2 (`100%` GPU util).
  - **`B_drgrpo_s2` (Sherlock `H100_SXM5 | L40S`, Slurm Job `56856532`):** Initial `mercury1` GPU 0 attempt hit a co-tenant OOM (`594 MiB` short after another user spawned 5 jobs taking ~3.7 GiB on GPU 0), so moved cleanly to dedicated 48–80 GB Sherlock GPU with per-job `MASTER_PORT` isolation (`$SCRATCH/rl4cv_sherlock/e29_causal/jobs_e29_e33.tsv`).
  - **`B_drgrpo_s3` (Sherlock `H100_SXM5 | L40S`, Slurm Job `56856535`):** Multi-seed replication on second collapsing Exp 25 seed (`B_s3`, `15.65%` under `Std-GRPO`).
  - **`B_strict_gated_s3` (Sherlock `H100_SXM5 | L40S`, Slurm Job `56856536`):** Multi-seed `Strict-Gated` replication on `B_s3`.
- **Pre-registered success criterion:** Causal interventions prevent the `B_s2` (`3.82%`) / `B_s3` (`15.65%`) collapse under `Std-GRPO`, reaching held-out validation strict pass@1 `>= 25.0%` at update 48 (`no DT`, `veribench@1.3`) while holding conditional all-fail smooth reward inflation `< +50%` and `fp16` mismatch gate `<= 1.0%`.
