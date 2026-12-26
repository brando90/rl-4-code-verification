# Experiment 38 Results: Downstream Lean 4 RLVR Causal Impact of `bf16` vs. `fp16` (`A_bf16_s2`)

- **Date:** 12-26-2026
- **Frozen Protocol & Prospective Forecast (SHA-256 frozen 12-25-2026 before any update ran):** [PROTOCOL.md](PROTOCOL.md), [forecasts/e38_forecast.json](forecasts/e38_forecast.json) (`sha256: 6c1dc93f96e24c6a63155a9875e0acb1236ff8b2fb7a9ed6cf208c01633cac98`).
- **Receipts:**
  - Full 48-update training telemetry: [results/e38_abf16_s2_full48_receipt.json](results/e38_abf16_s2_full48_receipt.json)
  - Held-out `u48` validation (`135 × 16 = 2,160` cells, `0` unscored, `no DT`, `veribench@1.3`, test split sealed): [results/e26_m2_partial_A_bf16_s2_u48.json](results/e26_m2_partial_A_bf16_s2_u48.json)
  - Unseen hidden gold-reference behavioral audit (`k ∈ {0, 1}`, `270` cells + full `2,160`-cell theorem audit): [results/e26_hidden_A_bf16_s2_u48.json](results/e26_hidden_A_bf16_s2_u48.json)
- **Compute & Spend:** SNAP NVIDIA H200 (`skampere2` GPU 2), `$0.00` paid API spend.

---

## 1. Pre-Registered Verdict (`sha256: 6c1dc93f`)

1. **`H38-1` (Persistent `bf16` mismatch across full RL) — CONFIRMED (`48 / 48 = 100.0%` of updates violate `> 1%` gate, vs. `>= 90%` threshold):**
   - `A_bf16_s2` (`--dtype bfloat16 --gate-share 1.0`, identical Arm A strict reward, seed `2`, `step_658`, `539` train tasks, `lr=5e-6`, `48` updates, `20.77M` generated tokens, `0` non-finite parameters) exceeded the `1%` truncated-support log-probability mismatch threshold on **`48 / 48` updates (`100.0%`)**, peaking at **`3.8855%`** (`2.83%–3.89%` block maxima across all six 8-update blocks — roughly **`28×`** above matched `fp16` `A_s2`'s `<= 0.14%`).
2. **`H38-2` (Downstream pass@1 impact — two-sided decisive test) — DAPO-CLIPPING ROBUSTNESS CONFIRMED (null on catastrophic final pass@1 degradation):**
   - Held-out validation strict pass@1 at `u48` (`2,160 / 2,160` cells, `0` unscored, `no DT`): **`1,179 / 2,160 = 54.58%`** (`+50.14 pp [+43.10, +57.03]` vs. `gate_u0` `4.44%`, paired 100-`group_id` permutation `p = 0.0001`; **`103 / 135` pass@16 tasks**; truncation `1.34%`; mean `1,218.0` tokens).
   - **Pre-registered comparison against Exp 25 `fp16` Arm A (`[37.34%, 54.26%, 61.06%]`, pooled `50.89%`):** `A_bf16_s2` (`54.58%`) lands squarely **inside** the `fp16` Arm A envelope (`>= 37.34%`), trailing matched-seed `fp16` `A_s2` (`61.06%`) by `-6.48 pp` (smaller than the `>= 10 pp` degradation threshold) and exceeding `fp16` `A_s0` (`37.34%`) and `A_s1` (`54.26%`).
   - **Hidden behavioral verification (`k ∈ {0, 1}`, `270` cells):** **`1,553 / 1,553` (`100.0%`, `0` failures)** unseen gold-reference behavioral unit tests pass (`132/132` full-app + `11/11` part-app; **`48.89%` end-to-end hidden pass**), with `3,158` audited theorems (`0` trivial `: True`, `100.0%` quantified/bound, `29.07%` target-def ref) and **`40.14%` `>= 3`-theorem strict pass** (`2.68` mean theorems — avoiding `fp16` `A_s2`'s `0.28%` theorem-surface compression).

## 2. Per-Block Training Trajectory (`A_bf16_s2`, 48 Updates)

| Block | Train Strict (`n/1,024`) | Active Groups | Trained Seqs/Up | Truncation | Mean Grad Norm | Max Mismatch Gate (`>1%` FAIL) |
|---|---:|---:|---:|---:|---:|---:|
| `u01–08` | `6.84%` (`70`) | `19/128` | `19.0` | `21.68%` | `0.0376` | **`2.9458%`** |
| `u09–16` | `8.11%` (`83`) | `21/128` | `21.0` | `16.70%` | `0.0408` | **`2.8342%`** |
| `u17–24` | `13.77%` (`141`) | `33/128` | `33.0` | `11.91%` | `0.0656` | **`3.2409%`** |
| `u25–32` | `26.07%` (`267`) | `41/128` | `41.0` | `11.72%` | `0.0871` | **`3.3248%`** |
| `u33–40` | `33.89%` (`347`) | `55/128` | `55.0` | `4.39%` | `0.1610` | **`3.8420%`** |
| `u41–48` | `52.34%` (`536`) | `49/128` | `49.0` | `1.56%` | `0.1935` | **`3.8855%`** |

**Scientific takeaway:** `bf16` rounding causes persistent, non-transient `2.8%–3.9%` per-update off-policy log-probability mismatch across 100% (`48/48`) of Lean GRPO updates (Exp 32/35/38), invalidating strict on-policy accounting unless `fp16` is used. However, under DAPO-clipped, importance-ratio-capped (`is_cap = 2.0`) strict-reward GRPO, downstream Lean pass@1 is **not catastrophically broken** by `bf16` mismatch (`54.58%` val strict, `48.89%` hidden behavioral pass vs. `61.06%` / `54.44%` in matched `fp16` `A_s2`).
