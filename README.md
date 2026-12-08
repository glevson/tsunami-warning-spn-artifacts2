# Tsunami Warning System SPN — reproducibility artifacts

Artifacts for the paper **“Modeling and Analysis of a Tsunami Warning Systems using Stochastic Petri Nets”** by Glevson da Silva, Thiago Pinheiro, José Manuel Martínez, Fumio Machida and Paulo Maciel, submitted to the *Journal of Reliable Intelligent Environments* (JRIE).

Use the three-buoy Mercury project for Table 6 and the sensitivity scenarios for Table 7 and Figures 5–7 and 12. They answer different questions: Table 6 varies sensing probability with repairable buoys; most sensitivity cases keep the buoys operational while varying redundancy, sensing, or communication. The assumptions, file names and reproduction steps are mapped below.

---

## 1. Quick start

From the repository root, use Python 3.9 or later in a fresh virtual environment. On Windows create it with `python -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`; on macOS/Linux use `python3 -m venv .venv` and `source .venv/bin/activate`. Then run:

```shell
python -m pip install -r requirements.txt
python tools/make_tables.py
python tools/make_figures.py --figure12-only
python tools/coastal_check.py
```

These three scripts do **not** require Mercury. They generate `tables/tab_pivoted_metrics.tex` (Table 6), `tables/tab_sensitivity_results.tex` (Table 7), and `figures/transient_curves/scenario-grid-98-checkpoints.pdf` (Figure 12), and print the coastal probabilities. The table inputs are recorded Mercury outputs; the coastal check solves a complementary model, not a new Mercury run.

| Check | Expected result |
|---|---|
| Table 6, SP = 0.98 | Cumulative miss: `7.485002e-6` (published: `7.485e-6`); repairable buoys |
| Table 7, SP98 | Cumulative miss: `6.754550e-6` (published: `6.8e-6`); buoys remain operational |
| Figure 12 | Detection at 28.6 / 30 min: 0.607 / 0.625; the plot shows 0–40 min, not warning delivery |
| Coastal check | Receipt by 140 min: 0.98276330; receipt by 140 min **and before the coast**: 0.98062936; receipt before the coast without the 140-min cutoff: 0.99662145 |

| Goal | Needs Mercury? | Command |
|---|---|---|
| Independently re-run Table 6 (five fresh Mercury evaluations) | Yes (JDK 21 and Mercury 7 JAR) | `python tools/reference_sweep.py --jar "/path/to/Mercury.jar"` (replace with your JAR path); see the [sweep details](docs/MERCURY_GUIDE.md#table-6-three-buoy-sweep) |
| Rebuild Tables 6 and 7 from recorded outputs | No | `python tools/make_tables.py` |
| Rebuild the transient-curve figures from the recorded curves | No | `python tools/make_figures.py` |
| Re-solve all sensitivity scenarios at $T_w = 140$ min | Yes (Mercury 7) | open `models/mercury-script/TWS_SPN_sensitivity.mry` in Mercury and run it |
| Re-solve the transient curves $P(t)$, $t = 0 \dots 140$ min | Yes (Mercury 7 JAR) | `python tools/run_transient_curves.py --jar Mercury.jar` |
| Inspect the model graphically | Yes (Mercury 7) | open `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml` |

The Table 6 re-run compares all five output rows against the recorded CSV before writing a new copy under `build/`. It does not edit the XML or replace the recorded values.

---

## 2. Repository structure

```
models/
  mercury-script/
    Journal06-reference.mry            script export of the graphical reference used for Table 6
    TWS_SPN_sensitivity.mry            sensitivity scenarios and redundancy/sensing grid
    variants/TWS_SPN_stationary_buoys.mry   each buoy available with probability 0.84 at the wave encounter
    parameters/MTTF_GPS_4of27_and_buoy.mry  CTMC used to derive the GPS 4-out-of-27 and buoy+GPS MTTF
  mercury-gui/
    Model_Tsunami_Detection-Journal06.xml   graphical SPN (Mercury project file)
results/
  mercury-script/
    sensitivity_t140_console.txt       raw console output of TWS_SPN_sensitivity.mry
    sensitivity_t140.csv               parsed scenarios (full precision)
    grid_NxSP_t140.csv                 parsed N x SP grid (full precision)
    transient_curves/*.txt             P_det(t), P_nondet(t), P_warn(t), t = 0..140 min, 15 scenarios
    stationary_buoys_variant/          results of the variant with A_b = 0.84
  mercury-gui/
    Model_Tsunami_Detection-Journal06-TransientAnalysis.txt   transient export of the graphical model
    table6-reference.csv               five fresh-run reference outputs at 140 min, before rounding
figures/transient_curves/              plots of the sensitivity grid and summary_at_Tw.csv
tables/                                LaTeX tables generated from the results
tools/                                 Python/Java scripts (tables, figures, Mercury batch runs)
docs/                                  parameters, Mercury guide, artifact-to-paper map
dart/                                  NOAA DART records and the Tohoku comparison (see dart/README.md)
```

---

## 3. Model summary

The SPN represents the offshore detection and monitoring-center delivery segment of a tsunami warning system:

* **Wave propagation** along a line of up to three buoys and to the coast (exponential delays `FBPT`, `IBPT`, `BCPT`, mean 30 min each).
* **Detection** at each active buoy with probability `SP` (immediate transitions `DetectSuccess_i` / `DetectFail_i`). Buoys are operational when the earthquake occurs.
* **Warning transmission** (`AlertLat`, mean `TTSM` = 3 min) enabled only while the communication service is up.
* **Communication service** failure and recovery have mean durations of 7,485 min up and 15 min down at baseline (availability 0.998). The service starts up in Table 6 and in the `UP` sensitivity case. Other Table 7 cases use a stationary mixture: 0.998 times the result conditional on starting up plus 0.002 times the result conditional on starting down.
* **Mission outcomes**: on a detected trajectory, the model follows the alert to the monitoring center (`P1`); it does not test delivery against coastal arrival on that trajectory. On an undetected trajectory, the wave passes the last active buoy (`P0`) and can reach the coast (`P2`).

Metrics (transient analysis, uniformization, evaluated at the mission window $T_w = 140$ min):

| Metric | Mercury expression | Meaning |
|---|---|---|
| $P_{\mathrm{det}}$ | `P{#Detected>0}` | the wave was detected |
| $P_{\mathrm{nondet}}$ | Table 6: `P{#P0>0} + P{#P2=1}`; sensitivity cases: `P{#P0>0}` | cumulative probability of passing all active buoys without detection by time *t*; excludes waves still upstream |
| $P_{\mathrm{warn}}$ | `P{#P1>0}` | the warning was delivered to the monitoring center |
| $\Delta_{\mathrm{comm}}$ | $P_{\mathrm{det}} - P_{\mathrm{warn}}$ | probability that detection has occurred but receipt is still pending at time *t*, not permanent communication failure |
| $P_{\mathrm{coast}}$ | `P{#P2=1}` | an undetected wave reached the coast |

All times are in minutes. See [`docs/PARAMETERS.md`](docs/PARAMETERS.md) for the origin of every value.

---

## 4. Artifact-to-paper map

| Paper element | Artifact | How to regenerate |
|---|---|---|
| Table “Transient sensitivity results” (`tab:sensitivity_results`) | `results/mercury-script/sensitivity_t140.csv` → `tables/tab_sensitivity_results.tex` | run `TWS_SPN_sensitivity.mry`, save console to `sensitivity_t140_console.txt`, then `python tools/make_tables.py` |
| Table 6 (`tab:pivoted_metrics`) | `results/mercury-gui/table6-reference.csv` | `python tools/make_tables.py`; for new Mercury runs, vary only `SP` using the [reference sweep](docs/MERCURY_GUIDE.md#table-6-three-buoy-sweep). The sensitivity grid is **not** this table. |
| Figures 5–7 (one to three buoys) and 12 (three buoys, SP = 0.98) | `results/mercury-script/transient_curves/*.txt` | `python tools/make_figures.py` plots the grid; Figure 12 uses only the first 40 min of the three-buoy detection curve. See the [artifact map](docs/ARTIFACT_MAP.md) for its checkpoints. |
| T50 / T90 / T95 of the warning probability | `figures/transient_curves/summary_at_Tw.csv` | `python tools/make_figures.py` |
| Buoy+GPS MTTF (68,556 min) and GPS 4-out-of-27 MTTF (101,414 min) | `models/mercury-script/parameters/MTTF_GPS_4of27_and_buoy.mry` | run in Mercury |
| Conclusions: warning probability ≈ 0.959 when buoys start from stationary availability | `results/mercury-script/stationary_buoys_variant/sensitivity_t140_stationary_buoys.csv` | run `variants/TWS_SPN_stationary_buoys.mry` |
| Graphical SPN figure | `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml` | open in Mercury |
| Tohoku comparison (`tab:tohoku_arrivals`) | `dart/` | see `dart/README.md` |

A more detailed map is in [`docs/ARTIFACT_MAP.md`](docs/ARTIFACT_MAP.md).

---

## 5. Reproducing with Mercury 7

Mercury is developed by the MoDCS research group (UFPE). The scripting language used here is documented in the [Mercury Tool Manual – Scripting](https://www.modcs.org/mercury-manual/docs/scripting/). Step-by-step instructions (GUI and command line) are in [`docs/MERCURY_GUIDE.md`](docs/MERCURY_GUIDE.md).

Expected output of `TWS_SPN_sensitivity.mry` (first lines):

```
Scenario | Pdet | Pnondet | Pwarn | Dcomm | Pcoast_nowarn   (t = TW = 140 min)
S4-EE | Pdet=0.98434... | Pnondet=8.443...E-4 | Pwarn=0.98284... | Dcomm=0.00149... | ...
```

The full recorded output is `results/mercury-script/sensitivity_t140_console.txt`.

### Analytical check (no Mercury needed)

`python tools/coastal_check.py` uses the three-buoy reference parameters (SP = 0.90; buoys and service initially up). Unlike the SPN output, the complementary CTMC continues the remaining independent exponential wave segments after first detection, in competition with transmission and service outages. Its two finite-horizon results count receipt by 140 min with and without the coastal condition; its third result imposes only the coastal condition. These are deterministic numerical calculations, not simulation estimates.

With exponential propagation delays of mean 30 min, the probability that the wave has reached buoy *k* by time *t* is the Erlang-*k* CDF $E_k(t)$. For the baseline (N = 3, SP = 0.90):

$P_{\mathrm{det}}(140) = 0.9\,E_1(140) + 0.09\,E_2(140) + 0.009\,E_3(140) = 0.98434$,

= 0.9843398, identical to the Mercury value `0.9843398…`.

---

## 6. Which configuration produced each result?

| Paper configuration | Artifact or output identifier | What differs |
|---|---|---|
| Table 6: three repairable buoys | `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml` | All three buoys and the service start up. Mean buoy up/repair times: 68,556.34 / 13,058.35 min. Only `SP` varies. |
| Table 7: Baseline; Figures 5–7 and 12 | `models/mercury-script/TWS_SPN_sensitivity.mry`: baseline row `S4-EE`; curves use the N × SP grid | Active buoys remain operational. The service starts up with probability 0.998. The two “E”s denote exponential wave propagation and alert transmission. |
| Table 7: Buoy repair | Same script, row `UP` | Buoy failures and repairs are included; mean repair time is 1,800 min. All buoys and the service start up. |

At the default SP = 0.90, the Table 6 project and the two Table 7 cases all give 0.9828 for alert receipt to four decimals. They are not interchangeable. In particular, the coast transition consumes the `P0` token in the project but retains it in the sensitivity cases. Do not add `P2` to the sensitivity-grid miss probability.

---

## 7. License

* Code and models (`models/`, `tools/`): [MIT License](LICENSE).
* Documentation, figures, tables and results (`docs/`, `figures/`, `tables/`, `results/`, `dart/`, this README): [CC BY 4.0](LICENSE-CC-BY-4.0.md).
* NOAA DART data are public-domain U.S. Government data; please cite NOAA/NDBC.

## 8. How to cite

See [`CITATION.cff`](CITATION.cff). Please cite the paper when using these artifacts.
