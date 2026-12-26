# Experiment 33 Live Results: Causal Theorem-Richness-Floored Strict GRPO (`A_rich3_s2`)

- **Date:** 12-26-2026
- **Status:** PARTIAL (`26 / 48` updates logged on SNAP `skampere1` A100 before external GPU-2 memory contention triggered a vLLM `cumem` OOM; `ckpt_u008`, `ckpt_u016`, `ckpt_u024` saved; Sherlock `56856537` Duo-gated; `$0.00` API spend, `veribench@1.3`, `no DT`, D-013 test split sealed)
- **Frozen prospective forecast (SHA-256 frozen before job submission):** [forecasts/e33_richness_floor_forecast_12-23-2026.json](forecasts/e33_richness_floor_forecast_12-23-2026.json) (`sha256: 4f9a77d24156e95137f5b9815fad8a1880cb8035571614500eaeba736bc6053f`)
- **Receipt:** [results/e33_arich3_s2_26u_receipt.json](results/e33_arich3_s2_26u_receipt.json)

| Run | Arm & Intervention | Seed | Host | Status | Updates | Max Gate |
|---|---|---:|---|---|---:|---:|
| `A_rich3_s2` (Sherlock) | Arm A strict + `--min-theorems 3` ($r_{\text{rich3}}$) | `2` | Sherlock `-p gpu` (`56856537`) | SUBMITTED (Duo gated) | — | — |
| `A_rich3_s2` (SNAP) | Arm A strict + `--min-theorems 3` ($r_{\text{rich3}}$) | `2` | SNAP `skampere1` GPU 2 (A100-80GB) | **PAUSED AT `u26`** (external GPU-2 OOM) | `26 / 48` (`13.50M` tok) | **`0.1098%`** (`0` non-finite) |

## Observed 26-Update Trajectory (`A_rich3_s2`, SNAP A100)
- `u01–08`: `5.47%` (`56/1,024` `>=3`-thm strict), `20/128` active groups, `trunc=17.68%`, `grad=0.0423`, `max_gate=0.0880%`
- `u09–16`: `7.81%` (`80/1,024`), `24/128` active groups, `trunc=14.26%`, `grad=0.0488`, `max_gate=0.0691%`
- `u17–24`: `3.91%` (`40/1,024`), `16/128` active groups, `trunc=8.69%`, `grad=0.0471`, `max_gate=0.1098%`
- `u25–26`: `0.00%` (`0/256`), `0/32` active groups, `trunc=12.50%`, `max_gate=0.0890%` (vLLM `cumem` OOM at `u27` wakeup when another process consumed `47 GiB` on shared GPU 2)

**Interim observation:** Enforcing $n_{\text{thm}} \ge 3$ directly from update 0 passed the `fp16` mismatch gate cleanly (`0/26` violations, `max_gate = 0.1098%`) but did not trigger an early takeoff through `u26` (stalling around `3.9%–7.8%` vs. unconstrained `A_s2`'s `21.5%` in `u17–32`), suggesting a harsh zero-floor from step 0 may suppress early signal unless phased in after warm-up (to be tested to `u48` once GPU 2 frees).
