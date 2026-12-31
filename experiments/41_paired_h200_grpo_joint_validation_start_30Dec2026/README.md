# Paired H200 training and joint validation (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/README.md>

**TLDR:** Does removing group scaling from smooth rewards improve behavior and proof dependence together? The [plan](PREREG.md) separates four fresh pairs from a selected seed-2 control.

As of 12-31-2026, [the matched H200 control](results.md) gives 143–159 versus 48–55 joint passes out of 270 on seed 2. The lower difference was +32.59 points (95% group interval [23.90, 41.42]). Both scaling and gating changed. All eight H200s were occupied, so 0/4 fresh pairs ran. [Checkpoint](CKPT_wave4.md) · [Frozen forecast](forecasts/paired.json) · [Protocol](PROTOCOL.md). This folder remains a live dependency of the paper and the prospective seed comparison. All results use veribench@1.3 validation. No formal specification coverage judge or test evaluation.
