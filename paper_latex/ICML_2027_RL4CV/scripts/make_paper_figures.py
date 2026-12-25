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

    # Right: 5-cell Held-Out Validation Gain U (pp) vs Frozen Math Eq. 7 U_hat (12-25-2026, 10,800 cells, no DT)
    an5_path = exp26_dir / "results" / "e26_5cell_analysis_12-25-2026.json"
    if an5_path.exists():
        an5 = json.loads(an5_path.read_text())
        suite = an5["suite_latest_5cell"]
        ckpts = an5["checkpoints"]
        order = ["LH", "HH", "UNI", "LL", "HL"]
        xlabels = [r"LH" + "\n" + r"(100\% C)", r"HH" + "\n" + r"(41\% C)", r"UNI" + "\n" + r"(100\% C)", r"LL" + "\n" + r"(100\% C)", r"HL" + "\n" + r"(100\% C)"]
        obs_d = [suite["observed_delta_vs_gate_pp"][e] for e in order]
        eq7_d = [ckpts[suite["picked_checkpoints"][e]]["eq7_uhat_matchedC_pp"] for e in order]
        ci_lo = [obs_d[i] - ckpts[suite["picked_checkpoints"][e]]["vs_gate_u0"]["ci95_pp"][0] for i, e in enumerate(order)]
        ci_hi = [ckpts[suite["picked_checkpoints"][e]]["vs_gate_u0"]["ci95_pp"][1] - obs_d[i] for i, e in enumerate(order)]
        x = np.arange(len(order))
        w = 0.36
        ax2.bar(x - w/2, eq7_d, width=w, color="#dddddd", edgecolor="#444444", hatch="///", linewidth=0.6,
                label=r"Budget-matched Eq. 7 $\hat{U}$ (1/10)")
        ax2.bar(x + w/2, obs_d, width=w, yerr=[ci_lo, ci_hi], capsize=2.5,
                color=[colors[e] for e in order], edgecolor="black", linewidth=0.5,
                error_kw={"elinewidth": 0.9, "ecolor": "#222222"},
                label=r"Observed val $U$ ($S_{\mathrm{MM}}$ 8/10; 5/6 prosp.)")
        ax2.axhline(0.0, color="#333333", linewidth=0.7)
        for i, (ov, ev, hi) in enumerate(zip(obs_d, eq7_d, ci_hi)):
            if ov >= 0:
                ax2.text(i + w/2, ov + hi + 1.5, f"{ov:+.1f}", ha="center", va="bottom", fontsize=6.2, fontweight="bold")
            else:
                ax2.text(i + w/2, ov - ci_lo[i] - 1.5, f"{ov:+.1f}", ha="center", va="top", fontsize=6.2, fontweight="bold")
        ax2.set_xticks(x)
        ax2.set_xticklabels(xlabels, fontsize=6.4)
        ax2.set_ylim(-14, 76)
        ax2.set_ylabel(r"Val $\Delta$pass@1 vs gate (pp)")
        ax2.set_title(r"(b) Wave-0 val $U$ (+58.7 pp B200) vs. Eq. 7")
        ax2.legend(frameon=False, loc="upper right", fontsize=5.9)
        ax2.grid(True, axis="y", alpha=0.22, linewidth=0.5)
    else:
        raise FileNotFoundError(f"Missing 5-cell analysis artifact: {an5_path}")

    fig.tight_layout(w_pad=1.6)
    fig.savefig(fig_dir / "fig_exp26_overview.pdf", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)

# 2. Figure 2: Exp 25 Reward-Channel Collapse Mechanism (2-panel, from RESULTS_rollout_collapse_audit_12-23-2026.md)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.7, 2.38), gridspec_kw={"width_ratios": [1.0, 1.15]})

# Panel (a): Held-out u48 strict pass@1 across all 7 runs
labels = [r"A\_s0", r"A\_s1", r"A\_s2", r"B\_s0", r"B\_s1", r"B\_s2", r"B\_s3"]
val_p1 = [37.34, 54.26, 61.06, 49.86, 50.23, 3.82, 15.65]
bar_cols = ["#1f77b4", "#1f77b4", "#1f77b4", "#2ca02c", "#2ca02c", "#d62728", "#d62728"]
x = np.arange(len(labels))
bars = ax1.bar(x, val_p1, color=bar_cols, edgecolor="black", linewidth=0.5, width=0.64)
ax1.axhline(4.26, color="#666666", linestyle="--", linewidth=0.8, label=r"Start (u0: 4.26\%)")
for i, v in enumerate(val_p1):
    ax1.text(i, v + 1.5, f"{v:.1f}", ha="center", va="bottom", fontsize=6.5, fontweight="bold")
ax1.set_xticks(x)
ax1.set_xticklabels(labels, fontsize=7.0)
ax1.set_ylim(0, 72)
ax1.set_ylabel(r"Held-out val strict pass@1 (\%)")
ax1.set_title("(a) Exp 25 u48 outcomes (3A vs. 4B)")
ax1.legend(frameon=False, loc="upper right")
ax1.grid(True, axis="y", alpha=0.22, linewidth=0.5)

# Panel (b): GRPO Partial-Credit Hijacking (mean_smooth | strict=0 across 16-update blocks)
blocks = ["u1--16", "u17--32", "u33--48"]
bx = np.arange(len(blocks))
ax2.plot(bx, [0.0446, 0.0611, 0.0855], "o--", color="#2ca02c", linewidth=1.3, markersize=4.5, label=r"B\_s0 (val 49.9\%)")
ax2.plot(bx, [0.0426, 0.0652, 0.0658], "s--", color="#98df8a", linewidth=1.3, markersize=4.5, label=r"B\_s1 (val 50.2\%)")
ax2.plot(bx, [0.0459, 0.0594, 0.0934], "^-", color="#d62728", linewidth=1.8, markersize=5.5, label=r"B\_s2 stall (val 3.8\%, +103\%)")
ax2.plot(bx, [0.0490, 0.0970, 0.1142], "D-", color="#8c1515", linewidth=1.8, markersize=5.0, label=r"B\_s3 collapse (val 15.7\%, +133\%)")
ax2.axhline(0.0, color="#1f77b4", linestyle=":", linewidth=1.1, label="Arm A (strict: 0 all-fail grad)")
ax2.set_xticks(bx)
ax2.set_xticklabels(blocks)
ax2.set_ylim(-0.006, 0.168)
ax2.set_ylabel(r"Mean smooth reward $\mid \mathrm{strict}=0$")
ax2.set_title("(b) Partial-credit inflation on zero-strict failures")
ax2.legend(frameon=False, loc="upper left", fontsize=6.3, ncol=1)
ax2.grid(True, alpha=0.22, linewidth=0.5)

fig.tight_layout(w_pad=1.8)
fig.savefig(fig_dir / "fig_exp25_collapse.pdf", bbox_inches="tight", pad_inches=0.04)
plt.close(fig)

# 3. Figure 3: Cross-Family Matched Lean SFT Scaling (Exp 08 v26/v28) & Cross-Domain Ranking Summary (Exp 16/18c)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.7, 2.32), gridspec_kw={"width_ratios": [1.0, 1.15]})

# Panel (a): Cross-family SFT pass@1 with 95% CIs (Exp 08 v26 + v28 results.md)
fam_labels = ["Llama-3.2\n1B (3s)", "Qwen3\n1.7B (3s)", "Llama-3.2\n3B (3s)", "Qwen3\n4B (2s)"]
means = [2.96, 5.03, 7.35, 8.84]
lo = [2.96 - 1.45, 5.03 - 2.87, 7.35 - 4.44, 8.84 - 5.69]
hi = [4.85 - 2.96, 7.56 - 5.03, 10.68 - 7.35, 12.45 - 8.84]
cols = ["#ff7f0e", "#1f77b4", "#d95f02", "#08519c"]
fx = np.arange(len(fam_labels))
ax1.bar(fx, means, yerr=[lo, hi], capsize=3.0, color=cols, edgecolor="black", linewidth=0.5, width=0.58,
        error_kw={"elinewidth": 1.0, "ecolor": "#333333"})
for i, v in enumerate(means):
    ax1.text(i, means[i] + hi[i] + 0.4, f"{v:.2f}\\%", ha="center", va="bottom", fontsize=6.6, fontweight="bold")
ax1.set_xticks(fx)
ax1.set_xticklabels(fam_labels, fontsize=6.8)
ax1.set_ylim(0, 14.5)
ax1.set_ylabel(r"Val strict pass@1 (no DT, \%)")
ax1.set_title("(a) Cross-family Lean SFT (Exp 08)")
ax1.grid(True, axis="y", alpha=0.22, linewidth=0.5)

# Panel (b): Exp 18c / Exp 34 (16 Reasoning Gym RL envs, 48 runs) Raw vs Collider-Free Pre-RL Probe Length Partial Spearman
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
             elinewidth=1.0, capsize=3.5, markersize=5.2, label="Raw Spearman")
ax2.errorbar(mx + dx, par_sp, yerr=[par_lo, par_hi], fmt="s", color="#1f77b4", ecolor="#1f77b4",
             elinewidth=1.2, capsize=3.5, markersize=5.4, label="Partial (ctrl pre-RL len)")
ax2.axhline(0.0, color="#d62728", linestyle="--", linewidth=0.8)
for i, (rv, pv) in enumerate(zip(raw_sp, par_sp)):
    ax2.text(i - dx - 0.05, rv + (0.04 if rv >= 0 else -0.09), f"{rv:+.2f}", ha="right", va="center", fontsize=6.4, color="#555555")
    ax2.text(i + dx + 0.05, pv + 0.03, f"{pv:+.2f}", ha="left", va="center", fontsize=6.6, fontweight="bold", color="#1f77b4")
ax2.set_xticks(mx)
ax2.set_xticklabels(methods, fontsize=7.0)
ax2.set_xlim(-0.62, 2.68)
ax2.set_ylim(-0.82, 1.08)
ax2.set_ylabel(r"Spearman corr. (95\% CI)")
ax2.set_title("(b) RG pre-RL length audit (Exps 18c, 31, 34)")
ax2.legend(frameon=False, loc="lower left", fontsize=6.3)
ax2.grid(True, axis="y", alpha=0.22, linewidth=0.5)

fig.tight_layout(w_pad=2.0)
fig.savefig(fig_dir / "fig_cross_family_and_rg.pdf", bbox_inches="tight", pad_inches=0.04)
plt.close(fig)

print("Generated ICML figures:", sorted(p.name for p in fig_dir.glob("*.pdf")))
