# Experiment 30: Proof-Substance Compression & Hidden Gold-Reference Behavioral Test Audit (Goodhart Check)

- **Experiment ID:** `30_goodhart_substance_and_hidden_behavioral_tests_audit_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Directly tests Reviewer 2's #1 objection against kernel-only RL for formal verification — whether strict-reward GRPO (`Exp 25`, `veribench@1.3`, `no DT`, Qwen3-1.7B SFT) achieves its `37.3%–61.1%` validation pass@1 through vacuous hacking or produces functionally faithful verified Lean code.
- **API Spend:** `$0.00` (local Lean 4.22.0 execution on `skampere1`, D-013 135-task validation split only; 222-task test split strictly sealed).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [forecasts/e30_goodhart_forecast_12-23-2026.json](forecasts/e30_goodhart_forecast_12-23-2026.json) (`sha256: d019ad4e0f3313448630bbba521c51491d91b285b406b31bcb813188b202cada`)
  - [scripts/run_e30b_hidden_tests.py](scripts/run_e30b_hidden_tests.py), [scripts/run_e30cd_controls_and_substance.py](scripts/run_e30cd_controls_and_substance.py)
  - [results/e30_summary.json](results/e30_summary.json), [results/e30b_per_run_detailed.json](results/e30b_per_run_detailed.json), [results/e30cd_summary.json](results/e30cd_summary.json)
  - [results.md](results.md)

## Headline Findings (12-23-2026)

1. **Stage 30A (All `30,240` Exp 25 u48 rollouts): Pure Specification-Surface Compression in `A_s2`:**
   - `0 / 30,240` zero-theorem hacks across all 7 runs (`strict_0thm_n = 0`).
   - However, **`A_s2` (`61.06%` headline strict pass@1)** achieves its top score by compressing stated theorems to `mean = 1.35` (`>= 1` thm `61.06%` → `>= 2` thms `21.23%` → **`>= 3` thms `0.28%` (`12 / 4,320`)**) and dropping `<think>` to `100.0%` empty!
   - By contrast, the other four strong runs preserve rich theorem suites: **`A_s0`** (`37.34%` → **`37.34%`** at `>= 3` thms, mean `4.07`), **`A_s1`** (`54.26%` → **`50.62%`**, mean `2.93`), **`B_s0`** (`49.86%` → **`49.86%`**, mean `3.95`), and **`B_s1`** (`50.23%` → **`50.21%`**, mean `3.00`).
2. **Stages 30B & 30C (Frozen Exp 12 v2 Hidden Gold-Reference Behavioral Tests, `9` conditions / `851` compiling strict Lean 4.22.0 files):**
   - **Zero behavioral failures across all `9,483 / 9,483` (`100.00%`) individual unseen hidden gold-reference input-output unit tests executed** (`763 / 763` fully-applicable cells pass all hidden tests; `62 / 62` partially-applicable cells pass `100%` of evaluable tests; `0` recompile errors; mutated-implementation negative control verified harness catches real bugs at `3/8` fail).
   - **Before-RL → After-RL end-to-end hidden behavioral pass:** `gate_u0` (Before RL, `1,080` cells) `3.52%` (`38/1,080`, `590/590` tests); starved `LL_s0_BUDGET` (`2,160` cells) regresses to `2.45%` (`53/2,160`, `808/808` tests); strong Exp 25 RL lifts end-to-end hidden behavioral pass **`10×–15.5×`** to `A_s2` **`54.44%`** (`147/270`), `A_s1` **`51.48%`** (`139/270`), `B_s0` **`48.15%`** (`130/270`), `B_s1` **`44.44%`** (`120/270`), `A_s0` **`35.93%`** (`97/270`), vs regressing `B_s3` `11.11%` (`30/270`) and collapsed `B_s2` `3.33%` (`9/270`).
3. **Stage 30D (`36,026`-Theorem Substance & Target-Def Reference Audit across `11,761` Strict-Passing Files):**
   - **`0 / 36,026` (`0.00%`) trivial `: True :=` hacks**, with `98.5%–100.0%` referencing a candidate definition, while uncovering **three seed-divergent proof regimes**: rich proofs lifting target-def referencing sharply above pre-RL `gate_u0` (`15.48%` → `91.65%` in `A_s0`, `77.92%` in `B_s1`, `0%–0.23%` one-liners), one-liner tactic specialization (`A_s1`: `99.69%` one-liners, `94.62%` files ref target), and theorem-count/statement-length compression (`A_s2`: `0.28%` `>= 3` thms, `41.4`-char statements, target-def `22.39%` near pre-RL `15.48%`) — directly motivating our causal `L4` theorem-richness floor intervention (`Exp 33`, `A_rich3_s2`).
