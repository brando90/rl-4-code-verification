# 02B v2 SNAP rerun — Lean compile, weight hash, remaining blockers (11-29-2026)

**Doc link:** https://github.com/brando90/rl-4-code-verification/blob/main/experiments/02_rho_h_guided_lean_env_design_eval_vbv1_3_metrics/phase_b_prospective_2x2_forecast_check/expt_v2/prep_11-27-2026/r2_snap_rerun_11-29-2026.md

**TLDR:** On skampere1, the pinned `Qwen/Qwen3-1.7B-Base` revision `ea980cb0a6c2ae4b936e82123acc929f1cec04c1` was re-hashed, and the frozen VERINA 24-task panel was recompiled under Lean 4.22.0 (22/24 pass, same two failures as 10-06). This is **not** reference-proof acceptance. 16/24 original references still contain `sorry`; the two compile failures remain unknown. No forecast was frozen and no GPU mismatch baseline or 02B training job was launched. Config stays `PREPARED_NOT_ADMITTED`. Remaining Lean acceptance work is still lethan3's.

## Weight re-hash (skampere1, 21:00:53 America/Los_Angeles)

Host snapshot: `/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--Qwen--Qwen3-1.7B-Base/snapshots/ea980cb0a6c2ae4b936e82123acc929f1cec04c1`. `refs/main` is that same revision. SHA-256 of `model.safetensors` is `6df85b39330e5a425ee36253d0f894e4387e4f0a15b9c53cb467d668e6b3a841` (matches the Hub blob name). Full per-file hashes: `qwen3_1p7b_base_ea980cb0_sha256_11-29-2026.txt`. Experiment 08 VeriBench SFT checkpoints were not used.

## Lean 4.22.0 original-source compile (21:03:41–21:04:56 America/Los_Angeles)

Command (receipt written to a new directory; the frozen 10-06 receipt was not overwritten):

```bash
python3 .../compile_verina_external24.py \
  --manifest .../verina_external24_candidate_manifest_2026-10-06.json \
  --verina-root /lfs/skampere1/0/brando9/rl4cv_at3598/qa_review_evidence/verina_66b3ce5014edafb20cb26b87c681e7f31847249f \
  --lake-dir /lfs/skampere1/0/brando9/rl4cv_e01/rl-4-code-verification/external/veribench_scorer/veribench_dataset/lean_src \
  --out /lfs/skampere1/0/brando9/rl4cv_grok_11-29-2026/verina_compile_rerun_11-29-2026 \
  --timeout-seconds 30
```

The first attempt against `/lfs/skampere1/0/brando9/verina` failed because that tree is missing `reject_inputs.json`. The complete pin `66b3ce5…7249f` was used instead; the script hash-checked every frozen file before compiling.

- Lean: 4.22.0, commit `ba2cbbf09d4978f416e0ebd1fceeebc2c4138c05`
- Result: **22/24 pass**, **2/24 fail** (`verina_basic_9`, `verina_basic_49`, both `rc=1`), same split as the 10-06 receipt
- Machine-readable copy: `verina_compile_rerun_11-29-2026/results.json`

A source scan of the 24 `task.lean` files found `sorry` in 16 tasks and not in 8. The 8 without a `sorry` token are the six compile-passing references treated as kernel-honest plus the two compile failures (unknown). This scan is a diagnostic, not an allowed-axiom / non-vacuity acceptance receipt.

Compile pass is **not** proof acceptance. There is still no in-repo command that turns the 16 `sorry` references into theorems whose kernel axioms are only `propext`, `Classical.choice`, and `Quot.sound` and that pass the non-vacuity screen. That remains blocked on lethan3.

## Not done, and why

- **Forecast freeze:** not run. No new pre-RL ρ/H probe was measured, and a prediction must not be invented. `forecast_freeze_11-27-2026.py` was not called with `--commit-freeze`.
- **Mismatch / Lean-throughput baseline:** not launched. 02B is still not admitted without accepted references; a 1-GPU baseline would also need an agent-sync claim first. At the R1 inventory, skampere3 GPUs 4–7 were exclusive-idle B200s and could host a later one-GPU measurement.
- **`production_config_11-27-2026.json`:** left `PREPARED_NOT_ADMITTED`. The frozen 10-06 readiness manifest was not edited.

**TLDR-end:** [rl4cv: 02B v2 SNAP 11-29] Weights re-hashed at ea980cb0; Lean 4.22 recompile still 22/24 pass; 16/24 sorry references block acceptance; no forecast and no 02B GPU job.
