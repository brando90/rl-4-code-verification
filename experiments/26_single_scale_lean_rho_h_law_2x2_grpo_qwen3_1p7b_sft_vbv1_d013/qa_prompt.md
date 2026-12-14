ok so I need a hard, adversarial QA pass on rl-4-code-verification Experiment 26 before anything gets committed as a result. Read experiments/26_.../PROTOCOL.md (locked 12-13-2026), AMENDMENTS.md, forecasts/ (with the .sha256 sidecars and ledger), analysis/analyze_e26.py, the raw eval outputs, and the draft RESULTS.md / PUBLISHABILITY.md.

Check, and answer each with PASS/FAIL plus evidence (file:line or number):
1. Was the forecast frozen (hash + ledger + git commit time) before the first training job started (manifest_runs.jsonl timestamps)?
2. Does analyze_e26.py implement PROTOCOL §5 exactly (L1 rule, L3 rule, bootstrap structure, verdict mapping)? Recompute at least L1 spread and L3 pairwise accuracy by hand from the per-run numbers.
3. Was the update-0 gate reproduced (53/1080 ± 1.5 pts)?
4. Matched budget: did every run stop within 5% of C generated tokens? Any run that crashed, resumed or got cut by the hard stop?
5. Is the verdict label the one §5 dictates, and does the text avoid claiming L2 (cross-scale) is confirmed?
6. Any leakage: test split touched? validation tasks in any training cell?
7. Are the publishability claims honest (arXiv / Stanford SDR)?
End with: overall GO / GO-AFTER-FIXES / NO-GO and a short list of required fixes.
