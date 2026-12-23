# Experiment 28 live results: Qwen3-4B Lean `ρ–H` probe (Phase 0 of L2 cross-scale test)

**Status:** RUNNING (submitted 12-23-2026 on Sherlock, `sanmi` account, `$0` API spend, `no DT`, test split unopened)
**Last updated:** 12-23-2026 11:48 CST

## Phase table

| Phase | Status | Details |
|---|---|---|
| Protocol lock & prospective forecast freeze | DONE | `PROTOCOL.md` locked; `forecasts/e28_probe_forecast_12-23-2026.json` frozen (`sha256: af88b429...`) |
| Update-0 validation gate (`135 × 8`, seed 91) | **DONE — PASS** | `gen_gate_val` (`56805662`) + `score_gate_val[0-7]` (`56805663_0..7`, `8/8` JSONs, `0` unscored): **`108 / 1,080 = 10.00%` strict pass@1** (`31 / 135` pass@8 tasks, `no DT`, `veribench@1.3`), cleanly inside frozen forecast `[6.98%, 10.98%]` (`2.25×` stronger than Qwen3-1.7B's `4.44%`) |
| Train probe 1 (`539 × 8`, seed 2801) | QUEUED (`32G` mem hardened) | `gen_probe1` (`56805664`) → `score_probe1` (`56805665`, upgraded `16G -> 32G` via `scontrol`) |
| Train probe 2 (`539 × 8`, seed 2802) | QUEUED (`32G` mem hardened) | `gen_probe2` (`56805666`) → `score_probe2` (`56805667`, upgraded `16G -> 32G` via `scontrol`) |
| Train probe 3 (`539 × 8`, seed 2803) | QUEUED (`32G` mem hardened) | `gen_probe3` (`56805668`) → `score_probe3` (`56805669`, upgraded `16G -> 32G` via `scontrol`) |
| Collector & `(ρ, H)` cell analysis | PENDING | Runs `afterany` into `$SCRATCH/rl4cv_sherlock/expt_28_probe_results.tgz` |

## Slurm job IDs (Sherlock `$SCRATCH/rl4cv_sherlock/expt_28_qwen4b_probe/jobs_e28.tsv`)

| Phase | Job ID |
|---|---|
| `gen_gate_val` / `score_gate_val[0-7]` | `56805662` / `56805663` |
| `gen_probe1` / `score_probe1[0-7]` | `56805664` / `56805665` |
| `gen_probe2` / `score_probe2[0-7]` | `56805666` / `56805667` |
| `gen_probe3` / `score_probe3[0-7]` | `56805668` / `56805669` |
| `collect` (`afterany`) | `56805670` |

**TLDR-end:** [rl-4-code-verification: exp28 4B rho-H probe] Locked protocol (`fc29bd3f`), froze prospective forecast (`af88b429...`), and submitted 37-job Qwen3-4B SFT 3×G=8 Lean `ρ–H` probe on Sherlock (`56805662`–`56805670`, `$0` API spend, `no DT`).
