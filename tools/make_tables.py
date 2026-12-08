# -*- coding: utf-8 -*-
"""
Parse the console output of the Mercury script (TWS_SPN_sensitivity.mry, block
`main`) and generate:
  results/mercury-script/sensitivity_t140.csv   (all scenarios, full precision)
  results/mercury-script/grid_NxSP_t140.csv     (N x SP grid)
  tables/tab_sensitivity_results.tex            (Table "Transient sensitivity results")
  tables/tab_pivoted_metrics.tex                (Table "Impact of SP", N = 3)

Usage (from the repository root):
    python tools/make_tables.py [console_output.txt]
Default Table 7 input: results/mercury-script/sensitivity_t140_console.txt.
Table 6 always uses results/mercury-gui/table6-reference.csv.
No Mercury installation is needed.
"""
import csv
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    ROOT, "results", "mercury-script", "sensitivity_t140_console.txt")
RES = os.path.join(ROOT, "results", "mercury-script")
TAB = os.path.join(ROOT, "tables")
os.makedirs(TAB, exist_ok=True)

LABEL = {"S4-EE": "S4-EE", "N1": "N1", "N2": "N2",
         "SP=0.8": "SP80", "SP=0.85": "SP85", "SP=0.95": "SP95", "SP=0.98": "SP98",
         "TTSM=1": "TT1", "TTSM=10": "TT10", "TTSM=30": "TT30",
         "MTTRSC=1": "SR1", "MTTRSC=60": "SR60", "MTTRSC=720": "SR720", "UP": "UP"}
num = r"([-\d.Ee]+)"
scen, grid = [], []
for line in open(SRC, encoding="utf-8"):
    vals = dict(re.findall(r"(Pdet|Pnondet|Pwarn|Dcomm|Pcoast_nowarn)=" + num, line))
    if not vals:
        continue
    key = line.split("|")[0].strip()
    row = {k: float(v) for k, v in vals.items()}
    m = re.match(r"N=(\d) SP=([\d.]+)", key)
    if m:
        grid.append({"N": int(m.group(1)), "SP": float(m.group(2)), **row})
    else:
        scen.append({"scenario": LABEL.get(key, key), **row})

with open(os.path.join(RES, "sensitivity_t140.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, ["scenario", "Pdet", "Pnondet", "Pwarn", "Dcomm", "Pcoast_nowarn"])
    w.writeheader()
    w.writerows(scen)
with open(os.path.join(RES, "grid_NxSP_t140.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, ["N", "SP", "Pdet", "Pnondet", "Pwarn", "Dcomm"])
    w.writeheader()
    w.writerows(grid)


def p5(x):
    """Five decimals; scientific notation when the value would round to < 1e-4."""
    if 0 < x < 5e-5:
        m, e = f"{x:.1e}".split("e")
        return f"${m}\\times10^{{{int(e)}}}$"
    return f"{x:.5f}"


S = {r["scenario"]: r for r in scen}


def row(sc, param):
    r = S[sc]
    display = {"S4-EE": "Baseline", "UP": "Buoy repair"}.get(sc, sc)
    return (f"{display} & {param} & {r['Pdet']:.4f} & {p5(r['Pnondet'])} & "
            f"{r['Pwarn']:.4f} & {r['Dcomm']:.4f}\\\\")


groups = [
    ("Baseline", [("S4-EE", "--")]),
    ("Buoy redundancy (detection layer)", [("N1", "$N=1$"), ("N2", "$N=2$")]),
    ("Detection probability (sensing layer)",
     [(f"SP{v}", f"$\\mathrm{{SP}}=0.{v}$") for v in ("80", "85", "95", "98")]),
    ("Transmission duration (communication layer)",
     [(f"TT{v}", f"$\\mathrm{{TTSM}}={v}$ min") for v in ("1", "10", "30")]),
    ("Service recovery at fixed availability 0.998 (communication layer)",
     [(f"SR{v}", f"$\\mathrm{{MTTRSC}}={v}$ min") for v in ("1", "60", "720")]),
    ("Initial state", [("UP", "All up at $t=0$; $\\mathrm{MTTR}_b=1800$ min")]),
]
out = [r"\begin{table*}[htb!]", r"\centering",
       r"\captionsetup{font={color=reviewred},labelfont={color=reviewred}}",
       r"\caption{Transient sensitivity results at $T_w=140$ min (baseline: buoys remain operational and the service starts in its stationary distribution).}",
       r"\label{tab:sensitivity_results}", r"\small", r"\arrayrulecolor{reviewred}", r"\color{reviewred}",
       r"\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}llcccc@{}}", r"\toprule",
       r"\textbf{Scenario} & \textbf{Changed parameter} & $P_{\mathrm{det}}$ & $P_{\mathrm{nondet}}$ & $P_{\mathrm{warn}}$ & $\Delta_{\mathrm{comm}}$\\"]
for gi, (title, rows) in enumerate(groups):
    out.append(r"\midrule")
    out.append(r"\multicolumn{6}{@{}l}{\textit{" + title + "}}\\\\")
    out += [row(sc, p) for sc, p in rows]
out += [r"\bottomrule", r"\end{tabular*}", r"\end{table*}"]
open(os.path.join(TAB, "tab_sensitivity_results.tex"), "w").write("\n".join(out) + "\n")

piv = [r"\begin{table*}[htb!]", r"    \centering",
       r"    \captionsetup{font={color=reviewred},labelfont={color=reviewred}}",
       r"    \arrayrulecolor{reviewred}", r"    \color{reviewred}",
       r"    \caption{Impact of buoy detection success probability (\texttt{SP}) on key performance metrics at the mission time window $T_w = 140$ minutes (three-buoy configuration).}",
       r"    \label{tab:pivoted_metrics}",
       r"    \begin{tabular*}{\textwidth}{@{\extracolsep{\fill}} c c c c @{}}", r"        \toprule",
       r"        \textbf{Scenario (SP)} & \shortstack{\textbf{Detection} \\ \texttt{Psuc\_det}($T_w$)} & \shortstack{\textbf{No Detection} \\ \texttt{Pnondet}($T_w$)} & \shortstack{\textbf{Alert Received} \\ \texttt{Psuc\_warning}($T_w$)} \\",
       r"        \midrule"]
with open(os.path.join(ROOT, "results", "mercury-gui", "table6-reference.csv"), newline="") as f:
    ref = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
if [r["SP"] for r in ref] != [.80, .85, .90, .95, .98]:
    raise ValueError("Expected one reference run per Table 6 sensing probability")
for r in ref:
    miss = r["P0"] + r["P2"]
    if abs(miss - r["Pmiss_cumulative"]) > 1e-14:
        raise ValueError(f"Inconsistent reference miss probability at SP={r['SP']}")
    if miss < 1e-4:
        m, e = f"{miss:.3e}".split("e")
        shown = f"${m}\\times10^{{{int(e)}}}$"
    else:
        shown = f"{miss:.4g}"
    piv.append(f"        {r['SP']:.2f} & {r['Pdet']:.4f} & {shown} & {r['Pwarn']:.4f} \\\\")
piv += [r"        \bottomrule", r"    \end{tabular*}", r"\end{table*}"]
open(os.path.join(TAB, "tab_pivoted_metrics.tex"), "w").write("\n".join(piv) + "\n")
print(f"{len(scen)} scenarios and {len(grid)} grid points written.")
