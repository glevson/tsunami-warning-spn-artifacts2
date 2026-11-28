# Tsunami Warning System SPN — reproducibility artifacts

Artifacts for the paper **“Modeling and Analysis of a Tsunami Warning Systems using Stochastic Petri Nets”** by Glevson da Silva, Thiago Pinheiro, José Manuel Martínez, Fumio Machida and Paulo Maciel, submitted to the *Journal of Reliable Intelligent Environments* (JRIE).

The repository contains the Stochastic Petri Net (SPN) models in Mercury script (`.mry`) and Mercury graphical-model (`.xml`) format, the derivation of every parameter, the recorded Mercury outputs, and the scripts that rebuild the tables and figures of the paper. Every number reported in the sensitivity study can be checked against a file in this repository.

---

## 1. Quick start

| Goal | Needs Mercury? | Command |
|---|---|---|
| Rebuild the sensitivity tables from the recorded Mercury output | No | `python tools/make_tables.py` |
| Rebuild the transient-curve figures from the recorded curves | No | `python tools/make_figures.py` |
| Re-solve all sensitivity scenarios at $T_w = 140$ min | Yes (Mercury 7) | open `models/mercury-script/TWS_SPN_sensitivity.mry` in Mercury and run it |
| Re-solve the transient curves $P(t)$, $t = 0 \dots 140$ min | Yes (Mercury 7 JAR) | `python tools/run_transient_curves.py --jar Mercury.jar` |
| Inspect the model graphically | Yes (Mercury 7) | open `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml` |

Python requirements (for the scripts in `tools/`): `pip install -r requirements.txt` (Python ≥ 3.9, NumPy, pandas, Matplotlib).

---

## 2. Repository structure

```
models/
  mercury-script/
    TWS_SPN_sensitivity.mry            SPN models + all sensitivity scenarios (paper model;
                                       local name: TWS_SPN_sensibilidade_sem_Ab.mry)
    variants/TWS_SPN_stationary_buoys.mry   same model, buoys start from stationary availability A_b = 0.84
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
figures/transient_curves/              one PDF per scenario (figures of the paper) + summary_at_Tw.csv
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
* **Communication service** failure/recovery (`SatFail` / `SatRepair`, mean up time `MTTFSC` = 7485 min, mean recovery `MTTRSC` = 15 min, availability 0.998). The service starts from its stationary state; this is computed exactly as `A_sc·P(start up) + (1 − A_sc)·P(start down)` because Mercury cannot start a transient analysis from a vanishing marking.
* **Absorbing outcomes**: `P1` (warning delivered), `P0` (wave passed all buoys undetected), `P2` (undetected wave reached the coast).

Metrics (transient analysis, uniformization, evaluated at the mission window $T_w = 140$ min):

| Metric | Mercury expression | Meaning |
|---|---|---|
| $P_{\mathrm{det}}$ | `P{#Detected>0}` | the wave was detected |
| $P_{\mathrm{nondet}}$ | `P{#P0>0}` | the wave passed all buoys undetected |
| $P_{\mathrm{warn}}$ | `P{#P1>0}` | the warning was delivered to the monitoring center |
| $\Delta_{\mathrm{comm}}$ | $P_{\mathrm{det}} - P_{\mathrm{warn}}$ | loss introduced by the communication layer |
| $P_{\mathrm{coast}}$ | `P{#P2=1}` | an undetected wave reached the coast |

All times are in minutes. See [`docs/PARAMETERS.md`](docs/PARAMETERS.md) for the origin of every value.

---

## 4. Artifact-to-paper map

| Paper element | Artifact | How to regenerate |
|---|---|---|
| Table “Transient sensitivity results” (`tab:sensitivity_results`) | `results/mercury-script/sensitivity_t140.csv` → `tables/tab_sensitivity_results.tex` | run `TWS_SPN_sensitivity.mry`, save console to `sensitivity_t140_console.txt`, then `python tools/make_tables.py` |
| Table “Impact of SP” (`tab:pivoted_metrics`) | `results/mercury-script/grid_NxSP_t140.csv` (N = 3) → `tables/tab_pivoted_metrics.tex` | same as above |
| Transient-curve figures (N × SP) | `results/mercury-script/transient_curves/*.txt` → `figures/transient_curves/*.pdf` | `python tools/run_transient_curves.py --jar Mercury.jar`, then `python tools/make_figures.py` |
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

With exponential propagation delays of mean 30 min, the probability that the wave has reached buoy *k* by time *t* is the Erlang-*k* CDF $E_k(t)$. For the baseline (N = 3, SP = 0.90):

$P_{\mathrm{det}}(140) = 0.9\,E_1(140) + 0.09\,E_2(140) + 0.009\,E_3(140) = 0.98434$,

= 0.9843398, identical to the Mercury value `0.9843398…`.

---

## 6. Notes on the graphical model

`Model_Tsunami_Detection-Journal06.xml` contains the same SPN structure drawn in the Mercury editor, configured as scenario **UP** (all buoys operational at $t = 0$, buoy failure/repair enabled, communication service up at $t = 0$). Its transient export (`results/mercury-gui/…TransientAnalysis.txt`) gives $P_{\mathrm{det}}(140) = 0.98426$ and $P_{\mathrm{warn}}(140) = 0.98276$, equal to row UP of the sensitivity table. In that file the coast transition consumes the token in `P0`, so the non-detection probability is `P{#P0>0} + P{#P2=1}` (0.00016 + 0.00070 = 0.00086).

---

## 7. License

* Code and models (`models/`, `tools/`): [MIT License](LICENSE).
* Documentation, figures, tables and results (`docs/`, `figures/`, `tables/`, `results/`, `dart/`, this README): [CC BY 4.0](LICENSE-CC-BY-4.0.md).
* NOAA DART data are public-domain U.S. Government data; please cite NOAA/NDBC.

## 8. How to cite

See [`CITATION.cff`](CITATION.cff). Please cite the paper when using these artifacts.
