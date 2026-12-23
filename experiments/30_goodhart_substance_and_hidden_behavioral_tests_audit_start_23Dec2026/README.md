# Experiment 30: Proof-Substance Compression & Hidden Gold-Reference Behavioral Test Audit (Goodhart Check)

- **Experiment ID:** `30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Directly tests Reviewer 2's #1 objection against kernel-only RL for formal verification — whether strict-reward GRPO (`Exp 25`, `veribench@1.3`, `no DT`, Qwen3-1.7B SFT) achieves its `37.3%–61.1%` validation pass@1 through vacuous hacking or produces functionally faithful verified Lean code.
- **API Spend:** `$0.00` (local Lean 4.22.0 execution on `skampere1`, D-013 135-task validation split only; 222-task test split strictly sealed).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [forecasts/e30_goodhart_forecast_12-23-2026.json](forecasts/e30_goodhart_forecast_12-23-2026.json) (`sha256: d019ad4e0f3313448630bbba521c51491d91b285b406b31bcb813188b202cada`)
  - [scripts/run_e30b_hidden_tests.py](scripts/run_e30b_hidden_tests.py)
  - [results/e30_summary.json](results/e30_summary.json) + [results/e30b_per_run_detailed.json](results/e30b_per_run_detailed.json)
  - [results.md](results.md)

## Headline Findings (12-23-2026)

1. **Stage 30A (All `30,240` Exp 25 u48 rollouts): Pure Specification-Surface Compression in `A_s2`:**
   - `0 / 30,240` zero-theorem hacks across all 7 runs (`strict_0thm_n = 0`).
   - However, **`A_s2` (`61.06%` headline strict pass@1)** achieves its top score by compressing stated theorems to `mean = 1.35` (`>= 1` thm `61.06%` → `>= 2` thms `21.23%` → **`>= 3` thms `0.28%` (`12 / 4,320`)**) and dropping `<think>` to `100.0%` empty!
   - By contrast, the other four strong runs preserve rich theorem suites: **`A_s0`** (`37.34%` → **`37.34%`** at `>= 3` thms, mean `4.07`), **`A_s1`** (`54.26%` → **`50.62%`**, mean `2.93`), **`B_s0`** (`49.86%` → **`49.86%`**, mean `3.95`), and **`B_s1`** (`50.23%` → **`50.21%`**, mean `3.00`).
2. **Stage 30B (Frozen Exp 12 v2 Hidden Gold-Reference Behavioral Tests, `1,890` cells / `737` unique compiling Lean 4.22.0 files):**
   - **Zero behavioral failures across all `8,093 / 8,093` (`100.00%`) individual unseen hidden gold-reference input-output unit tests executed** (`673 / 673` fully-applicable cells pass all hidden tests; `43 / 43` partially-applicable cells pass `100%` of evaluable tests; `0` recompile errors; mutated-implementation negative control verified harness catches real bugs at `3/8` fail).
   - **End-to-end verified + functionally faithful hidden-test pass rates (`k ∈ {0, 1}`, `270` cells/run):** `A_s2` **`54.44%`** (`147/270`), `A_s1` **`51.48%`** (`139/270`), `B_s0` **`48.15%`** (`130/270`), `B_s1` **`44.44%`** (`120/270`), `A_s0` **`35.93%`** (`97/270`), vs regressing `B_s3` `11.11%` (`30/270`) and collapsed `B_s2` `3.33%` (`9/270`).
   - **Scientific resolution (P30.1–P30.3):** Strict-reward GRPO produces **genuinely functionally correct implementations** (`54.4%` end-to-end hidden pass on `A_s2` vs `3.3%` on collapsed `B_s2`), with the entire `0.37–5.93 pp` strict-to-hidden gap caused by symbol-mapping non-applicability (`0–8` unmapped files/run) rather than wrong code. Yet `A_s2`'s `61.06% -> 0.28%` collapse at `>= 3` theorems proves kernel-only strict reward still permits **specification-surface compression** without functional Goodharting — demonstrating why formal-verification RL needs **both** behavioral/kernel verification **and** specification-coverage floors (`L4`).
