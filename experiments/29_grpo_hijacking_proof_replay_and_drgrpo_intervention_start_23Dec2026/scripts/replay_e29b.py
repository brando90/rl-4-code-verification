#!/usr/bin/env python3
"""Exp 29B: Exact 43,008-rollout counterfactual advantage-energy replay across all 7 Exp 25 runs.

Reads all 768 rollout groups (6,144 rollouts/run x 7 = 43,008 rollouts) on skampere1
(/lfs/skampere1/0/brando9/at3558/combined/full/{A_s0..B_s3}_lr5e-6/rollouts.jsonl)
and computes exact squared L2 advantage mass contributed by all-fail groups vs mixed
strict-pass groups under four advantage estimators:
  1. Std-GRPO: (r - mean) / std
  2. Dr.GRPO:  (r - mean)
  3. Floor-Std(0.25): (r - mean) / max(std, 0.25)
  4. Strict-Gated Smooth: smooth * 1[group has >= 1 strict pass], normalized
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
FULL_ROOT = Path("/lfs/skampere1/0/brando9/at3558/combined/full")


def fval(x, default=0.0):
    return default if x is None else float(x)


def group_energies(rewards, stricts, arm):
    g = len(rewards)
    m = sum(rewards) / g
    diffs = [r - m for r in rewards]
    var = sum(d * d for d in diffs) / g
    std = math.sqrt(var)
    has_strict = any(s > 0.5 for s in stricts)

    e_std = sum((d / std) ** 2 for d in diffs) if std > 1e-8 else 0.0
    e_dr = sum(d * d for d in diffs)
    denom_fl = max(std, 0.25)
    e_fl = sum((d / denom_fl) ** 2 for d in diffs) if std > 1e-8 else 0.0
    if arm == "B" and not has_strict:
        e_sg = 0.0
    else:
        e_sg = e_std
    return has_strict, e_std, e_dr, e_fl, e_sg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    out = {"experiment": "29B_counterfactual_replay", "total_rollouts": 0, "runs": {}}
    for run, arm, rtype, u48_strict in RUNS:
        p = FULL_ROOT / f"{run}_lr5e-6" / run / "rollouts.jsonl"
        # Deduplicate by (update, slot, sample_idx) keeping last row (matches Exp 25 audit)
        dedup = {}
        with p.open() as f:
            for line in f:
                if not line.strip():
                    continue
                d = json.loads(line)
                dedup[(d["update"], d["slot"], d["sample_idx"])] = d
        groups = {}
        for d in dedup.values():
            key = (d["update"], d["slot"])
            groups.setdefault(key, []).append(d)
        n_roll = len(dedup)
        out["total_rollouts"] += n_roll

        agg = {k: {"all_fail": 0.0, "has_strict": 0.0} for k in ("std_grpo", "drgrpo", "floor_std_0p25", "strict_gated")}
        n_all_fail_groups = 0
        n_all_fail_nonconst = 0
        n_strict_groups = 0
        for _, items in sorted(groups.items()):
            stricts = [fval(x.get("strict")) for x in items]
            rewards = [fval(x.get("strict")) if arm == "A" else fval(x.get("smooth")) for x in items]
            has_strict, e_std, e_dr, e_fl, e_sg = group_energies(rewards, stricts, arm)
            bucket = "has_strict" if has_strict else "all_fail"
            if has_strict:
                n_strict_groups += 1
            else:
                n_all_fail_groups += 1
                if e_std > 0:
                    n_all_fail_nonconst += 1
            agg["std_grpo"][bucket] += e_std
            agg["drgrpo"][bucket] += e_dr
            agg["floor_std_0p25"][bucket] += e_fl
            agg["strict_gated"][bucket] += e_sg

        rec = {
            "arm": arm,
            "reward": rtype,
            "u48_val_strict_pct": u48_strict,
            "n_rollouts": n_roll,
            "n_groups": len(groups),
            "n_all_fail_groups": n_all_fail_groups,
            "n_all_fail_nonconst_groups": n_all_fail_nonconst,
            "n_has_strict_groups": n_strict_groups,
            "estimators": {},
        }
        for k, v in agg.items():
            tot = v["all_fail"] + v["has_strict"]
            share = round(100.0 * v["all_fail"] / tot, 2) if tot > 0 else 0.0
            ratio = round(v["all_fail"] / v["has_strict"], 4) if v["has_strict"] > 0 else None
            rec["estimators"][k] = {
                "all_fail_l2_sq": round(v["all_fail"], 4),
                "has_strict_l2_sq": round(v["has_strict"], 4),
                "all_fail_share_pct": share,
                "all_fail_to_strict_ratio": ratio,
            }
        if rec["estimators"]["drgrpo"]["all_fail_to_strict_ratio"] and rec["estimators"]["std_grpo"]["all_fail_to_strict_ratio"]:
            rec["drgrpo_ratio_cut_factor"] = round(
                rec["estimators"]["std_grpo"]["all_fail_to_strict_ratio"] / rec["estimators"]["drgrpo"]["all_fail_to_strict_ratio"],
                1,
            )
        else:
            rec["drgrpo_ratio_cut_factor"] = None
        out["runs"][run] = rec

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
