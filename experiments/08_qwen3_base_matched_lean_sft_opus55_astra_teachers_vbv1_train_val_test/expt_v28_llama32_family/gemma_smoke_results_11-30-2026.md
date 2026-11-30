# Gemma-3 smoke results (11-30-2026, read from Sherlock)

Own PyTorch/HF trainer (chunked lm_head loss) plus vLLM 0.30 image, Sherlock H100 80 GB, no agent harness, provider spend 0. AT-3575.
Smoke = 4 steps over the 8 longest examples (longest 17,221 tokens first), so peak memory is the worst case. Sources: sacct, runs_smoke/*/result.json and steps.csv, logs/ on Sherlock ($SCRATCH/rl4cv_sherlock/expt_v28_gemma_smoke).

| Run | Job | Result | Loss step 1 to 4 | Peak GPU | Notes |
|---|---|---|---|---|---|
| gemma-3-1b-pt sdpa, seed 20260830 | 53692825 | PASS, 1:46 | 1.1273, 0.9930, 1.0054, 1.0041 | 24.8 GiB | export loads in vLLM, gen smoke ran |
| gemma-3-1b-pt eager, seed 20260831 | 53692826 | PASS, 0:58 | 1.1273, 0.9932, 1.0056, 1.0037 | 36.0 GiB | eager costs 11 GiB more than sdpa |
| gemma-3-4b-pt sdpa, seed 20260830 | 53779920 | PASS, 4:13 | 0.5749, 0.5240, 0.5202, 0.5289 | 47.97 GiB GPU; host RSS 107 GB of 128 GB | fp32 params and grads on GPU, HostAdamW on CPU; 86 s for 4 steps; grad norm 14.3 at step 1, 2.5-2.8 after |
| gemma-3-4b-pt eager, seed 20260831 | 53779923 | FAIL, OOM in backward (8.27 GiB allocation, 54 GiB allocated) | none logged | n/a | eager attention at 17k tokens; side probe, sdpa is the design; not needed |
| gemma-3-4b first tries (full logits) | 53692827 / 53692828 | FAIL, OOM (16.82 GiB fp32 logits) | none | n/a | fixed by the chunked loss, see gemma_smoke_oom_fix_11-26-2026.md |

"Finite falling loss": 1B and 4B sdpa fall from step 1 to step 2 then stay within about 0.01 (4 steps at a 1e-6 to 3.85e-6 warmup, so only the first drop is expected to show). All values finite.

## vLLM load and generation
- 1B (53692830): vLLM loads the export (Gemma3ForCausalLM text-only); 6/6 cells; finish reasons stop 1, length 5 at the smoke's 1,024-token cap, mean 853 tokens. So "generations finish with stop" is NOT shown at a 1,024 cap (4 training steps, base model).
- 4B (53779926): FAILED, exit 1 after 45 s. Cause ours: the export is Gemma3ForConditionalGeneration, and vLLM looks for preprocessor_config.json next to the weights; trainer export (save_pretrained plus tokenizer) does not write it (`OSError: Can't load image processor for .../runs_smoke/gemma4b_s20260830/hf`).
- Fix (no change to train_v28.py, whose hash is pinned in prepare_receipt.json): gen_v28.sbatch copies preprocessor_config.json and processor_config.json from the pinned base snapshot into the export dir for gemma4b runs; SMOKE_MAXTOK (default 1024) lets the smoke use a longer cap. Resubmitted on Sherlock 11-30-2026 08:56 with SMOKE_MAXTOK=4096: 4B gen 54186495, 1B gen 54186499 (labels *_mt4096). Pending in the queue when this was written.

## Update 11-30-2026 10:10: generation smokes after the fix (4,096-token cap, 3 tasks x 2 samples, 4-step checkpoints)
- 4B gen 54186495: COMPLETED exit 0 in 3:10. vLLM resolves Gemma3ForConditionalGeneration and loads the export (the processor-file fix works). 6/6 cells, 18,755 tokens, 110 tok/s; finish stop 2, length 4 (truncated at 4,096). The one 1-token stop cell has no Lean block.
- 1B gen 54186499: COMPLETED exit 0 in 1:47. 6/6 cells, 17,371 tokens, 197 tok/s; finish stop 5, length 1.
- Reading: both exports load in vLLM and generations do stop on `<end_of_turn>`/`<eos>` (2/6 for the 4B, 5/6 for the 1B). With only 4 smoke steps the base models often run past 4,096 tokens, so the stop rate here is a plumbing check, not a quality measure.

## Open choice: keep all 1315 rows or drop the 2 long ones
The 4B fits at the 17,221-token worst case with sdpa: 47.97 GiB GPU peak of 80 GB, host RAM 107 of 128 GB. Recommendation: keep all 1315 rows (nothing in memory forces dropping the 2 long ones). The tight resource is host RAM for the 4B (107 of 128 GB); give real runs the 128 GB request or more.

## Still open
- Nothing blocking. 4B eager was not shown to fit; not required.
