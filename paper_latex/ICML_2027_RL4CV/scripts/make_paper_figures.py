"""TLDR: Generate publication-grade ICML 2027 PDF figures from verified repository JSON/Markdown artifacts."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage{amsmath}\usepackage{mathptmx}",
    "font.family": "serif",
    "font.size": 8.5,
    "axes.labelsize": 8.5,
    "axes.titlesize": 9.0,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

here = Path(__file__).resolve().parent.parent
repo = Path(sys.argv[1]).resolve()
fig_dir = here / "figures"
fig_dir.mkdir(parents=True, exist_ok=True)

exp26_dir = repo / "experiments" / "26_single_scale_lean_rho_h_law_2x2_grpo_qwen3_1p7b_sft_vbv1_d013"
fc_path = exp26_dir / "forecasts" / "e26_forecast.json"
an_path = exp26_dir / "analysis" / "out" / "results_e26.json"
fc = json.loads(fc_path.read_text()) if fc_path.exists() else None
an = json.loads(an_path.read_text()).get("BUDGET", {}) if an_path.exists() else {}

# 1. Figure 1: Exp 26 (log rho, H) plane + Frozen Eq. 7 Ranking vs Live Telemetry Contrast
if fc:
    envs = ["HH", "LH", "UNI", "HL", "LL"]
    colors = {"HH": "#1f77b4", "LH": "#2ca02c", "UNI": "#7f7f7f", "HL": "#ff7f0e", "LL": "#d62728"}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.7, 2.38), gridspec_kw={"width_ratios": [1.05, 1.0]})

    # Left: (log rho, H) plane
    for e in envs:
        rho = fc["measurements"][e]["rho"]
        H = fc["measurements"][e]["H"]
        uh = fc["paper_frozen_14b_U_hat"][e]
        uhat_pp = uh * 100 if abs(uh) <= 1.5 else uh
        ax1.scatter(math.log(rho), H, color=colors[e], s=55, zorder=4, edgecolor="white", linewidth=0.6)
        if e == "HH":
            dx, dy = (-42, -14)
        elif e == "LH":
            dx, dy = (6, 4)
        elif e == "UNI":
            dx, dy = (7, -14)
        elif e == "HL":
            dx, dy = (7, 10)
        elif e == "LL":
            dx, dy = (0, 12)
        ax1.annotate(f"{e}\n($\\hat{{U}}={uhat_pp:+.1f}$)", (math.log(rho), H),
                     xytext=(dx, dy), textcoords="offset points", fontsize=6.7, color=colors[e], fontweight="bold")
    ax1.axvline(0.0, color="#cccccc", linestyle="--", linewidth=0.7)
    ax1.set_xlim(-2.2, 4.7)
    ax1.set_ylim(-0.04, 0.47)
    ax1.set_xlabel(r"$\log \rho$ (probe mean, admitted mass / 1M tok)")
    ax1.set_ylabel(r"Effective coverage $H$")
    ax1.set_title("(a) Exp 26 Lean cells (A12, $n_{\\mathrm{cell}}{=}104$)")
    ax1.grid(True, alpha=0.22, linewidth=0.5)

    # Right: Pooled 5-cell 100% C B200 Held-Out Validation Gain U (pp) vs Frozen Math Eq. 7 U_hat (12-28-2026, all 14 completed full-C runs, 30,240 cells, no DT)
    an5_path = exp26_dir / "results" / "e26_5cell_analysis_12-28-2026.json"
    if not an5_path.exists():
        an5_path = exp26_dir / "results" / "e26_5cell_analysis_12-27-2026.json"
    if an5_path.exists():
        an5 = json.loads(an5_path.read_text())
        msb = an5["multi_seed_budget_by_env"]
        ckpts = an5["checkpoints"]
        order = ["HH", "LH", "UNI", "HL", "LL"]
        xlabels = [
            f"{e}\n" + r"($n{=}" + f"{msb[e]['n_seeds']}" + r"$)"
            for e in order
        ]
        obs_d = [msb[e]["pooled_vs_gate_u0"]["delta_pp"] for e in order]
        eq7_d = [msb[e]["eq7_uhat_fullC_pp"] for e in order]
        ci_lo = [obs_d[i] - msb[e]["pooled_vs_gate_u0"]["ci95_pp"][0] for i, e in enumerate(order)]
        ci_hi = [msb[e]["pooled_vs_gate_u0"]["ci95_pp"][1] - obs_d[i] for i, e in enumerate(order)]
        x = np.arange(len(order))
        w = 0.36
        n_tot = an5["suite_pooled_fullC_5cell"]["n_runs_total"]
        eq7_c = an5["suite_pooled_fullC_5cell"]["L3_rank_tests"]["frozen_math_eq7_fullC"]["concordant_pairs"]
        smm_c = an5["suite_pooled_fullC_5cell"]["L3_rank_tests"]["frozen_S_MM_rho0_2_all5"]["concordant_pairs"]
        l1_sp = an5["suite_pooled_fullC_5cell"]["L1_spread_task_cluster"]["delta_pp"]
        ax2.bar(x - w/2, eq7_d, width=w, color="#dddddd", edgecolor="#444444", hatch="///", linewidth=0.6,
                label=rf"Frozen Math Eq. 7 $\hat{{U}}$ ({eq7_c}/10, inverted)")
        ax2.bar(x + w/2, obs_d, width=w, yerr=[ci_lo, ci_hi], capsize=2.5,
                color=[colors[e] for e in order], edgecolor="black", linewidth=0.5,
                error_kw={"elinewidth": 0.9, "ecolor": "#222222"},
                label=rf"B200 100\% $C$ $U$ ($n{{=}}{n_tot}$; $H$/$S_{{\mathrm{{MM}}}}$: {smm_c}/10)")
        # Overlay individual seed outcomes (Delta vs gate 4.44%) with slight horizontal jitter
        for i, e in enumerate(order):
            s_deltas = sorted(ckpts[n]["vs_gate_u0"]["delta_pp"] for n in msb[e]["seeds"])
            offsets = np.linspace(-0.08, 0.08, len(s_deltas)) if len(s_deltas) > 1 else [0.0]
            ax2.scatter([i + w/2 + o for o in offsets], s_deltas, color="white", edgecolor="black", s=16, zorder=6, linewidth=0.7)
        ax2.axhline(0.0, color="#333333", linewidth=0.7)
        for i, (ov, hi) in enumerate(zip(obs_d, ci_hi)):
            s_deltas = [ckpts[n]["vs_gate_u0"]["delta_pp"] for n in msb[order[i]]["seeds"]]
            if ov >= 0:
                top_y = max(ov + hi, max(s_deltas))
                ax2.text(i + w/2, top_y + 1.6, f"{ov:+.1f}", ha="center", va="bottom", fontsize=6.1, fontweight="bold")
            else:
                bot_y = min(ov - ci_lo[i], min(s_deltas))
                ax2.text(i + w/2, bot_y - 1.6, f"{ov:+.1f}", ha="center", va="top", fontsize=6.1, fontweight="bold")
        ax2.set_xticks(x)
        ax2.set_xticklabels(xlabels, fontsize=6.5)
        ax2.set_ylim(-15, 86)
        ax2.set_ylabel(r"Val $\Delta$pass@1 vs gate (pp)")
        ax2.set_title(rf"(b) B200 100\% $C$ ($n{{=}}{n_tot}$, +{l1_sp:.1f} pp) vs. Eq. 7")
        ax2.legend(frameon=False, loc="upper right", fontsize=5.5)
        ax2.grid(True, axis="y", alpha=0.22, linewidth=0.5)
    else:
        raise FileNotFoundError(f"Missing 5-cell analysis artifact: {an5_path}")

    fig.tight_layout(w_pad=1.6)
    fig.savefig(fig_dir / "fig_exp26_overview.pdf", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)

# 2. Figure 2: Exp 25 Collapse + Exp 29C (2-seed Dr.GRPO + Strict-Gated) / Exp 38 Causal Interventions
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.7, 2.42), gridspec_kw={"width_ratios": [1.30, 1.0]})

# Panel (a): Held-out u48 strict pass@1 across Exp 25 + causal seed-2 & seed-3 rescues (Exp 29C & Exp 38)
labels = [r"A\_s0", r"A\_s1", r"A\_s2", r"B\_s0", r"B\_s1", r"B\_s2", r"B\_s3", r"Dr.G" + "\n" + r"B\_s2", r"Dr.G" + "\n" + r"B\_s3", r"Gate" + "\n" + r"B\_s2", r"bf16" + "\n" + r"A\_s2"]
val_p1 = [37.34, 54.26, 61.06, 49.86, 50.23, 3.82, 15.65, 59.95, 62.41, 7.78, 54.58]
bar_cols = ["#1f77b4", "#1f77b4", "#1f77b4", "#2ca02c", "#2ca02c", "#d62728", "#d62728", "#9467bd", "#6a3d9a", "#ff7f0e", "#17becf"]
x = np.arange(len(labels))
ax1.bar(x, val_p1, color=bar_cols, edgecolor="black", linewidth=0.5, width=0.66)
ax1.axvline(6.5, color="#444444", linestyle=":", linewidth=0.9)
ax1.plot([-0.45, 6.45], [4.26, 4.26], color="#666666", linestyle="--", linewidth=0.85, label=r"Exp 25 u0 (4.26\%)")
ax1.plot([6.55, 10.45], [4.44, 4.44], color="#222222", linestyle="-.", linewidth=0.85, label=r"gate\_u0 (4.44\%)")
ax1.text(8.5, 69.5, "Causal s2/s3 (29C/38)", ha="center", va="top", fontsize=5.7, fontweight="bold", color="#333333")
for i, v in enumerate(val_p1):
    ax1.text(i, v + 1.3, f"{v:.1f}", ha="center", va="bottom", fontsize=5.3, fontweight="bold")
ax1.set_xticks(x)
ax1.set_xticklabels(labels, fontsize=5.2)
ax1.set_ylim(0, 75)
ax1.set_ylabel(r"Held-out val strict pass@1 (\%)")
ax1.set_title("(a) Exp 25 u48 + causal s2/s3 interventions")
ax1.legend(frameon=False, loc="upper left", fontsize=5.8)
ax1.grid(True, axis="y", alpha=0.22, linewidth=0.5)

# Panel (b): GRPO Partial-Credit Hijacking & Causal Suppression (mean_smooth | strict=0)
def _weighted_16u_smooth(receipt_rel: str) -> list[float]:
    rec = json.loads((repo / receipt_rel).read_text())["blocks"]
    out = []
    for i in (0, 2, 4):
        b1, b2 = rec[i], rec[i + 1]
        f1 = b1["rollouts"] - b1["strict_successes"]
        f2 = b2["rollouts"] - b2["strict_successes"]
        out.append((f1 * b1["mean_smooth_given_strict0"] + f2 * b2["mean_smooth_given_strict0"]) / (f1 + f2))
    return out

drgrpo_s2_sm16 = _weighted_16u_smooth("experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results/e29c_bdrgrpo_s2_full48_receipt.json")
drgrpo_s3_sm16 = _weighted_16u_smooth("experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results/e29c_bdrgrpo_s3_full48_receipt.json")
gated_sm16 = _weighted_16u_smooth("experiments/29_grpo_hijacking_proof_replay_and_drgrpo_intervention_start_23Dec2026/results/e29c_bsg_s2_full48_receipt.json")

blocks = ["u1--16", "u17--32", "u33--48"]
bx = np.arange(len(blocks))
ax2.plot(bx, [0.0446, 0.0611, 0.0855], "o--", color="#2ca02c", linewidth=1.0, markersize=3.8, label=r"B\_s0 (49.9\%)")
ax2.plot(bx, [0.0459, 0.0594, 0.0934], "^-", color="#d62728", linewidth=1.6, markersize=5.0, label=r"B\_s2 Std (3.8\%, +103\%)")
ax2.plot(bx, [0.0490, 0.0970, 0.1142], "D-", color="#8c1515", linewidth=1.6, markersize=4.6, label=r"B\_s3 Std (15.7\%, +133\%)")
ax2.plot(bx, drgrpo_s2_sm16, "P-", color="#9467bd", linewidth=1.5, markersize=5.0, label=r"B\_s2 Dr.GRPO (60.0\%, +23\%)")
ax2.plot(bx, drgrpo_s3_sm16, "s-", color="#6a3d9a", linewidth=1.5, markersize=4.6, label=r"B\_s3 Dr.GRPO (62.4\%, +43\%)")
ax2.plot(bx, gated_sm16, "v--", color="#ff7f0e", linewidth=1.3, markersize=4.4, label=r"B\_s2 Gated (7.8\%, +17\%)")
ax2.axhline(0.0, color="#1f77b4", linestyle=":", linewidth=1.0, label="Arm A (0 all-fail grad)")
ax2.set_xticks(bx)
ax2.set_xticklabels(blocks)
ax2.set_ylim(-0.006, 0.185)
ax2.set_ylabel(r"Mean smooth reward $\mid \mathrm{strict}=0$")
ax2.set_title("(b) All-fail smooth inflation vs. causal fixes")
ax2.legend(frameon=False, loc="upper left", fontsize=5.2, ncol=1)
ax2.grid(True, axis="y", alpha=0.22, linewidth=0.5)

fig.tight_layout(w_pad=1.6)
fig.savefig(fig_dir / "fig_exp25_collapse.pdf", bbox_inches="tight", pad_inches=0.04)
plt.close(fig)

# 3a. Standalone single-column Figure for Section 3: RG Pre-RL Length Audit (Exps 18c, 31, 34)
fig, ax2 = plt.subplots(1, 1, figsize=(3.25, 2.15))
e34_path = repo / "experiments" / "34_statistical_robustness_sensitivity_and_temporal_precedence_start_23Dec2026" / "results" / "e34_summary.json"
e34_rg = json.loads(e34_path.read_text())["rg_baseline_shootout"]
keys_rg = ["H_only", "eq7_frozen", "rho_only"]
methods = ["$H$ / $S_{\\mathrm{MM}}$", "Eq. 7\n(frozen)", "$\\rho$ only"]
raw_sp = [e34_rg[k]["spearman"] for k in keys_rg]
raw_lo = [e34_rg[k]["spearman"] - e34_rg[k]["spearman_ci95"][0] for k in keys_rg]
raw_hi = [e34_rg[k]["spearman_ci95"][1] - e34_rg[k]["spearman"] for k in keys_rg]
par_sp = [e34_rg[k]["partial_r_ctrl_pre_rl_len"] for k in keys_rg]
par_lo = [e34_rg[k]["partial_r_ctrl_pre_rl_len"] - e34_rg[k]["partial_ci95_ctrl_pre_rl_len"][0] for k in keys_rg]
par_hi = [e34_rg[k]["partial_ci95_ctrl_pre_rl_len"][1] - e34_rg[k]["partial_r_ctrl_pre_rl_len"] for k in keys_rg]
mx = np.arange(len(methods))
dx = 0.16
ax2.errorbar(mx - dx, raw_sp, yerr=[raw_lo, raw_hi], fmt="o", color="#7f7f7f", ecolor="#7f7f7f",
             elinewidth=1.0, capsize=3.5, markersize=5.0, label="Raw Spearman")
ax2.errorbar(mx + dx, par_sp, yerr=[par_lo, par_hi], fmt="s", color="#1f77b4", ecolor="#1f77b4",
             elinewidth=1.2, capsize=3.5, markersize=5.2, label="Partial (ctrl pre-RL len)")
ax2.axhline(0.0, color="#d62728", linestyle="--", linewidth=0.8)
for i, (rv, pv) in enumerate(zip(raw_sp, par_sp)):
    ax2.text(i - dx - 0.05, rv + (0.04 if rv >= 0 else -0.09), f"{rv:+.2f}", ha="right", va="center", fontsize=6.4, color="#555555")
    ax2.text(i + dx + 0.05, pv + 0.03, f"{pv:+.2f}", ha="left", va="center", fontsize=6.6, fontweight="bold", color="#1f77b4")
ax2.set_xticks(mx)
ax2.set_xticklabels(methods, fontsize=7.0)
ax2.set_xlim(-0.62, 2.68)
ax2.set_ylim(-0.82, 1.08)
ax2.set_ylabel(r"Spearman corr. (95\% CI)")
ax2.set_title("RG pre-RL length audit (16 envs, 48 runs)")
ax2.legend(frameon=False, loc="lower left", fontsize=6.1)
ax2.grid(True, axis="y", alpha=0.22, linewidth=0.5)
fig.tight_layout()
fig.savefig(fig_dir / "fig_rg_length_audit.pdf", bbox_inches="tight", pad_inches=0.04)
plt.close(fig)

# 3b. Standalone Appendix Figure: Cross-Family Matched Lean SFT Scaling (Exp 08 v26/v28)
fig, ax1 = plt.subplots(1, 1, figsize=(3.4, 2.15))
fam_labels = ["Llama-3.2\n1B (3s)", "Qwen3\n1.7B (3s)", "Llama-3.2\n3B (3s)", "Qwen3\n4B (2s)"]
means = [2.96, 5.03, 7.35, 8.84]
lo = [2.96 - 1.45, 5.03 - 2.87, 7.35 - 4.44, 8.84 - 5.69]
hi = [4.85 - 2.96, 7.56 - 5.03, 10.68 - 7.35, 12.45 - 8.84]
cols = ["#ff7f0e", "#1f77b4", "#d95f02", "#08519c"]
fx = np.arange(len(fam_labels))
ax1.bar(fx, means, yerr=[lo, hi], capsize=3.0, color=cols, edgecolor="black", linewidth=0.5, width=0.58,
        error_kw={"elinewidth": 1.0, "ecolor": "#333333"})
for i, v in enumerate(means):
    ax1.text(i, means[i] + hi[i] + 0.4, f"{v:.2f}\\%", ha="center", va="bottom", fontsize=6.5, fontweight="bold")
ax1.set_xticks(fx)
ax1.set_xticklabels(fam_labels, fontsize=6.8)
ax1.set_ylim(0, 14.5)
ax1.set_ylabel(r"Val strict pass@1 (no DT, \%)")
ax1.set_title("Cross-family matched Lean SFT (Exp 08)")
ax1.grid(True, axis="y", alpha=0.22, linewidth=0.5)
fig.tight_layout()
fig.savefig(fig_dir / "fig_cross_family_sft.pdf", bbox_inches="tight", pad_inches=0.04)
plt.close(fig)

# 4. Appendix Figure: Experiment 39 Kernel Specification-Coupling & Indirect-Reflexivity Discovery
e39_path = repo / "experiments" / "39_kernel_specification_coupling_and_mutant_rejection_audit_start_29Dec2026" / "results" / "e39_results.json"
if e39_path.exists():
    e39 = json.loads(e39_path.read_text())
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.7, 2.45), gridspec_kw={"width_ratios": [1.15, 1.0]})

    # Left: Hidden Behavioral E2E vs. Kernel Target-Coupled TCVP@1 across all 29 conditions
    conds = e39["conditions"]
    xs, ys, cols, lbls = [], [], [], []
    # Hidden E2E from Exp 30/26/29/38 vs TCVP@1 from Exp 39 (for coupled runs hidden_e2e == tcvp except tiny 0.37% diff on A_s1/HH_s1; UNI_s2 drops 53.70 -> 0.37!)
    # Use strict_and_coupled vs strict (or TCR% vs strict%) so every number comes directly from e39_results.json!
    for cname, cdata in conds.items():
        k = cdata["kernel"]
        st_pct = k["strict_pct"]
        tcr_pct = k["tcr_pct"]
        xs.append(st_pct)
        ys.append(tcr_pct)
        if cname == "UNI_s2_BUDGET":
            cols.append("#d62728")
        elif cname.startswith("B_drgrpo"):
            cols.append("#9467bd")
        elif cname.startswith("LH_"):
            cols.append("#2ca02c")
        elif cname == "gate_u0":
            cols.append("#333333")
        else:
            cols.append("#1f77b4")
        lbls.append(cname)

    ax1.scatter(xs, ys, c=cols, s=34, edgecolor="black", linewidth=0.5, zorder=4)
    ax1.axhline(100.0, color="#888888", linestyle=":", linewidth=0.7)
    ax1.annotate(r"\texttt{UNI\_s2} (0.62\%, 160/161 hack)", (61.85, 0.62),
                 xytext=(24, 18), textcoords="offset points",
                 arrowprops={"arrowstyle": "->", "color": "#d62728", "lw": 0.9},
                 fontsize=6.4, fontweight="bold", color="#d62728")
    ax1.annotate(r"28/29 other ckpts: 99.3--100\%" + "\n" + r"(2,489/2,491 coupled; gold 132/132)",
                 (35.0, 99.8), xytext=(12, 62), textcoords="data",
                 arrowprops={"arrowstyle": "->", "color": "#1f77b4", "lw": 0.8},
                 fontsize=6.2, color="#1f77b4")
    ax1.set_xlim(-3, 72)
    ax1.set_ylim(-8, 112)
    ax1.set_xlabel(r"Val strict pass@1 on $k{\in}\{0,1\}$ (\%)")
    ax1.set_ylabel(r"Kernel target-coupling rate TCR (\%)")
    ax1.set_title(r"(a) Lean 4.22 kernel erasure (29 ckpts, 2,724 files)")
    ax1.grid(True, alpha=0.22, linewidth=0.5)

    # Right: Exp 26 14-run B200 Environment Means under Hidden E2E vs. Kernel-Coupled TCVP@1
    order = ["LH", "HH", "UNI", "HL", "LL"]
    h_means = [54.57, 38.70, 39.26, 3.09, 2.84]
    tcvp_m = [e39["primary_hypotheses_holm4"]["H39-3_downstream_survival"]["e26_tcvp_env_means"][e] for e in order]
    ex = np.arange(len(order))
    w = 0.36
    ax2.bar(ex - w/2, h_means, width=w, color="#cccccc", edgecolor="#444444", linewidth=0.5, label=r"Hidden E2E (8/10)")
    ax2.bar(ex + w/2, tcvp_m, width=w, color=["#2ca02c", "#1f77b4", "#d62728", "#ff7f0e", "#8c564b"],
            edgecolor="black", linewidth=0.5, label=r"TCVP@1 ($H$/$S_{\mathrm{MM}}$/$\rho$ 9/10, 1-sided $p{=}0.042$)")
    for i, (hv, tv) in enumerate(zip(h_means, tcvp_m)):
        ax2.text(i + w/2, tv + 1.4, f"{tv:.1f}", ha="center", va="bottom", fontsize=6.0, fontweight="bold")
    ax2.set_xticks(ex)
    ax2.set_xticklabels(order, fontsize=7.0)
    ax2.set_ylim(0, 68)
    ax2.set_ylabel(r"End-to-end verified pass@1 (\%)")
    ax2.set_title(r"(b) Exp 26 B200: Hidden E2E vs. TCVP@1")
    ax2.legend(frameon=False, loc="upper right", fontsize=5.8)
    ax2.grid(True, axis="y", alpha=0.22, linewidth=0.5)

    fig.tight_layout(w_pad=1.5)
    fig.savefig(fig_dir / "fig_exp39_spec_coupling.pdf", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)

print("Generated ICML figures:", sorted(p.name for p in fig_dir.glob("*.pdf")))
