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

Executed with frozen Exp 12 v2 `adapter_v2.py` + `hidden_tests_manifest.json` (`10,534` unseen gold-reference tests) in Lean `4.22.0` (`737 / 737` unique compiling Lean files evaluated in `592.7 s`, `0` recompile errors).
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
| **Total (`737` unique)** | — | **`673 / 673` (`100%`)** | **`43 / 43` (`100%`)** | `21` | **`8,093 / 8,093` (`0` fail)** | — | — |

## Pre-Registered Forecast Evaluation (`sha256: d019ad4e...`)
- **P30.1 (Substantial real behavioral gain): CONFIRMED.** All 5 strong runs reach `35.93%–54.44%` end-to-end hidden behavioral pass (far above `>= 15.0%` and `10×–16×` above collapsed `B_s2`'s `3.33%`).
- **P30.2 (Positive Goodhart gap `>= 5.0 pp`): PARTIALLY CONFIRMED (`1.11–5.93 pp`), WITH MECHANISM REFINEMENT.** Only `A_s2` (`5.93 pp`) and `B_s1` (`5.19 pp`) exceed `5.0 pp`, and **100% of that gap is adapter symbol-mapping non-applicability (`part_app + not_app`), with `0 / 8,093` actual behavioral test failures!**
- **P30.3 (`A_s2` theorem compression vs functional fidelity): RESOLVED — PURE SPECIFICATION-SURFACE COMPRESSION.** `A_s2`'s `1–2`-theorem files pass **`145 / 145` (`100.0%`)** of fully-applicable hidden behavioral suites (`1,749 / 1,749` individual tests). Thus RL under strict kernel-binary reward compressed the proof obligation surface (`>= 3` thms: `0.28%`, empty `<think>`: `100%`) while preserving 100% functional fidelity on mapped hidden behavioral tests.
