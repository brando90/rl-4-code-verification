# Experiment 26 Five-Cell Held-Out Validation Results (`12-25-2026`, Post-Probe Amended A12)

- **Date:** 12-25-2026
- **Benchmark:** `veribench@1.3` (D-013 `135` validation tasks across `100` problem-family `group_id`s × `16` samples = `2,160` Lean `4.22.0` cells per checkpoint, `0` unscored, `no DT`; `222`-task test split strictly sealed; `$0.00` API spend).
- **Amendment label:** **post-probe amended (A12)** (`n_cell = 104` train prompts per environment, budget $C = 18{,}391{,}040$ generated tokens).
- **Source scripts & machine-readable receipts:**
  - [scripts/analyze_e26_5cell.py](scripts/analyze_e26_5cell.py) → [results/e26_5cell_analysis_12-25-2026.json](results/e26_5cell_analysis_12-25-2026.json)
  - [scripts/run_e26_hidden_behavioral.py](scripts/run_e26_hidden_behavioral.py) → [results/e26_5cell_hidden_behavioral_12-25-2026.json](results/e26_5cell_hidden_behavioral_12-25-2026.json)

---

## 1. Five-Environment Held-Out Validation Matrix (`10,800` Primary Lean `4.22.0` Cells, `0` Unscored, `no DT`)

Pre-RL baseline (`gate_u0`, `step_658`, `135 × 8` seed 91): **`48 / 1,080 = 4.44%`** strict pass@1 (`19 / 135` pass@8 tasks).

| Environment (A12) | Frozen Probe $(\rho, H)$ | Frozen Math Eq. 7 $\hat U$ (Rank) | Prospectively Frozen $S_{\mathrm{MM}}(\rho_0{=}2)$ (Rank) | Checkpoint (`%` of $C$, Eval Host) | Held-Out Strict Pass@1 (`2,160` cells, `no DT`) | Paired $\Delta$ vs `gate_u0` [95% 100-group CI] ($p$) | Eq. 7 Error | Pass@16 Tasks (`/135`) | Mean Gen Tok |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| **`LH`** (`LH_s0_u40`) | `(20.44, 0.222)` | `-6.31 pp` (**`#4`**) | `0.2023` (**`#2`**) | `u40` (`77.4% C`, `m2` `fp16`) | **`51.57%`** (`1,114/2,160`) | **`+47.13 pp` `[+39.65, +54.27]`** (`p=0.0001`) | **`+53.44 pp`** | **`97 / 135`** | `1,544.0` |
| **`HH`** (`HH_s1_u40`) | `(55.91, 0.401)` | `-7.51 pp` (**`#5`**) | `0.3872` (**`#1`**) | `u40` (`40.7% C`, `m2` `fp16`) | **`46.94%`** (`1,014/2,160`) | **`+42.50 pp` `[+35.26, +49.85]`** (`p=0.0001`) | **`+50.01 pp`** | **`96 / 135`** | `1,124.7` |
| **`UNI`** (`UNI_s0_BUDGET`) | `(9.99, 0.135)` | `-4.71 pp` (**`#3`**) | `0.1126` (**`#3`**) | `u32` (`100% C`, `sk3` `fp16`) | **`5.65%`** (`122/2,160`) | **`+1.20 pp` `[-0.45, +2.94]`** (`p=0.198`) | `+5.91 pp` | `24 / 135` | `3,859.2` |
| **`LL`** (`LL_s0_BUDGET`) | `(0.18, 0.006)` | `+10.70 pp` (**`#1`**) | `0.0005` (**`#5`**) | `u18` (`100% C`, `sk3` `fp16`) | **`3.10%`** (`67/2,160`) | **`-1.34 pp` `[-2.80, -0.04]`** (`p=0.072`) | **`-12.04 pp`** | `20 / 135` | `6,208.9` |
| **`HL`** (`HL_s0_BUDGET`) | `(0.74, 0.016)` | `+4.60 pp` (**`#2`**) | `0.0043` (**`#4`**) | `u19` (`100% C`, `sk3` `fp16`) | **`1.11%`** (`24/2,160`) | **`-3.33 pp` `[-5.42, -1.46]`** (`p=0.0007`) | **`-7.93 pp`** | `16 / 135` | `5,736.1` |

*Complete 5-cell matched-`~C/2` (`40.7%–50.0% C`) readouts (`2,160` cells each = `10,800` cells, `0` unscored, `no DT`):*
- **`HH_s1_u40` (`40.7% C`, `m2` RTX A4000 `fp16`):** **`1,014 / 2,160 = 46.94%`** (`+42.50 pp [+35.26, +49.85]`, `p=0.0001`, `96/135` tasks).
- **`LH_s0_HALF_u16` (`50.0% C`, `m2` RTX A4000 `fp16`):** **`392 / 2,160 = 18.15%`** (`+13.70 pp [+9.28, +18.43]`, `p=0.0001`, `57/135` tasks, `100% >=3` thm, mean `4.66` thm/strict).
- **`UNI_s0_HALF` (`50.0% C`, `sk3` B200 `fp16`):** `115 / 2,160 = 5.32%` (`+0.88 pp [-0.40, +2.21]`, `p=0.221`, `29/135` tasks).
- **`LL_s0_HALF` (`50.0% C`, `sk3` B200 `fp16`):** `60 / 2,160 = 2.78%` (`-1.67 pp [-3.26, -0.19]`, `p=0.044`, `16/135` tasks).
- **`HL_s0_HALF` (`50.0% C`, `sk3` B200 `fp16`):** `22 / 2,160 = 1.02%` (`-3.43 pp [-5.51, -1.55]`, `p=0.0004`, `12/135` tasks).
- **Matched-`~C/2` 5-cell verdict:** Ordering becomes **`HH (46.94%) > LH (18.15%) > UNI (5.32%) > LL (2.78%) > HL (1.02%)`** — **`HH - LH = +28.80 pp [+22.81, +34.95]` (`p=0.0001`)** even at lower budget (`40.7%` vs `50.0% C`), **L1 spread `HH - HL = +45.93 pp [+37.82, +54.00]` (`p=0.0001`)**, **Frozen Math Eq. 7 = `1 / 10` (`10.0%`, $\tau = -0.80$, $\rho_s = -0.90$, $r = -0.6737$)** (90% inverted!) vs. **Prospectively Frozen $S_{\mathrm{MM}}(\rho_0{=}2)$ = `9 / 10` (`90.0%`, $\tau = +0.80$, $\rho_s = +0.90$, $r = +0.9697$)** (`H_only` `9/10`, $r=+0.9599$; `rho_only` `9/10`, $r=+0.9942$).

*Checkpoint-budget & hardware transparency note:* `UNI_s0`, `HL_s0`, and `LL_s0` are final `100% C` (and `50% C` HALF) checkpoints evaluated on `skampere3` (B200, `fp16`, seed 91), whereas `LH_s0_u40` (`77.4% C`), `LH_s0_HALF_u16` (`50.0% C`), and `HH_s1_u40` (`40.7% C`) are evaluated under the identical frozen `fp16` seed-91 vLLM sampler on `mercury2` (RTX A4000; note `step_658` agreed within `0.18 pp` across A100 `4.26%` and B200 `4.44%`, and Exp 35C showed `vLLM(fp16)` agrees with exact `fp32` within `0.0110%` on RTX A4000). Remarkably, BOTH `HH_s1_u40` and `LH_s0_u40` already surpass every `100% C` low-signal cell by `+41` to `+50 pp` despite using less compute (`40.7%` and `77.4%` of $C$), and matching `LH` to `50.0% C` (`LH_s0_HALF_u16 = 18.15%`) confirms that `HH_s1_u40`'s `-4.63 pp` gap behind `LH_s0_u40` (`p=0.056`) was purely a budget-stage difference (`7.49M` vs `14.23M` tokens).

---

## 2. Primary L1 and L3 Statistical Verdicts (Wave-0 5-Cell Readout, `100`-`group_id` Cluster Bootstrap)

- **L1 (Existence — environment choice moves held-out Lean utility massively):** **CONFIRMED (`+50.46 pp` spread!)**
  - Maximum minus minimum held-out validation strict pass@1 (`LH_s0_u40` vs `HL_s0_BUDGET`): **`+50.46 pp`, 95% CI `[+42.23, +58.43]`, exact 100-`group_id` sign-flip permutation `p = 0.0001`**.
  - High-signal cells beat every other cell with `p = 0.0001`:
    - `LH - LL`: **`+48.47 pp [+40.62, +55.91]`** (`p = 0.0001`)
    - `LH - UNI`: **`+45.93 pp [+38.47, +53.08]`** (`p = 0.0001`)
    - `HH - HL`: **`+45.83 pp [+37.78, +53.91]`** (`p = 0.0001`)
    - `HH - LL`: **`+43.84 pp [+36.32, +51.51]`** (`p = 0.0001`)
    - `HH - UNI`: **`+41.30 pp [+34.06, +48.54]`** (`p = 0.0001`)
  - Uniform also significantly beats both starved cells at `100% C`:
    - `UNI - HL`: **`+4.54 pp [+2.64, +6.62]`** (`p = 0.0001`)
    - `UNI - LL`: **`+2.55 pp [+1.14, +4.09]`** (`p = 0.0014`)
  - Within-tier contrasts: `HH_s1_u40 - LH_s0_u40 = -4.63 pp [-9.33, -0.14]` (`p = 0.0565`, unequal budget `40.7%` vs `77.4% C`); `HL_s0_BUDGET - LL_s0_BUDGET = -1.99 pp [-3.53, -0.66]` (`p = 0.010`, both regressed below gate).

- **L3 (Math-to-Lean Coefficient Transfer — `C(5,2) = 10` Pairs):** **REFUTED FOR FROZEN MATH EQ. 7; VALIDATED FOR PROSPECTIVELY FROZEN $S_{\mathrm{MM}}(\rho_0{=}2)$!**
  - Observed 5-cell ordering: **`LH (51.57%) > HH (46.94%) > UNI (5.65%) > LL (3.10%) > HL (1.11%)`**.
  - **Frozen Math Eq. 7** (`LL > HL > UNI > LH > HH`): **`2 / 10` pairs (`20.0%`), Kendall $\tau = -0.60$, Spearman $\rho_s = -0.80$, Pearson $r = -0.7426$** — **INVERTED** across 8 of 10 pairs, confirming Theorem 4A (`linear_neg_slope_unbounded_starvation`) in real Lean 4 RL!
  - **Prospectively Frozen $S_{\mathrm{MM}}(\rho, H; \rho_0{=}2)$** (`sha256: 6db04ab2`, `HH > LH > UNI > HL > LL`, committed before any held-out cell eval): **`8 / 10` pairs (`80.0%`), Kendall $\tau = +0.60$, Spearman $\rho_s = +0.80$, Pearson $r = +0.8558$** (`+60 pp` pairwise accuracy gain over Eq. 7, reversing $\tau$ from `-0.60` to `+0.60`!).
  - **Collinearity honesty note:** Under A12's sparse Lean probe pool, $\rho$ and $H$ are monotonically co-ordered across the 5 cells (`HH > LH > UNI > HL > LL`), so `H_only` (`8/10` latest, `r = +0.8567`; `9/10` matched `~C/2`, `r = +0.9599`) and `rho_only` (`8/10` latest, `r = +0.7923`; `9/10` matched `~C/2`, `r = +0.9942`) match `S_MM`'s rank accuracy on Exp 26 alone. Across Math 14B, Reasoning Gym, and A12 Lean, parameter-free `H_only` matches `S_MM(rho0=2)` empirically on rank/regret metrics, while `S_MM`'s Michaelis-Menten $\rho/(\rho+2)$ factor provides a theoretically motivated starvation safeguard (Lean Propositions 4B–4C) for regimes where high $H$ co-occurs with vanishing $\rho$.

---

## 3. Five-Cell Unseen Hidden Gold-Reference Behavioral & Theorem Substance Audit (`2,977 / 2,977 = 100.0%`)

Running the frozen Exp 12 v2 hidden gold-reference behavioral test harness on `k ∈ {0, 1}` (`270` cells per environment, completely unseen during training) plus a full `2,160`-cell theorem substance audit across ALL 5 Exp 26 environments confirms that `LH`/`HH`'s `+45–50 pp` gain is **genuine verified program synthesis**, NOT Goodhart gaming:

| Exp 26 Cell | Full `2,160` Strict Files | Theorems Audited | Target-Def Ref % | Quant/Binder % | Trivial `: True` | Hidden Tests (`k ∈ {0, 1}`, `270` cells) | End-to-End Hidden Behavioral Pass (`270` cells) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`LH_s0_u40`** (`77.4% C`) | `1,114` | `3,346` | **`33.50%`** | **`99.85%`** | **`0`** | **`1,489 / 1,489` (`100%`, `0` fail)** (`121` full + `12` part) | **`44.81%`** (`121 / 270`) |
| **`HH_s1_u40`** (`40.7% C`) | `1,014` | `3,042` | **`33.50%`** | **`100.00%`** | **`0`** | **`1,178 / 1,178` (`100%`, `0` fail)** (`89` full + `9` part) | **`32.96%`** (`89 / 270`) |
| **`UNI_s0_BUDGET`** (`100% C`) | `122` | `731` | `17.65%` | `79.21%` | **`0`** | **`220 / 220` (`100%`, `0` fail)** (`17` full) | **`6.30%`** (`17 / 270`) |
| **`LL_s0_BUDGET`** (`100% C`) | `67` | `511` | `18.00%` | `88.26%` | **`0`** | **`76 / 76` (`100%`, `0` fail)** (`5` full + `1` part) | **`1.85%`** (`5 / 270`) |
| **`HL_s0_BUDGET`** (`100% C`) | `24` | `253` | `19.76%` | `82.21%` | **`0`** | **`14 / 14` (`100%`, `0` fail)** (`1` full) | **`0.37%`** (`1 / 270`) |
| **Total (5 Exp 26 Envs)** | `2,341` | **`7,883`** | — | — | **`0`** | **`2,977 / 2,977` (`100.0%`, `0` fail)** | **L1 Hidden Spread: `+44.44 pp` (`LH` vs `HL`)!** |

Notably, BOTH `HH_s1_u40` and `LH_s0_u40` achieve **`100.0%` `>= 3`-theorem pass rate** on all strict files (`strict_ge3_thm_pct = 46.94%` and `51.57%`, mean `3.0` theorems/file — zero theorem-dropping!), **double** target-def referencing over pre-RL `gate_u0` (`15.48% -> 33.50%`), maintain `99.85%–100.00%` quantified/binder theorem statements with `0 / 7,883` trivial `: True` hacks, and replicate the exact 5-cell ordering (`LH > HH > UNI > LL > HL`, `+44.44 pp` spread) on unseen functional correctness.
