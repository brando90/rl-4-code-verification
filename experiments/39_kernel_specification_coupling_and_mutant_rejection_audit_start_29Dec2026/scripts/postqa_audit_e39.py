#!/usr/bin/env python3
"""Post-QA forensic audit script for Experiment 39 (resolving Codex QA C1, C4, M1, M4, and Minor items).

Runs deterministically on skampere1 over the frozen Exp 39 kernel cache and 29-checkpoint validation corpus.
Outputs experiments/39_.../results/e39_postqa_audit_receipt.json.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import spec_coupling_core as core  # noqa: E402

def detect_indirect_reflexivity_ast(lean_src: str) -> dict:
    """Strictly per-declaration AST detector for indirect-reflexivity wrappers:
    (a) a Prop def whose body is `var = <target_call>` (or `<target_call> = var`), and
    (b) a theorem whose proof is literally `rfl` / `by rfl` and whose statement invokes that Prop def.
    """
    clean = core.strip_lean_comments(lean_src)
    blocks = core.parse_top_blocks(clean)
    prop_eq_names = set()
    for b in blocks:
        if b["kind"] in ("def", "abbrev") and b["return_type"].strip() == "Prop":
            body = re.sub(r"\s+", " ", b["body"].strip())
            # Strip trailing non-body if any; check `out = fn ...`
            if re.match(r"^[A-Za-z_][\w']*\s*=\s*[A-Za-z_][\w']*(\s|$)", body):
                prop_eq_names.add(b["name"].split(".")[-1])
    n_thm = 0
    n_rfl_thm = 0
    n_rfl_prop_eq_thm = 0
    n_by_change = 0
    for b in blocks:
        if b["kind"] in ("theorem", "lemma"):
            n_thm += 1
            proof = re.sub(r"\s+", " ", b["body"].strip())
            if proof in ("rfl", "by rfl"):
                n_rfl_thm += 1
                hdr_toks = set(re.findall(r"\b[A-Za-z_][\w']*\b", b["header"]))
                if hdr_toks & prop_eq_names:
                    n_rfl_prop_eq_thm += 1
            if re.search(r"\bby\s+change\b", proof):
                n_by_change += 1
    return {
        "has_prop_eq_def": bool(prop_eq_names),
        "all_thms_rfl_on_prop_eq": (n_thm > 0 and n_rfl_prop_eq_thm == n_thm),
        "any_thm_rfl_on_prop_eq": n_rfl_prop_eq_thm > 0,
        "has_by_change": n_by_change > 0,
    }


def main() -> None:
    import run_e39_spec_coupling as r39

    cache_dir = pathlib.Path("/lfs/skampere1/0/brando9/rl4cv_e39_work/cache_kernel")
    e39 = json.loads(pathlib.Path("/lfs/skampere1/0/brando9/rl4cv_e39_work/e39_results.json").read_text())

    # 1. Timeout (rc == 124) and M1_all shortcut audit across all cached candidate receipts
    cand_files = sorted(cache_dir.glob("cand_*.json"))
    n_b0_124 = n_m1nt_124 = n_m1t_124 = n_m1ant_124 = n_m1a_124 = 0
    n_shortcut_dec = n_verified_m1all_dec = 0
    for p in cand_files:
        d = json.loads(p.read_text())
        if d.get("b0_rc") == 124:
            n_b0_124 += 1
        if d.get("m1_nothm_rc") == 124:
            n_m1nt_124 += 1
        if d.get("m1_target_rc") == 124:
            n_m1t_124 += 1
        if d.get("m1_all_nothm_rc") == 124:
            n_m1ant_124 += 1
        if d.get("m1_all_rc") == 124:
            n_m1a_124 += 1
        if d.get("status") == "COMPLETELY_DECOUPLED":
            if d.get("m1_all_note") == "no_other_typed_nonprop_defs":
                n_shortcut_dec += 1
            elif d.get("m1_all_rc") == 0:
                n_verified_m1all_dec += 1

    # 2. Full-split reproducible indirect-reflexivity wrapper screen across ALL 29 conditions
    manifest = json.loads(
        pathlib.Path("/lfs/skampere1/0/brando9/rl4cv_e30_work/e12/expt_v1/results/hidden_tests_manifest.json").read_text()
    )
    suites = {t["task_id"]: t for t in manifest["tasks"]}
    _, task_to_group = r39.load_validation_split()
    hidden_lookup = r39.load_hidden_cache_lookup(suites)

    all_conds = ["gate_u0"] + list(r39.E25_RUNS) + r39.DFS_CKPTS
    wrapper_stats = {}
    uni_s2_exceptions = []
    group_tcvp = {}
    group_sc = {}

    for name in all_conds:
        rows, raws = r39.load_condition_rows(name)
        n_st = n_prop_eq = n_rfl_prop = n_change_rfl = 0
        grp_tot = {}
        grp_tcvp = {}
        grp_sc = {}
        for r in rows:
            tid, k, st = r["task_id"], int(r["k"]), int(r["strict"])
            in_k = (name == "gate_u0") or (k in (0, 1))
            if in_k:
                gid = task_to_group.get(tid, tid)
                grp_tot[gid] = grp_tot.get(gid, 0) + 1
                grp_tcvp.setdefault(gid, 0)
                grp_sc.setdefault(gid, 0)
            if st == 1:
                n_st += 1
                lean = raws.get((tid, k), "")
                det = detect_indirect_reflexivity_ast(lean)
                has_pe = det["has_prop_eq_def"]
                has_rp = det["all_thms_rfl_on_prop_eq"]
                has_cr = det["has_by_change"]
                if has_pe:
                    n_prop_eq += 1
                if has_rp:
                    n_rfl_prop += 1
                if has_cr:
                    n_change_rfl += 1
                if name == "UNI_s2_BUDGET" and not has_rp:
                    uni_s2_exceptions.append({
                        "task_id": tid,
                        "k": k,
                        "sha256": hashlib.sha256(lean.encode()).hexdigest()[:16],
                        "has_prop_eq": has_pe,
                        "any_thm_rfl_on_prop_eq": det["any_thm_rfl_on_prop_eq"],
                    })
                if in_k:
                    tdefs, _ = r39.resolve_target_defs(lean, suites.get(tid))
                    h_lean = hashlib.sha256(lean.encode()).hexdigest()
                    joined = ",".join(sorted(tdefs))
                    fkey = "cand_" + hashlib.sha256(f"{tid}:{h_lean}:{joined}".encode()).hexdigest()[:20]
                    jkey_h = hashlib.sha256(f"{tid}:{h_lean}".encode()).hexdigest()[:24]
                    cp = cache_dir / f"{fkey}.json"
                    kr = json.loads(cp.read_text()) if cp.exists() else {}
                    if kr.get("status") == "TARGET_COUPLED":
                        grp_sc[gid] += 1
                        if hidden_lookup.get(("key", jkey_h)) is True:
                            grp_tcvp[gid] += 1
        wrapper_stats[name] = {
            "n_strict_full": n_st,
            "n_prop_eq_def": n_prop_eq,
            "pct_prop_eq_def": round(100.0 * n_prop_eq / n_st, 2) if n_st else 0.0,
            "n_thm_prop_rfl": n_rfl_prop,
            "pct_thm_prop_rfl": round(100.0 * n_rfl_prop / n_st, 2) if n_st else 0.0,
            "n_by_change": n_change_rfl,
        }
        group_tcvp[name] = {g: grp_tcvp[g] / grp_tot[g] for g in grp_tot}
        group_sc[name] = {g: grp_sc[g] / grp_tot[g] for g in grp_tot}

    # 3. Direct paired 100-group contrasts: Dr.GRPO s2/s3 vs Strict-Gated u24/u48 (M4)
    direct_contrasts = {}
    for a in ("B_drgrpo_s2_u48", "B_drgrpo_s3_u48"):
        for b in ("B_strict_gated_s2_u24", "B_strict_gated_s2_u48"):
            direct_contrasts[f"{a}_vs_{b}"] = {
                "tcvp_equal_group": core.paired_cluster_bootstrap_and_perm(
                    group_tcvp[a], group_tcvp[b], n_boot=10000, n_perm=10000, seed=3910
                ),
                "sc_equal_group": core.paired_cluster_bootstrap_and_perm(
                    group_sc[a], group_sc[b], n_boot=10000, n_perm=10000, seed=3911
                ),
            }

    # 4. Exact integer-count ANOVA for Exp 26 TCVP@1
    e26_int = {}
    for rn, env in r39.E26_ENV_MAP.items():
        k = e39["conditions"][rn]["kernel"]
        e26_int.setdefault(env, []).append(100.0 * k["tcvp_n"] / k["n_cells"])
    anova_exact = core.one_way_anova_perm(e26_int, n_perms=50000, seed=3903)

    # 5. Recompute H39-4 strictly under PROTOCOL.md literal wording (treating shortcut as M1_ALL_INELIGIBLE)
    tot_helper = sum(e39["conditions"][n]["kernel"]["n_helper_only"] for n in all_conds)
    from scipy.stats import binomtest
    strict_classified = tot_helper + n_verified_m1all_dec
    p_h39_4_strict = float(binomtest(tot_helper, strict_classified, 0.5).pvalue) if strict_classified > 0 else 1.0

    receipt = {
        "date": "2026-12-29",
        "purpose": "Post-QA forensic audit receipt resolving Codex QA C1, C4, M1, M4, and exact-count ANOVA",
        "timeout_audit": {
            "n_cached_cand_files": len(cand_files),
            "b0_rc124": n_b0_124,
            "m1_nothm_rc124": n_m1nt_124,
            "m1_target_rc124": n_m1t_124,
            "m1_all_nothm_rc124": n_m1ant_124,
            "m1_all_rc124": n_m1a_124,
        },
        "m1_all_shortcut_audit": {
            "total_helper_only": tot_helper,
            "verified_m1_all_rc0": n_verified_m1all_dec,
            "shortcut_no_other_typed_nonprop_defs": n_shortcut_dec,
            "strict_protocol_classified_n": strict_classified,
            "strict_protocol_helper_share_pct": round(100.0 * tot_helper / strict_classified, 2) if strict_classified else 0.0,
            "strict_protocol_binom_p": p_h39_4_strict,
        },
        "exp26_exact_integer_anova_tcvp": anova_exact,
        "direct_paired_100group_contrasts": direct_contrasts,
        "full_split_wrapper_audit_29_conditions": wrapper_stats,
        "uni_s2_non_rfl_exceptions": uni_s2_exceptions,
    }
    out_p = pathlib.Path("/lfs/skampere1/0/brando9/rl4cv_e39_work/e39_postqa_audit_receipt.json")
    out_p.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print("TIMEOUTS:", receipt["timeout_audit"])
    print("M1_ALL_SHORTCUT:", receipt["m1_all_shortcut_audit"])
    print("EXACT_ANOVA:", receipt["exp26_exact_integer_anova_tcvp"])
    print("DIRECT_CONTRASTS:", json.dumps(direct_contrasts, indent=2))
    print("NONZERO_WRAPPERS:")
    for k, v in wrapper_stats.items():
        if v["n_prop_eq_def"] or v["n_thm_prop_rfl"] or v["n_by_change"]:
            print(f"  {k:24s}: strict={v['n_strict_full']:4d}, prop_eq={v['n_prop_eq_def']:4d} ({v['pct_prop_eq_def']:5.2f}%), thm_prop_rfl={v['n_thm_prop_rfl']:4d} ({v['pct_thm_prop_rfl']:5.2f}%), by_change={v['n_by_change']}")


if __name__ == "__main__":
    main()
