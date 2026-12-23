# Experiment 26 live in-loop training telemetry audit (12-23-2026, PRE-EVALUATION — NOT held-out verdict)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013/TELEMETRY_AUDIT_12-23-2026.md>

**Date:** 12-23-2026 | **Caveat:** Every number below is **in-loop training telemetry** from `runs/<ENV>_s<seed>/A_s<seed>/log.jsonl` on `skampere3` before held-out validation evaluations (`135 × 16`) complete. **No L1 or L3 verdict is claimed here**; held-out verdicts require ≥ 2–3 complete evaluated seed waves per `PROTOCOL.md §5`, labeled "post-probe amended (A12)".

## In-loop training telemetry across all 5 started runs (frozen budget `C = 18,391,040` tokens)

| Run | Eq. 7 frozen `Û` (rank) | Updates done | Tokens (`% of C`) | Active groups (zero-active updates) | Trained seqs | First-5 → Last-5 train `mean_strict` | First-5 → Last-5 tok/rollout | First-5 → Last-5 trunc rate | Max mismatch gate (`≤ 0.01`) | Status on 12-23-2026 |
|---|---|---|---|---|---|---|---|---|---|---|
| `LL_s0` | `+10.70 pp` (#1) | `18` | `19,286,539` (`104.9%`) | `1` (`17 / 18`) | `8` / `2,304` (`0.35%`) | `0.00% → 0.00%` | `8,168 → 8,680` | `40.8% → 45.8%` | `0.000686` | Training 100% COMPLETE; queued first for val eval (A14+A15) |
| `LH_s0` | `-6.31 pp` (#4) | `42` | `14,549,457` (`79.1%`) | `345` (`0 / 42`) | `2,760` | `7.81% → 73.12%` | `4,218 → 1,350` | `13.3% → 0.0%` | `0.000891` | Resuming from `state_latest` (`u40`, `14.23M` tok) |
| `HH_s1` | `-7.51 pp` (#5) | `44` | `7,942,872` (`43.2%`) | `308` (`0 / 44`) | `2,464` | `26.56% → 78.59%` | `2,922 → 880` | `2.2% → 0.0%` | `0.000945` | Resuming from `state_latest` (`u40`, `7.49M` tok) |
| `HH_s0` | `-7.51 pp` (#5) | `6` | `2,035,588` (`11.1%`) | `48` (`0 / 6`) | `384` | `24.53% → 29.06%` | `2,812 → 2,376` | `3.0% → 2.0%` | `0.000936` | Pre-A13 crash at u7 (no ckpt); restarts from u0 with A13 fix |
| `UNI_s0` | `-4.71 pp` (#3) | `5` | `3,666,528` (`19.9%`) | `8` (`0 / 5`) | `64` | `4.84% → 4.84%` | `5,729 → 5,729` | `20.2% → 20.2%` | `0.000736` | Pre-A15 OOM at u5 (no ckpt); restarts from u0 |

## Mechanism observation (pending held-out validation verification)

- **Mismatch gate stability:** Every update across all 5 runs (115 updates total) passed the `≤ 1%` fp16 truncated-support log-prob mismatch gate by more than an order of magnitude (`max_gate_share <= 0.000945`), confirming Exp 24's fp16 fix holds on B200.
- **Sharp signal-starvation contrast:** Under frozen math-fit Eq. 7 coefficients (`b_ρ < 0`, `b_H > 0`), `LL` (`ρ = 0.179, H = 0.006`) is forecast #1 (`+10.70 pp`) and `HH` (`ρ = 55.91, H = 0.401`) is forecast last (`-7.51 pp`). In training, however, `LL_s0` exhausted its entire `18.39M`-token budget in 18 updates with only **1 active group (8 trained sequences total)** and `45.8%` truncation, while `HH_s1` and `LH_s0` sustained `0` zero-active updates, >2,460 trained sequences each, and rose to `73%–79%` in-cell training strict pass rate (`86.7%` at `HH_s1` u44) with `0.0%` truncation. Held-out validation evaluations (`135 × 16`) will establish whether this massive in-loop contrast transfers to held-out VeriBench validation pass@1 (testing L1 and L3).

**TLDR-end:** [rl-4-code-verification: exp26 telemetry audit] Recorded live in-loop training telemetry for all 5 started Exp 26 runs (all 115 updates pass mismatch gate `<= 0.000945`; `LL_s0` starved at `1` active group over 100% budget while `LH_s0`/`HH_s1` reached `73%–79%` train strict); held-out validation verdicts remain pending.
