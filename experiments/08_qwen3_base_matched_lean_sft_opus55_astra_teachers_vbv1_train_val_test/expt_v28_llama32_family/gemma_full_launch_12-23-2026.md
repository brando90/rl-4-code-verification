# V28 Gemma-3 full 3-seed SFT chain: launched on Sherlock (12-23-2026, no DT)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v28_llama32_family/gemma_full_launch_12-23-2026.md>

**TLDR:** Locked the Gemma-3 full-chain addendum in `PROTOCOL.md`, froze prospective forecast `forecasts/gemma3_full_forecast_12-23-2026.json` (`sha256: cccb143b...`, commit `fc29bd3f`), and submitted the isolated 61-job Sherlock chain (`$SCRATCH/rl4cv_sherlock/expt_v28_gemma_full`, `sanmi` account, `$0` API spend, `no DT`, test split sealed).

- **Models & revisions:** `unsloth/gemma-3-1b-pt @ 34a98bf3...` (GPU AdamW, 64G RAM) and `unsloth/gemma-3-4b-pt @ 52aba939...` (`HostAdamW`, 160G RAM), `V28_ATTN=sdpa`, `V28_MAX_SEQ=17408` (all 1,315 examples retained), seeds `20260830–20260832`.
- **Collector archive:** `$SCRATCH/rl4cv_sherlock/expt_v28_gemma_full_results.tgz` (Llama receipts untouched).
- **Slurm job IDs (`jobs_v28_gemma_full.tsv`):**

| Phase | Job ID |
|---|---|
| `train_gemma1b_s20260830` / `gen` / `score[0-7]` | `56805546` / `56805549` / `56805551` |
| `train_gemma1b_s20260831` / `gen` / `score[0-7]` | `56805554` / `56805556` / `56805558` |
| `train_gemma1b_s20260832` / `gen` / `score[0-7]` | `56805561` / `56805563` / `56805566` |
| `train_gemma4b_s20260830` / `gen` / `score[0-7]` | `56805572` / `56805577` / `56805578` |
| `train_gemma4b_s20260831` / `gen` / `score[0-7]` | `56805603` / `56805605` / `56805607` |
| `train_gemma4b_s20260832` / `gen` / `score[0-7]` | `56805610` / `56805612` / `56805617` |
| `collect` (`afterany`) | `56805619` |

**TLDR-end:** [rl-4-code-verification: exp08 v28 Gemma-3 full launch] Submitted 61-job 3-seed Gemma-3 1B & 4B Lean SFT replicate on Sherlock (`56805546`–`56805619`, `$0` API spend, `no DT`); pending in Slurm queue.
