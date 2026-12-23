# Experiment 32: Cross-Family & Cross-Scale `bf16` vs `fp16` Colocated vLLM-vs-PyTorch Log-Probability Mismatch Matrix

- **Experiment ID:** `32_cross_family_bf16_fp16_logprob_mismatch_matrix_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Answers Reviewer 2's generality objection against our Exp 20/24 `bf16` vs `fp16` numerics gate — proving across **7 models spanning 5 distinct architectural families** (`Qwen3`, `Qwen2.5`, `Llama-3.2`, `SmolLM3`, `Granite-3.3`, `0.6B–4B` parameters) on **NVIDIA RTX A4000 (Ampere)** that colocated vLLM-vs-PyTorch `bf16` truncated-support log-probability mismatch is a **universal cross-family RLVR pathology**, and matching `fp16` cures it universally (`58.7×–317.8×` reduction).
- **API Spend:** `$0.00` (local `mercury2` GPUs `0–6`, offline HuggingFace snapshots, D-013 test split untouched).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [forecasts/e32_mismatch_forecast_12-23-2026.json](forecasts/e32_mismatch_forecast_12-23-2026.json) (`sha256: 97e32f50...`)
  - [scripts/run_mismatch_cell.py](scripts/run_mismatch_cell.py)
  - [results/](results/) (`14` paired JSON artifacts: `7` models × `2` dtypes)
  - [results.md](results.md)

## Headline Result (12-23-2026): **7 / 7 Models & 5 / 5 Families Fail `bf16` (`5.02%–13.87%`); 7 / 7 Pass `fp16` (`0.028%–0.156%`, `58.7×–317.8×` Cut)**

Every model was audited under the exact Exp 20/24/25/26 GRPO sampling contract (`T=0.6`, `top_p=0.95`, `top_k=20`, `logprobs_mode="processed_logprobs"`, `logprobs=0`, `32` prompts × `G=4` = `128` sequences, `32,768` tokens/cell on RTX A4000, `vLLM 0.30.0`, `PyTorch 2.13.0+cu129`). All pre-registered hypotheses (**H32-1**, **H32-2**, **H32-3**) **PASS 100%**.
