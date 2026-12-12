# VERINA reference-proof repair, acceptance package (AT-3834, 12-11-2026)

Repairs the 16 forbidden-sorryAx and 2 compile-failing frozen VERINA external-24 reference proofs under Lean 4.22.0. Six tasks already compiled kernel-honest and are byte-identical to the original.
Receipt: `ACCEPTANCE_RECEIPT_12-11-2026.json` (written beside results/; training_readiness_manifest_2026-10-06.json untouched).

- Result: 24/24 verify PASS (compile rc 0, kernel axioms within propext/Classical.choice/Quot.sound, frozen regions identical, non-vacuity probes); 18/24 repaired, 6/24 unchanged.
- Decontamination: 0 exact, 0 near (Jaccard >= 0.7 on word 5-grams) against 1795 protected items.
- Prover: Codex CLI gpt-6-astra (Vals and Stanford plans alternating, high effort); per task in the receipt.
- Reviews of the landed repairs: Codex family = Codex CLI gpt-6-astra, high (Vals plan): 11 ACCEPT, 13 ACCEPT_WITH_NOTES; Claude family = Claude Code CLI claude-opus-5-5 (Stanford plan): 6 ACCEPT, 18 ACCEPT_WITH_NOTES. No cheats found by either; notes are file-local simp attributes and pre-existing spec/description mismatches (adv_12, adv_48, adv_53, adv_71, basic_49, basic_9, basic_104), not proof defects.
- Logs are committed with `git add -f`; personal email addresses in CLI headers are redacted.
- `scripts/` holds verify.py, run_prover.py, run_review.py, decontam.py, kernel_axioms_pinned.py.
