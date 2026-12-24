# Experiment 28 live results: Qwen3-4B Lean `ρ–H` probe (Phase 0 of L2 cross-scale test)

**Status:** RUNNING (submitted 12-23-2026 on Sherlock, `sanmi` account, `$0` API spend, `no DT`, test split unopened)
**Last updated:** 12-23-2026 19:30 PST

## Phase table

| Phase | Status | Details |
|---|---|---|
| Protocol lock & prospective forecast freeze | DONE | `PROTOCOL.md` locked; `forecasts/e28_probe_forecast_12-23-2026.json` frozen (`sha256: af88b429...`) |
| Update-0 validation gate (`135 × 8`, seed 91) | **DONE — PASS** | `gen_gate_val` (`56805662`) + `score_gate_val[0-7]` (`56805663_0..7`, `8/8` JSONs, `0` unscored): **`108 / 1,080 = 10.00%` strict pass@1** (`31 / 135` pass@8 tasks, `no DT`, `veribench@1.3`), cleanly inside frozen forecast `[6.98%, 10.98%]` (`2.25×` stronger than Qwen3-1.7B's `4.44%`). **Confirmed unchanged by a `32G` re-score of `s2`, `s3`, `s5` (12-23 19:13 PST, array `56898953`): per-task outputs identical to the `16G` run, still `108 / 1,080`** |
| Train probe 1 (`539 × 8`, seed 2801) | QUEUED (`32G` mem hardened) | `gen_probe1` (`56805664`) → `score_probe1` (`56805665`, upgraded `16G -> 32G` via `scontrol`) |
| Train probe 2 (`539 × 8`, seed 2802) | gen TIMED OUT at 8 h, resubmitted 12-23-2026 17:54 PST | `gen_probe2` (`56805666`) hit the 8 h limit with `2,944 / 4,312` cells (`368 / 539` tasks) on disk; `score_probe2` (`56805667`) was cancelled unrun (`DependencyNeverSatisfied`). Rerun resumes from `raw.jsonl`: `gen_probe2r` (`56898317`, 5 h) → `score_probe2r` (`56898320`, 32G). See Incident below |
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


## Incident 12-23-2026: `gen_probe2` TIMEOUT and cancelled `score_probe2` (from sacct and logs)

What ran (`gen_probe_e28.sbatch`, frozen Exp 26 sampler, harness `rl4cv.veribench.generate` under vLLM `0.30.0` in the `vllm-openai_v0.30.0.sif` container): Qwen3-4B SFT `expt_v26/runs/4b_s20260830/hf`, `--samples 8 --thinking on --seed 2802 --stop-token '<|im_end|>' --max-tokens 12288 --temperature 0.6 --top-p 0.95 --top-k 20 --batch 128 --tensor-parallel-size 1 --gpu-memory-utilization 0.85`, 1x L40S (`sh04-01n12`), 8 CPUs, 48G, `-t 08:00:00`.

- **Why `gen_probe2` (`56805666`) timed out:** the wall limit was too short, not a fault. Started 09:42:04, `TIMEOUT` at 17:42:28 (`08:00:24`), exit code `0:0` for the job, batch step `CANCELLED 0:15` (SIGTERM from the timeout). Log shows normal vLLM progress to the end (no traceback, no OOM; `12.97 GB` max RSS of `48G`; the `0.64%` CPU efficiency is expected for a GPU-bound vLLM job, 1 busy GPU and idle CPUs). Throughput matched the gate: `18.83M` tokens in 8 h is about `654` tok/s (gate: `712` tok/s, `1,080` cells in `7,865 s`). The `4,312` cells at about `6,400` tokens each need about `11.7 h`; the `8 h` limit (protocol text said `6 h`) covered 68%.
- **What is on disk:** `gen/e28_probe2/raw.jsonl` has `2,944` valid rows, `368` tasks, each with all 8 samples (`23` full batches of 128; the last batch at `17:36:07 PST` UTC `01:36:07` was flushed, the in-flight batch was lost, about 6 min of work). `605` of the `2,944` cells truncated at `12,288` tokens. Nothing in `raw.jsonl` is corrupt.
- **`score_probe2` (`56805667`, array 0-7) killed tasks:** none ran. The array never started: it had `--dependency=afterok:56805666 --kill-on-invalid-dep=yes`, so when `gen_probe2` ended `TIMEOUT` Slurm cancelled all 8 pending tasks at `17:42:45` with `Reason=DependencyNeverSatisfied` (that is the `MaxSignal 9` in the Slurm summary mail). No Lean scoring cells were lost; no score outputs exist for probe 2.
- **Gate jobs `56805662` / `56805663` (completed 12-23 morning):** `gen_gate_val` COMPLETED `02:11:34`, `1,080 / 1,080` cells. `score_gate_val` tasks `_2`, `_3`, `_5` show `OUT_OF_MEMORY` at the `16G` limit (an oom_kill event in the batch step, the scorer script still returned `rc=0`) but all `8 / 8` score JSONs were written. **Re-scored 12-23-2026 at `32G`** (`rl4cv-e28-sc-gate-r32`, array `56898953`, tasks `2,3,5`, `sanmi`/`normal`, `-t 03:00:00`, same `score_probe_e28.sbatch`, frozen scorer `59059a20 --skip-tc`, no DT; the `16G` outputs were kept in `score/e28_gate_val/oom16g_backup/`). All three tasks again ended `OUT_OF_MEMORY` (MaxRSS `~32G`: `s2` `01:10:08`, `s3` `00:56:27`, `s5` `00:35:29`, the same wall times as at `16G`), and the scorer again returned `rc=0` and wrote all `135` per-task rows, `0` unscored. The per-task CSVs are identical to the `16G` run on every compared field (`IC_pp`, `IC_ap`, `TC`, `agent_compiles`, `scoring_status`, `submission_status`): `s2=13`, `s3=14`, `s5=13` (with `s0=14, s1=14, s4=13, s6=11, s7=16` this is `108 / 1,080 = 10.00%`). Reading: the oom_kill is not a missing-headroom problem (doubling the limit changed nothing and the kill came at the same time); one scorer subprocess grows without bound in these three tasks and is scored as a failure at either limit, so the gate figure is **not** low because of the `16G` limit. The victim process was not identified. Caveat: `score_probe[1-3]` (`32G`) may show the same oom_kill events on a few tasks; check `score_inventory.txt` row counts, not the Slurm state, when collecting.
- **Fix (R1, R2: free hardware, no idle holds, Slurm mail to brandojazz and brando.science):** resubmitted `gen_probe2r` `56898317` (`-t 05:00:00`, same command and seed `2802`, resumes via `done_cells`: `1,368` cells left, about `3.7 h` at the observed rate) and `score_probe2r` `56898320` (`afterok`, `32G`, `12 h`). `collect_e28` (`56805670`) now also waits on both (`afterany`). The still-pending `gen_probe1` (`56805664`) and `gen_probe3` (`56805668`) had the same `8 h` limit and would have timed out the same way; raised to `14:00:00` with `scontrol` (they stay in queue). Mail on all remaining e28 jobs now goes to both addresses. `timing.json` for `e28_probe2` will report only the resumed part's `wall_s`; the first 8 h segment is in `sacct` for `56805666`. Receipt rows appended to `jobs_e28.tsv` (`gen_probe2_rerun`, `score_probe2_rerun`).
