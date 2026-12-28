# Publishability of rl-4-code-verification (as of 12-13-2026, Sun 13 Dec 2026)

**TLDR:** Not publishable yet as a paper on the main hypothesis, because the main hypothesis (L2, [`docs/PLAN.md` line 53](../../docs/PLAN.md#L53)) has never been tested in Lean. A Stanford SDR deposit (PURL, optional DOI, discoverable in SearchWorks if the collection is cataloged) is open to any Stanford affiliate with no peer-review bar (collection rules and any review workflow still apply). An honest technical report could go there now. An arXiv preprint becomes reasonable once Exp 26 finishes, as a scoped "first Lean test of the ρ–H law at one scale" plus the adjacent negative/weak results (Exp 17, 18c, 25). A venue paper needs at least two more scales (the L2 test) or a clean, well-powered negative.

## 1. arXiv

- **Sufficiency bar:** arXiv moderates for scholarly form and topic, not correctness. Original research reports are accepted in cs.LG/cs.LO. The Oct 2025 CS policy change requires prior peer review only for review and position papers, which this would not be. Brando has prior arXiv papers, so endorsement is not an issue.
- **Today:** there is no draft, and no Lean result for the main hypothesis. A preprint now would be a plan plus adjacent-domain results, which is weak and easy to criticize ("math-only, then not tested").
- **After Exp 26:** sufficient for a short, scoped arXiv preprint (6–9 pages) if the verdict is a clear label (SUPPORTED, NOT SUPPORTED or REFUTED). An INCONCLUSIVE outcome is not enough by itself; it needs the seed/scale follow-up first.
  - Positive (L1 and L3 pass) → "ρ–H coefficients from math rank Lean environments at 1.7B".
  - Negative → "where the law stops: Lean verification", which PLAN.md §1 explicitly counts as a result.
  - Must be titled and scoped as single-scale.
- **Coauthor and anonymity gate:** the method is from the parent ICLR 2027 submission (Varun Madan and Brando, "Which Environments Should LLMs Learn From? Predicting RL Utility Across Scale"). Get Varun's consent and check the venue's anonymity/preprint policy before posting anything that builds on it.

## 2. Stanford Digital Repository (SDR) / SearchWorks

- **Who and what:** any Stanford student can self-deposit preprints, working papers, technical reports and data at no charge (sdr.library.stanford.edu). Each deposit gets a PURL, and optionally a DOI. PURL/DOI can be reserved first.
- **Discoverability:** SearchWorks inclusion is configured per collection by the collection manager; it is not automatic. Deposit into a collection that is cataloged (or ask SDR staff to release it to SearchWorks and web crawlers).
- **Sufficient now?** Yes, formally. Recommended content: a technical report (the PLAN, the implementation and its exact reproduction of the paper's 14B numbers, Exp 17/18c/25 results, Exp 26 when done) plus a curated code/data snapshot. The repo is private, and `docs/meeting_notes/` holds confidential notes (CLAUDE.md rule), so **strip meeting notes and anything private before any public deposit**. SDR's automatic GitHub archiving needs a public repo with a tagged release; a private repo has to be uploaded manually as a curated archive. Best done right after Exp 26, so the report has the Lean result.

## 3. Existing paper draft in the repo

None. A search of all 15,384 paths at `41762d8a` for `.tex`, paper, draft, arxiv or venue names found only meeting notes (`docs/meeting_notes/notes_B_project_direction_paper_feedback_received_2026-09-30.md`) and Exp 13 method drafts unrelated to ρ–H. The parent ICLR 2027 submission (Varun and Brando, math) lives outside this repo.

## 4. What's missing

- **Experiments:**
  1. Exp 26 (running) for L1 and L3 at 1.7B.
  2. For L2: the same 2×2 at ≥ 2 more scales (e.g. 0.6B or 4B, plus 8B) with frozen cross-scale forecasts. This needs the Exp 08 SFT warm starts at those sizes and about 5–10× Exp 26 compute.
  3. L4 (judge-gated reward channel) optional.
  4. L5: VeriBench transfer of cell effects. Cheap once checkpoints exist: evaluate them on the 896 VeriBench V1 tasks with SCSC.
- **Baselines:** budget/scale-only model, fixed-HL rule, highest-H, highest-ρ, mixedness rule, random. Exp 26 includes all of these at one scale. Add the uniform-mixture comparison the paper flagged as a failure mode.
- **Power:** Exp 25 shows a large seed spread at 1.7B (strict arm 37–61%; smooth arm 3.8–50%). Exp 26 uses 3 seeds per environment for this reason; L1 may still come back INCONCLUSIVE.
- **Writeup:** no draft yet. Needs the method (ρ, H, Eq. 7, cells), the Lean setting (Lean kernel, SCSC, D-013), results and limits.
- **Related work:** the parent paper; GRPO/RLVR for theorem proving (DeepSeek-Prover, Kimina, Goedel-Prover); Lean code-verification benchmarks (VeriBench, VERINA, FVAPPS, Clever); data/environment selection for RL (curriculum, learnability, variance-based prompt filtering).
- **Figures:**
  1. ρ vs H scatter of the 5 Lean environments.
  2. Û vs observed U.
  3. Learning curves per cell (C/2, C).
  4. A cross-domain comparison panel (math paper, Reasoning Gym 18c, Lean 26).

## 5. Ordered checklist

1. Let Exp 26 finish (end condition by Thu 12-17-2026 23:59 PST); QA and commit RESULTS.md with the verdict label.
2. If L1 is INCONCLUSIVE from seed noise even with 3 seeds, add seeds 3–4 for the 2×2 cells before writing.
3. Write a 6–9 page technical report: method, Lean setting, Exp 26, Exp 18c, Exp 17, Exp 25 as context, and explicit limits (single scale; L2 untested).
4. With coauthor consent, deposit the report plus a curated (meeting-notes-free) code snapshot to SDR (reserve PURL/DOI first; pick a SearchWorks-cataloged collection).
5. Post the same report to arXiv (cs.LG, cross-list cs.LO), scoped as single-scale.
6. For a venue paper: run the 2×2 at two more scales with frozen cross-scale forecasts (the real L2 test), add L5 VeriBench transfer, and fold everything into the parent ICLR line or a workshop paper.

## 6. Mega-QA consensus on this verdict

Design-stage QA, 12-13-2026: Cursor CLI and Gemini 4 Carbon (high, via agy) both returned GO-AFTER-FIXES. Both agree the main hypothesis is currently untested in Lean (verdict INCONCLUSIVE, n = 0), that Exp 26 can test only L1 and L3, and that the publishability call above is honest. Gemini added the SDR privacy and coauthor-consent caveats, now included. Full outputs: `qa/design_qa_cursor_12-13-2026.md`, `qa/design_qa_gemini_12-13-2026.md`. A results-stage mega-QA is run by `scripts/finalize.sh` before results are committed.

## Exp 26 outcome

Filled 12-27-2026 after mega-QA.

**Outcome:** Exp 26 verdict **INCONCLUSIVE (PARTIAL)**, post-probe amended (A12), PARTIAL (HH_s0 missing, A16), complete seeds 1 and 2. L1 INCONCLUSIVE (2×2 spread 57.08 pp at C, exact permutation p = 20/105 = 0.1905). L3 FAIL (frozen 14B-math Eq. 7 ranks 3/10 pairs correctly at C; Kendall τ-b −0.40). L2 UNTESTED. See `RESULTS.md`.

**Assessment:**
- **arXiv:** borderline for a standalone preprint. The pre-declared bar in §1 said an INCONCLUSIVE outcome needs a seed/scale follow-up first. What makes a scoped single-scale technical report defensible is the clear component result: the frozen math Eq. 7 forecast ranks the Lean environments poorly (3/10 pairs, top-1 regret 58.70 pp vs 26.75 pp random), together with the adjacent weak/negative results (Exp 16 toy, 17, 18c, 25). If posted, it must lead with INCONCLUSIVE (PARTIAL), label secondary analyses (13/14-run ANOVA, HH_s0 [0%, 100%] bounds) as post-hoc, disclose A12 and A16, and say L2 is untested. It must not say "refuted" or "the ρ–H law does not transfer to Lean".
- **Stanford SDR / SearchWorks:** suitable now for a technical report plus a curated code/data snapshot (strip `docs/meeting_notes/` and private material; choose a SearchWorks-cataloged collection).
- **Venue paper:** not yet. Needs the L2 test at more scales, or more seeds, and coauthor consent.
- **Remaining TODOs:** Varun Madan's consent and the ICLR 2027 preprint/anonymity check; coauthor list and order; GRPO and VeriBench citations; further related work; Exp 27 conclusion is now written, but the draft still carries those TODO markers; reserve SDR PURL/DOI.
