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

## Part 29C — Live Causal Lean 4.22.0 GRPO Interventions on Collapsing Seeds `2` and `3` (DOUBLE DISSOCIATION CONFIRMED, 12-26-2026)

- **Frozen prospective forecast:** [forecasts/e29_causal_forecast_12-23-2026.json](forecasts/e29_causal_forecast_12-23-2026.json) (`sha256: 75c0984e9130ee36a39efeffc90657b99dacead212f9d7798b66544aeff2bf42`)
- **Pre-registered success criterion:** Reach held-out validation strict pass@1 `>= 25.0%` at update `48` (`135 × 16 = 2,160` cells, `0` unscored, `no DT`, `veribench@1.3`, test split sealed, `$0.00` API spend) on the exact collapsing seed (`seed 2`, where `Std-GRPO B_s2` stalled at `3.82%`), while holding conditional all-fail smooth inflation `< +50%` and `fp16` mismatch gate `<= 1.0%`.
- **Machine-readable receipts:**
  - `B_drgrpo_s2`: [results/e29c_bdrgrpo_s2_full48_receipt.json](results/e29c_bdrgrpo_s2_full48_receipt.json), [results/e26_m2_partial_B_drgrpo_s2_u48.json](results/e26_m2_partial_B_drgrpo_s2_u48.json), [results/e26_hidden_B_drgrpo_s2_u48.json](results/e26_hidden_B_drgrpo_s2_u48.json)
  - `B_strict_gated_s2`: [results/e29c_bsg_s2_full48_receipt.json](results/e29c_bsg_s2_full48_receipt.json), [results/e26_m2_partial_B_strict_gated_s2_u48.json](results/e26_m2_partial_B_strict_gated_s2_u48.json), [results/e26_hidden_B_strict_gated_s2_u48.json](results/e26_hidden_B_strict_gated_s2_u48.json)
  - `B_drgrpo_s3` (2nd collapsing seed, live at `u15/48`): [results/e29c_bdrgrpo_s3_live_receipt.json](results/e29c_bdrgrpo_s3_live_receipt.json)

### Completed Seed-2 Causal Comparison (`48/48` Updates, Exact Same Seed `2`, Smooth Reward, `fp16`)

| Intervention (Seed `2`, Smooth) | Train Tok (`48`u) | Max Gate (`<=1%`) | $\mathbb{E}[\text{sm}\mid\text{st}=0]$ (`u1–8 → u41–48`) | Held-Out `u48` Strict (`2,160` cells) | $\Delta$ vs `gate_u0` [95% 100-grp CI] (`p`) | Pass@16 (`/135`) | Hidden Tests (`k∈{0,1}`, `270` cells) | End-to-End Hidden Pass | Mean Thms (`>=3`%) | Pre-Reg Verdict (`>=25%`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Std-GRPO` (`B_s2`, Exp 25) | — | `<=0.384%` | `0.0459 → 0.0934` (`+103%`) | **`3.82%`** (`165/4,320`) | `-0.62 pp` | — | `130/130` (`100%`) | `3.33%` | `4.36` (`3.77%`) | **Collapsed** |
| **`Dr.GRPO`** (`B_drgrpo_s2`, H200) | **`13.33M`** | **`0.1218%`** | **`0.0370 → 0.0552`** (`+49.2%`) | **`59.95%`** (`1,295/2,160`) | **`+55.51 pp` `[+48.19, +62.55]`** (`p=0.0001`) | **`106 / 135`** | **`1,687 / 1,687` (`100%`, `0` fail)** | **`52.96%`** (`143/270`) | `2.00` (`3.43%`) | **CONFIRMED RESCUE (`+56.13 pp` vs `B_s2`)** |
| **`Strict-Gated`** (`B_strict_gated_s2`, A4k) | `35.47M` | **`0.2280%`** | `0.0371 → 0.0174` (`u33–40`) / `0.0479` (`+29.1%`) | **`7.78%`** (`168/2,160`) | `+3.33 pp [+1.10, +5.82]` (`p=0.0046`) | `22 / 135` | **`309 / 309` (`100%`, `0` fail)** | `7.78%` (`21/270`) | `4.22` (`7.78%`) | **NOT RESCUED (`-52.18 pp` vs `Dr.GRPO`)** |

### Scientific Double Dissociation (Why `Dr.GRPO` Rescues Seed 2 While `Strict-Gated` Starves)
1. **Causal sufficiency of removing per-group variance division (`Dr.GRPO` vs. `Std-GRPO`, `+56.13 pp`):** Keeping the exact collapsing seed `2`, exact smooth declaration reward, and exact `fp16` trainer, removing within-group std normalization (`Dr.GRPO`) turned a `3.82%` stall into a **`59.95%`** held-out strict pass@1 breakout (`106/135` pass@16; **`52.96%` end-to-end hidden behavioral pass**, `1,687/1,687 = 100.0%` unseen unit tests passed — `15.9×` above `B_s2`'s `3.33%`), climbing monotonically across all six 8-update blocks (`7.03% → 10.84% → 11.52% → 25.98% → 38.09% → 56.35%`) while keeping `grad_norm <= 0.0737` (`6×` below `B_s2`), `max_gate = 0.1218%`, `0` non-finite parameters, and conditional all-fail smooth change `+49.2%` (`< +50%`).
2. **Why `Strict-Gated` failed to rescue seed `2` (`7.78%` vs. `59.95%`, `2.66×` more tokens burned):** Hard-zeroing all-fail groups eliminated smooth inflation (`0` all-fail groups trained; $\mathbb{E}[\text{sm}\mid\text{st}=0]$ fell `-53%` through `u40`) and preserved rich proof structure (`4.22` mean thms, `100% >= 3` thms on strict), **but starved early gradient signal** (`7–20` trained seqs/up, `29%–54%` truncation, `35.47M` tokens burned vs. `Dr.GRPO`'s `13.33M`!). Thus **scale-proportional shaping (`Dr.GRPO`)** beats both scale-inflated `Std-GRPO` (`3.82%`) and hard-zeroed `Strict-Gated` (`7.78%`).
3. **Second collapsing seed (`B_drgrpo_s3`, LIVE on `skampere2` H200 at `u15/48`, plus Sherlock resumes `57127319` & `57127322`):** On `skampere2` H200, `B_drgrpo_s3` is already replicating early takeoff cleanly (`u1–8: 4.10%`, `13/128` active groups, `trunc=23.6%` → `u9–15: 16.85%`, `31/112` active groups, `trunc=3.68%`, `max_gate=0.1088%`, `0` non-finite).
   - **Sherlock 16 h TIMEOUT and resume (12-26-2026, `scalable-coworker[bot]`):** Jobs `56856532` (`B_drgrpo_s2`, `19`/`48` updates, `state_latest` = `u16`; not resubmitted, same arm and seed is on `skampere2`), `56856535` (`B_drgrpo_s3`, `26` updates logged, `state_latest` = `u24`) and `56856536` (`B_strict_gated_s3`, `23` updates logged, `state_latest` = `u16`) all hit the `16:00:00` limit (`TIMEOUT`, exit `0`; `245–4,254` s/update Lean scoring, not OOM/hang; `0.00%` CPU / `0 MB` Slurm mail was an accounting artifact). **Resubmitted 12-26-2026 04:49 PST** with `-t 2-00:00:00` resuming from `state_latest`: `e29-drgrpo-s3` = job `57127319` (resumes at `u24`, `24` updates left) and `e29-stgate-s3` = job `57127322` (resumes at `u16`, `32` updates left).
   - **Resume status check (12-26-2026 11:03 PST, `scalable-coworker[bot]`):** both resumes left PENDING and are `RUNNING` (`57127322` since 04:56, `57127319` since 04:58, limit `2-00:00:00`, ends ~12-28 04:57). `AveCPU` ≈ 8 h / 7.6 h (not stuck at zero CPU). New updates logged: `B_drgrpo_s3` redid `u25–26`, now at `u30` (log lines 32); `B_strict_gated_s3` redid `u17–24`, now at `u24` (log lines 31), `ckpt_u024` written 10:20. Pace ≈ 0.7–1 h/update, so ≈ 18 h (drgrpo) and ≈ 17–24 h (stgate) remain, inside the 2-day limit. **Measurement caveat:** `B_drgrpo_s3` `u25–30` are almost all `unresolved_measurement` (Lean `lake env lean` per-task timeouts, `score_seconds` ≈ 3,608 s cap, `active_groups` 0 at `u27–30`), i.e. no learning signal there; `B_strict_gated_s3` runs ~25–50% unresolved per update. Treat both arms' `u25+` (drgrpo) and unresolved-heavy updates as unmeasured, not zero. No further resume chained yet.
4. **Proof-surface compression persists under `Dr.GRPO`:** Notably, `B_drgrpo_s2_u48` still compressed stated theorems (`mean 2.00`, `3.43% >= 3` thms, `1.82%` target-def ref, `0/2,586` trivial `: True`) while achieving `1,687/1,687 = 100.0%` hidden functional correctness (`52.96%` e2e), confirming that proof-surface compression is orthogonal to `Std-GRPO` collapse.
   - **Cause of the `unresolved_measurement` timeouts and rerun (12-26-2026 12:00 PST, `scalable-coworker[bot]`):** the 32 concurrent `lean -j 1` scorers stall on Lustre mmap page faults (`ll_layout_refresh`, kernel state `D`, system CPU ~10× user CPU, ~1 MB/s per process), a shared-metadata-server effect that is bursty across nodes, not OOM or CPU. Fix: node-local Lean/Mathlib copy (`scripts/sherlock/`), Sherlock shim and batch script updated. `57127319` / `57127322` cancelled at `state_latest` = `u24` and resubmitted as `57151247` / `57151248`. See `lean_scoring_timeouts_diagnosis_26Dec2026.md`; `u25–31` of the cancelled `B_drgrpo_s3` attempt were no-ops.
