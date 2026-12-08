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

Why two initial service states (`…SUp` / `…SDown`) in the baseline and grid? These cases start from the
stationary state. Mercury cannot run a transient analysis from a vanishing initial marking
(an initialization done with immediate transitions at t = 0 returns `NaN`), so the stationary-start cases are solved
twice — service initially up and initially down — and combined in `main` as
`A_sc·P_up + (1 − A_sc)·P_down`. This is exact because the initial state is the only difference
between the two runs. The `UP` row is different: it starts the service up and includes buoy failures and repairs (1,800 min mean repair).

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

## Table 6: three-buoy sweep

**Command line.** Install JDK 21 (both `java` and `javac` on PATH) and obtain [Mercury 7 without JRE](https://www.modcs.org/?page_id=2392). From the repository root, substitute the path to the unzipped `Mercury.jar`:

```shell
python tools/reference_sweep.py --jar "/path/to/Mercury.jar"
```

The driver compiles the included Java helper and uses temporary copies of `models/mercury-script/Journal06-reference.mry`, the script export of the graphical reference. It changes only SP, requests the four transient metrics and checks all five runs against `results/mercury-gui/table6-reference.csv`. The output is `build/table6-reference.csv`; neither reference model is modified. The legacy metric named `MTTA` is the probability of marking P2, not a time. The tested JAR has SHA-256 `9b12ef1ef1ae985790938ddc160528de3dc8a2a9214812e4aca1a86873cf34be`.

**Graphical alternative.**
1. Open a working copy of `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml` in Mercury 7. Select the three-buoy SPN with detection and alert delivery. Keep the initial marking (three buoys and service up) and the supplied buoy failure and repair means (68,556.34 and 13,058.35 min).
2. Vary **only** the per-buoy detection probability `SP`: 0.80, 0.85, 0.90, 0.95 and 0.98. For each value, run transient analysis by uniformization and read the results at 140 min, not the stationary distribution.
3. Record `P{#Detected>0}` for detection and `P{#P1>0}` for alert receipt. For cumulative non-detection, **add** `P{#P0>0}` (past the last buoy but not yet at the coast) and `P{#P2=1}` (at the coast without detection). These states cannot coexist on the same trajectory.
4. At SP = 0.98, the two miss terms are approximately 0.000001474333 and 0.000006010669: their sum is 0.000007485002. In the **Table 7** SP98 case, `P0` persists and already gives the cumulative miss (about 0.000006754550). Do not add `P2` there.

The recorded GUI export at **SP = 0.90** is `results/mercury-gui/Model_Tsunami_Detection-Journal06-TransientAnalysis.txt`. The project binds the third wave segment to `BCPT` and the sensitivity scenarios bind it to `IBPT`; both means are 30 min here. The project also uses OR between the outcome-place tests in the failure/repair guards, whereas the `UP` sensitivity case uses AND. Use the supplied configuration for each result rather than substituting one for the other.

## 4. Known Mercury behaviors relevant to these models

* Transient analysis from a vanishing initial marking returns `NaN` → use the mixture described above.
* `solve_rm(model=…, metric=…)` re-solves the model after a parameter change inside `main`; use it in loops.
* A single evaluation request accepts between 1 and 256 metrics.
