# Experiment 38 Protocol: Downstream Lean 4 RLVR Causal Impact of `bf16` vs. `fp16`

**Locked:** `12-25-2026` (before any `bf16` non-halting training update runs; `forecasts/e38_forecast.json` `sha256: 6c1dc93f96e24c6a63155a9875e0acb1236ff8b2fb7a9ed6cf208c01633cac98`).

## 1. Scientific Question
Experiments 20, 24, 32, and 35 established that colocated vLLM + PyTorch `bf16` training violates the `<= 1%` truncated-support log-probability consistency gate across `7/7` models / `5` families (`5.02%–13.87%` mismatch; `2.62%` at Exp 20 update 2) due to 7-bit `bf16` mantissa rounding, whereas `fp16` passes `7/7` (`0.028%–0.156%`). However, because Exp 20 halted at update 2, **no experiment has yet tested whether `bf16` mismatch causally degrades downstream Lean 4 RLVR accuracy** under DAPO-clipped importance-ratio-capped (`is_cap = 2.0`) GRPO.

## 2. Controlled Experimental Design
- **Starting checkpoint:** Identical Qwen3-1.7B-Base Lean SFT `step_658` (`4.26%` fresh `fp16` val pass@1, `4.44%` B200 gate).
- **Benchmark & splits:** `veribench@1.3` (`539` train tasks / `135` val tasks, `no DT`, `222`-task test split strictly sealed).
- **Matched baseline (already completed in Exp 25):** Arm A (`strict` `kernel_binary` reward, `fp16` forward + `fp32` CPU master weights + static loss scale `16,384`, lr `5e-6`, `16 × 8` rollouts/update, max `12,288` tokens, `48` updates):
  - `A_s2` (`fp16`, seed 2): **`61.06%`** val pass@1 at `u48` (`4,320` cells; `max_gate_share <= 0.14%`).
  - `A_s0..s2` (`fp16`, 3 seeds): `37.34%`, `54.26%`, `61.06%` (pooled `50.89%`).
- **Interventional treatment (`A_bf16_s2`, followed by `A_bf16_s0` if GPU time permits):**
  - Identical trainer (`train_e29.py`), identical Arm A `strict` `kernel_binary` reward, identical seed `2`, identical `539` train tasks, identical lr `5e-6`, `16 × 8`, `48` updates, checkpoints at `u16, u32, u48`.
  - **Single factor changed:** `--dtype bfloat16` (both vLLM sampling and PyTorch trainer forward pass in `bf16`, `fp32` CPU master weights) with `--gate-share 1.0` so per-update truncated-support logprob mismatch (`gate_share`) is **logged identically every update without halting**.
- **Evaluation:** Held-out `135`-task validation split (`16` samples/task = `2,160` cells, `no DT`, seed `91`, `0` unscored) at `u16, u32, u48`, compared via paired `100`-`group_id` cluster bootstrap against `A_s2` (`fp16`) and `gate_u0`.

## 3. Pre-Registered Hypotheses & Decision Rules
- **H38-1 (Persistent `bf16` mismatch across full RL):** `A_bf16_s2` violates the `1%` truncated-support mismatch gate (`gate_share > 0.01`) on `>= 90%` of its `48` updates (confirming mismatch is persistent, not transient).
- **H38-2 (Downstream pass@1 impact — two-sided decisive test):**
  - **Degradation confirmed** if `A_bf16_s2` `u48` held-out strict pass@1 trails `fp16` `A_s2` (`61.06%`) by `>= 10 pp` AND falls below the Exp 25 `fp16` Arm A range (`37.34%`) or stalls/collapses (`< 20%`).
  - **DAPO-clipping robustness confirmed (null on final pass@1)** if `A_bf16_s2` reaches `>= 37.34%` (inside the `fp16` Arm A envelope) despite persistent `> 1%` per-update mismatch.
  - Both outcomes are recorded verbatim regardless of direction.
