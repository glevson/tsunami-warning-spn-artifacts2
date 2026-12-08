"""Re-evaluate the five Table 6 inputs with Mercury 7 and check the recorded CSV."""
import argparse
import csv
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RECORDED = ROOT / "results/mercury-gui/table6-reference.csv"
MODEL = ROOT / "models/mercury-script/Journal06-reference.mry"
FIELDS = ("SP", "Pdet", "P0", "P2", "Pmiss_cumulative", "Pwarn")
METRICS = ("Psuc_det", "Pnondet", "MTTA", "Psuc_warning")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "build/table6-reference.csv")
    args = parser.parse_args()
    jar = args.jar.resolve(strict=True)
    if args.out.resolve() == RECORDED.resolve():
        parser.error("Use a separate output; the recorded CSV is the comparison input.")
    source = MODEL.read_text(encoding="ascii")
    if source.count("SP = 0.90;") != 1:
        raise ValueError("The reference model must have a single SP assignment.")
    rows = []
    with tempfile.TemporaryDirectory() as work:
        subprocess.run(["javac", "-proc:none", "-cp", str(jar), "-d", work,
                        str(ROOT / "tools/EvaluateScript.java")], check=True)
        for sp in ("0.80", "0.85", "0.90", "0.95", "0.98"):
            model = Path(work) / "reference.mry"
            model.write_text(source.replace("SP = 0.90;", f"SP = {sp};"), encoding="ascii")
            run = subprocess.run(["java", "-Djava.awt.headless=true", "-cp",
                                  os.pathsep.join((work, str(jar))), "EvaluateScript",
                                  str(model), "Reference", *METRICS], cwd=work,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, errors="replace", timeout=240)
            if run.returncode or "Evaluation: OK" not in run.stdout:
                raise RuntimeError(f"Mercury failed at SP={sp}:\n{run.stdout}")
            values = dict(re.findall(r"Metric (\w+): ([\d.eE+-]+)", run.stdout))
            det, p0, p2, warn = (float(values[k]) for k in METRICS)
            rows.append(dict(zip(FIELDS, (sp, det, p0, p2, p0+p2, warn))))
    with RECORDED.open(newline="") as f:
        expected = list(csv.DictReader(f))
    if len(expected) != len(rows):
        raise ValueError("Unexpected recorded row count")
    for got, want in zip(rows, expected):
        for k in FIELDS:
            if not math.isclose(float(got[k]), float(want[k]), rel_tol=1e-8, abs_tol=1e-12):
                raise ValueError(f"Mismatch for SP={got['SP']}, {k}: {got[k]} vs {want[k]}")
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with args.out.open("w", newline="", encoding="ascii") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Five Mercury runs match the recorded Table 6 inputs: {args.out}")


if __name__ == "__main__":
    main()
