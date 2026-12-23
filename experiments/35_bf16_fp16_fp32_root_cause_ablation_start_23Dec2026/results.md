# Experiment 35 Results: 7-Bit `bf16` Mantissa Rounding — Not CUDA Graphs or SDPA — Causes Colocated RLVR Mismatch

- **Date:** 12-23-2026
- **Host / Hardware:** `mercury2` NVIDIA RTX A4000 (GPUs `0, 1, 2`), `vLLM 0.30.0`, `PyTorch 2.13.0+cu129`, `$0.00` API spend, `16` prompts × `G=4` (`64` sequences, max `256` tokens, `T=0.6`, `top_p=0.95`, `top_k=20`).
- **Frozen prospective forecast:** [forecasts/e35_root_cause_forecast_12-23-2026.json](forecasts/e35_root_cause_forecast_12-23-2026.json) (`sha256: 976c10da...`)
- **Raw artifacts:** [results/qwen3_1p7b.json](results/qwen3_1p7b.json), [results/llama32_3b.json](results/llama32_3b.json), [results/smollm3_3b.json](results/smollm3_3b.json)

## Complete Root-Cause & Exact `fp32` Ground-Truth Matrix (`<= 1.0%` Gate Share)

| Model (`tok`) | `bf16` default (`vLLM` vs `PT-sdpa`) | `bf16` `enforce_eager=T` (`vLLM` vs `PT-sdpa`) | `bf16` `vLLM` vs `PT-eager` | **`bf16` `PT-sdpa` vs `PT-eager` (no vLLM!)** | **`bf16` `vLLM` vs `fp32` truth** | **`bf16` `PT-sdpa` vs `fp32` truth** | **`fp16` `vLLM` vs `PT-sdpa`** | **`fp16` `PT-sdpa` vs `PT-eager`** | **`fp16` `vLLM` vs `fp32` truth** | **`fp16` `PT-sdpa` vs `fp32` truth** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Qwen3-1.7B` (`16,384`) | `8.6426%` | `9.0149%` | `9.4482%` | **`9.3994%`** | **`6.6895%`** | **`7.4524%`** | **`0.2258%`** | **`0.2930%`** | **`0.0793%`** (`84×` closer) | **`0.1404%`** (`53×` closer) |
| `Llama-3.2-3B-Inst` (`16,384`) | `9.6069%` | `9.8450%` | `9.8145%` | **`9.7351%`** | **`6.5613%`** | **`8.0811%`** | **`0.0610%`** | **`0.1038%`** | **`0.0244%`** (`269×` closer) | **`0.0488%`** (`166×` closer) |
| `SmolLM3-3B` (`15,916–16,265`) | `14.2875%` | `13.9379%` | `14.6959%` | **`14.8907%`** | **`12.7356%`** | **`13.5273%`** | **`0.1188%`** | **`0.0750%`** | **`0.0250%`** (`509×` closer) | **`0.0625%`** (`216×` closer) |

## Pre-Registered Hypothesis Verdicts (`sha256: 976c10da...`)

1. **`H35-1` (Rules out vLLM CUDA graphs): PASS (`3/3`).** Disabling CUDA graphs (`enforce_eager=True`) leaves `bf16` mismatch virtually unchanged or slightly worse (`8.64% -> 9.01%`, `9.61% -> 9.85%`, `14.29% -> 13.94%`).
2. **`H35-2` (Rules out PyTorch SDPA/FlashAttention): PASS (`3/3`).** Switching PyTorch to `eager` attention still fails at `9.45%`, `9.81%`, and `14.70%`. Decisively, **even within PyTorch alone (zero vLLM)**, `bf16` `sdpa` vs `bf16` `eager` disagrees by **`9.40%–14.89%`**, whereas switching both to `fp16` cuts that internal PyTorch kernel discrepancy **`32×–198×`** down to **`0.075%–0.293%`**!
3. **`H35-3` (Exact `fp32` ground truth): PASS (`3/3`, `53×–509×` closer to exact `fp32`).** Under `bf16`, BOTH `vLLM` (`6.56%–12.74%`) and `PyTorch` (`7.45%–13.53%`) diverge severely from exact `fp32` ground truth. Under `fp16`, BOTH engines snap tightly to exact `fp32` truth: **`vLLM(fp16)` reaches `0.0244%–0.0793%` (`84×–509×` closer to `fp32`!)** and **`PyTorch(fp16, sdpa)` reaches `0.0488%–0.1404%` (`53×–216×` closer to `fp32`!)**.
4. **No sequence-length compounding on vLLM-anchored pairs (`2nd/1st` half ratio `0.72×–0.99×`):** Across all `vLLM`-anchored comparisons (`vLLM vs PT-sdpa`, `vLLM vs PT-eager`, `vLLM vs fp32`, where the generated token is always in `vLLM`'s sampling support), mismatch does not compound over token positions `1..256` (`2nd/1st` half ratio `0.719×–0.994×`). *(Audit note: the initial `run_e35_ablation.py` script only masked `cand_in_support` and not `ref_in_support` on PyTorch-vs-PyTorch pairs, inflating `max_abs_diff` to `~24.66` on `1–19` support-boundary tokens without affecting the `9.4%–14.9%` vs `0.08%–0.29%` gate share by more than `0.12` pp; `compare_pair` has been patched to intersect both masks for future runs. Also note each dtype generated its own trajectory set via vLLM, e.g., SmolLM3 `15,916` vs `15,992` tokens.)*
