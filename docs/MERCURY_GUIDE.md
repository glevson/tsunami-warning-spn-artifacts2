# Running the models with Mercury 7

Mercury is the modeling and evaluation tool of the MoDCS group (Centro de Informática, UFPE).
Language reference: [Mercury Tool Manual – Scripting Language](https://www.modcs.org/mercury-manual/docs/scripting/).

The results in this repository were obtained with **Mercury 7** (Windows x64 distribution with bundled JRE).
Mercury is not redistributed here; obtain it from the MoDCS group.

---

## 1. Re-solving the sensitivity table (GUI, script mode)

1. Start Mercury.
2. Open the script editor and load `models/mercury-script/TWS_SPN_sensitivity.mry`.
3. Run the script. The `main` block solves every scenario with `solve_rm(...)` and prints one line per scenario:
   ```
   S4-EE | Pdet=0.98434... | Pnondet=... | Pwarn=0.98284... | Dcomm=... | Pcoast_nowarn=...
   ```
4. Copy the console output into `results/mercury-script/sensitivity_t140_console.txt` and run
   `python tools/make_tables.py` to regenerate the CSV files and the LaTeX tables.

Every metric is a transient analysis at `time = TW` (140 min) with
`method = "Uniformization"`, `internalStep = 0.1`, `error = 1e-10`.

Why two models per scenario (`…SUp` / `…SDown`)? The communication service must start from its
stationary state. Mercury cannot run a transient analysis from a vanishing initial marking
(an initialization done with immediate transitions at t = 0 returns `NaN`), so each scenario is solved
twice — service initially up and initially down — and combined in `main` as
`A_sc·P_up + (1 − A_sc)·P_down`. This is exact because the initial state is the only difference
between the two runs.

## 2. Re-solving the transient curves (command line, Mercury JAR)

The figure curves need ~140 time points × 3 metrics × 2 initial states × 15 scenarios. They are produced
in batch through Mercury's Java API:

```bash
# Mercury.exe of the Windows distribution is a Java archive; copy it as Mercury.jar
cp /path/to/Mercury7/Mercury.exe Mercury.jar
javac -cp Mercury.jar -d tools tools/EvaluateScript.java
python tools/run_transient_curves.py --jar Mercury.jar --threads 2
python tools/make_figures.py
```

`tools/EvaluateScript.java` calls `org.modcs.tools.api.MercuryEvaluator` with a script, a model name and a
list of metric names. A request accepts at most 256 metrics, so the Python driver splits the time grid
automatically. With two threads the 15 scenarios take about 15–20 min on a laptop.

## 3. Graphical model

`models/mercury-gui/Model_Tsunami_Detection-Journal06.xml` is a Mercury project file (compressed XML).
Open it from Mercury's file menu. It contains the SPN drawn in the editor (scenario UP: buoys
operational at t = 0 with failure/repair enabled, communication service up at t = 0). A transient analysis
of the metrics `P{#Detected>0}`, `P{#P1>0}`, `P{#P0>0}`, `P{#P2=1}` up to 140 min reproduces
`results/mercury-gui/Model_Tsunami_Detection-Journal06-TransientAnalysis.txt`.

## 4. Known Mercury behaviors relevant to these models

* Transient analysis from a vanishing initial marking returns `NaN` → use the mixture described above.
* `solve_rm(model=…, metric=…)` re-solves the model after a parameter change inside `main`; use it in loops.
* A single evaluation request accepts between 1 and 256 metrics.
