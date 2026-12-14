**Design QA — Experiment 26 (ρ–H / Lean, pre-GPU).** Reviewed `exp26/PROTOCOL.md`, `RESULTS.md`, `PUBLISHABILITY.md`, `cursor_agent_prompt.md` against `PLAN.md` L52–54, `NS1201.md` R2, `e25_results.md` / `e25_protocol.md`, and `cells.py` / `experience.py` / `utility_model.py` / `forecast.py`. No files edited.

### 1. Main hypothesis quote + citation
**PASS.** Matches `PLAN.md` line 53 exactly: “The Eq. 7 family, refit on Lean at small scales and frozen, predicts untouched larger-scale Lean curves”, labeled L2 (primary). Same citation in `PROTOCOL.md` and `RESULTS.md`.

### 2. Pre–Exp 26 verdict + numbers
**CONCERN.** Call is right: **INCONCLUSIVE / untested in Lean** for L1–L3. `NS1201.md` R2 is still `0/4` env-cell trajectories; Exp 25 is reward-channel, not ρ–H cells.

Table numbers check against sources (paper repro 2.291 / 14/18 / 0.287; Exp 16/17/18c; Exp 25 A 37.34/54.26/61.06, B 49.86/50.23/3.82/15.65, 3v3 −16.25 [−19.17, −13.28], perm p=0.50, 3A−4B −21.00).

Misreport: “+41 to +46 pp over start in **good seeds**” — those are the **2-seed** pooled gains A +41.54 / B +45.79 over update-0 (`e25_results.md`), not the later “good seed” story. With 3 seeds, A spread is 37–61% (~24 pp), which is the L1-power point.

### 3. Design: L1/L3 test, L2 discipline, minimality, seeds
**CONCERN.**

- **L1 / L3 in Lean:** Yes, scoped. One scale, Lean `kernel_binary`, matched token budget, `paper_frozen_14b_model()` for Û (L3), 2×2 spread + bootstrap for L1. Reuses working Exp 25 trainer/start/reward.
- **L2 overclaim:** §5 verdict strings correctly keep **L2 UNTESTED** even on L1+L3 PASS. Good.
- **Smallest clear L1/L3 design?** Almost, not quite. Clear L1 under Exp 25 seed noise wants **3 seeds**. Better spend: **4 cells × 3 seeds (12 runs)** over **5 envs × 2 seeds (10)**; UNI can be 1–2 seeds or deferred. Protocol already admits L1 may be seed-noise inconclusive.
- **2 seeds enough? Should it be 3?** **No / yes.** A |s0−s1| can be ~17 pp with only two seeds; paper cell spreads are ~3.7–11.4 pp. L1’s “spread > max two-seed gap” bar will often fail even if effects are real. **Lock 3 seeds now, or auto-run seed 2 in PROTOCOL** (today that contingency lives only in `PUBLISHABILITY.md`).

### 4. Leakage / analysis holes
**CONCERN.** Freeze-before-train (`freeze_forecast`, commit-before-train) and **test 222 untouched** are sound; train→cells, val→U is not classic prompt leakage.

Holes:
1. **Stage D** (`stage_d_confirmation` in `cells.py`) is not in the primary §2 pipeline; only named in the fallback (“no Stage-D gate”). Risk: cells pass selection on the banding probe without a fresh confirmation gate.
2. **Probe T=1.0** vs “Exp 25 sampling settings” (train was **T=0.6**) — contradictory lock.
3. Outcome panel is **val 135 × 8**, not PLAN §5’s ~1000 hash-disjoint within-source panel; ×8 (vs Exp 25 ×32) adds U noise on top of 2-seed noise.
4. Hierarchical bootstrap with **n_seed=2** is weak; L3 may default to INCONCLUSIVE even when point rank > 50%.

### 5. `PUBLISHABILITY.md` (arXiv + Stanford SDR / SearchWorks)
**PASS.** Honest: no venue paper on L2 yet; scoped arXiv after Exp 26 is plausible (moderates form/topic, not correctness); SDR self-deposit is available to Stanford affiliates with PURL/optional DOI; **SearchWorks is collection-manager configured, not automatic** — correctly stated. Soften “no quality bar beyond affiliation” slightly (deposit rules / collection review still apply), but the science honesty is fine.

### 6. Required fixes
1. Resolve probe sampling lock: either T=1.0 for ρ/H probes **or** Exp 25’s T=0.6/top-p/top-k — not both.
2. Lock Stage D: run `stage_d_confirmation` on a held-out probe **or** explicitly waive it with a dated reason (don’t leave it only in fallback text).
3. Seeds: **3 seeds per env**, or PROTOCOL-locked auto seed-2 if L1 is inconclusive; don’t leave that only in publishability checklist.
4. Prefer **2×2 × 3 seeds** for L1 power; keep UNI as optional/extra, not equal first-class if budget-bound.
5. Bump endpoint eval toward **×16 or ×32** (or justify ×8 as power-accepted).
6. State val-135 (not PLAN’s within-source 1000) as an intentional single-scale deviation.
7. Fix RESULTS wording: “+41/+46” = 2-seed pooled gains over update-0, not “good seeds.”

### Final line
**GO-AFTER-FIXES**

[p 10/10] Lock fixes 1–3 in PROTOCOL (or AMENDMENTS) before any probe/train GPU work.  
[p 9/10] Prefer 4×3 over 5×2 if compute is tight.  
[p 7/10] Fix RESULTS “+41/+46” wording when convenient (non-blocking for launch).

**TLDR-end:** [rl4cv: Exp 26 design QA] Hypothesis quote and L2 non-claim are solid; pre-Lean verdict stands, but 2 seeds + Stage-D/T ambiguity are underpowered/ambiguous — fix those, then GO.
exit 0
