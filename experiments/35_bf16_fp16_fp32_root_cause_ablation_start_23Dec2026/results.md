# Experiment 35 Results: 7-Bit `bf16` Mantissa Rounding — Not CUDA Graphs or SDPA — Causes Colocated RLVR Mismatch

- **Date:** 12-23-2026 (clean shared-trajectory + dual-support-mask verification re-run 12-25-2026)
- **Host / Hardware:** `mercury2` NVIDIA RTX A4000 (GPUs `0, 1, 2`), `vLLM 0.30.0`, `PyTorch 2.13.0+cu129`, `$0.00` API spend, `16` prompts × `G=4` (`64` sequences, max `256` tokens, `T=0.6`, `top_p=0.95`, `top_k=20`).
- **Frozen prospective forecast:** [forecasts/e35_root_cause_forecast_12-23-2026.json](forecasts/e35_root_cause_forecast_12-23-2026.json) (`sha256: 976c10da...`)
- **Raw artifacts:** [results/qwen3_1p7b.json](results/qwen3_1p7b.json), [results/llama32_3b.json](results/llama32_3b.json), [results/smollm3_3b.json](results/smollm3_3b.json)

## Complete Root-Cause & Exact `fp32` Ground-Truth Matrix (`<= 1.0%` Gate Share, Dual-Support Masked)

| Model (`tok`) | `bf16` default (`vLLM` vs `PT-sdpa`) | `bf16` `enforce_eager=T` (`vLLM` vs `PT-sdpa`) | `bf16` `vLLM` vs `PT-eager` | **`bf16` `PT-sdpa` vs `PT-eager` (no vLLM!)** | **`bf16` `vLLM` vs `fp32` truth** | **`bf16` `PT-sdpa` vs `fp32` truth** | **`fp16` `vLLM` vs `PT-sdpa`** | **`fp16` `PT-sdpa` vs `PT-eager`** | **`fp16` `vLLM` vs `fp32` truth** | **`fp16` `PT-sdpa` vs `fp32` truth** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Qwen3-1.7B` (`16,384`) | `8.6426%` | `9.0149%` | `9.4482%` | **`9.3994%`** | **`6.6895%`** | **`7.4524%`** | **`0.2258%`** | **`0.2930%`** | **`0.0793%`** (`84×` closer) | **`0.1404%`** (`53×` closer) |
| `Llama-3.2-3B-Inst` (`16,384`) | `9.7595%` | `9.8450%` | `9.9731%` | **`9.7900%`** | **`6.7627%`** | **`8.2336%`** | **`0.0610%`** | **`0.1038%`** | **`0.0244%`** (`277×` closer) | **`0.0488%`** (`169×` closer) |
| `SmolLM3-3B` (`15,916–16,265`) | `14.2875%` | `13.9379%` | `14.6959%` | **`14.8907%`** | **`12.7356%`** | **`13.5273%`** | **`0.1188%`** | **`0.0750%`** | **`0.0250%`** (`509×` closer) | **`0.0625%`** (`216×` closer) |

## Shared-Trajectory Cross-Dtype Verification (`12-25-2026`, Zero Sequence-Set Confound)

To eliminate any confound from separate `bf16` vs. `fp16` generation sets, we rescored the **exact same `fp16`-generated trajectories** (and separately the **exact same `bf16`-generated trajectories**) across all five PyTorch engines (`bf16 sdpa/eager`, `fp16 sdpa/eager`, exact `fp32 eager`) with strict dual-support masking (`ref_in_support & cand_in_support`; zero `-27.63` clamp artifacts, all `max_abs_diff <= 1.13`, `2nd/1st`-half ratios `0.715×–0.998×` across primary pairs and up to `1.013×` on `qwen3_1p7b` `bf16_default -> other_torch_eager_vs_fp32_truth`):

| Model (Identical `fp16` Trajectories, `tok`) | `bf16` `PT-sdpa` vs `PT-eager` | `fp16` `PT-sdpa` vs `PT-eager` (cut) | `bf16` `PT-sdpa` vs `fp32` | `fp16` `PT-sdpa` vs `fp32` (cut) | **Continuous `mean_abs_diff` (`bf16` -> `fp16`, cut)** | Identical `bf16` Traj.: `bf16` vs `fp32` -> `fp16` vs `fp32` (cut) |
|---|---:|---:|---:|---:|---:|---:|
| `Qwen3-1.7B` (`16,384`) | **`9.9304%`** | **`0.2930%`** (**`33.9×`**) | **`7.6416%`** | **`0.1404%`** (**`54.4×`**) | `0.011125` -> `0.001435` (**`7.75×`**) | `7.4524%` -> **`0.1648%`** (**`45.2×`**) |
| `Llama-3.2-3B-Inst` (`16,384`) | **`9.8145%`** | **`0.1038%`** (**`94.6×`**) | **`8.2825%`** | **`0.0488%`** (**`169.7×`**) | `0.012202` -> `0.001463` (**`8.34×`**) | `8.2336%` -> **`0.0916%`** (**`89.9×`**) |
| `SmolLM3-3B` (`15,992`) | **`14.8074%`** | **`0.0750%`** (**`197.4×`**) | **`13.5130%`** | **`0.0625%`** (**`216.2×`**) | `0.019210` -> `0.002341` (**`8.21×`**) | `13.5273%` -> **`0.1445%`** (**`93.6×`**) |

## Pre-Registered Hypothesis Verdicts (`sha256: 976c10da...`)

1. **`H35-1` (Rules out vLLM CUDA graphs): PASS (`3/3`).** Disabling CUDA graphs (`enforce_eager=True`) leaves `bf16` mismatch virtually unchanged or slightly worse (`8.64% -> 9.01%`, `9.76% -> 9.85%`, `14.29% -> 13.94%`).
2. **`H35-2` (Rules out PyTorch SDPA/FlashAttention): PASS (`3/3`).** Switching PyTorch to `eager` attention still fails at `9.45%`, `9.97%`, and `14.70%`. Decisively, **even within PyTorch alone (zero vLLM)** on **identical trajectories**, `bf16` `sdpa` vs `bf16` `eager` disagrees by **`9.81%–14.81%`** (`9.40%–14.89%` on `bf16` trajectories), whereas switching both to `fp16` cuts that internal PyTorch kernel discrepancy **`33.9×–197.4×`** down to **`0.075%–0.293%`** (and cuts continuous `mean_abs_diff` **`7.38×–7.99×`**)!
3. **`H35-3` (Exact `fp32` ground truth): PASS (`3/3`, continuous `mean_abs_diff` cut `7.75×–8.34×` matching the exact $2^{10-7} = 8\times$ mantissa bit ratio; tail-threshold `|\Delta|>0.05` cut `54×–509×`).** Under `bf16`, BOTH `vLLM` (`6.69%–12.74%`) and `PyTorch` (`7.45%–13.53%`) diverge severely from exact `fp32` ground truth. Under `fp16`, BOTH engines snap tightly to exact `fp32` truth: **`PyTorch(fp16, sdpa)` on identical `fp16` trajectories reaches `0.0488%–0.1404%` (`54.4×–216.2×` tail cut; `7.75×–8.34×` continuous `mean_abs_diff` cut)**, and **`vLLM(fp16)` on its own trajectories reaches `0.0244%–0.0793%` (`84×–509×` tail cut vs. `vLLM(bf16)` on `bf16` trajectories; `7.68×–8.16×` continuous `mean_abs_diff` cut)**. Note clearly that the `54×–509×` factors are tail-threshold (`|\Delta| > 0.05`) ratios subject to small-count Poisson variance, whereas the underlying mantissa-precision gain in continuous `mean_abs_diff` is a rock-solid **`7.75×–8.34×`**.
4. **No sequence-length compounding (`2nd/1st` half ratio `0.715×–1.013×` across ALL pairs):** With strict dual-support masking (`ref_in_support & cand_in_support`) verified across every engine pair (`vLLM`-anchored and `PyTorch`-vs-`PyTorch`), mismatch does not compound over token positions `1..256` (`0.715×–0.998×` on primary pairs; `1.013×` max on `qwen3_1p7b` `bf16_default -> other_torch_eager_vs_fp32_truth`).

## Part 35C — Real VeriBench Lean 4 `1,024`-Token & Temperature Sensitivity Check (`12-25-2026`)

- **Script & artifact:** [scripts/run_e35c_veribench_temp_len.py](scripts/run_e35c_veribench_temp_len.py) → [results/e35c_veribench_temp_len.json](results/e35c_veribench_temp_len.json)
- **Setup:** RL-trained Lean policy (`HH_s1_u40`, Qwen3-1.7B `fp16`) evaluated on `8` real `veribench@1.3` validation prompts (`16` trajectories **sampled once at `T = 0.6`**, `9,097` completion tokens, mean `568.6` tok, up to `1,024` tok) and rescored on those **identical `T = 0.6` trajectories** at `T = 0.6` (on-policy) and off-temperature `T ∈ {0.2, 1.0}` under `bf16 (sdpa/eager)`, `fp16 (sdpa/eager)`, and exact `fp32 (eager)` with dual-support masking (`vllm_bf16` is not run in Part 35C):

| Temperature (all on `T=0.6` trajectories) | `bf16 PT-sdpa` vs `fp32` | `fp16 PT-sdpa` vs `fp32` (tail cut) | **Continuous `mean_abs_diff` (`bf16` -> `fp16`, cut)** | `bf16 PT-sdpa` vs `PT-eager` | `fp16 PT-sdpa` vs `PT-eager` (cut) | `vLLM(fp16)` vs `fp32` (`T=0.6`) | `2nd/1st` half ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| `T = 0.6` *(on-policy RL temp)* | **`3.3637%`** (FAIL) | **`0.0220%`** (`2/9,097`, **`152.9×`**, PASS) | `0.004701` -> `0.000535` (**`8.79×`**) | **`2.7372%`** (FAIL) | **`0.1429%`** (**`19.2×`**, PASS) | **`0.0110%`** (`1/9,097`, `0` out) | `0.326×–0.430×` |
| `T = 1.0` *(off-temp broader rescore)* | **`2.7921%`** (FAIL) | **`0.0110%`** (`1/9,097`, **`253.8×`**, PASS) | `0.004319` -> `0.000509` (**`8.49×`**) | **`3.0779%`** (FAIL) | **`0.0440%`** (**`70.0×`**, PASS) | — | `0.462×–0.500×` |
| `T = 0.2` *(off-temp sharp rescore)* | `3.2098%` (`184` in-supp `>0.05`) | `1.6379%` (`45` in-supp `>0.05`; `104` off-temp support shift) | `0.005035` -> `0.000706` (**`7.13×`**) | `2.1765%` | `1.7918%` (mean `4.5×` lower) | — | `0.373×–0.553×` |

At on-policy `T = 0.6` and broader off-temperature rescoring `T = 1.0` (`0` outside-support tokens in `fp16`), `bf16` fails the `1%` gate (`2.79%–3.36%` vs `fp32`, `2.74%–3.08%` internal PyTorch `sdpa` vs `eager`), while matched-engine `PT(fp16)` cuts continuous `mean_abs_diff` **`8.49×–8.79×`** (again matching the $2^{10-7} = 8\times$ mantissa ratio) and cuts tail-threshold `|\Delta| > 0.05` mismatch **`152.9×–253.8×`** down to `0.0110%–0.0220%` (`1–2` tokens out of `9,097` — noting small-count Poisson variance on the tail ratio; `vLLM(fp16)` reaches `0.0110%` at `T=0.6`) with zero length compounding (`2nd/1st` ratio `0.33×–0.50×`). At sharp off-temperature rescoring (`T = 0.2` applied to `T=0.6` trajectories), `104` tokens fall outside the narrowed top-p support (`fp16` gate share `1.64%` vs `bf16` `3.21%`), while `fp16` still cuts continuous `mean_abs_diff` **`7.13×`** and in-support `>0.05` errors `4.1×` (`184 -> 45`).
