# Experiment 33 Live Results: Causal Theorem-Richness-Floored Strict GRPO (`A_rich3_s2`)

- **Date:** 12-23-2026
- **Status:** QUEUED / RUNNING on Sherlock (`$SCRATCH/rl4cv_sherlock/e29_causal/jobs_e29_e33.tsv`, `$0.00` API spend, `veribench@1.3`, `no DT`, D-013 test split sealed)
- **Frozen prospective forecast (SHA-256 frozen before job submission):** [forecasts/e33_richness_floor_forecast_12-23-2026.json](forecasts/e33_richness_floor_forecast_12-23-2026.json) (`sha256: 4f9a77d24156e95137f5b9815fad8a1880cb8035571614500eaeba736bc6053f`)

| Run | Arm & Intervention | Seed | Host / Partition | Slurm Job ID | Status |
|---|---|---:|---|---:|---|
| `A_rich3_s2` | Arm A strict + `--min-theorems 3` ($r_{\text{rich3}}$) | `2` | Sherlock `-p gpu` (`H100_SXM5 \| L40S`, 16 CPU, 96 GB, 16h) | **`56856537`** | SUBMITTED / QUEUED |

## Pre-Registered Success Criteria (`sha256: 4f9a77d2...`)
1. Prevents Exp 30A/D theorem-surface collapse on seed `2`: held-out `>= 3`-theorem strict pass@1 at update 48 rises from `0.28%` (`A_s2`) to `>= 25.0%` (mean theorems `>= 3.0`).
2. Preserves real functional gain (`>= 25.0%` end-to-end hidden behavioral pass on frozen Exp 12 v2 gold-reference unit tests) and keeps `fp16` mismatch gate `<= 1.0%` on every update.
