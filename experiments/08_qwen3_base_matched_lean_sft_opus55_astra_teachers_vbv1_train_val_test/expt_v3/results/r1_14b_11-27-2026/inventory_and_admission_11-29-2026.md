# Experiment 08 version 3 — 14B SNAP inventory and admission (11-29-2026)

**Doc link:** https://github.com/brando90/rl-4-code-verification/blob/main/experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test/expt_v3/results/r1_14b_11-27-2026/inventory_and_admission_11-29-2026.md

**TLDR:** Fresh SNAP inventory at 21:06 America/Los_Angeles on 11-29-2026 failed the official `admit_node` gate. R1 (four Qwen3-14B-Base validation rungs) was **not launched**. skampere3 had four exclusive idle B200s (GPUs 4–7), not eight. skampere2 had no exclusive idle H200s. A100-80GB on skampere1 is refused. Locked `PROTOCOL.md`, the frozen forecast, and the 12,960 measured cells were left untouched.

**Authorization:** Brando's 11-27 and 11-29 go-ahead covers a launch only after a fresh inventory and an agent-sync claim. The inventory was taken; the claim for a launch was not filed because the gate failed.

## Inventory (21:06 America/Los_Angeles)

| Host | Class | Disk `/lfs/<host>/0` | Exclusive idle GPUs | Occupied by (do not kill) |
|---|---|---|---|---|
| skampere3 | 8× B200 (183,359 MiB) | 84T, 870G free, 99% | 4, 5, 6, 7 (182,632 MiB free, used 0) | GPU 0,3: `srivats+` vLLM TP0/TP1 since 11-24 17:45; GPU 1: `alexspan` LoRA; GPU 2: `rschaef` poisonpt |
| skampere2 | 8× H200 (143,771 MiB) | 56T, 12T free, 79% | none | `ericc27` vLLM + expk.rl2 on GPUs 0,2–5 (since 11-25); `rschaef` tokeval on GPUs 1,6,7. GPU 4/5 memory was moving during 20:57–21:07 but foreign PIDs stayed. |
| skampere1 | 8× A100-80GB (refused for this rank) | 56T, 7.6T free, 86% | none | `rschaef` sampling_confounds on 0,2–7; GPU 1 has Zip-Mix Exp04 v2 PID 1805037 (claimed, not touched) plus a `rschaef` process |

Floors in the 11-27 plan: every one of eight GPUs exclusive, `used_mib == 0`, `free_mib >= 163840` (B200) or `>= 122880` (H200). Machine-readable rows: `inventory.json`. Official gate output: `admission.json` (`admitted: false`).

## Sherlock (via `sherlockctl`, no Duo)

At 20:56 America/Los_Angeles: `54133409_[0-11]` `jr1-e07` PENDING on `gpu` (Antigravity unified-training Exp 07) and `48402562` `sherlock-agent-bridge` RUNNING on `service`. No ub9sc `xf-*` or Gemma-smoke jobs were in the queue. Nothing was cancelled. Sherlock H100/L40S is not an R1 fallback.

## Decision

Do not start `train_continuation.sh`. Re-inventory later; if eight exclusive B200s or H200s appear, claim in `brando90/agent-sync` `assistants/experiment-claims.md` first, set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`, and launch E-335 → E-667 → R-334 → R-658 as written in the 11-27 plan.

**TLDR-end:** [rl4cv: R1 11-29 inventory] Admission failed: 4/8 B200s free on skampere3, 0/8 H200s free on skampere2, A100 refused; no 14B job started.
