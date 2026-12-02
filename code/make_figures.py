"""Builds the figures (PDF + PNG) and LaTeX tables from results/results.json."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "..", "results", "results.json")))
FIG = os.path.join(HERE, "..", "figures"); os.makedirs(FIG, exist_ok=True)
TAB = os.path.join(HERE, "..", "tables"); os.makedirs(TAB, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 9, "axes.titlesize": 9,
    "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
    "xtick.color": "#666666", "ytick.color": "#666666",
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6,
    "axes.axisbelow": True, "savefig.dpi": 300, "savefig.bbox": "tight",
})

# Colour follows the method (fixed categorical order); hatch/marker give a
# second encoding for greyscale printing.
STYLE = {
    "Assurance workflow":      dict(c="#257de0", h="",     m="o"),
    "Cross-model triage":      dict(c="#f47230", h="////", m="s"),
    "ID check + proofreading": dict(c="#00b894", h="\\\\\\\\", m="^"),
    "ID check":                dict(c="#f2a600", h="....", m="D"),
    "Proofreading":            dict(c="#ee7fac", h="xxx",  m="v"),
}
ORDER = ["Proofreading", "ID check", "ID check + proofreading", "Cross-model triage", "Assurance workflow"]
ERR = ["FAB", "VAL", "TIME", "ATTR", "CITE", "OVR"]
ERR_LABEL = {"FAB": "Fabricated\nevent", "VAL": "Altered\nvalue", "TIME": "Time /\ntime zone",
             "ATTR": "Misattri-\nbution", "CITE": "Wrong\ncitation", "OVR": "Interpretive\noverreach"}


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"))
    plt.close(fig)


# --- Figure: recall by error type ------------------------------------------
fig, ax = plt.subplots(figsize=(6.8, 2.9))
w = 0.16
x = np.arange(len(ERR))
for i, m in enumerate(ORDER):
    bt = R["main"][m]["by_type"]
    y = np.array([bt[e]["recall"] for e in ERR])
    lo = y - np.array([bt[e]["ci"][0] for e in ERR]); hi = np.array([bt[e]["ci"][1] for e in ERR]) - y
    st = STYLE[m]
    ax.bar(x + (i - 2) * w, y, w * 0.88, color=st["c"], hatch=st["h"], edgecolor="white",
           linewidth=0.0, label=m, zorder=2)
    ax.errorbar(x + (i - 2) * w, y, yerr=[lo, hi], fmt="none", ecolor="#444444", elinewidth=0.6, capsize=1.2, zorder=3)
ax.set_xticks(x, [ERR_LABEL[e] for e in ERR])
ax.set_ylabel("Errors detected and corrected")
ax.set_ylim(0, 1); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.grid(axis="x", visible=False)
ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.16), frameon=False, handlelength=1.4, columnspacing=1.0)
save(fig, "fig_recall_by_error_type")

# --- Figure: residual errors vs examiner effort -----------------------------
fig, ax = plt.subplots(figsize=(4.6, 3.0))
base = R["main"]["None"]["residual_per100"]
ax.axhline(base, color="#999999", lw=1, ls="--", zorder=1)
ax.text(1, base + 0.25, "no verification", color="#666666", fontsize=8, va="bottom")
offs = {"Proofreading": (6, 5), "ID check": (6, -2), "ID check + proofreading": (8, -3),
        "Cross-model triage": (4, -17), "Assurance workflow": (-12, 8)}
for m in ORDER:
    s = R["main"][m]; st = STYLE[m]
    y = s["residual_per100"]; lo, hi = s["residual_ci"]
    ax.errorbar(s["minutes"], y, yerr=[[y - lo], [hi - y]], fmt=st["m"], ms=7, color=st["c"],
                mec="white", mew=1.0, ecolor="#444444", elinewidth=0.7, capsize=2, zorder=3)
    ax.annotate(m, (s["minutes"], y), xytext=offs[m], textcoords="offset points", fontsize=8,
                color="#191919", ha="right" if offs[m][0] < 0 else "left")
ax.set_xlabel("Examiner time per report (min, illustrative time model)")
ax.set_ylabel("Residual errors per 100 claims")
ax.set_ylim(0, base * 1.12); ax.set_xlim(-3, max(R["main"][m]["minutes"] for m in ORDER) * 1.12)
save(fig, "fig_residual_vs_effort")

# --- Figure: sensitivity ----------------------------------------------------
SW = [("systematic_frac", "Share of errors made consistently by all models"),
      ("r_fact", "Examiner diligence (P detect, flagged factual claim)"),
      ("a2_grade_acc", "A2 support-grading accuracy"),
      ("n_claims_mean", "Claims per report (mean)")]
SWM = ["Proofreading", "ID check + proofreading", "Cross-model triage", "Assurance workflow"]
fig, axs = plt.subplots(2, 2, figsize=(6.8, 4.6))
for ax, (p, lab) in zip(axs.flat, SW):
    d = R["sweeps"][p]
    xs = [float(k) for k in d.keys()]
    for m in SWM:
        st = STYLE[m]
        ax.plot(xs, [d[k][m]["recall"] for k in d], color=st["c"], marker=st["m"], ms=4.5, lw=2,
                mec="white", mew=0.8, label=m)
    ax.axvline(float(R["params"][p]), color="#bbbbbb", lw=0.8, ls=":", zorder=1)
    ax.set_xlabel(lab); ax.set_ylim(0, 1)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
for ax in axs[:, 0]:
    ax.set_ylabel("Overall recall")
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.03), frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.96))
save(fig, "fig_sensitivity")

# --- Tables -----------------------------------------------------------------
def pct(v): return f"{100 * v:.1f}"

rows = []
for m in ["None"] + ORDER:
    s = R["main"][m]
    rows.append(f"{m} & {pct(s['recall'])} [{pct(s['recall_ci'][0])}, {pct(s['recall_ci'][1])}] & "
                f"{s['residual_per100']:.2f} & {pct(s['clean_reports'])} & {s['decisions']:.1f} & "
                f"{s['minutes']:.0f} & {s['wrong_alter']:.2f} \\\\")
open(os.path.join(TAB, "tab_main.tex"), "w").write("\n".join(rows) + "\n")

rows = []
full = R["ablations"]["Full workflow"]
for m, s in R["ablations"].items():
    d = "--" if m == "Full workflow" else f"{100 * (s['recall'] - full['recall']):+.1f}"
    weak = min(ERR, key=lambda e: s["by_type"][e]["recall"] - full["by_type"][e]["recall"]) if m != "Full workflow" else None
    SHORT = dict(FAB="Fabricated event", VAL="Altered value", TIME="Time error", ATTR="Misattribution",
                 CITE="Wrong citation", OVR="Overreach")
    wtxt = "-- & --" if weak is None else f"{SHORT[weak]} & {pct(full['by_type'][weak]['recall'])}$\\to${pct(s['by_type'][weak]['recall'])}"
    rows.append(f"{m} & {pct(s['recall'])} & {d} & {s['residual_per100']:.2f} & {s['minutes']:.0f} & {wtxt} \\\\")
open(os.path.join(TAB, "tab_ablation.tex"), "w").write("\n".join(rows) + "\n")
print("figures and tables written")
