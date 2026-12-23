# Experiment 35: Mechanistic Root-Cause Ablation of `bf16` vs `fp16` Log-Probability Mismatch Against Exact `fp32` Ground Truth

- **Experiment ID:** `35_bf16_fp16_fp32_root_cause_ablation_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Mechanistically isolates WHY `7/7` models across `5` families fail `bf16` (`5.02%–13.87%`) and pass `fp16` (`0.028%–0.156%`) in Experiment 32 — ruling out vLLM CUDA graphs (`enforce_eager=True`), ruling out PyTorch SDPA vs eager attention, and measuring both vLLM and PyTorch directly against exact `fp32` PyTorch ground truth.
- **Hardware & Cost:** `mercury2` RTX A4000 GPUs `0, 1, 2` (`vLLM 0.30.0`, `PyTorch 2.13.0+cu129`, `$0.00` API spend, D-013 sealed test split untouched).
- **Frozen Forecast:** [forecasts/e35_root_cause_forecast_12-23-2026.json](forecasts/e35_root_cause_forecast_12-23-2026.json) (`sha256: 976c10dac0ea7b3f9713a7b2f9226599dc15663964f4da675280011b4a26b0e3`)
- **Files:** [PROTOCOL.md](PROTOCOL.md), [scripts/run_e35_ablation.py](scripts/run_e35_ablation.py), [results/qwen3_1p7b.json](results/qwen3_1p7b.json), [results/llama32_3b.json](results/llama32_3b.json), [results/smollm3_3b.json](results/smollm3_3b.json), [results.md](results.md).
