# Experiment 32 Results: Cross-Family & Cross-Scale `bf16` vs `fp16` Colocated vLLM-vs-PyTorch Log-Probability Mismatch Matrix

- **Date:** 12-23-2026
- **Host / Hardware:** `mercury2`, NVIDIA RTX A4000 (16 GB Ampere, GPUs `0–6`), `vLLM 0.30.0`, `PyTorch 2.13.0+cu129`, `logprobs_mode="processed_logprobs"`, `logprobs=0`, `T=0.6`, `top_p=0.95`, `top_k=20`, `32` prompts × `G=4` (`128` sequences/cell, up to `256` tokens/seq; **`453,243` exact audited completion tokens** across all `14` paired cells).
- **Nonparametric significance (Exp 34):** `7/7` fail `bf16`, `7/7` pass `fp16` → exact binomial sign test one-sided $p = 0.00781$ (two-sided $0.01563$), exact Wilcoxon signed-rank on $\log(\text{gate}_{\text{bf16}}/\text{gate}_{\text{fp16}})$ $W = 28.0, p = 0.00781$, geometric-mean reduction **`112.22×`** (`58.7×–317.8×`).
- **Frozen prospective forecast:** [forecasts/e32_mismatch_forecast_12-23-2026.json](forecasts/e32_mismatch_forecast_12-23-2026.json)
- **Raw artifacts:** `results/{granite33_2b,llama32_3b,qwen25_coder_1p5b,qwen3_0p6b,qwen3_1p7b,qwen3_4b_base,smollm3_3b}_{bfloat16,float16}.json`
- **API Spend:** `$0.00` (test split untouched).

---

## Complete 7-Model / 5-Family Paired Mismatch Matrix (`<= 1.0%` Gate)

| Model | Family | Scale | `bf16` Gate Share | `bf16` Out-Supp | `bf16` Max $|\Delta|$ | **`fp16` Gate Share** | `fp16` Out-Supp | `fp16` Max $|\Delta|$ | **`fp16` Reduction** | `bf16` / `fp16` Gate (`<= 1%`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `Qwen3-0.6B` | Qwen3 | 0.6B | **`5.0232%`** | `14` | `0.5561` | **`0.0763%`** | `1` | `0.2354` | **`65.8×`** | FAIL / **PASS** |
| `Qwen3-1.7B` | Qwen3 | 1.7B | **`9.1370%`** | `18` | `1.1470` | **`0.1556%`** | `2` | `0.3069` | **`58.7×`** | FAIL / **PASS** |
| `Qwen3-4B-Base` | Qwen3 | 4.0B | **`7.6452%`** | `11` | `0.6455` | **`0.0717%`** | `1` | `0.0909` | **`106.7×`** | FAIL / **PASS** |
| `Qwen2.5-Coder-1.5B-Inst` | Qwen2.5 | 1.5B | **`8.7280%`** | `21` | `0.5790` | **`0.0275%`** | `2` | `0.0717` | **`317.8×`** | FAIL / **PASS** |
| `Llama-3.2-3B-Inst` | Llama-3.2 | 3.0B | **`9.8755%`** | `26` | `0.6370` | **`0.0732%`** | `5` | `0.0817` | **`134.8×`** | FAIL / **PASS** |
| `SmolLM3-3B` | SmolLM3 | 3.0B | **`13.8678%`** | `33` | `0.6988` | **`0.0841%`** | `3` | `0.0717` | **`165.0×`** | FAIL / **PASS** |
| `Granite-3.3-2B-Inst` | Granite | 2.0B | **`9.6176%`** | `20` | `0.9517` | **`0.1251%`** | `3` | `0.0836` | **`76.9×`** | FAIL / **PASS** |

---

## Pre-Registered Hypothesis Verdicts

- **H32-1 (Cross-family `bf16` failure): PASS (`7/7` models, `5/5` families).** Every single tested architecture fails the `1.0%` mismatch gate by **`5.0×–13.9×`** under `bf16` (`5.02%` to `13.87%` gate share; `11–33` sampled tokens fall completely outside the trainer's recomputed nucleus support; max $|\Delta\log p|$ reaches `0.56–1.15`).
- **H32-2 (Cross-family `fp16` cure): PASS (`7/7` models, `5/5` families).** Switching both vLLM and the PyTorch trainer forward pass to `fp16` cuts `gate_share` by **`58.7×–317.8×`** (far exceeding the `>= 5×` criterion) and brings **all `7/7` models** under `0.16%` (`0.0275%–0.1556%`, `6.4×–36×` below the `1.0%` gate and beating even the `< 0.2%` stretch target on every single model!).
- **H32-3 (Cross-hardware generality): PASS.** Together with Exp 20/24/25 on **A100-80GB** (`2.62%` `bf16` → `0.059%–0.078%` `fp16`) and Exp 26 on **B200-180GB** (`<= 0.095%` `fp16` across `115` updates), Exp 32 establishes on **RTX A4000 (Ampere)** that colocated `bf16` log-probability mismatch is a universal multi-family, multi-scale, multi-GPU RLVR bug cured cleanly by `fp16`.
