# Experiment 28 live results: Qwen3-4B Lean `ρ–H` probe (Phase 0 of L2 cross-scale test)

**Status:** RUNNING (submitted 12-23-2026 on Sherlock, `sanmi` account, `$0` API spend, `no DT`, test split unopened)
**Last updated:** 12-23-2026 00:55 CST

## Phase table

| Phase | Status | Details |
|---|---|---|
| Protocol lock & prospective forecast freeze | DONE | `PROTOCOL.md` locked; `forecasts/e28_probe_forecast_12-23-2026.json` frozen via `rl4cv.forecast.freeze_forecast` |
| Update-0 validation gate (`135 × 8`, seed 91) | IN PROGRESS | Submitted on Sherlock (`gen_gate_val` → `score_gate_val`) |
| Train probe 1 (`539 × 8`, seed 2801) | IN PROGRESS | Submitted on Sherlock (`gen_probe1` → `score_probe1`) |
| Train probe 2 (`539 × 8`, seed 2802) | IN PROGRESS | Submitted on Sherlock (`gen_probe2` → `score_probe2`) |
| Train probe 3 (`539 × 8`, seed 2803) | IN PROGRESS | Submitted on Sherlock (`gen_probe3` → `score_probe3`) |
| Collector & `(ρ, H)` cell analysis | PENDING | Runs `afterany` into `$SCRATCH/rl4cv_sherlock/expt_28_probe_results.tgz` |

## Slurm job IDs (Sherlock `$SCRATCH/rl4cv_sherlock/expt_28_qwen4b_probe/jobs_e28.tsv`)

Populated immediately upon submission below.

**TLDR-end:** [rl-4-code-verification: exp28 4B rho-H probe] Locked protocol and frozen prospective forecast for Qwen3-4B SFT 3×G=8 Lean `ρ–H` probe (Phase 0 of L2 multi-scale test); submitting overnight Sherlock chain (`$0` API spend, `no DT`).
