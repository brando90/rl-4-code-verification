# Experiment 37 Protocol: 4-Domain Meta-Evaluation, Statistical Power/MDE, and Split Integrity

- **Part 1 (Unified 4-Domain Meta-Evaluation):** Normalize top-1 allocation regret by each domain's empirical utility span ($\max U - \min U$) across Math 14B (`span = 5.617 pp`) and Reasoning Gym 16 envs (`span = 0.5057`), paired with Synthetic MDP Nights 3–5 and Lean Exp 26 starvation behavior.
- **Part 2 (Statistical Power & MDE):**
  - *Exp 25 bimodal collapse power:* Exact two-sided permutation test (`5,000` MC trials) for Arm A ($\mathcal{N}(50, 10^2)$) vs bimodal Arm B ($50\%$ collapse $\mathcal{N}(10, 6^2)$, $50\%$ escape $\mathcal{N}(50, 10^2)$) at $(n_A, n_B) \in \{(3,4), (4,4), (5,5), (6,6), (8,8)\}$.
  - *Exp 26 `5 × 3` power:* Monte Carlo power (`5,000` trials, seed SD `10 pp`) for L1 range detection and L3 pairwise rank accuracy `>= 0.70` / `>= 0.80` across true spreads `5–30 pp`.
- **Part 3 (D-013 Split Integrity):** Check exact `task_id` and `group_id` disjointness across train (`539`), validation (`135`), and test (`222`) ID manifests only (never reading test prompts or reference code).
