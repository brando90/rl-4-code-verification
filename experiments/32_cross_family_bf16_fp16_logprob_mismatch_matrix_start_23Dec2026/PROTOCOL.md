# Experiment 32 protocol: Cross-Family & Cross-Scale `bf16` vs `fp16` Colocated vLLM-vs-PyTorch Log-Probability Mismatch Matrix (RTX A4000, `mercury2`)

**Locked:** 12-23-2026 (before running any measurement).
**Goal link (Project Goal First):** Tests whether the colocated vLLM-vs-PyTorch `bf16` log-probability mismatch bug (discovered in Exp 20 on `Qwen3-1.7B` on A100 and fixed by `fp16` in Exp 24) is a **general cross-family, cross-scale, cross-hardware RLVR phenomenon** across 3 distinct model families (`Qwen3`, `Llama-3.2`, `Pythia/GPT-NeoX`) and 5 models (`Qwen3-0.6B`, `Qwen3-1.7B`, `Qwen3-4B-Base`, `Llama-3.2-3B-Instruct`, `Pythia-1B`) on `NVIDIA RTX A4000` (Ampere 16 GB) GPUs on `mercury2` (`$0.00` paid API spend).

## 1. Exact experimental design (10 paired cells = 5 models × 2 dtypes)

- **Models (pinned local HuggingFace snapshot revisions, offline):**
  1. `Qwen/Qwen3-0.6B` (`c1899de289a04d12100db370d81485cdf75e47ca`)
  2. `Qwen/Qwen3-1.7B` (`70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`)
  3. `Qwen/Qwen3-4B-Base` (`906bfd4b4dc7f14ee4320094d8b41684abff8539`)
  4. `unsloth/Llama-3.2-3B-Instruct` (`006f5dcd1393c3add266de40994ba96225e9689d`)
  5. `EleutherAI/pythia-1b` (`f73d7dcc545c8bd326d8559c8ef84ffe92fea6b2`)
- **Prompts:** 32 deterministic prompts derived from VeriBench D-013 validation task Python stubs (test split never touched), fixed seed `20261223`, `G = 4` rollouts/prompt (`128` sequences per cell, `max_tokens = 256`, `T = 0.6`, `top_p = 0.95`, `top_k = 20`, matching Exp 20/24/25/26 sampling hyperparameters).
- **Engine & Trainer Forward Pass (paired per model):**
  - Generate completions with `vLLM 0.30.0` (`dtype = bfloat16` or `float16`, `logprobs = 1`, `enforce_eager=False`, `gpu_memory_utilization = 0.50`), then unload vLLM cleanly and run `transformers 5.20.2` / `PyTorch 2.13.0` exact truncated-support log-probability recomputation (`loss_e20.truncated_logprobs`: logits `/ T`, top-`k=20`, nucleus top-`p=0.95`, renormalize) in the **matching dtype** (`bfloat16` vs `float16`).
- **Primary metrics (identical to Exp 20/24/25/26 gate):**
  - `gate_share` = `(n_outside_support + n_in_support_abs_diff_gt_0.05) / total_tokens` (abort threshold `<= 1.0%`),
  - `outside_support_share`, `mean_abs_diff`, `max_abs_diff`, `p99_abs_diff`.

## 2. Pre-registered hypotheses (frozen in `forecasts/e32_mismatch_forecast_12-23-2026.json`)

- **H32-1 (Cross-family `bf16` failure):** Under `bf16`, `>= 3 / 5` models (and `>= 2 / 3` model families) exceed the `1.0%` mismatch gate (`gate_share > 0.01`).
- **H32-2 (Cross-family `fp16` cure):** Switching from `bf16` to `fp16` reduces `gate_share` by `>= 5×` on every model where `bf16` fails (`> 0.01`), and keeps **all 5/5 models** below the `1.0%` gate (`gate_share < 0.01`, target `< 0.002`).
- **H32-3 (Hardware generality):** Confirms the `bf16` mismatch pathology and `fp16` fix hold on `RTX A4000` (Ampere consumer/workstation GPU), complementing `A100` (Exp 24/25) and `B200` (Exp 26).

## 3. Amendment A1 (12-23-2026, before observing valid processed-logprob results)
- `EleutherAI/pythia-1b` was not present in the offline `mercury2` HuggingFace cache, and `microsoft/Phi-4-mini-instruct` failed vLLM EngineCore initialization (`trust_remote_code=False`). Prior to observing any valid processed-logprob comparison, we retained all 4 cached core models (`Qwen3-0.6B`, `Qwen3-1.7B`, `Qwen3-4B-Base`, `unsloth/Llama-3.2-3B-Instruct`) and expanded across 3 additional distinct modern cached open-weight families (**7 models × 2 dtypes = 14 paired cells across 5 distinct architectural families**): `Qwen/Qwen2.5-Coder-1.5B-Instruct`, `HuggingFaceTB/SmolLM3-3B`, and `ibm-granite/granite-3.3-2b-instruct`.
- Matched TRL `VLLMGeneration` bit-for-bit by setting `logprobs_mode="processed_logprobs"` in `vllm.LLM(...)` and `logprobs=0` in `SamplingParams(...)` (catching and discarding an initial test run where standalone vLLM defaulted to `raw_logprobs`), replaced `device_map="cuda:0"` with `.to("cuda:0")`, and used `/lfs/mercury2/0/brando9/vb120/venv_cu129/bin/python` (`torch 2.13.0+cu129`, `vllm 0.30.0`) to match `mercury2`'s CUDA 12.8 driver. Frozen forecast SHA-256 `97e32f50...` remains intact.
