# Experiment 33 Protocol: Causal Theorem-Richness-Floored Strict GRPO (`A_rich3_s2`)

- **Experiment ID:** `33_theorem_richness_floor_causal_grpo_start_23Dec2026`
- **Date:** 12-23-2026
- **Project Goal Link:** Directly tests our causal L4 remedy for the specification-surface compression discovered in Experiment 30A/30B — where strict-reward `A_s2` achieved `61.06%` headline strict pass@1 (`54.44%` end-to-end hidden behavioral pass, `1,749/1,749` unseen gold tests) yet collapsed `>= 3`-theorem strict pass to `0.28%` (`12/4,320`, mean `1.35` theorems, `100%` empty `<think>`).
- **Intervention:** Exact matched Exp 25 Arm A strict GRPO recipe on the exact theorem-compressing seed (`seed = 2`, `step_658`, `539` train tasks, `fp16`, `lr = 5e-6`, `48` updates, `--save-at 16,32,48`, `no DT`, `veribench@1.3`, test split sealed, `$0.00` paid API spend) with a single surgical reward modification (`--min-theorems 3`):
  $$r_{\text{rich3}}(x) = \mathbb{1}[\text{kernel\_binary}(x) = 1 \;\wedge\; n_{\text{thm}}(x) \ge 3].$$
- **Compute:** Sherlock GPU Slurm (`H100_SXM5` / `L40S`, `-c 16`, `--mem=96G`, `-t 16:00:00`).
- **Pre-Registered Forecast:** SHA-256 frozen in `forecasts/e33_richness_floor_forecast_12-23-2026.json` BEFORE job submission.
