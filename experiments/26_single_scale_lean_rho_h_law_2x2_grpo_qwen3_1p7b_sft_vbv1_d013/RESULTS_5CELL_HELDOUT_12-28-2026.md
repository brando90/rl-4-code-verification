# Experiment 26 Complete 14-Run (`100% C` B200) Five-Cell Held-Out Validation Results (`12-28-2026`, Post-Probe Amended A12 & Amendment A16)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/RESULTS_5CELL_HELDOUT_12-28-2026.md>

**TLDR:** All `14/14` completed identical-B200 `100% C` Exp 26 runs (`30,240` validation cells, `0` unscored, `no DT`, `veribench@1.3`, test split sealed) yield **`+57.19 pp`** L1 spread (`LH 60.79% > HH 47.55% > UNI 43.81% > LL 3.83% > HL 3.60%`, all-14 ANOVA `F(4,9)=7.220, p=0.0069, perm p_F=0.0119, p_range=0.1682`; A16 2-wave `4×2` perm `p=20/105=0.1905` formally `INCONCLUSIVE (PARTIAL)`), `L3 FAIL` for Eq. 7 (`2/10, τ=-0.60, r=-0.9345`; `3/10` on 2-wave) vs. `8/10` (`5/6` prospective; `7/10` on 2-wave) for $H$/$S_{\mathrm{MM}}$, and **`29,694 / 29,699 (99.983%, 5 fails)`** unique unseen hidden behavioral tests passing across **`28` conditions** (`76,936` post-RL theorems across `27` checkpoints, `0` trivial `: True`).

- **Date:** 12-28-2026
- **Benchmark:** `veribench@1.3` (D-013 `135` validation tasks across `100` problem-family `group_id`s × `16` samples = `2,160` Lean `4.22.0` cells per checkpoint, **`0` unscored**, `no DT`; `222`-task test split strictly sealed; `$0.00` paid API spend).
- **Amendment labels:** **post-probe amended (A12)** (`n_cell = 104` train prompts per environment, fixed token budget $C = 18{,}391{,}040$ generated tokens) and **Amendment A16** (`HH_s0` aborted cleanly at `u26` on the inherited `1%` `fp16` log-probability mismatch gate; QA consensus: preserve gate, finish without `HH_s0`, report pre-registered 2-wave `seeds 1 & 2` verdict labeled `INCONCLUSIVE (PARTIAL)`, report `HH_s0_u24` descriptively, and report `[0%, 100%]` sensitivity bounds).
- **Hardware uniformity:** **ALL `14` completed `100% C` BUDGET runs across Waves 0–2 (`30,240` primary validation cells) were trained AND evaluated on the EXACT SAME `skampere3` NVIDIA B200 host (`fp16`, seed 91, `0` unscored)** (`UNI_s2` completed `u65` on `12-27-2026 11:31 PST` at `18,406,325` generated tokens with `max_gate_share = 0.1512%` and scored `1,342/2,160 = 62.13%` at `13:53 PST`, `151/2,160 = 6.99%` at `HALF`; across all `14` completed B200 runs, **`771/771` unique updates held `max_gate_share <= 0.1630%`**).
- **Machine-readable receipts:**
  - [scripts/analyze_e26_5cell.py](scripts/analyze_e26_5cell.py) → [results/e26_5cell_analysis_12-28-2026.json](results/e26_5cell_analysis_12-28-2026.json)
  - [analysis/out/results_e26.json](analysis/out/results_e26.json) (official 2-wave mega-QA finalized JSON)
  - [results/e26_m2_hidden_behavioral_merged_12-28-2026.json](results/e26_m2_hidden_behavioral_merged_12-28-2026.json)

---

## 1. Complete 5-Environment Identical-B200 `100% C` Matrix (`14` Full-Budget Runs, `30,240` Val Cells, `0` Unscored)

Pre-RL baseline (`gate_u0`, `step_658`, `135 × 8` seed 91): **`48 / 1,080 = 4.44%`** strict pass@1 (`19 / 135` pass@8 tasks).

| Env (A12) | Probe $(\rho, H)$ | Eq. 7 Full-$C$ $\hat U$ (Rk) | Frozen $S_{\mathrm{MM}}$ (Rk) | Completed `100% C` B200 Seeds (`u`, strict, `pass@16`) | **All-14 Mean Pass@1 (Seed SD)** | Pooled $\Delta$ vs `gate_u0` [95% 100-grp CI] (`p`) | All-14 `50% C` HALF Mean | Full-$C$ Hidden E2E Mean (Seeds) |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| **`LH`** | `(20.44, 0.222)` | `-6.31 pp` (`#4`) | `0.2023` (`#2`) | `s0`: `66u`, **`59.81%`** (`96/135`); `s1`: `107u`, **`58.80%`** (`95/135`); `s2`: `123u`, **`63.75%`** (`99/135`) | **`60.79%`** (**SD `2.62 pp`**, `n=3`) | **`+56.34 pp` `[+48.63, +63.89]`** (`p=0.0001`) | **`37.31%`*** (`n=3`, bounds `[36.94%, 39.03%]`) | **`54.57%`** (`50.74, 55.93, 57.04%`) |
| **`HH`** | `(55.91, 0.401)` | `-7.51 pp` (`#5`) | `0.3872` (`#1`) | `s1`: `140u`, **`60.28%`** (`100/135`); `s2`: `60u`, **`34.81%`** (`79/135`) *(s0 gate-halted u26 per A16)* | **`47.55%`** (SD `18.01 pp`, `n=2`) | **`+43.10 pp` `[+36.44, +49.78]`** (`p=0.0001`) | **`34.86%`** (`n=2`) | **`38.70%`** (`44.81, 32.59%`) |
| **`UNI`** | `(9.99, 0.135)` | `-4.71 pp` (`#3`) | `0.1126` (`#3`) | `s0`: `32u`, **`5.65%`** (`24/135`); `s1`: `58u`, **`63.66%`** (`103/135`); `s2`: `65u`, **`62.13%`** (`105/135`) | **`43.81%`** (SD `33.06 pp`, `n=3`, **bistable**) | **`+39.37 pp` `[+34.42, +44.22]`** (`p=0.0001`) | `7.92%` (`n=3`) | **`39.26%`** (`6.30, 57.78, 53.70%`) |
| **`LL`** | `(0.18, 0.006)` | `+10.70 pp` (`#1`) | `0.0005` (`#5`) | `s0`: `18u`, **`3.10%`** (`20/135`); `s1`: `19u`, **`4.40%`** (`21/135`); `s2`: `19u`, **`3.98%`** (`20/135`) | **`3.83%`** (**SD `0.66 pp`**, `n=3`) | `-0.62 pp [-1.75, +0.45]` (`p=0.299` NS) | `4.07%` (`n=3`) | **`2.84%`** (`1.85, 4.07, 2.59%`) |
| **`HL`** | `(0.74, 0.016)` | `+4.60 pp` (`#2`) | `0.0043` (`#4`) | `s0`: `19u`, **`1.11%`** (`16/135`); `s1`: `26u`, **`7.27%`** (`34/135`); `s2`: `19u`, **`2.41%`** (`19/135`) | **`3.60%`** (SD `3.25 pp`, `n=3`) | `-0.85 pp [-2.23, +0.38]` (`p=0.226` NS) | `4.01%` (`n=3`) | **`3.09%`** (`0.37, 6.30, 2.59%`) |

*Exact integer counts:* `LH` `3,939/6,480 = 60.79%`, `HH` `2,054/4,320 = 47.55%`, `UNI` `2,839/6,480 = 43.81%`, `LL` `248/6,480 = 3.83%`, `HL` `233/6,480 = 3.60%` (`0` unscored across all `14` `100% C` runs [`30,240/30,240`] and `13/14` `HALF` runs). *`*` Note on `LH_s0_HALF`:* sample index `11` (`135` cells) was unscored (`359/2,025 = 17.73%` over scored cells -> 3-seed mean `37.31%`, full-manifest `[0, 135]` bounds `[36.94%, 39.03%]`, preserving `LH > HH > UNI > LL > HL`). Descriptive aborted checkpoint `HH_s0_u24` (`6.0011M` tokens = `32.6% C`): `298/2,160 = 13.80%` (`+9.35 pp [+5.11, +14.06]`, `40/135` pass@16).

---

## 2. Headline Statistical, A16 Confirmatory, and Hidden-Audit Findings (`12-28-2026`)

1. **All-14 Identical-B200 L1 Spread & Run-Level Significance (`p < 0.01`):**
   - **Pooled L1 spread (`LH - HL`, both `n=3` seeds):** **`+57.19 pp [+49.28, +64.82]` (`p = 0.0001`, task-cluster CI)**; `LH - LL = +56.96 pp` (`60.79%` vs `3.83%`).
   - **Run-level one-way ANOVA across all 14 runs ($df=(4,9)$):** **`F = 7.220`, parametric `p = 0.0069`, exact run-level permutation `p_F = 0.0119`** (`50,000` permutations; range-stat perm `p = 0.1682` due to `UNI` `33.06 pp` SD).
   - **Amendment A16 Pre-Registered 2-Wave (`seeds 1 & 2`, `10/10` runs complete) Confirmatory Verdict:** Official mega-QA verdict (`RESULTS.md`, `results_e26.json`): **`INCONCLUSIVE (PARTIAL)`** for L1 (`4×2` spread `57.08 pp [49.15, 66.59]`, exact `4×2` range permutation `p = 20/105 = 0.1905` [floor `3/105 = 0.0286`]; 10-run 2-wave ANOVA `F(4,5) = 24.878, p = 0.0017, perm p_F = 0.0188, p_range = 0.1813`) and **`FAIL`** for L3 (Eq. 7 `3/10 = 0.30, τ = -0.40, r = -0.9144` at `C` and `1/10` at `C/2`, top-1 regret `58.70 pp` vs. random `26.75 pp` vs. highest-$H$/$S_{\mathrm{MM}}$ `15.35 pp`; $H$/$S_{\mathrm{MM}}$ `7/10`, `3/6 = 50%` prospective on seeds 1–2 where `UNI` `62.89%` [`2,717/4,320`] edges `LH` `61.27%`).
   - **`HH_s0` `[0%, 100%]` Sensitivity Bounds (All 15 Runs):**
     - `0%` (`HH` 3s `31.70%`): L1 `57.19 pp`, ANOVA **`p = 0.0221`** (`perm p_F = 0.0302`), Eq. 7 `3/10` vs. $H$/$S_{\mathrm{MM}}$ `7/10`.
     - `u24` (`13.80%`, `HH` 3s `36.30%`): L1 `57.19 pp`, ANOVA **`p = 0.0111`** (`perm p_F = 0.0172`), Eq. 7 `3/10` vs. $H$/$S_{\mathrm{MM}}$ `7/10`.
     - `100%` (`HH` 3s `65.03%`): L1 `61.44 pp`, ANOVA **`p = 0.0091`** (`perm p_F = 0.0176`), Eq. 7 `1/10` vs. $H$/$S_{\mathrm{MM}}$ `9/10`.
2. **All-14 L3 Ranking (`LH > HH > UNI > LL > HL` at both `100% C` and `50% C`):**
   - Frozen Math Eq. 7: **`2 / 10` (`20.0%`, $\tau = -0.60$, $\rho_s = -0.80$, $r = -0.9345$)** — severe inversion (`L3 FAIL`).
   - Unfitted $H$ and $S_{\mathrm{MM}}(\rho_0{=}2)$: **`8 / 10` (`80.0%`, $\tau = +0.60$, $\rho_s = +0.80$, $r = +0.7881$ / $+0.7675$)** across all 5 environments and **`5 / 6` (`83.3%`, $\tau = +0.6667$)** prospectively (identical `8/10` vs. `2/10` at matched `50% C` HALF).
3. **Complete Full-Suite Hidden Behavioral & Theorem-Substance Audit (`16` Exp 26 Checkpoints; Grand Deduplicated `29,694 / 29,699` Across `28` Conditions & `76,936` Theorems Across `27` Post-RL Checkpoints):**
   - `UNI_s2_BUDGET` (`1,342/2,160 = 62.13%` strict, `105/135` pass@16): **`1,740 / 1,744` (`99.77%`, `4` part-app fails; `145/145` full-app pass, `0` full-app fails)** unseen hidden behavioral tests pass, **`53.70%`** (`145/270`) end-to-end hidden pass, and `1,348` audited theorems (`0` trivial `: True`, **`92.88%`** target-def ref, `100.0%` quantified).
   - Across all `14` full-budget Exp 26 runs: **`12,309 / 12,314` (`99.959%`, `5` fails: `1` on `HH_s1_BUDGET` + `4` part-app on `UNI_s2_BUDGET`)** hidden tests pass, giving hidden e2e means `LH 54.57% > UNI 39.26% > HH 38.70% > HL 3.09% > LL 2.84%` (**`+51.73 pp`**, **`19.2×`** spread).
   - Across all `16` audited Exp 26 checkpoints (`14` full-budget + `HH_s1_u40` + `LH_s0_u40`): **`14,976 / 14,981` (`99.967%`, `5` fails)** hidden tests across `30,410` theorems (`0` trivial `: True`).
   - **Grand deduplicated repository totals (`Exp30 9,483 [9] + Exp26 14,981 [16] - LL_s0 overlap 76 [1] + Exp29C/38 5,311 [4]`):** **`29,694 / 29,699` (`99.983%`, `5` fails)** unique unseen hidden behavioral tests across **`28` unique conditions**, and **`76,936` kernel-proved post-RL theorems** (`36,026 + 30,410 + 10,500`) across **`27` post-RL checkpoints** with **`0` trivial `: True` hacks**.
