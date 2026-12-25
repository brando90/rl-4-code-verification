# Experiment 38: Downstream RLVR Causal Impact of `bf16` vs. `fp16` Log-Probability Mismatch

- **Start date:** `12-25-2026`
- **Project goal link:** Directly tests whether the `5%–14%` `bf16` vLLM-vs-PyTorch log-probability mismatch isolated in Exps 20, 24, 32, and 35 actually degrades or collapses downstream Lean 4 GRPO pass@1 when training is allowed to proceed without the `1%` mismatch halt gate (`veribench@1.3`, `no DT`, `222`-task test split strictly sealed, `$0.00` paid API spend).
- **Pre-registered protocol:** [PROTOCOL.md](PROTOCOL.md)
- **Frozen forecast:** [forecasts/e38_forecast.json](forecasts/e38_forecast.json) (`sha256: 6c1dc93f96e24c6a63155a9875e0acb1236ff8b2fb7a9ed6cf208c01633cac98`, locked before any `bf16` run).
