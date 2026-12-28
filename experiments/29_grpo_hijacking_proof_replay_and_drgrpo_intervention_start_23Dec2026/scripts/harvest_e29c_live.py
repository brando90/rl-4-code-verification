#!/usr/bin/env python3
"""Summarize live Exp 29C / Exp 33 / Exp 38 training logs (8-update blocks + full run stats)."""
from __future__ import annotations
import json, sys
from pathlib import Path


def summarize_run(log_path: Path, rollouts_path: Path | None = None) -> dict:
    raw = [json.loads(l) for l in log_path.read_text().splitlines() if l.strip()]
    raw = [r for r in raw if "update" in r and "generated_tokens" in r]
    if not raw:
        return {"updates": 0}
    # Deduplicate by update number (keeping the latest post-resume entry per update)
    by_u: dict[int, dict] = {}
    for r in raw:
        by_u[int(r["update"])] = r
    rows = [by_u[u] for u in sorted(by_u)]
    roll_by_u: dict[int, list[dict]] = {}
    if rollouts_path and rollouts_path.exists():
        for line in rollouts_path.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            roll_by_u.setdefault(int(r.get("update", 0)), []).append(r)

    blocks = []
    for i in range(0, len(rows), 8):
        sub = rows[i : i + 8]
        u_lo, u_hi = sub[0]["update"], sub[-1]["update"]
        n_roll = sum(r.get("generated_rollouts_this_update", 128) for r in sub)
        n_st = sum(r["strict_successes"] for r in sub)
        n_ag = sum(r["active_groups"] for r in sub)
        n_grp = sum(r.get("groups", 16) for r in sub)
        n_tr = sum(r.get("truncated", 0) for r in sub)
        n_un = sum(r.get("unresolved", 0) for r in sub)
        ts = sum(r.get("train_trained_sequences", 0) for r in sub)
        tok = sum(r["generated_tokens"] for r in sub)
        gn = [r["train_grad_norm"] for r in sub if r.get("train_grad_norm") is not None]
        gs = [r["train_gate_share"] for r in sub if r.get("train_gate_share") is not None]
        nf = sum(r.get("train_nonfinite_params_after_step", 0) for r in sub)

        # Conditional smooth on strict=0 from deduplicated rollouts (last 128 per update)
        sm_fail = []
        for u in range(u_lo, u_hi + 1):
            ur = roll_by_u.get(u, [])[-128:]
            for rr in ur:
                if int(round(float(rr.get("strict", 0)))) == 0 and rr.get("smooth") is not None:
                    sm_fail.append(float(rr["smooth"]))

        blocks.append({
            "block": f"u{u_lo:02d}-{u_hi:02d}",
            "n_updates": len(sub),
            "strict_successes": n_st,
            "rollouts": n_roll,
            "train_strict_pct": round(100.0 * n_st / max(n_roll, 1), 2),
            "active_groups": f"{n_ag}/{n_grp}",
            "trained_seqs_per_up": round(ts / len(sub), 1),
            "trunc_pct": round(100.0 * n_tr / max(n_roll, 1), 2),
            "unresolved": n_un,
            "mean_tok_per_up": round(tok / len(sub), 0),
            "mean_grad_norm": round(sum(gn) / len(gn), 4) if gn else None,
            "max_gate_share_pct": round(100.0 * max(gs), 4) if gs else None,
            "nonfinite_params": nf,
            "mean_smooth_given_strict0": round(sum(sm_fail) / len(sm_fail), 4) if sm_fail else None,
        })

    all_gs = [r["train_gate_share"] for r in rows if r.get("train_gate_share") is not None]
    all_gn = [r["train_grad_norm"] for r in rows if r.get("train_grad_norm") is not None]
    gate_gt_1pct = sum(1 for g in all_gs if g > 0.01)
    return {
        "updates": len(rows),
        "raw_log_rows": len(raw),
        "total_rollouts": sum(r.get("generated_rollouts_this_update", 128) for r in rows),
        "unresolved_total": sum(r.get("unresolved", 0) for r in rows),
        "total_tokens": sum(r["generated_tokens"] for r in rows),
        "max_gate_share_pct": round(100.0 * max(all_gs), 4) if all_gs else None,
        "max_grad_norm": round(max(all_gn), 4) if all_gn else None,
        "updates_gate_gt_1pct": gate_gt_1pct,
        "nonfinite_params_total": sum(r.get("train_nonfinite_params_after_step", 0) for r in rows),
        "blocks": blocks,
    }


if __name__ == "__main__":
    lp = Path(sys.argv[1])
    rp = Path(sys.argv[2]) if len(sys.argv) > 2 else lp.parent / "rollouts.jsonl"
    print(json.dumps(summarize_run(lp, rp), indent=2))
