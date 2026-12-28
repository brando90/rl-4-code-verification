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

## Part 29C — Live Causal Lean 4.22.0 GRPO Interventions on Collapsing Seeds `2` and `3` (2/2 `Dr.GRPO` RESCUE + SEED-2 DOUBLE DISSOCIATION CONFIRMED, Updated 12-28-2026)

- **Frozen prospective forecast:** [forecasts/e29_causal_forecast_12-23-2026.json](forecasts/e29_causal_forecast_12-23-2026.json) (`sha256: 75c0984e9130ee36a39efeffc90657b99dacead212f9d7798b66544aeff2bf42`)
- **Pre-registered success criterion:** Reach held-out validation strict pass@1 `>= 25.0%` at update `48` (`135 × 16 = 2,160` cells, `0` unscored, `no DT`, `veribench@1.3`, test split sealed, `$0.00` API spend) on the exact collapsing Exp 25 Arm B seeds (`seed 2`: `3.82%`; `seed 3`: `15.65%`), while holding conditional all-fail smooth inflation `< +50%` and `fp16` mismatch gate `<= 1.0%`.
- **Machine-readable receipts:**
  - `B_drgrpo_s2`: [results/e29c_bdrgrpo_s2_full48_receipt.json](results/e29c_bdrgrpo_s2_full48_receipt.json), [results/e26_m2_partial_B_drgrpo_s2_u48.json](results/e26_m2_partial_B_drgrpo_s2_u48.json), [results/e26_hidden_B_drgrpo_s2_u48.json](results/e26_hidden_B_drgrpo_s2_u48.json)
  - `B_drgrpo_s3` (2nd collapsing seed, **48/48 COMPLETE & SCORED 12-27/28-2026**): [results/e29c_bdrgrpo_s3_full48_receipt.json](results/e29c_bdrgrpo_s3_full48_receipt.json), [results/e26_m2_partial_B_drgrpo_s3_u48.json](results/e26_m2_partial_B_drgrpo_s3_u48.json), [results/e26_hidden_B_drgrpo_s3_u48.json](results/e26_hidden_B_drgrpo_s3_u48.json)
  - `B_strict_gated_s2`: [results/e29c_bsg_s2_full48_receipt.json](results/e29c_bsg_s2_full48_receipt.json), [results/e26_m2_partial_B_strict_gated_s2_u48.json](results/e26_m2_partial_B_strict_gated_s2_u48.json), [results/e26_hidden_B_strict_gated_s2_u48.json](results/e26_hidden_B_strict_gated_s2_u48.json)

### Completed Causal Comparison Across Both Collapsing Seeds `2` and `3` (`48/48` Updates, Smooth Reward, `fp16`)

| Intervention (Smooth, `fp16`) | Train Tok (`48`u) | Max Gate (`<=1%`) | $\mathbb{E}[\text{sm}\mid\text{st}=0]$ (`u1–8 → u41–48`) | Held-Out `u48` Strict (`2,160` cells) | $\Delta$ vs `gate_u0` [95% 100-grp CI] (`p`) | Pass@16 (`/135`) | Hidden Tests (`k∈{0,1}`, `270` cells) | End-to-End Hidden Pass | Mean Thms (`>=3`%) | Pre-Reg Verdict (`>=25%`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Std-GRPO` (`B_s2`, Exp 25) | — | `<=0.384%` | `0.0459 → 0.0934` (`+103%`) | **`3.82%`** (`165/4,320`) | `-0.62 pp` | — | `130/130` (`100%`) | `3.33%` | `4.36` (`3.77%`) | **Collapsed** |
| `Std-GRPO` (`B_s3`, Exp 25) | — | `<=0.384%` | `0.0490 → 0.1142` (`+133%`) | **`15.65%`** (`676/4,320`) | `+11.20 pp` | — | `430/430` (`100%`) | `11.11%` | `3.99` (`15.51%`) | **Regressed** |
| **`Dr.GRPO`** (`B_drgrpo_s2`, H200) | **`13.33M`** | **`0.1218%`** | **`0.0370 → 0.0552`** (`+49.2%`) | **`59.95%`** (`1,295/2,160`) | **`+55.51 pp` `[+48.19, +62.55]`** (`p=0.0001`) | **`106 / 135`** | **`1,687 / 1,687` (`100%`, `0` fail)** | **`52.96%`** (`143/270`) | `2.00` (`3.43%`) | **CONFIRMED RESCUE (`+56.13 pp` vs `B_s2`)** |
| **`Dr.GRPO`** (`B_drgrpo_s3`, H200) | **`12.87M`** | **`0.1088%`** | **`0.0363 → 0.0534`** (`+47.1%`) | **`62.41%`** (`1,348/2,160`) | **`+57.96 pp` `[+50.65, +65.11]`** (`p=0.0001`) | **`110 / 135`** | **`1,762 / 1,762` (`100%`, `0` fail)** | **`55.56%`** (`150/270`) | **`3.00` (`62.41%`)** | **CONFIRMED RESCUE (`+46.76 pp` vs `B_s3`)** |
| **`Strict-Gated`** (`B_strict_gated_s2`, A4000) | `35.47M` | **`0.2280%`** | `0.0371 → 0.0174` (`u33–40`) / `0.0479` (`+29.1%`) | **`7.78%`** (`168/2,160`) | `+3.33 pp [+1.10, +5.82]` (`p=0.0046`) | `22 / 135` | **`309 / 309` (`100%`, `0` fail)** | `7.78%` (`21/270`) | `4.22` (`7.78%`) | **NOT RESCUED (`-52.18 pp` vs `Dr.GRPO`)** |

### Scientific Double Dissociation & 2-Seed `Dr.GRPO` Replication (`2/2` Collapsing Seeds Rescued)
1. **Causal sufficiency of removing per-group variance division (`Dr.GRPO` vs. `Std-GRPO`, `2/2` collapsing seeds rescued, pooled `61.18%`, SD `1.74 pp`, `+51.45 pp` mean rescue):**
   - **Seed 2 (`B_drgrpo_s2`, H200):** Keeping the exact collapsing seed `2`, smooth declaration reward, and `fp16` trainer, removing within-group std normalization (`Dr.GRPO`) turned a `3.82%` stall into **`59.95%`** held-out strict pass@1 (`1,295/2,160`, **`+56.13 pp`** vs. `B_s2`, `106/135` pass@16; **`52.96%` end-to-end hidden behavioral pass**, `1,687/1,687 = 100.0%` unseen unit tests passed — `15.9×` above `B_s2`'s `3.33%`), climbing monotonically across all six 8-update blocks (`7.03% → 10.84% → 11.52% → 25.98% → 38.09% → 56.35%`) while keeping `grad_norm <= 0.0737` (`6×` below `B_s2`), `max_gate = 0.1218%`, `0` non-finite parameters, and conditional all-fail smooth change `+49.2%` (`< +50%`).
   - **Seed 3 (`B_drgrpo_s3`, H200, deduplicated `48/48` updates, `12.87M` tokens, `45/6,144 = 0.73%` unresolved rollouts):** Replicating on the second collapsing Exp 25 Arm B seed (`Std-GRPO B_s3 = 15.65%`), `Dr.GRPO` climbed monotonically across all six 8-update blocks (`4.10% → 17.29% → 22.95% → 37.21% → 52.05% → 53.22%`, `max_gate = 0.1088%`, `max_grad_norm = 0.1171`, `0` non-finite, $\mathbb{E}[\text{sm}\mid\text{st}=0]$ `0.0363 → 0.0534` [`+47.1% < +50%`, transient peak `0.0802` in `u25–32`]) to **`62.41%`** held-out `u48` strict pass@1 (`1,348/2,160`, **`+46.76 pp`** vs. `B_s3`, **`+57.96 pp [+50.65, +65.11]`**, `p=0.0001` vs. `gate_u0`, **`110/135`** pass@16, `0.65%` truncation, `1,031.7` mean tok) and **`1,762/1,762 = 100.0%` (`0` fail)** unseen hidden behavioral tests (**`55.56%`** end-to-end hidden pass, `150/270`, `5.0×` above `B_s3`'s `11.11%`). Critically, `B_drgrpo_s3` **avoided proof-surface compression completely**: `100.0%` of strict passes kept `>= 3` theorems (`62.41% >= 3` thms, mean `3.00` thms, `4,047` audited theorems, `0` trivial `: True`, `100.0%` quantified/bound, `33.38%` target-def ref), demonstrating that `B_drgrpo_s2`'s theorem compression (`2.00` mean thms, `3.43% >= 3`) is seed-specific rather than inherent to `Dr.GRPO`.
2. **Why `Strict-Gated` failed to rescue seed `2` (`7.78%` vs. `59.95%`, `2.66×` more tokens burned):** Hard-zeroing all-fail groups eliminated smooth inflation (`0` all-fail groups trained; $\mathbb{E}[\text{sm}\mid\text{st}=0]$ fell `-53%` through `u40`) and preserved rich proof structure (`4.22` mean thms, `100% >= 3` thms on strict), **but starved early gradient signal** (`7–20` trained seqs/up, `29%–54%` truncation, `35.47M` tokens burned vs. `Dr.GRPO`'s `13.33M`!). Thus **scale-proportional shaping (`Dr.GRPO`)** beats both scale-inflated `Std-GRPO` (`3.82%`, `15.65%`) and hard-zeroed `Strict-Gated` (`7.78%`).
3. **Sherlock `s3` completion & Active H200 Controls (`12-28-2026` Update):**
   - **Sherlock `s3` `48/48`-update completion (`57151247` / `57151248`, `scalable-coworker[bot]`, 12-26-2026):** After deploying node-local Lean/Mathlib staging (`/tmp/rl4cv_lean_local`, fixing Lustre mmap stalls documented in [lean_scoring_timeouts_diagnosis_26Dec2026.md](lean_scoring_timeouts_diagnosis_26Dec2026.md)), both seed-3 arms completed `48/48` updates on `sh04-11n10` (`B_drgrpo_s3` u48 train strict `50.78%`, `526/6,144` pre-fix unresolved; `B_strict_gated_s3` u48 train strict `26.6%`, `977/6,144` pre-fix unresolved; no held-out val eval yet).
   - **Hardened SNAP `skampere2` H200 GPU 5 continuation queue (LIVE, 12-28-2026, `tmux h200-gpu5-causal`, `--vllm-gpu-memory-utilization 0.25 --logit-chunk 512`, paired 48h `skampere1` CPU auto-scorer `tmux sk1-auto-score`, `$0.00` API spend):** Resumed `B_strict_gated_s3` from `ckpt_u008` (`u1–8` `3.71%` train strict, `12.0` trained seqs/up, `29.88%` trunc, `max_gate = 0.0777%`) after an external GPU-5 co-tenant memory spike halted v1 at `u11`, followed sequentially on the **same H200** by: (2) same-H200 `B_strict_gated_s2_h200` (`48`u, removing the seed-2 H200-vs-A4000 hardware difference), (3) 2nd-seed Exp 38 `A_bf16_s1` (`48`u), and (4) non-regression control `B_drgrpo_s0` (`48`u).
