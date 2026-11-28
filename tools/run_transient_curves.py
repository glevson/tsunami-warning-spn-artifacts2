# -*- coding: utf-8 -*-
"""
Regenerate the transient curves P(t), t = 0..TW, for the N x SP grid using the
published Mercury script and the Mercury 7 JAR (Java API).

The communication service starts from its stationary availability, so every
curve is the exact mixture
    P(t) = A_sc * P_SatUp(t) + (1 - A_sc) * P_SatDown(t),
where P_SatUp / P_SatDown are solved on models ModelN{N}SUp / ModelN{N}SDown.

Usage (from the repository root):
    javac -cp Mercury.jar -d tools tools/EvaluateScript.java
    python tools/run_transient_curves.py --jar Mercury.jar [--threads 2] [--step 1]

Output: results/mercury-script/transient_curves/*.txt (Mercury export format).
Each request evaluates at most 256 metrics (Mercury API limit), so the time grid
is split into chunks automatically.
"""
import argparse
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "models", "mercury-script", "TWS_SPN_sensitivity.mry")
OUT = os.path.join(ROOT, "results", "mercury-script", "transient_curves")
WORK = os.path.join(ROOT, "build", "curves")

EXPR = [("Pdet", "P{#Detected>0}"), ("Pnondet", "P{#P0>0}"), ("Pwarn", "P{#P1>0}")]
NS = [1, 2, 3]
SPS = [0.80, 0.85, 0.90, 0.95, 0.98]
A_SC = 0.998
N_NAME = {1: "One", 2: "Two", 3: "Three"}
# file names used in the paper (three files carry a hyphen for historical reasons)
SPECIAL = {(1, 98): "TsunamiDetection-TransientAnalysis-Onebuoys98.txt",
           (2, 98): "TsunamiDetection-TransientAnalysis-Twobuoys98.txt",
           (3, 98): "TsunamiDetection-TransientAnalysis-threebuoys98.txt"}


def file_name(n, sp):
    k = (n, int(round(sp * 100)))
    return SPECIAL.get(k, f"TsunamiDetection-TransientAnalysis{N_NAME[n]}buoys{k[1]}.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jar", default=os.path.join(ROOT, "Mercury.jar"))
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--step", type=float, default=1.0, help="time step (min)")
    ap.add_argument("--tw", type=float, default=140.0)
    a = ap.parse_args()

    src = open(SCRIPT, encoding="utf-8").read()
    header = src[:src.index("SPN ModelN3SUp{")]

    def block(name):
        i = src.index(f"SPN {name}{{")
        j = src.index("}\n\n", i)
        return re.sub(r"\n\tmetric .*", "", src[i:j])

    grid = [round(k * a.step, 6) for k in range(int(round(a.tw / a.step)) + 1)]
    chunks = [grid[i:i + 250] for i in range(0, len(grid), 250)]
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    cp = os.pathsep.join([os.path.join(ROOT, "tools"), a.jar])

    def run(job):
        n, sp, sat, (mname, expr), ci = job
        model = f"ModelN{n}S{sat}"
        h = re.sub(r"^SP = [^;]*;", f"SP = {sp};", header, flags=re.M)
        ts = chunks[ci]
        mets = "".join(
            f'\tmetric M{k} = transientAnalysis(time={t}, method="Uniformization", '
            f'internalStep=0.1, error=1e-10, expression="{expr}");\n' for k, t in enumerate(ts))
        fn = os.path.join(WORK, f"{n}_{sp}_{sat}_{mname}_{ci}.mry")
        open(fn, "w", encoding="utf-8").write(h + block(model) + "\n" + mets + "}\n")
        out = subprocess.run(["java", "-Djava.awt.headless=true", "-cp", cp, "EvaluateScript", fn, model]
                             + [f"M{k}" for k in range(len(ts))],
                             capture_output=True, text=True, timeout=3600).stdout
        d = {int(x): float(y) for x, y in re.findall(r"Metric M(\d+): ([-\d.Ee]+)", out)}
        if len(d) != len(ts):
            raise RuntimeError(f"Mercury failed for {job}:\n{out[-800:]}")
        return job, [d[k] for k in range(len(ts))]

    jobs = [(n, sp, sat, e, ci) for n in NS for sp in SPS for sat in ("Up", "Down")
            for e in EXPR for ci in range(len(chunks))]
    res = {}
    with ThreadPoolExecutor(a.threads) as ex:
        for k, (job, vals) in enumerate(ex.map(run, jobs)):
            n, sp, sat, (mname, _), ci = job
            res.setdefault((n, sp, sat, mname), {})[ci] = vals
            print(f"[{k + 1}/{len(jobs)}] N={n} SP={sp} {sat} {mname}", flush=True)

    for n in NS:
        for sp in SPS:
            cols = []
            for mname, _ in EXPR:
                up = sum((res[(n, sp, "Up", mname)][c] for c in range(len(chunks))), [])
                dn = sum((res[(n, sp, "Down", mname)][c] for c in range(len(chunks))), [])
                cols.append([A_SC * u + (1 - A_SC) * d for u, d in zip(up, dn)])
            lines = ["Uniformization", "Time\t" + "\t".join(e for _, e in EXPR) + "\t"]
            for k, t in enumerate(grid):
                ts = str(int(t)) if float(t).is_integer() else str(t)
                lines.append(ts + "\t" + "\t".join(repr(c[k]) for c in cols) + "\t")
            open(os.path.join(OUT, file_name(n, sp)), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("Curves written to", OUT)


if __name__ == "__main__":
    main()
