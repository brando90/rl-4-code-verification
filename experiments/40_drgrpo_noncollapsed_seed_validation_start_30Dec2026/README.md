# Dr.GRPO on a successful validation seed (12-30-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026/README.md>

**TLDR:** Experiment 40 checks whether removing group standard deviation scaling helps outside previously failed seeds.

As of 12-30-2026. The active ICML paper and numerical checks depend on this folder. See [the fixed plan](PREREG.md), [execution protocol](PROTOCOL.md) and [live results](results.md).

## Reproduce the fixed comparison

From this folder, run `python scripts/verify_numbers.py`. It reads the per-draw receipts in [expt_v1/results](expt_v1/results), checks the frozen plan and the historical comparator, and recomputes the primary test and diagnostics. To reproduce from the cluster archives, use the paths below. Preserve completed files.

1. On skampere2, use `experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/scripts/harvest_e29c_live.py` with `/lfs/skampere2/0/brando9/rl4cv_h200/e29/runs/B_drgrpo_s0/B_s0/{log,rollouts}.jsonl`. From the H200 root verify [training.sha256](expt_v1/results/training.sha256). Training used the H200 trainer with SHA-256 `87598e19f2944455077aeabd572af8f52456e16d0354d7102e39dbd663bfaa88`. It predates the optional theorem floor. The reward transformation matches experiment 29 for arm B.
2. On skampere1, run the following from the repository root with the archived validation pack and Lean 4.22.0 environment. The scripts use no GPU. The runner checks all saved prompt hashes and validation IDs before calling the logged scorer. Existing shards are reused. The audit keeps full compiler streams, source and status in the experiment's `probes/` folder on the host.

```bash
e=experiments/40_drgrpo_noncollapsed_seed_validation_start_30Dec2026
r=/lfs/skampere1/0/brando9/rl4cv_e40_471ce33b
export PYTHONPATH="$PWD/$e/scripts:$(echo "$PWD"/experiments/26_*/scripts):$(echo "$PWD"/experiments/39_*/scripts)"
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 "$e/scripts/score_seed0.py" && python3 "$e/scripts/audit_seed0.py"
```

3. Compare the host's `standard.csv`, `dr.csv`, `audit.csv`, `provenance.json` and `audit_provenance.json` with the receipts. Source text, generated completions, weights and compiler logs remain on SNAP. The CSV fields identify the task, sample index, group, binary outcome and diagnostics. The 270-row audit includes failed draws so that the denominator remains fixed. The experiment never trains or generates during reproduction.

For a cutoff snapshot on skampere1 run `python3 "$e/scripts/check_receipts.py" --snapshot`. It archives all finished validation shards and returns their IDs, counts and digests without running a statistical test. After scoring finishes, omit the flag to check every captured source, setup file and compiler stream against the recorded hashes. A compile timeout is a failed compile in the frozen strict scorer. An invalid erasure control or an erasure timeout leaves proof dependence unknown.

The original process stopped before draw index 14 emitted a CSV. On a preserved interrupted run only, execute `python3 "$e/scripts/recover_shard.py"` before the scoring driver. The utility refuses to replace a completed result. This repeat divides independent tasks among workers. Validation scores use only one recorded outcome per task and draw. The frozen CLI indexes the entire public reference directory before scoring the allowlisted tasks.
