# Joint validation on matched H200 hardware (12-31-2026)

**Doc link:** <https://github.com/brando90/rl-4-code-verification/blob/main/experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/results.md>

**Status:** PARTIAL, H41B complete and H41A blocked (started 12-31-2026 00:04 CST)
**Last updated:** 12-31-2026 00:52 CST

**TLDR:** On H200 seed 2 the joint comparison favored centering by at least 32.59 points (95% task-group interval [23.90, 41.42] for the lower bound). This control changes both gating and scaling. The primary comparison has 0/4 fresh pairs.

The [protocol](PREREG.md) excludes the test split. The release check confirmed veribench@1.3 on main at 055833c155. The plan was committed at [bbd22fed](https://github.com/brando90/rl-4-code-verification/commit/bbd22fed8ad9d24be5b59d0475f333d3f0828fe4) before new scoring. The earlier queue generated the control before this plan.

| Phase | State | Coverage |
|---|---|---|
| Fresh standard and centered training | BLOCKED | 0/4 pairs. No idle H200 on skampere2 |
| Historical H200 gated seed 2 | DONE, generation only | 2,160/2,160 responses from the earlier queue |
| Archived Dr.GRPO | DONE | Reproduced 1,295/2,160 strict. Joint bounds 143–159/270 after 777 probe calls |
| New H200 control | DONE | 144/144 partitions, 2,160/2,160 strict scores and 270/270 audit slots. Joint bounds 48–55/270 |

## Primary comparison

As of 12-31-2026 00:26 CST, [all eight H200s were in use](expt_v1/results/capacity.json). The fresh comparison has 0/8 runs and 0/4 pairs. Each arm has a fixed cap of 6,144 training draws and 75,497,472 generated tokens. Each would use 2,160 validation draws and 270 joint checks. There is no paired estimate, interval or p-value. The [launcher](scripts/run_pairs.sh) passed its read-only preflight on skampere2. We left the earlier seed-3 trainer alone.

The [final inventory](expt_v1/results/capacity_final.json) at 00:48:17 CST preceded the 00:49:06 cutoff. All eight H200s were occupied. All Wave 4 CPU work had finished. There is no Wave 4 Slurm ID, GPU process or inference server. On skampere2 the pre-existing experiment 29 tmux session `h200-gpu5-v3-recover` had PID 1942170 in process group 2220723 and had logged update 11 of 48 for the gated seed-3 run. That independent queue remains with its owner. Do not count it as a fresh pair.

The next supervised session can check the original queue after the gateway check with this read-only command.

```bash
ssh brando9@skampere2.stanford.edu 'cd /lfs/skampere2/0/brando9/rl4cv_h200 && tail -1 e29/runs/B_strict_gated_s3/B_s3/log.jsonl && nvidia-smi'
```

See the [preflight and launch commands](expt_v1/cc.md#reproduce-the-run) for seeds 41–44. Run the preflight again when capacity changes. No scheduled retry.

## What the matched H200 control shows

**H41B met its criterion on one selected seed.** Dr.GRPO centers each group's rewards. The gated method also divides by the group standard deviation plus 0.0001, then zeros the advantages of groups without a strict success. Both ran on H200 hardware for 48 updates on seed 2. The choice of seed followed a failure under standard training. These results rule out needing different GPU models to see a gap on this seed. They cannot separate scaling from gating or estimate the average effect across training seeds.

We froze the comparison after generation and before scoring the new gated outputs. Earlier results, including the archived strict rate for Dr.GRPO, were known. We verified the archived scored rows against each original source and compiler record. We scored the gated outputs once and reran the joint checks on both arms. The two procedures differ in evaluation date and parallelism. All results are for veribench@1.3 validation without differential testing. The [machine-readable summary](expt_v1/results/summary.json) has full precision.

| Validation measure | Center only (Dr.GRPO) | Standardize and gate |
|---|---:|---:|
| Strict passes | 1,295/2,160 (59.95%) | 489/2,160 (22.64%) |
| Strict rate, 95% group interval | [51.96, 67.63]% | [17.94, 27.41]% |
| Tasks with any strict pass in 16 draws | 106/135 | 86/135 |
| Truncated responses | 24/2,160 | 7/2,160 |
| Initial compile timeouts, counted as failures | 0/2,160 | 7/2,160 |
| Strict passes on the first two draws per task | 159/270 | 55/270 |
| All hidden checks applicable and passed | 143/159 | 48/55 |
| Proof fails after erasure and both controls succeed | 153/159 | 52/55 |
| Individual checks passed, including partial suites | 1,687/1,687 | 611/611 |
| Joint passes, observed through best case | 143–159/270 | 48–55/270 |
| Unresolved joint draws | 16/270 | 7/270 |

Each of the 214 strict successes in the smaller panel had a unique task and source within its arm. Among the 16 unresolved centered draws, 10 were sensitive to erasure but lacked complete hidden checks and six had no usable target mapping or type. Among the seven unresolved gated draws, four were sensitive with incomplete checks, two lacked a usable mapping or type, and one failed the erasure control without theorems. Two initial compile timeouts affected this gated panel. They count as strict failures under the plan. The bounds apply only to unresolved joint checks after strict scoring. An erasure failure after both controls establishes dependence under this probe. It cannot establish that the proof covers every requirement.

| Difference in percentage points, centered minus gated | Estimate | 95% task-group interval |
|---|---:|---:|
| Strict, 16 draws per task | +37.31 | [31.65, 42.99] |
| Lower joint bound, (143 − 55)/270 | +32.59 | [23.90, 41.42] |
| Upper joint bound, (159 − 48)/270 | +41.11 | [32.75, 49.31] |

The joint difference ranges from +32.59 to +41.11 points under the missing outcomes. The two confidence intervals quantify sampling uncertainty for those endpoints separately. We resampled 100 validation groups in pairs 20,000 times with replacement, preserving each task's weight, and used the 2.5th and 97.5th percentiles. The lower endpoint of the interval for the conservative difference was +23.90 points, above the registered threshold of zero. This was the only inferential comparison. No separate p-value or multiplicity correction. The older prediction that both interventions would recover seed 2 remains failed on its original A4000 comparison (168/2,160). The separate seed-0 comparison remains unfavorable on the joint endpoint.

## Compiler failures and reference access

[Two nonzero probe exits](expt_v1/results/probe_failures.json) were outside the intended proof failures. For Dr.GRPO, 153/154 nonzero exits were failures after erasure with the original and theorem-free controls passing. The remaining exit was a type mismatch in the hidden-test adapter on the second draw for `humaneval_42_incr_list`. Only 11 of 14 checks could run and all 11 passed. This draw was already among the ten erasure-sensitive draws with incomplete tests. For gating, 52/53 were intended proof failures. The remaining exit was an unfold failure in the theorem-free control. Only 10 of 14 hidden checks applied, all passing. This was the one invalid control above. Neither case adds an extra draw.

The new gated scorer and both joint audits used only the same 135 hash-checked validation references. Both audits read the validation-only suite manifest, SHA-256 starting `46b2aa04`. For archived Dr.GRPO strict results, we read validation generations, scored rows, solution files and their compiler receipts and snapshots. We did not invoke a new strict scorer or load a reference index for this archive check. The original historical scoring predates this protocol. The 896-reference index accessed during Wave 3 was not used in these Wave 4 checks.

## Evidence and reproducibility

The [decode check](expt_v1/results/decode.json) verified the vLLM backend, checkpoint paths, generator settings and draw seeds on all 4,320 validation records. The archived and new scoring runs have 4,730 and 3,131 compiler invocations respectively. The two additional audits have 777 and 266 probe calls, including expected failures on erased code. The [hash list](expt_v1/results/receipts.sha256) binds all 15 original evidence files and the later diagnostic receipt. Run `python experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026/scripts/verify_numbers.py` at the repository root to reconstruct the summary from the scored rows. The [runbook](expt_v1/cc.md) covers the remote inputs. No new training or model generation, no test reference content or test predictions in this wave, and $0.00 in new charges.

**[Light QA](../../paper_latex/ICML_2027_RL4CV/qa/wave4_12-31-2026.md).** One Stanford Claude Opus 5.5 review (1 model, 1 stage) identified four reporting issues. We clarified selection, hardware and interval scope, reconciled every probe failure and documented reference access. The recomputed summary is unchanged. The four fresh pairs are still the only readiness decision.

**ICML 2027 form.** Yes, the paper analyzes newly generated model outputs. The H200 control plan preceded its new scores and followed generation. The private commit is identifiable. Leave the optional anonymous public registration URL blank. See [the frozen answer](PREREG.md#icml-2027-form).

## Training and scoring checks

As of 12-31-2026 00:20 CST, the [training records](expt_v1/results/training.json) show 48/48 updates on each arm, the same 539 prompt hashes and the same path to the Qwen3-1.7B supervised starting checkpoint on skampere2. The file currently at that path matches the registered hash. The original manifests omitted the starting weight digest, so we cannot independently attest to its historical contents. Each run generated 6,144 retained training draws. The gate run resumed from update 16. We used the last log row and last 128 draws per update, retaining 48 of 50 logged updates for gating and all 48 for centering. Two superseded update records do not add training replicates.

| Seed 2 on NVIDIA H200 | Center only (Dr.GRPO) | Standardize and gate |
|---|---:|---:|
| Generated training tokens | 13,331,147 | 21,087,309 |
| Unresolved training scores | 44/6,144 | 92/6,144 |
| Maximum token mismatch in one update | 0.1218% | 0.9772% |
| Updates over the 1% limit | 0/48 | 0/48 |
| Peak gradient norm | 0.1231 | 1.1187 |

Both use vLLM 0.30.0, PyTorch 2.13.0+cu130, Transformers 5.17.0 and TRL 1.16.0. The host trainer at 87598e19 differs from the tracked version in port defaults, an unused mode alias and the absence of the optional theorem floor (disabled in the tracked recipe). The previous appendix called 0.0737 the maximum gradient norm. It is the last eight-update mean. The maximum was 0.1231. Both training histories were already complete. We did not rerun baseline fitting or one-batch overfitting.

This wave checked both 135 × 16 grids, matching system and user prompt hashes. For the gated run we materialized a validation-only index after checking all 135 reference files against the split manifest. The frozen scoring script receives both this index and a partition of the validation pack. The joint audit reconstructs tests from those same files. Each partition contains 15 tasks at one draw index. The 600-second initial compile limit is unchanged.

[Companion document](https://docs.google.com/document/d/1TvlWon2UJFXfk8Ppk74wASK8TSEbsg3QHdgC83zgUJw/edit) · [Manuscript](../../paper_latex/ICML_2027_RL4CV/00_main_icml2027.pdf) · [Technical report](../../paper_latex/mega_tech_report/mega_tech_report.pdf)

**TLDR-end:** [rl-4-code-verification: Wave 4] The seed-2 check cannot replace the four fresh pairs.
