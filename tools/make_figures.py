# -*- coding: utf-8 -*-
"""
Generate one PDF per scenario (transient curves of the paper) from Mercury
transient-analysis exports. Both export layouts are accepted: a single Time
column, or one Time column per metric (Mercury GUI export).

Usage (from the repository root):
    python tools/make_figures.py [curves_folder] [output_folder]
Defaults: results/mercury-script/transient_curves -> figures/transient_curves
Curves are plotted up to the mission window T_w = 140 min. The dotted lines mark
the first times at which the warning probability reaches 50 %, 90 % and 95 %.
"""
import sys, os, re, glob
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("curves", nargs="?", default=os.path.join(ROOT, "results", "mercury-script", "transient_curves"))
parser.add_argument("output", nargs="?", default=os.path.join(ROOT, "figures", "transient_curves"))
parser.add_argument("--figure12-only", action="store_true", help="Draw only the three-buoy detection checkpoints.")
args = parser.parse_args()
CURVES_DIR, OUT_DIR = args.curves, args.output
TW = 140.0
PERCENTILES = [0.50, 0.90, 0.95]
PCT_COLOR = {0.50: "green", 0.90: "darkorange", 0.95: "red"}
LABEL_Y = {0.50: 0.36, 0.90: 0.74, 0.95: 0.87}
N_NAME = {"one": 1, "two": 2, "three": 3}
os.makedirs(OUT_DIR, exist_ok=True)


def ler(path):
    """Read a Mercury .txt export; return a DataFrame with Time + one column per metric."""
    with open(path, encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()
    header = [c.strip() for c in lines[1].split("\t") if c.strip()]
    metrics = header[1:]
    rows = []
    for ln in lines[2:]:
        v = [x for x in ln.split("\t") if x.strip() != ""]
        if not v:
            continue
        v = [float(x) for x in v]
        if len(v) == 2 * len(metrics):          # one Time column per metric
            rows.append([v[0]] + v[1::2])
        elif len(v) == len(metrics) + 1:        # single Time column
            rows.append(v)
    df = pd.DataFrame(rows, columns=["Time"] + metrics)
    df = df.drop_duplicates(subset="Time", keep="last").sort_values("Time")
    df = df[df["Time"] <= TW + 1e-9]                 # plot only up to T_w = 140 min
    # drop repeated columns (e.g. P{#ToB2=1} identical to P{#ToB2>0})
    keep = ["Time"]
    for c in metrics:
        if not any(np.allclose(df[c], df[k]) for k in keep[1:]):
            keep.append(c)
    return df[keep].reset_index(drop=True)


def role(col):
    # legacy place names: P18 = detected, P17 = warning, P13/P9/P5 = not detected
    if re.search(r"#P18\b", col):
        return r"$P_{\mathrm{det}}$", "#003f5c", 0
    if re.search(r"#P17\b", col):
        return r"$P_{\mathrm{warn}}$", "#ff6361", 2
    if "Detected" in col:
        return r"$P_{\mathrm{det}}$", "#003f5c", 0
    if re.search(r"#P1\b", col):
        return r"$P_{\mathrm{warn}}$", "#ff6361", 2
    return r"$P_{\mathrm{nondet}}$", "#bc5090", 1


def first_time_reaching(t, p, target):
    idx = np.where(p >= target)[0]
    if len(idx) == 0:
        return np.nan
    k = idx[0]
    if k == 0:
        return t[0]
    return t[k-1] + (target - p[k-1]) * (t[k] - t[k-1]) / (p[k] - p[k-1])


def figure12():
    path = os.path.join(CURVES_DIR, "TsunamiDetection-TransientAnalysis-threebuoys98.txt")
    df = ler(path)
    t, det = df["Time"].to_numpy(), df["P{#Detected>0}"].to_numpy()
    if not np.array_equal(t, np.arange(141)):
        raise ValueError("Figure 12 requires the recorded one-minute time grid.")
    targets = (28.6, 30.0)
    values = np.interp(targets, t, det)
    with plt.style.context("default"), plt.rc_context({"font.size": 9, "pdf.fonttype": 42,
             "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .65}):
        fig, ax = plt.subplots(figsize=(3.45, 2.35))
        fig.subplots_adjust(left=.18, right=.96, bottom=.22, top=.96)
        ax.plot(t, det, color="#175678", lw=2)
        ax.scatter(targets, values, c="#175678", edgecolors="white", linewidths=.6, s=23, zorder=4)
        for x, y, xy in zip(targets, values, ((8,.72), (26,.29))):
            ax.annotate(f"{x:g} min: {y:.3f}", (x,y), xytext=xy, fontsize=8,
                        bbox=dict(fc="#e2f3e3", ec="none", pad=2),
                        arrowprops=dict(arrowstyle="-", color="#175678", lw=.7))
        ax.set(xlim=(0,40), ylim=(0,.82), xticks=(0,10,20,30,40), yticks=(0,.2,.4,.6,.8),
               xlabel="Time after earthquake (min)", ylabel="Detection probability")
        ax.grid(axis="y", alpha=.19)
        fig.savefig(os.path.join(OUT_DIR, "scenario-grid-98-checkpoints.pdf"),
                    metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)
    print("Figure 12: " + ", ".join(f"Pdet({x:g})={y:.9f}" for x, y in zip(targets, values)))


figure12()
if args.figure12_only:
    sys.exit(0)
summary = []
plt.style.use("seaborn-v0_8-whitegrid")
for path in sorted(glob.glob(os.path.join(CURVES_DIR, "*.txt"))):
    m = re.search(r"(one|two|three)buoys(\d+)", os.path.basename(path), re.I)
    n, sp = N_NAME[m.group(1).lower()], int(m.group(2)) / 100
    df = ler(path)
    t = df["Time"].to_numpy()
    cols = sorted(df.columns[1:], key=lambda c: role(c)[2])

    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    row = {"N": n, "SP": sp}
    for c in cols:
        label, color, _ = role(c)
        p = df[c].to_numpy()
        v = float(np.interp(TW, t, p))
        row[label.strip("$").replace("\\mathrm", "").replace("{", "").replace("}", "")] = v
        ax.plot(t, p, color=color, lw=2.8, label=f"{label} = {v:.4f}")
    warn = [c for c in cols if role(c)[2] == 2][0]
    pw = df[warn].to_numpy()
    for q in PERCENTILES:
        tq = first_time_reaching(t, pw, q)
        row[f"T{int(q*100)}_warn"] = tq
        if not np.isnan(tq) and tq <= TW:
            ax.axvline(tq, color=PCT_COLOR[q], ls=":", lw=1.6)
            left = q > 0.5
            ax.text(tq + (-1.5 if left else 1.5), LABEL_Y[q], f"T{int(q*100)} = {tq:.1f} min",
                    ha="right" if left else "left", va="center", fontsize=13, weight="bold",
                    bbox=dict(boxstyle="round,pad=0.25", fc=PCT_COLOR[q], ec="white", alpha=0.6))
    summary.append(row)
    ax.axvline(TW, color="gray", ls="--", lw=1.4)
    ax.set_title(f"N = {n} buoy{'s' if n > 1 else ''}, SP = {sp:.2f}", fontsize=18, weight="bold")
    ax.set_xlim(0, TW); ax.set_ylim(-0.03, 1.03)
    ax.set_xlabel("Time after the earthquake (min)", fontsize=16)
    ax.set_ylabel("Probability", fontsize=16)
    ax.tick_params(labelsize=14)
    ax.legend(fontsize=13, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3,
              title=f"Values at $T_w$ = {TW:.0f} min", title_fontsize=13,
              frameon=False, handlelength=1.4, columnspacing=1.0)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, os.path.basename(path) + ".pdf"), bbox_inches="tight")
    plt.close(fig)

table = pd.DataFrame(summary).sort_values(["N", "SP"])
table.to_csv(os.path.join(OUT_DIR, "summary_at_Tw.csv"), index=False, float_format="%.5f")
print(table.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
