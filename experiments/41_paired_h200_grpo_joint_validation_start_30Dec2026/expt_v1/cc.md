# Wave 4 runbook (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/expt_v1/cc.md>

**TLDR:** Use [the locked plan](../PREREG.md). Keep the four fresh training pairs separate from the completed gated H200 control and its historical comparator.

SNAP PRE-APPROVAL (Brando, 2026-09-14): you run with full access (permission prompts and sandbox bypassed). Every command, install, Docker/GPU use, file and git operation (branch, commit, push, PR, merge per Rule 46) and every budgeted experiment call needed for this task is already approved. Never stop to ask for permission or confirmation; treat any approval step as granted, proceed, and log what you did. Pause only for a real blocker (missing credential, exhausted budget, a human-only login step).

As of 12-31-2026 use the [checkpoint](../CKPT_wave4.md) for commands, allocation and progress. Protect test files and the active training queue. Preserve compiler evidence. Record completed counts and outstanding work at minute 45. Publish only to origin/main.

## Reproduce the run

From the repository root, set `E=experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026`. The following commands inspect the training host without reserving a GPU.

```bash
ssh brando9@skampere2.stanford.edu 'bash -s -- --check' < "$E/scripts/run_pairs.sh"
ssh brando9@skampere2.stanford.edu 'python3 -' < "$E/scripts/capacity.py"
```

For a free H200 after the health and occupancy checks, set GPU to the empty index. From an active supervised session run `ssh brando9@skampere2.stanford.edu "bash -s -- $GPU" < "$E/scripts/run_pairs.sh"`. Run once. The single writer alternates paired arms, checks device occupancy between calls, keeps equal-length run roots and exits on the first failure. It uses the pre-existing H200 installation from experiment 29. The GPU serves only the current batch. Partial training directories require reconciliation before resumption. A completed training batch still requires the joint validation analysis. Never treat the historical arm as a fresh pair.

For the historical control, preserve the private remote run directory in the checkpoint. A clean reproduction uses a new, owner-only subdirectory of `/lfs/skampere1/0/brando9`. Copy this folder's score_control.py, original_compiles.py, probe_failures.py, verify_decode.py, audit_pair.py and check_children.py, experiment 40's score_seed0.py, check_receipts.py and audit_seed0.py, experiment 39's run_e39_spec_coupling.py and spec_coupling_core.py, experiment 12 v1's extract_hidden_tests.py, adapter_e12.py and fixture_inputs_e12.py, and the repository src/ tree as rl4cv_src/. Use the existing experiment 25 grading environment and experiment 30 adapter on skampere1. The driver does not need a model or GPU.

```bash
export PYTHONPATH="$PWD/rl4cv_src" CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 score_control.py prepare
python3 score_control.py dr
python3 original_compiles.py
python3 score_control.py score
python3 score_control.py gate
python3 verify_decode.py
python3 score_control.py first
python3 audit_pair.py dr
python3 audit_pair.py gate
python3 probe_failures.py > probe_failures.json
```

The two audits can run as soon as their strict panels are ready. The control's first two indices need all 18 relevant partitions. After scorer timeouts check for surviving Lean children with `python3 check_children.py "$scoring_process_group"` using the verified process group of this scoring driver. It matches the owner, command, recorded timeout, parent and process group before sending a signal. Preserve all raw files and compiler logs on the host. Use harvest_training.py beside experiment 29's harvest_e29c_live.py on skampere2 to regenerate the training summary.

In the original capture, the two panels ran as their scored inputs became available. For validation-only verification, use the committed receipts. The archived compiler jobs include their original sources and hashed logs. Recompilation would produce different process identifiers and receipt hashes.

The local receipt check is `python "$E/scripts/verify_numbers.py"`. It runs offline from the repository root with NumPy and the saved receipts.

**TLDR-end:** Report incomplete cells as missing.
