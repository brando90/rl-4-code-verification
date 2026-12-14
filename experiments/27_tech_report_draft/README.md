# Experiment 27: tech report draft — single-scale Lean test of the ρ–H law

**TLDR:** LaTeX technical report draft (`main.tex` → `main.pdf`, 9 pages) on whether the ρ–H environment-utility law transfers to Lean 4 code verification, at one scale (Qwen3-1.7B SFT `step_658`, VeriBench V1 D-013, Lean-checked strict pass@1). Exp 26 results are red `[E26: …]` placeholders until Exp 26 finalizes. **L2 (the repo's primary, cross-scale hypothesis) is not tested here.**

- Every number has a `% SRC: <repo path> :: <exact substring>` comment. `python scripts/check_sources.py <repo_root>` re-verifies them all and writes `qa/source_check.md` with resolved `file#Lnn` links. `qa/source_excerpts.md` holds the cited lines that the QA reviewers saw.
- Exp 26 numbers drop in automatically: `experiments/26_*/scripts/finalize.sh` runs `scripts/fill_e26_numbers.py <exp26_dir>` (→ `generated/e26_numbers.tex`, read by `main.tex` in place of `e26_placeholders.tex`), `scripts/make_figures.py <exp26_dir>` (→ `figures/*.pdf`), then pdflatex + bibtex. Inputs are `forecasts/e26_forecast.json` and `analysis/out/results_e26.json`. Both scripts were tested on mock outputs on 12-13-2026.
- Build by hand: `latexmk -pdf main.tex` (or `pdflatex main && bibtex main && pdflatex main && pdflatex main`).

## QA log
- 12-13-2026, ~23:05–23:30 PST: one factual-accuracy and overclaiming pass, reviewers Cursor CLI (`cursor-agent -p`, default model) and Gemini via `agy --model gemini-4-carbon --effort high`, both run from Brando's Mac. Prompt: `qa/qa_prompt_12-13-2026.md`. Outputs: `qa/qa_gemini_12-13-2026.md` and `qa/qa_cursor_12-13-2026.md`. **Both PASS-AFTER-FIXES.**
- Consensus fixes applied (v1→v2): toy Nights 4–5 corrected (the plain law also beat random, α added nothing, and "best on n3" was best); the full frozen Eq. 7 constructor ($C_0$, $H$ standardizers, $N_a/N_b$, fraction units); every verdict branch quoted, plus "L2 untested" in Section 6; Exp 18c regret units and the non-significance wording; the L1 criterion attributed to PLAN.md, not the paper; figure-plan errors; Exp 25 seed counts (2-seed gains; 3A vs 4B; 3v3 −16.25); cells rule (Stage A on probe 1, ρ>0, UNI overlap); the update-0 gate; added limitations (kernel-only/`--skip-tc`, theorem dropping, SFT overlap, small pools, one family/cap); bib author format and TODO title for the ICLR parent; abstract tense.
- Not adopted: Cursor's suggestion to drop the L5 row (it is now cited from PLAN.md instead), and listing every coauthor of the arXiv entries (left as "and others"; to do before submission).

## Still open (TODO markers in the PDF)
Coauthor list and order; the ICLR parent's exact title and authors; GRPO and VeriBench citations (the repo names none); further related work; conclusion (after Exp 26); a pipeline schematic and the Exp 25 seed-spread appendix figure.
