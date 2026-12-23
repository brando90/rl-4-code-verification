#!/usr/bin/env python3
"""Exp 36: 8-Estimator GRPO Advantage Ablation (eps-stabilized, Group-Centered Batch-Std, Dr.GRPO, Strict-Gated)
over all 43,008 deduplicated Exp 25 rollouts (7 runs x 768 groups x G=8).

Note on variance conventions: uses population std (ddof=0, matching Lean theorems where sum A_i^2 = G);
sample std (ddof=1, as in trl GRPOTrainer) scales every group uniformly by (G-1)/G = 7/8, leaving all-fail
shares and ratios identically unchanged. Standard defaults: trl uses eps=1e-4, verl uses eps=1e-6 (between
1e-8 and 1e-4).
"""
import argparse, json, math
from pathlib import Path

RUNS = [
    ("A_s0", "A", "strict", 37.34),
    ("A_s1", "A", "strict", 54.26),
    ("A_s2", "A", "strict", 61.06),
    ("B_s0", "B", "smooth", 49.86),
    ("B_s1", "B", "smooth", 50.23),
    ("B_s2", "B", "smooth", 3.82),
    ("B_s3", "B", "smooth", 15.65),
]

ESTIMATORS = [
    "std_grpo_eps1e-8",
    "std_grpo_eps1e-4_trl",
    "std_grpo_eps1e-2",
    "std_grpo_eps5e-2",
    "std_grpo_eps1e-1",
    "group_centered_batch_std",
    "drgrpo_unnorm",
    "strict_gated_smooth",
]


def fval(x, default=0.0):
    return default if x is None else float(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rollouts-root", type=Path, required=True, help="Directory containing <run>_lr5e-6/<run>/rollouts.jsonl")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    out = {"experiment": "36_grpo_8estimator_eps_and_batchstd_ablation", "total_rollouts": 0, "runs": {}}

    for run, arm, rtype, u48_strict in RUNS:
        p = args.rollouts_root / f"{run}_lr5e-6" / run / "rollouts.jsonl"
        dedup = {}
        with p.open() as f:
            for line in f:
                if not line.strip():
                    continue
                d = json.loads(line)
                dedup[(d["update"], d["slot"], d["sample_idx"])] = d
        out["total_rollouts"] += len(dedup)

        # Group by update -> slot so we can compute exact per-update batch std (128 rollouts/update)
        by_upd = {}
        for d in dedup.values():
            by_upd.setdefault(d["update"], {}).setdefault(d["slot"], []).append(d)

        agg = {k: {"all_fail": 0.0, "has_strict": 0.0} for k in ESTIMATORS}
        all_fail_sigmas = []
        strict_mix_sigmas = []

        for upd, slots in sorted(by_upd.items()):
            # Batch-level centered advantages for REINFORCE++ / batch-std:
            # First compute group-centered diffs d_i = r_i - mu_g, then divide by batch std of d across all 128 rollouts
            upd_groups = []
            all_diffs_upd = []
            for slot, items in sorted(slots.items()):
                stricts = [fval(x.get("strict")) for x in items]
                rewards = [fval(x.get("strict")) if arm == "A" else fval(x.get("smooth")) for x in items]
                g = len(rewards)
                m = sum(rewards) / g
                diffs = [r - m for r in rewards]
                var = sum(d * d for d in diffs) / g
                std = math.sqrt(var)
                has_strict = any(s > 0.5 for s in stricts)
                upd_groups.append((has_strict, diffs, std))
                all_diffs_upd.extend(diffs)
                if has_strict:
                    if std > 1e-12:
                        strict_mix_sigmas.append(std)
                else:
                    if std > 1e-12:
                        all_fail_sigmas.append(std)

            b_mean = sum(all_diffs_upd) / max(len(all_diffs_upd), 1)
            b_std = math.sqrt(sum((d - b_mean) ** 2 for d in all_diffs_upd) / max(len(all_diffs_upd), 1))

            for has_strict, diffs, std in upd_groups:
                bucket = "has_strict" if has_strict else "all_fail"
                if std > 1e-12:
                    agg["std_grpo_eps1e-8"][bucket] += sum((d / (std + 1e-8)) ** 2 for d in diffs)
                    agg["std_grpo_eps1e-4_trl"][bucket] += sum((d / (std + 1e-4)) ** 2 for d in diffs)
                    agg["std_grpo_eps1e-2"][bucket] += sum((d / (std + 1e-2)) ** 2 for d in diffs)
                    agg["std_grpo_eps5e-2"][bucket] += sum((d / (std + 5e-2)) ** 2 for d in diffs)
                    agg["std_grpo_eps1e-1"][bucket] += sum((d / (std + 1e-1)) ** 2 for d in diffs)
                if b_std > 1e-12:
                    agg["group_centered_batch_std"][bucket] += sum((d / (b_std + 1e-8)) ** 2 for d in diffs)
                agg["drgrpo_unnorm"][bucket] += sum(d * d for d in diffs)
                if not (arm == "B" and not has_strict) and std > 1e-12:
                    agg["strict_gated_smooth"][bucket] += sum((d / (std + 1e-8)) ** 2 for d in diffs)

        rec = {
            "arm": arm,
            "u48_val_strict_pct": u48_strict,
            "median_all_fail_sigma": round(sorted(all_fail_sigmas)[len(all_fail_sigmas)//2], 5) if all_fail_sigmas else 0.0,
            "mean_all_fail_sigma": round(sum(all_fail_sigmas)/len(all_fail_sigmas), 5) if all_fail_sigmas else 0.0,
            "mean_strict_mix_sigma": round(sum(strict_mix_sigmas)/len(strict_mix_sigmas), 5) if strict_mix_sigmas else 0.0,
            "estimators": {},
        }
        base_ratio = None
        for k in ESTIMATORS:
            af, st = agg[k]["all_fail"], agg[k]["has_strict"]
            tot = af + st
            share = round(100.0 * af / tot, 2) if tot > 0 else 0.0
            ratio = round(af / st, 4) if st > 0 else None
            if k == "std_grpo_eps1e-8":
                base_ratio = ratio
            cut = round(base_ratio / ratio, 2) if (base_ratio and ratio and ratio > 0) else None
            rec["estimators"][k] = {
                "all_fail_share_pct": share,
                "all_fail_to_strict_ratio": ratio,
                "ratio_cut_vs_std": cut,
            }
        out["runs"][run] = rec

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
