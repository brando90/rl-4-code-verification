# Experiment 33: Causal Theorem-Richness-Floored Strict GRPO (`A_rich3_s2`)

- **Experiment ID:** `33_theorem_richness_floor_causal_grpo_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Causally tests our `L4` specification-richness floor ($r_{\text{rich3}}(x) = \mathbb{1}[\text{kernel\_binary}(x)=1 \wedge n_{\text{thm}}(x)\ge 3]$) on the exact Exp 25 seed (`A_s2`) that compressed `>= 3`-theorem strict pass to `0.28%` (`12/4,320`, mean `1.35` theorems, `22.39%` target-def theorems) while reaching `61.06%` headline strict pass@1 (`54.44%` end-to-end hidden behavioral pass).
- **Compute & Hygiene:** Sherlock GPU Slurm (`H100_SXM5 | L40S`, Job ID **`56856537`**, `$0.00` API spend, `veribench@1.3`, `no DT`, D-013 `222`-task test split strictly sealed).
- **Files:**
  - [PROTOCOL.md](PROTOCOL.md)
  - [forecasts/e33_richness_floor_forecast_12-23-2026.json](forecasts/e33_richness_floor_forecast_12-23-2026.json) (`sha256: 4f9a77d24156e95137f5b9815fad8a1880cb8035571614500eaeba736bc6053f`)
  - Shared causal trainer: [../29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/scripts/train_e29.py](../29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/scripts/train_e29.py) (`--min-theorems 3`)
  - [results.md](results.md)
