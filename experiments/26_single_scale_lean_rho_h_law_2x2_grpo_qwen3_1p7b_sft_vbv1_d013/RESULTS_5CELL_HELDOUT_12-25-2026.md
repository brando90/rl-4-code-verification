# Experiment 26 Five-Cell Held-Out Validation Results (`12-25-2026`, Post-Probe Amended A12)

- **Date:** 12-25-2026
- **Benchmark:** `veribench@1.3` (D-013 `135` validation tasks across `100` problem-family `group_id`s × `16` samples = `2,160` Lean `4.22.0` cells per checkpoint, `0` unscored, `no DT`; `222`-task test split strictly sealed; `$0.00` API spend).
- **Amendment label:** **post-probe amended (A12)** (`n_cell = 104` train prompts per environment, budget $C = 18{,}391{,}040$ generated tokens).
- **Pre-registered status (`PROTOCOL.md §5`):** **`INCONCLUSIVE (PARTIAL)`** under the pre-registered multi-wave seed-level permutation rule (`< 2` complete waves at full budget `C`; with 1 run/cell, permuting run labels yields `p = 1`). All Wave-0 `100`-`group_id` cluster bootstrap CIs and `p = 0.0001` values below test **task-level** differences holding each single-seed checkpoint fixed (capturing zero run-to-run seed variance).
- **Retrospective `LL_s0` disclosure:** `e31_prospective_e26_e28_forecast_12-23-2026.json` (`sha256: 6db04ab2...`) froze $S_{\mathrm{MM}}(\rho_0{=}2)$ *after* `LL_s0` (`-1.34 pp`) had already been observed; the other 4 environments (`HH, LH, UNI, HL`; `C(4,2) = 6` unseen pairs) were strictly prospective (`5/6 = 83.3%` latest; **`6/6 = 100.0%, τ = +1.00, r = +0.977`** at matched `~C/2`).
- **Source scripts & machine-readable receipts:**
  - [scripts/analyze_e26_5cell.py](scripts/analyze_e26_5cell.py) → [results/e26_5cell_analysis_12-25-2026.json](results/e26_5cell_analysis_12-25-2026.json)
  - [scripts/run_e26_hidden_behavioral.py](scripts/run_e26_hidden_behavioral.py) → [results/e26_5cell_hidden_behavioral_12-25-2026.json](results/e26_5cell_hidden_behavioral_12-25-2026.json)
  - [results/HH_s0_u26_ABORT.json](results/HH_s0_u26_ABORT.json) (`HH_s0` clean mismatch-gate halt at `u26`: `gate_share = 0.010838 > 0.01`, `no_optimizer_step_taken = true`).

---

## 1. Five-Environment Held-Out Validation Matrix (`10,800` Primary Lean `4.22.0` Cells, `0` Unscored, `no DT`)

Pre-RL baseline (`gate_u0`, `step_658`, `135 × 8` seed 91): **`48 / 1,080 = 4.44%`** strict pass@1 (`19 / 135` pass@8 tasks).

| Environment (A12) | Frozen Probe $(\rho, H)$ | Frozen Math Eq. 7 $\hat U(C_{\text{actual}})$ [Full-$C$ Rank] | Frozen $S_{\mathrm{MM}}(\rho_0{=}2)$ (Rank) | Checkpoint (`%` of $C$, Eval Host) | Held-Out Strict Pass@1 (`2,160` cells, `no DT`) | Paired $\Delta$ vs `gate_u0` [95% 100-group CI] (task $p$) | Eq. 7 Error (Matched-$C$) | Pass@16 Tasks (`/135`) | Mean Gen Tok |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| **`LH`** (`LH_s0_BUDGET`) | `(20.44, 0.222)` | `-6.31 pp` (`#4`, full `-6.31`) | `0.2023` (**`#2`**) | `u66` (`100.2% C`, `sk3` B200 `fp16`) | **`59.81%`** (`1,292/2,160`) | **`+55.37 pp` `[+47.16, +63.40]`** (`p=0.0001`) | **`+61.68 pp`** | **`96 / 135`** | `1,167.5` |
| *(`LH` mid-run `u40`)* | `(20.44, 0.222)` | `-5.66 pp` | `0.2023` | `u40` (`77.4% C`, `m2` A4000 `fp16`) | `51.57%` (`1,114/2,160`) | `+47.13 pp [+39.65, +54.27]` (`p=0.0001`) | `+52.79 pp` | `97 / 135` | `1,544.0` |
| **`HH`** (`HH_s1_u40`) | `(55.91, 0.401)` | `-4.83 pp` (`#5`, full `-7.51`) | `0.3872` (**`#1`**) | `u40` (`40.7% C`, `m2` A4000 `fp16`) | **`46.94%`** (`1,014/2,160`) | **`+42.50 pp` `[+35.26, +49.85]`** (`p=0.0001`) | **`+47.33 pp`** | **`96 / 135`** | `1,124.7` |
| *(`HH` 2nd seed `s0_u24`)* | `(55.91, 0.401)` | `-5.17 pp` | `0.3872` | `u24` (`45.9% C`, `m2` A4000 `fp16`) | **`13.80%`** (`298/2,160`) | **`+9.35 pp` `[+5.11, +14.06]`** (`p=0.0001`) | `+14.52 pp` | `40 / 135` | `2,099.6` |
| **`UNI`** (`UNI_s0_BUDGET`) | `(9.99, 0.135)` | `-4.74 pp` (`#3`, full `-4.71`) | `0.1126` (**`#3`**) | `u32` (`101.2% C`, `sk3` B200 `fp16`) | **`5.65%`** (`122/2,160`) | **`+1.20 pp` `[-0.45, +2.94]`** (`p=0.198`) | `+5.94 pp` | `24 / 135` | `3,859.2` |
| **`LL`** (`LL_s0_BUDGET`) | `(0.18, 0.006)` | `+10.94 pp` (`#1`, full `+10.70`) | `0.0005` (**`#5`**) | `u18` (`104.9% C`, `sk3` B200 `fp16`) | **`3.10%`** (`67/2,160`) | **`-1.34 pp` `[-2.80, -0.04]`** (`p=0.072`) | **`-12.28 pp`** | `20 / 135` | `6,208.9` |
| **`HL`** (`HL_s0_BUDGET`) | `(0.74, 0.016)` | `+4.64 pp` (`#2`, full `+4.60`) | `0.0043` (**`#4`**) | `u19` (`101.6% C`, `sk3` B200 `fp16`) | **`1.11%`** (`24/2,160`) | **`-3.33 pp` `[-5.42, -1.46]`** (`p=0.0007`) | **`-7.97 pp`** | `16 / 135` | `5,736.1` |

*Complete 5-cell matched-`~C/2` (`40.7%–50.0% C`) readouts (`2,160` cells each = `10,800` cells, `0` unscored, `no DT`):*
- **`HH_s1_u40` (`40.7% C`, `m2` RTX A4000 `fp16`):** **`1,014 / 2,160 = 46.94%`** (`+42.50 pp [+35.26, +49.85]`, `p=0.0001`, `96/135` tasks).
- **`LH_s0_HALF_u16` (`50.0% C`, `m2` RTX A4000 `fp16`):** **`392 / 2,160 = 18.15%`** (`+13.70 pp [+9.28, +18.43]`, `p=0.0001`, `57/135` tasks, `100% >=3` thm, mean `4.66` thm/strict).
- **`UNI_s0_HALF` (`50.0% C`, `sk3` B200 `fp16`):** `115 / 2,160 = 5.32%` (`+0.88 pp [-0.40, +2.21]`, `p=0.221`, `29/135` tasks).
- **`LL_s0_HALF` (`50.0% C`, `sk3` B200 `fp16`):** `60 / 2,160 = 2.78%` (`-1.67 pp [-3.26, -0.19]`, `p=0.044`, `16/135` tasks).
- **`HL_s0_HALF` (`50.0% C`, `sk3` B200 `fp16`):** `22 / 2,160 = 1.02%` (`-3.43 pp [-5.51, -1.55]`, `p=0.0004`, `12/135` tasks).
- **Matched-`~C/2` 5-cell verdict:** Ordering becomes **`HH (46.94%) > LH (18.15%) > UNI (5.32%) > LL (2.78%) > HL (1.02%)`** — **`HH - LH = +28.80 pp [+22.81, +34.95]` (`p=0.0001`)** even at lower budget (`40.7%` vs `50.0% C`), **L1 spread `HH - HL = +45.93 pp [+37.82, +54.00]` (`p=0.0001`)**, **Frozen Math Eq. 7 = `1 / 10` (`10.0%`, $\tau = -0.80$, $\rho_s = -0.90$, $r = -0.6737$)** (90% inverted!) vs. **Prospectively Frozen $S_{\mathrm{MM}}(\rho_0{=}2)$ = `9 / 10` (`90.0%`, $\tau = +0.80$, $\rho_s = +0.90$, $r = +0.9697$)** (`H_only` `9/10`, $r=+0.9599$; `rho_only` `9/10`, $r=+0.9942$).

*Checkpoint-budget, same-hardware B200 elimination of host confound, & token-budget update-compression note:* **Four of five environments (`LH_s0_BUDGET`, `UNI_s0_BUDGET`, `HL_s0_BUDGET`, `LL_s0_BUDGET`) are now final `100% C` checkpoints evaluated on the exact same `skampere3` NVIDIA B200 (`fp16`, seed 91, `2,160/2,160` cells, `0` unscored)** — eliminating hardware-host confounding completely on the headline **`+58.70 pp` (`LH` `59.81%` vs. `HL` `1.11%`)** spread! Only `HH_s1_u40` (`40.7% C`) and mid-run `LH_s0_u40` / `LH_s0_HALF_u16` were evaluated on `mercury2` (RTX A4000) under the identical frozen `fp16` seed-91 vLLM sampler. **Same-checkpoint B200 vs. RTX A4000 parity (`12-25-2026`):** `LH_s0_HALF` (`ckpt_u016`) scored **`17.73%`** (`359/2,025`, `56/135` pass@16; `135` unscored on `s11` `rc=1`) on B200 vs. **`18.15%`** (`392/2,160`, `57/135`) on RTX A4000 (**`0.42 pp`** difference). **Token-budget update-compression mechanism & `UNI_s0` vs. Exp 25 Arm A diagnosis:** Under a fixed `18.39M` generated-token budget, failed rollouts hit the `12,288`-token cap and burn budget rapidly: `LL_s0` ran `18` updates (`1,071k` tok/up, `1` active group total; Wave-1 `LL_s1` replicated `0` active groups across `u1–u12`), `HL_s0` ran `19` updates (`984k` tok/up, `8` active groups), and `UNI_s0` ran `32` updates (`582k` tok/up, `98` active groups, `784` trained seqs; flat `3.06/16` active groups in `u1–16` and `u17–32`), whereas `LH_s0` (`66` updates at `18.42M` tok, `279k` tok/up, `488` active groups, `3,904` trained seqs; trajectory `u0: 4.44% -> u16: 18.15% -> u40: 51.57% -> u66: 59.81%`) and `HH_s1` (`44` updates at `7.94M` tok, `181k` tok/up, `308` active groups) triggered early length compression (`575k -> 163k` tok/up in `LH_s0`). Note that `UNI_s0` (`5.65%` at `u32`, `104` train prompts, single seed) remains a `5.2×` lower single-seed readout than Exp 25 Arm A's 3-seed `u32` mean (`29.20%`: `17.69%, 23.98%, 45.93%` on `539` train prompts, rising to `50.89%` at `u48`), which multi-wave `UNI_s1`/`UNI_s2` runs will separate from seed variance vs. `104`-prompt pool size.

---

## 2. Primary L1 and L3 Statistical Verdicts (Wave-0 5-Cell Readout — `INCONCLUSIVE (PARTIAL)` under Multi-Wave Protocol; `100`-`group_id` Task-Cluster Bootstrap)

- **L1 (Existence — Wave-0 Exploratory Spread: `+58.70 pp` on Identical B200 Hardware at `100% C`!):**
  - Maximum minus minimum held-out validation strict pass@1 (`LH_s0_BUDGET` vs `HL_s0_BUDGET`, both `100% C` on `skampere3` B200): **`+58.70 pp`, 95% CI `[+49.91, +67.33]`, exact 100-`group_id` sign-flip permutation `p = 0.0001`** (task-level holding single checkpoints fixed; formal multi-wave seed-level status remains `INCONCLUSIVE (PARTIAL)` under `PROTOCOL.md §5` until `>= 2` waves complete at `C`).
  - High-signal cells beat every other cell with `p = 0.0001`:
    - `LH - LL` (both `100% C` B200): **`+56.71 pp [+48.28, +65.01]`** (`p = 0.0001`)
    - `LH - UNI` (both `100% C` B200): **`+54.17 pp [+46.14, +62.09]`** (`p = 0.0001`)
    - `HH - HL`: **`+45.83 pp [+37.78, +53.91]`** (`p = 0.0001`)
    - `HH - LL`: **`+43.84 pp [+36.32, +51.51]`** (`p = 0.0001`)
    - `HH - UNI`: **`+41.30 pp [+34.06, +48.54]`** (`p = 0.0001`)
  - Uniform also significantly beats both starved cells at `100% C`:
    - `UNI - HL`: **`+4.54 pp [+2.64, +6.62]`** (`p = 0.0001`)
    - `UNI - LL`: **`+2.55 pp [+1.14, +4.09]`** (`p = 0.0014`)
  - Within-tier contrasts: `HH_s1_u40 - LH_s0_BUDGET = -12.87 pp [-18.05, -8.11]` (`p = 0.0001`, unequal budget `40.7%` vs `100.2% C`; at matched `~C/2`, `HH_s1_u40 - LH_s0_HALF_u16 = +28.80 pp [+22.81, +34.95], p = 0.0001`); `HL_s0_BUDGET - LL_s0_BUDGET = -1.99 pp [-3.53, -0.66]` (`p = 0.010`, both regressed below gate).

- **L3 (Math-to-Lean Coefficient Transfer — Wave-0 Exploratory; `INCONCLUSIVE (PARTIAL)` under Multi-Wave Protocol):**
  - Observed 5-cell ordering: **`LH (59.81%) > HH (46.94%) > UNI (5.65%) > LL (3.10%) > HL (1.11%)`** (latest; 4/5 at `100% C` on B200) and **`HH (46.94%) > LH (18.15%) > UNI (5.32%) > LL (2.78%) > HL (1.02%)`** (matched `~C/2`).
  - **Frozen Math Eq. 7:** Matched-budget $\hat U(C_{\text{actual}})$ achieves **`1 / 10` pairs (`10.0%`, $\tau = -0.80$, $\rho_s = -0.90$, $r = -0.697$ latest / $-0.644$ `~C/2`)** (full-$C$ formula: `2 / 10`, $\tau = -0.60$ latest; `1 / 10`, $\tau = -0.80$ `~C/2`) — **inverted across 8–9 of 10 pairs**.
  - **Frozen $S_{\mathrm{MM}}(\rho, H; \rho_0{=}2)$ (`sha256: 6db04ab2`, frozen after `LL_s0` was observed; 4 remaining envs `HH, LH, UNI, HL` strictly prospective):** Across all 5 envs, **`8 / 10` (`80.0%`, $\tau = +0.60, r = +0.805$)** latest and **`9 / 10` (`90.0%`, $\tau = +0.80, r = +0.970$)** at matched `~C/2`; across the **4 strictly prospective unseen envs (`6` pairs, excluding `LL`)**, **`5 / 6` (`83.3%`, $\tau = +0.667, r = +0.761$)** latest and **`6 / 6` (`100.0%`, $\tau = +1.00, r = +0.977$)** at matched `~C/2`.
  - **Collinearity & binary-reward bound honesty note:** Under A12's sparse Lean probe pool, $\rho$ and $H$ are monotonically co-ordered (`HH > LH > UNI > HL > LL`), so `H_only` (`8/10` latest, `9/10` `~C/2`) and `rho_only` (`8/10`, `9/10`) tie `S_MM` identically on rank accuracy. Moreover, for bounded-length binary rewards ($G=8, L_{\max}=12{,}288$), Cauchy--Schwarz implies $\rho \ge \frac{10^6}{(G-1)G L_{\max}} H = 1.453\,H$, so $\rho \to 0$ automatically forces $H \to 0$; empirically parameter-free `H_only` matches $S_{\mathrm{MM}}(\rho_0{=}2)$ across Math 14B, RG, and A12 Lean, while $S_{\mathrm{MM}}$'s $\rho/(\rho+2)$ factor only separates under unbounded lengths or small continuous rewards (and sits below Math 14B's exact $\rho_0^* = 2.487$ crossover).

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
