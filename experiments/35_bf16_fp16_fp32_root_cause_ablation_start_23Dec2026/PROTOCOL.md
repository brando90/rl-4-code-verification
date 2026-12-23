# Experiment 35 Protocol: Mechanistic Root-Cause Ablation of `bf16` vs `fp16` Log-Probability Mismatch Against Exact `fp32` Ground Truth

- **Experiment ID:** `35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Answers Reviewer 2's mechanistic question on Experiment 32 (`7/7` models across `5` families fail `bf16` at `5.02%–13.87%` and pass `fp16` at `0.028%–0.156%`): isolates whether mismatch is caused by vLLM CUDA graphs (`enforce_eager`), PyTorch attention backend (`sdpa` vs `eager`), or genuine 7-bit (`bf16`) vs 10-bit (`fp16`) mantissa rounding measured directly against exact `fp32` PyTorch ground truth.
- **Hardware & Cost:** `mercury2` RTX A4000 GPUs `0, 1, 2` (verified empty twice >60s apart), `vLLM 0.30.0`, `PyTorch 2.13.0+cu129`, `$0.00` API spend, D-013 test split untouched.
- **Models (3 distinct architectural families):** `Qwen3-1.7B`, `Llama-3.2-3B-Inst`, `SmolLM3-3B`.
- **Experimental Factors (16 prompts × `G=4` = `64` sequences, max `256` tokens, `T=0.6`, `top_p=0.95`, `top_k=20`, `logprobs_mode="processed_logprobs"`):**
  1. `bf16_default`: vLLM `bf16` (CUDA graphs enabled) vs PyTorch `bf16` (`sdpa`), `bf16` (`eager`), and exact `fp32` (`eager`) ground truth on the identical sampled sequences.
  2. `bf16_enforce_eager`: vLLM `bf16` with `enforce_eager=True` vs PyTorch `bf16` (`sdpa`), `bf16` (`eager`), and exact `fp32` (`eager`) ground truth.
  3. `fp16_default`: vLLM `fp16` vs PyTorch `fp16` (`sdpa`), `fp16` (`eager`), and exact `fp32` (`eager`) ground truth.
- **Pre-Registered Hypotheses (`forecasts/e35_root_cause_forecast_12-23-2026.json`, SHA-256 frozen before GPU launch):**
  - `H35-1` (Rules out CUDA graphs): `vLLM(bf16, enforce_eager=True)` vs `PyTorch(bf16, sdpa)` still fails the `1.0%` gate on `3/3` models (`>= 3.0%`).
  - `H35-2` (Rules out SDPA): `vLLM(bf16)` vs `PyTorch(bf16, eager)` still fails the `1.0%` gate on `3/3` models (`>= 3.0%`).
  - `H35-3` (Exact `fp32` ground truth): BOTH `vLLM(bf16)` and `PyTorch(bf16)` diverge from exact `fp32` ground truth (`>= 2.0%` gate share), whereas BOTH `vLLM(fp16)` and `PyTorch(fp16)` match exact `fp32` truth within `< 0.5%` gate share (`>= 10×` closer to exact `fp32` than `bf16`).
