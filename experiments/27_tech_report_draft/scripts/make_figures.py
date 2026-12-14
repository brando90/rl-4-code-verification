"""TLDR: Exp 26 paper figures (rho-H plane, pass@1 vs budget, forecast vs observed) from the frozen forecast and analysis JSON.
usage: python scripts/make_figures.py <exp26_dir>   -> figures/fig_rho_H.pdf, fig_curves.pdf, fig_pred_vs_obs.pdf (skips any figure whose inputs are missing)
"""
import json, math, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
here = Path(__file__).resolve().parent.parent; X = Path(sys.argv[1]); F = here / "figures"; F.mkdir(exist_ok=True)
envs = ["HH", "HL", "LH", "LL", "UNI"]; col = dict(zip(envs, ["C0", "C1", "C2", "C3", "0.4"]))
fc_p, an_p = X / "forecasts" / "e26_forecast.json", X / "analysis" / "out" / "results_e26.json"
fc = json.loads(fc_p.read_text()) if fc_p.exists() else None
an = json.loads(an_p.read_text()) if an_p.exists() else None
B = an.get("BUDGET", {}) if an else {}
if fc:
    fig, ax = plt.subplots(figsize=(4.2, 3.4)); U = B.get("U")
    xs = [math.log(fc["measurements"][e]["rho"]) for e in envs]; ys = [fc["measurements"][e]["H"] for e in envs]
    sc = ax.scatter(xs, ys, c=[100 * U[e] for e in envs] if U else "k", cmap="viridis", s=60)
    for e, x, y in zip(envs, xs, ys): ax.annotate(e, (x, y), xytext=(4, 4), textcoords="offset points")
    if U: fig.colorbar(sc, label="observed U at C (pts)")
    ax.set_xlabel(r"$\log\rho$ (probe mean)"); ax.set_ylabel("H (probe mean)"); fig.tight_layout(); fig.savefig(F / "fig_rho_H.pdf"); plt.close(fig)
if fc and B.get("run_pass_at_1"):
    g = fc["gate"]["pass_at_1"]; H = an.get("HALF", {}).get("run_pass_at_1", {}); C = fc["budget_C_million"]
    fig, ax = plt.subplots(figsize=(4.6, 3.4))
    for i, e in enumerate(envs):
        pts = [(0, 100 * g)]
        for x, d in ((C / 2, H.get(e, {})), (C, B["run_pass_at_1"][e])):
            vals = [100 * v for v in d.values()]
            ax.scatter([x + 0.15 * (i - 2)] * len(vals), vals, color=col[e], s=12, alpha=0.6)
            if vals: pts.append((x, sum(vals) / len(vals)))
        ax.plot(*zip(*pts), color=col[e], marker="o", label=e)
    ax.set_xlabel("generated tokens (millions)"); ax.set_ylabel("val strict pass@1 (%)"); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(F / "fig_curves.pdf"); plt.close(fig)
if fc and B.get("U"):
    uh = fc["paper_frozen_14b_U_hat"]; s = lambda v: 100 * v if abs(v) <= 1.5 else v
    fig, ax = plt.subplots(figsize=(4.0, 3.6))
    for e in envs: ax.scatter(s(uh[e]), 100 * B["U"][e], color=col[e], s=60); ax.annotate(e, (s(uh[e]), 100 * B["U"][e]), xytext=(4, 4), textcoords="offset points")
    acc = B.get("L3", {}).get("pairwise_acc_10")
    ax.set_xlabel(r"frozen $\hat U$ (pts, paper 14B coefficients)"); ax.set_ylabel("observed U at C (pts)")
    ax.set_title(f"pairwise rank accuracy {acc:.2f}" if acc is not None else ""); fig.tight_layout(); fig.savefig(F / "fig_pred_vs_obs.pdf"); plt.close(fig)
print("figures:", sorted(p.name for p in F.glob("*.pdf")))
