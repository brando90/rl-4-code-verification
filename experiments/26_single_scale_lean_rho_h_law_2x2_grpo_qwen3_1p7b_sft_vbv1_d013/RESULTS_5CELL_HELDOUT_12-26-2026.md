# Experiment 26 Multi-Wave (`100% C` B200) Five-Cell Held-Out Validation Results (`12-26-2026`, Post-Probe Amended A12)

- **Date:** 12-26-2026
- **Benchmark:** `veribench@1.3` (D-013 `135` validation tasks across `100` problem-family `group_id`s × `16` samples = `2,160` Lean `4.22.0` cells per checkpoint, **`0` unscored**, `no DT`; `222`-task test split strictly sealed; `$0.00` paid API spend).
- **Amendment label:** **post-probe amended (A12)** (`n_cell = 104` train prompts per environment, fixed token budget $C = 18{,}391{,}040$ generated tokens).
- **Hardware uniformity:** **ALL `9` completed `100% C` BUDGET runs across Waves 0–1 (`19,440` primary validation cells) were trained AND evaluated on the EXACT SAME `skampere3` NVIDIA B200 host (`fp16`, seed 91, `0` unscored)** — completely eliminating cross-GPU hardware confounding!
- **Pre-registered status (`PROTOCOL.md §5`):** **`INCONCLUSIVE (PARTIAL)`** (`9 / 10` runs toward `2` complete `100% C` waves: `LH: 2`, `UNI: 2`, `HL: 2`, `LL: 2`, `HH: 1` because `HH_s0` halted cleanly at `u26` on the `1%` `fp16` mismatch gate; Wave 2 `LL_s2` and `LH_s2` are actively training at `u8` on `skampere3`, with `HH_s2` queued next to complete 2 full waves and unlock the formal seed-level permutation test). All paired `100`-`group_id` CIs and `p = 0.0001` values below are task-cluster permutations across the available seeds; seed SDs are reported directly on all 4 replicated environments.
- **Machine-readable receipts:**
  - [scripts/analyze_e26_5cell.py](scripts/analyze_e26_5cell.py) → [results/e26_5cell_analysis_12-26-2026.json](results/e26_5cell_analysis_12-26-2026.json)
  - [results/e26_m2_hidden_behavioral_merged_12-26-2026.json](results/e26_m2_hidden_behavioral_merged_12-26-2026.json)

---

## 1. Complete 5-Environment Identical-B200 `100% C` Matrix (`9` Full-Budget Runs, `19,440` Val Cells, `0` Unscored)

Pre-RL baseline (`gate_u0`, `step_658`, `135 × 8` seed 91): **`48 / 1,080 = 4.44%`** strict pass@1 (`19 / 135` pass@8 tasks).

| Env (A12) | Probe $(\rho, H)$ | Eq. 7 Full-$C$ $\hat U$ (Rk) | Frozen $S_{\mathrm{MM}}$ (Rk) | Completed `100% C` B200 Seeds (`u`, `%C`, strict) | **Pooled Mean Pass@1 (Seed SD)** | Pooled $\Delta$ vs `gate_u0` [95% 100-grp CI] (`p`) | Wave-1 `50% C` HALF (`s1`, B200) |
|---|---:|---:|---:|---|---:|---:|---:|
| **`HH`** | `(55.91, 0.401)` | `-7.51 pp` (`#5`) | `0.3872` (`#1`) | `s1`: `u140`, `100.1%`, **`60.28%`** (`100/135`, `max_gate 0.1150%`) *(s0 gate-halted u26)* | **`60.28%`** (`n=1`) | **`+55.83 pp` `[+47.45, +63.92]`** (`p=0.0001`) | **`50.09%`** (`97/135`) |
| **`LH`** | `(20.44, 0.222)` | `-6.31 pp` (`#4`) | `0.2023` (`#2`) | `s0`: `u66`, `100.2%`, **`59.81%`** (`96/135`, `0.0951%`); `s1`: `u107`, `100.3%`, **`58.80%`** (`95/135`, `0.1179%`) | **`59.31%`** (**SD `0.72 pp`**, `n=2`) | **`+54.86 pp` `[+46.99, +62.55]`** (`p=0.0001`) | **`44.86%`** (`87/135`) |
| **`UNI`** | `(9.99, 0.135)` | `-4.71 pp` (`#3`) | `0.1126` (`#3`) | `s0`: `u32`, `101.2%`, **`5.65%`** (`24/135`, `0.0974%`); `s1`: `u58`, `100.6%`, **`63.66%`** (`103/135`, `0.1630%`) | **`34.65%`** (**SD `41.02 pp`**, `n=2`, **bistable**) | **`+30.21 pp` `[+26.18, +34.21]`** (`p=0.0001`) | `11.44%` (`46/135`) |
| **`HL`** | `(0.74, 0.016)` | `+4.60 pp` (`#2`) | `0.0043` (`#4`) | `s0`: `u19`, `101.6%`, **`1.11%`** (`16/135`, `0.0686%`); `s1`: `u26`, `101.6%`, **`7.27%`** (`34/135`, `0.0884%`) | **`4.19%`** (SD `4.35 pp`, `n=2`) | `-0.25 pp [-1.77, +1.15]` (`p=0.764` NS) | `6.30%` (`29/135`) |
| **`LL`** | `(0.18, 0.006)` | `+10.70 pp` (`#1`) | `0.0005` (`#5`) | `s0`: `u18`, `104.9%`, **`3.10%`** (`20/135`, `0.0686%`); `s1`: `u19`, `102.5%`, **`4.40%`** (`21/135`, `0.0733%`) | **`3.75%`** (**SD `0.92 pp`**, `n=2`) | `-0.69 pp [-1.98, +0.56]` (`p=0.311` NS) | `4.77%` (`23/135`) |

---

## 2. Headline L1, L3, and Mechanistic Findings (`12-26-2026`)

1. **Perfect `10/10` ($\tau = +1.00$) Rank Agreement for $S_{\mathrm{MM}}$ / $H$ vs. Complete `0/10` ($\tau = -1.00$) Inversion for Frozen Math Eq. 7:**
   - **Pooled `100% C` B200 5-cell ordering (`9` runs):** **`HH (60.28%) > LH (59.31%) > UNI (34.65%) > HL (4.19%) > LL (3.75%)`** (computed from exact integer counts: `HH` `1,302/2,160`, `LH` `2,562/4,320`, `UNI` `1,497/4,320`, `HL` `181/4,320`, `LL` `162/4,320`).
   - **L1 Pooled Spread (`HH - LL`, identical B200 `100% C`):** **`+56.53 pp [+48.18, +64.73]` (`p = 0.0001`, task-cluster CI excluding seed variance, `HH` `n=1`)**; 2-seed `LH - LL = +55.56 pp [+47.57, +63.35]` (`59.31%` vs `3.75%`, both `< 1 pp` seed SD!).
   - **L3 Frozen Math Eq. 7 (full-$C$):** **`0 / 10` (`0.0%`, $\tau = -1.00$, $\rho_s = -1.00$, $r = -0.9311$)** — **complete 100% inversion**!
   - **L3 Frozen $S_{\mathrm{MM}}(\rho_0{=}2)$ & parameter-free `H_only`:** **`10 / 10` (`100.0%`, $\tau = +1.00$, $\rho_s = +1.00$, $r = +0.9078$ / $+0.9197$)** across all 5 environments, AND **`6 / 6` (`100.0%`, $\tau = +1.00$, $r = +0.8779$)** across the 4 strictly prospective unseen environments (`HH, LH, UNI, HL`, excluding retrospective `LL`).
   - **Wave-1 `50% C` HALF (all 5 `s1` seeds on identical B200):** **`HH (50.09%) > LH (44.86%) > UNI (11.44%) > HL (6.30%) > LL (4.77%)`** — ALSO **`10 / 10` ($\tau = +1.00$)** for $S_{\mathrm{MM}}$ / $H$ vs. **`0 / 10` ($\tau = -1.00$)** for Eq. 7!
2. **Resolution of the `UNI_s0` Discrepancy — Bistability & Compound Token-to-Update Amplification (Deduplicated `log.jsonl` Telemetry):**
   - `UNI` (`20/104 = 19.2%` mixed, $H = 0.135$) sits directly on a **fixed-token-budget bistability cliff**: `UNI_s0` spent `563.1k` tok/up, exhausting `18.39M` tokens in **`32` updates (`768` trained seqs)** at **`5.65%`**, whereas `UNI_s1` triggered length compression (`316.2k` tok/up) and reached **`58` updates (`2,240` trained seqs)** at **`63.66%`** (`103/135` pass@16; 2-seed mean `34.65%`, SD **`41.02 pp`**!).
   - By contrast, high-$H$ environments (`HH_s1`: **`140`u, `4,640` trained seqs, `130.8k` tok/up** → `60.28%`; `LH_s0`/`LH_s1`: **`66–107`u, `3,880–5,064` trained seqs, `171.2k–277.3k` tok/up** → `59.81%`, `58.80%`, SD **`0.72 pp`**!) **multiply effective optimizer updates `2.5×–7.8×` (`3.7×–7.8×` vs. `LL`) and trained sequences `40×–633×` inside the exact same `18.39M` token budget**, eliminating takeoff variance, while Eq. 7's `#1/#2` picks (`LL` **`18–19`u / `8–16` trained seqs**; `HL` **`19–26`u / `64–96` trained seqs**) starve in **4 / 4 runs** (`1.11%–7.27%`)!
   - **B200 `fp16` mismatch gate across all 9 completed runs:** Every update across all 9 completed runs (`485` unique updates total) passed the `<= 1%` gate with **`max_gate_share <= 0.1630%`** (`UNI_s1` `0.1630%`; remaining 8 runs `0.0686%–0.1179%`; `HH_s0` halted cleanly at `u26` on `1.0743%`/`1.084%` before stepping).
3. **Multi-Seed Hidden Behavioral Verification (`LH_s0_BUDGET` & `LH_s1_BUDGET`, `0` Failures):**
   - `LH_s0_BUDGET` (`59.81%` strict): `1,292` strict files (`3,876` theorems, `0` trivial `: True`), **`1,675 / 1,675` (`100.0%`, `0` fail)** unseen gold behavioral tests pass (**`50.74%`** end-to-end hidden pass, `14.4×` over `gate_u0` `3.52%`)!
   - `LH_s1_BUDGET` (`58.80%` strict): `1,270` strict files (`3,939` theorems, `0` trivial `: True`, `100.0%` quantified/bound), **`1,760 / 1,760` (`100.0%`, `0` fail)** unseen gold behavioral tests pass (**`55.93%`** end-to-end hidden pass, `15.9×` over `gate_u0` `3.52%`)!
   - `LL_s1_BUDGET` (`4.40%` strict): `95` strict files (`574` theorems, `0` trivial `: True`), **`170 / 170` (`100.0%`, `0` fail)** unseen gold behavioral tests pass (`4.07%` e2e hidden pass).
