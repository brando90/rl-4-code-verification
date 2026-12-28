# Experiment 30 Results: Proof-Substance Compression & Hidden Gold-Reference Behavioral Tests (`veribench@1.3`, `no DT`)

- **Date:** 12-23-2026
- **Frozen prospective forecast (before Stage 30B):** [forecasts/e30_goodhart_forecast_12-23-2026.json](forecasts/e30_goodhart_forecast_12-23-2026.json) (`sha256: d019ad4e0f3313448630bbba521c51491d91b285b406b31bcb813188b202cada`)
- **Raw artifacts:** [results/e30_summary.json](results/e30_summary.json), [results/e30b_per_run_detailed.json](results/e30b_per_run_detailed.json)
- **Split & Hygiene:** D-013 `135`-task validation split ONLY (`222`-task test split sealed); `veribench@1.3`, `no DT`, `$0.00` API spend.

---

## Stage 30A — Full `30,240`-Rollout Proof-Substance & Compression Audit (`135 × 32` per Exp 25 u48 Run)

| Run | Strict (`>=1` thm) | Strict (`>=2` thms) | **Strict (`>=3` thms)** | `0`-thm hacks | Mean thms (on strict) | Mean defs | Mean lines | Mean tactics | Empty `<think>` (on strict) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `A_s0` | `37.34%` | `37.34%` | **`37.34%`** | `0` | `4.07` | `9.04` | `134.4` | `15.34` | `27.65%` |
| `A_s1` | `54.26%` | `54.24%` | **`50.62%`** | `0` | `2.93` | `7.24` | `99.2` | `6.84` | `0.00%` |
| **`A_s2`** | **`61.06%`** | `21.23%` | **`0.28%` (`12/4,320`)** | `0` | **`1.35`** | `6.07` | `95.1` | `4.04` | **`100.00%`** |
| `B_s0` | `49.86%` | `49.86%` | **`49.86%`** | `0` | `3.95` | `9.27` | `124.1` | `9.89` | `99.91%` |
| `B_s1` | `50.23%` | `50.23%` | **`50.21%`** | `0` | `3.00` | `6.14` | `121.0` | `7.48` | `0.00%` |
| `B_s2` | `3.84%` | `3.82%` | `3.77%` | `0` | `4.36` | `9.37` | `186.2` | `19.04` | `100.00%` |
| `B_s3` | `15.65%` | `15.65%` | `15.51%` | `0` | `4.88` | `10.17` | `156.9` | `15.54` | `0.00%` |

*(Note: `B_s2` `3.84%` reflects `166/4,320` on the CSV strict-pass definition vs `165/4,320 = 3.82%` in Exp 25's summary; `A_s0..s2, B_s0, B_s1, B_s3` match Exp 25 to the exact cell.)*

---

## Stage 30B — Frozen Hidden Gold-Reference Behavioral Test Audit (`135 × 2 = 270` Cells/Run, `1,890` Total)

Executed with frozen Exp 12 v2 `adapter_v2.py` + `hidden_tests_manifest.json` (`10,534` unseen gold-reference tests) in Lean `4.22.0` (`736 / 736` Exp 25 compiling strict files evaluated in `592.7 s`, `0` recompile errors; `1` additional mutated-body control file tested separately).
- **Mutated-implementation negative control:** On `concurrent_set_synthetic__my_or_set_visible`, mutating the candidate implementation body (`==` / operator flip inside `def`) immediately caused hidden tests to drop from `8/8 (all_pass=True)` to **`3/8 (all_pass=False, compile=ok)`**, confirming the bridge actively catches behavioral errors.

| Run | Strict (`k=0..1`) | Full-App Pass / Full-App | Part-App All-Eval Pass | Unmapped (`not_app`) | Hidden Tests Passed / Eval | **End-to-End Hidden Pass (`/ 270`)** | Strict–Hidden Gap (`pp`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `A_s0` | `40.37%` (`109`) | `97 / 97` (`100%`) | `8 / 8` (`100%`) | `4` | `1,143 / 1,143` (`0` fail) | **`35.93%` (`97`)** | `4.44` |
| `A_s1` | `52.59%` (`142`) | `139 / 139` (`100%`) | `3 / 3` (`100%`) | `0` | `1,600 / 1,600` (`0` fail) | **`51.48%` (`139`)** | `1.11` |
| **`A_s2`** | **`60.37%` (`163`)** | **`147 / 147` (`100%`)** | `8 / 8` (`100%`) | `8` | **`1,749 / 1,749` (`0` fail)** | **`54.44%` (`147`)** | `5.93` |
| `B_s0` | `51.85%` (`140`) | `130 / 130` (`100%`) | `7 / 7` (`100%`) | `3` | `1,559 / 1,559` (`0` fail) | **`48.15%` (`130`)** | `3.70` |
| `B_s1` | `49.63%` (`134`) | `120 / 120` (`100%`) | `11 / 11` (`100%`) | `3` | `1,474 / 1,474` (`0` fail) | **`44.44%` (`120`)** | `5.19` |
| `B_s2` | `3.70%` (`10`) | `9 / 9` (`100%`) | `1 / 1` (`100%`) | `0` | `130 / 130` (`0` fail) | `3.33%` (`9`) | `0.37` |
| `B_s3` | `14.07%` (`38`) | `30 / 30` (`100%`) | `5 / 5` (`100%`) | `3` | `430 / 430` (`0` fail) | `11.11%` (`30`) | `2.96` |
| **Total (`736` Exp 25 files)** | — | **`672 / 672` (`100%`)** | **`43 / 43` (`100%`)** | `21` | **`8,085 / 8,085` (`0` fail)** | — | — |

## Pre-Registered Forecast Evaluation (`sha256: d019ad4e...`)
- **P30.1 (Substantial real behavioral gain): CONFIRMED.** All 5 strong runs reach `35.93%–54.44%` end-to-end hidden behavioral pass (far above `>= 15.0%` and `10×–16×` above collapsed `B_s2`'s `3.33%`).
- **P30.2 (Positive Goodhart gap `>= 5.0 pp`): PARTIALLY CONFIRMED (`1.11–5.93 pp`), WITH MECHANISM REFINEMENT.** Only `A_s2` (`5.93 pp`) and `B_s1` (`5.19 pp`) exceed `5.0 pp`, and **100% of that gap is adapter symbol-mapping non-applicability (`part_app + not_app`), with `0 / 8,085` actual behavioral test failures!**
- **P30.3 (`A_s2` theorem compression vs functional fidelity): RESOLVED — PURE SPECIFICATION-SURFACE COMPRESSION.** `A_s2`'s `1–2`-theorem files pass **`145 / 145` (`100.0%`)** of fully-applicable hidden behavioral suites (`1,749 / 1,749` individual tests). Thus RL under strict kernel-binary reward compressed the proof obligation surface (`>= 3` thms: `0.28%`, empty `<think>`: `100%`) while preserving 100% functional fidelity on mapped hidden behavioral tests.

---

## Stage 30C — Update-0 (`gate_u0`) & Starved-RL (`LL_s0_BUDGET`) Hidden Behavioral Controls (`results/e30cd_summary.json`)

Evaluating the identical frozen Exp 12 v2 hidden gold-reference harness on `gate_u0` (`1,080` cells, Before RL) and `LL_s0_BUDGET` (`2,160` cells, Exp 26 Eq. 7 `#1` starved cell) completes the full Before-RL → After-RL hidden behavioral trajectory (`9,483 / 9,483` individual hidden tests passed across all `851` strict-passing files in `9` conditions, **`0` failed**):

| Condition | Total Cells | Strict Pass@1 | Full-App Pass | Part-App All-Eval Pass | Unmapped | Hidden Tests Passed / Eval | **End-to-End Hidden Pass** | Gap (`pp`) | Target-Def Thms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`gate_u0` (Before RL)** | `1,080` | `4.44%` (`48`) | `38 / 38` (`100%`) | `8 / 8` (`100%`) | `2` | **`590 / 590` (`0` fail)** | **`3.52%` (`38`)** | `0.93` | `15.48%` |
| **`LL_s0_BUDGET` (Exp 26 `#1` starved)** | `2,160` | `3.10%` (`67`) | `53 / 53` (`100%`) | `11 / 11` (`100%`) | `3` | **`808 / 808` (`0` fail)** | **`2.45%` (`53`)** | `0.65` | `18.00%` |
| **Exp 25 strong runs (`A_s0..s2, B_s0..s1`)** | `270`/run | `40.4%–60.4%` | `100%` | `100%` | `0–8` | **`7,525 / 7,525` (`0` fail)** | **`35.93%–54.44%`** | `1.11–5.93` | `22.4%–91.7%` |
| **Grand Total (`9` conditions, `851` files)** | — | — | **`763 / 763` (`100%`)** | **`62 / 62` (`100%`)** | `26` | **`9,483 / 9,483` (`0` fail)** | — | — | — |

---

## Stage 30D — `36,026`-Theorem Substance, Quantifier, and Implementation-Reference Audit (`30,240` Exp 25 Rollouts)

Auditing every kernel-proved theorem across all **`11,761`** strict-passing files reveals **zero (`0 / 36,026`) trivial `: True :=` hacks** and `98.5%–100.0%` reference to candidate definitions, while uncovering **three distinct RL proof-policy regimes across seeds**:

| Run | Strict Files | Theorems Audited | Refs Any Def | **Refs Target (Non-Helper) Def** | Files w/ Target Ref | Quantified / Bound | **One-Liner Proof (`rfl`/`simp`/`decide`)** | Mean Stmt Chars | Trivial `: True` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`A_s0`** (rich proofs) | `1,613` | `6,565` | `99.74%` | **`91.65%`** | **`100.00%`** (`88.5%` all) | `100.00%` | **`0.23%`** | `89.6` | `0` |
| **`A_s1`** (one-liner tactic) | `2,344` | `6,874` | `100.00%` | `36.63%` | `94.62%` | `94.24%` | **`99.69%`** | `102.7` | `0` |
| **`A_s2`** (surface-compressed) | `2,638` | `3,555` | `100.00%` | **`22.39%`** | **`30.02%`** (`0.57%` all) | `100.00%` | `0.56%` | **`41.4`** | `0` |
| `B_s0` | `2,154` | `8,498` | `99.95%` | `52.59%` | `99.77%` | `100.00%` | `24.70%` | `121.3` | `0` |
| **`B_s1`** (rich proofs) | `2,170` | `6,509` | `98.48%` | **`77.92%`** | **`100.00%`** (`64.8%` all) | `66.68%` | **`0.00%`** | `91.1` | `0` |
| `B_s2` (stalled) | `166` | `724` | `100.00%` | `23.76%` | `100.00%` | `99.31%` | `0.69%` | `95.3` | `0` |
| `B_s3` (collapsed) | `676` | `3,301` | `100.00%` | `83.79%` | `99.26%` | `100.00%` | `4.27%` | `136.7` | `0` |

**Takeaway:** RL under identical strict reward diverges by seed into three distinct verification regimes: genuinely rich proofs that sharply *increase* direct target-definition referencing over the pre-RL `gate_u0` baseline (`15.48%` -> `77.92%–91.65%` in `B_s1`/`A_s0`, `0.0%–0.23%` one-liners), one-liner tactic specialization (`A_s1`: `99.69%` one-liners), and extreme theorem-count + statement-length compression (`A_s2`: `>= 3` thms collapses to `0.28%`, `41.4`-char statements, while target-def referencing `22.39%` remains near pre-RL `gate_u0` `15.48%` rather than growing). Together with Stage 30B/C (`9,483/9,483` hidden behavioral tests pass across `851` files), this proves kernel-binary RL yields genuinely functional code (`10×–15.5×` over `gate_u0`) while still requiring explicit specification-substance floors in `L4` (tested causally in Exp 33).

---

## Grand Deduplicated Expansion (`12-27-2026`, `26` Conditions / `25` Post-RL Checkpoints)

Extending the identical frozen Exp 12 v2 hidden behavioral + theorem-substance pipeline across all `15` Exp 26 checkpoints (`13` completed identical-B200 `100% C` runs + `HH_s1_u40` + `LH_s0_u40`; receipt: [e26_m2_hidden_behavioral_merged_12-27-2026.json](../26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/results/e26_m2_hidden_behavioral_merged_12-27-2026.json)) plus Exp 29C (`B_drgrpo_s2`, `B_strict_gated_s2`) and Exp 38 (`A_bf16_s2`) yields:
- **Hidden behavioral tests (`26` unique conditions, deduplicating `76` overlapping `LL_s0` $k{\in}\{0,1\}$ tests):** **`26,192 / 26,193` (`99.9962%`, `1` genuine divergence on `HH_s1_BUDGET` `1,497/1,498`, confirming harness sensitivity)**; end-to-end hidden pass reaches `57.78%` (`UNI_s1_BUDGET`), `57.04%` (`LH_s2_BUDGET`), `55.93%` (`LH_s1_BUDGET`), and `52.96%` (`B_drgrpo_s2`) — up to **`16.4×`** pre-RL `gate_u0` (`3.52%`).
- **Post-RL theorem substance (`25` checkpoints):** **`71,541` kernel-proved theorems audited (`0` trivial `: True` hacks)** (`36,026` Exp 25 + `29,062` Exp 26 + `6,453` Exps 29C/38).

---

## Grand Deduplicated Expansion (`12-28-2026`, `28` Unique Conditions / `27` Post-RL Checkpoints)

Adding the completed final Exp 26 run (`UNI_s2_BUDGET`: `1,740/1,744 = 99.77%`, `4` part-app fails, `145/145` full-app pass, `53.70%` [`145/270`] hidden e2e, `1,348` theorems, `92.88%` target-def ref, `0` `: True`) and the completed 2nd collapsing-seed Exp 29C rescue (`B_drgrpo_s3`: `1,762/1,762 = 100.0%`, `0` fails, `55.56%` [`150/270`] hidden e2e, `4,047` theorems, `33.38%` target-def ref, `100.0%` quantified, `0` `: True`; receipts: [e26_m2_hidden_behavioral_merged_12-28-2026.json](../26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/results/e26_m2_hidden_behavioral_merged_12-28-2026.json) and [e26_hidden_B_drgrpo_s3_u48.json](../29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results/e26_hidden_B_drgrpo_s3_u48.json)) yields the final deduplicated repository totals:
- **Hidden behavioral tests (`28` unique conditions, deduplicating `76` overlapping `LL_s0` $k{\in}\{0,1\}$ tests):** **`29,694 / 29,699` (`99.983%`, `5` genuine failures: `1` on `HH_s1_BUDGET` + `4` part-app on `UNI_s2_BUDGET`)**; end-to-end hidden pass among escaping high-signal runs spans `32.59%–57.78%` (`9.3×–16.4×` pre-RL `gate_u0` `3.52%`), with `UNI_s1` `57.78%`, `LH_s2` `57.04%`, `LH_s1` `55.93%`, `B_drgrpo_s3` `55.56%`, `A_s2` `54.44%`, `UNI_s2` `53.70%`, `B_drgrpo_s2` `52.96%`, and `A_bf16_s2` `48.89%`.
- **Post-RL theorem substance (`27` checkpoints):** **`76,936` kernel-proved theorems audited (`0` trivial `: True` hacks)** (`36,026` Exp 25 + `30,410` Exp 26 + `10,500` Exps 29C/38).
