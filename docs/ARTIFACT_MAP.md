# Artifact-to-paper map

| Paper element | Values | Source artifact | Regenerate with |
|---|---|---|---|
| Table `tab:sensitivity_results` (14 scenarios at T_w = 140 min) | e.g. S4-EE: P_det 0.9843, P_nondet 0.00084, P_warn 0.9828 | `results/mercury-script/sensitivity_t140.csv` | Mercury: `models/mercury-script/TWS_SPN_sensitivity.mry` → `tools/make_tables.py` |
| Table 6 (`tab:pivoted_metrics`): three repairable buoys, only SP varies | At SP = 0.98, cumulative miss = 0.000007485002; alert receipt = 0.9885 | `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml`; the recorded GUI export covers the default SP = 0.90 only | [Five-run procedure](MERCURY_GUIDE.md#table-6-three-buoy-sweep) |
| Table 6 and Table 7 typeset outputs | `tab_pivoted_metrics.tex` uses the five reference runs; `tab_sensitivity_results.tex` uses the 14 sensitivity cases | `results/mercury-gui/table6-reference.csv` and `results/mercury-script/sensitivity_t140_console.txt`, respectively | `python tools/make_tables.py` |
| Coastal receipt, three repairable buoys | 0.98276330 by 140 min; 0.98062936 by 140 min and before the coast; 0.99662145 before the coast with no time cutoff | `tools/coastal_check.py` (independent CTMC with reference SPN rates) | `python tools/coastal_check.py` |
| Figure 12 (detection checkpoints) | 0.607 at 28.6 min and 0.625 at 30 min; only 0–40 min shown | N = 3, SP = 0.98 sensitivity curve | `python tools/make_figures.py --figure12-only`; output: `figures/transient_curves/scenario-grid-98-checkpoints.pdf` |
| Transient-curve figures (N × SP, 15 PDFs) | curves 0–140 min | `results/mercury-script/transient_curves/*.txt` → `figures/transient_curves/*.pdf` | `tools/run_transient_curves.py` (Mercury JAR) → `tools/make_figures.py` |
| T50 / T90 / T95 of P_warn | e.g. N3, SP 0.90: 26.3 / 80.0 / 103.3 min | `figures/transient_curves/summary_at_Tw.csv` | `python tools/make_figures.py` |
| Tohoku subsection: P_det(28.6) ≈ 0.607, P_det(30) ≈ 0.625, T95 detection 91.7 min, T95 warning 94.9 min (N = 3, SP = 0.98) | three-buoy sensitivity curve, not station-specific measurements | `results/mercury-script/transient_curves/TsunamiDetection-TransientAnalysis-threebuoys98.txt` | Restrict to 0–40 min for Fig. 12; linearly interpolate detection at 28.6 min, read the 30-min sample, and use the full curves for 95% crossing times. |
| Table `tab:tohoku_arrivals` (distances, d/√(gh), crossings 28.6 / 75.6 / 82.6 min) | 552.233 / 1242.047 / 1305.930 km | `dart/data/*.txt` (NOAA) → `dart/tohoku_comparison.csv` | `python dart/tohoku_comparison.py` |
| MTTF buoy + GPS = 68,556.34 min; GPS 4-out-of-27 = 101,414.03 min | Eq. (25)–(26) | `models/mercury-script/parameters/MTTF_GPS_4of27_and_buoy.mry` | Mercury |
| Communication service MTTF = 7485 min (A = 0.998, MTTR = 15 min) | — | `docs/PARAMETERS.md` | — |
| Conclusions: P_warn ≈ 0.959 with stationary buoy availability A_b = 0.84 | 0.9593 | `results/mercury-script/stationary_buoys_variant/sensitivity_t140_stationary_buoys.csv` | Mercury: `models/mercury-script/variants/TWS_SPN_stationary_buoys.mry` |
| Three-buoy SPN figure and Table 6 inputs | repairable buoys, 13,058.35 min mean repair; initially operational service | `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml`, `results/mercury-gui/Model_Tsunami_Detection-Journal06-TransientAnalysis.txt` | Mercury GUI; `UP` in Table 7 instead uses 1,800 min mean repair |

Consistency check performed for this release: the 15 transient curves evaluated at t = 140 min
agree with the console results of `TWS_SPN_sensitivity.mry` to within 5×10⁻⁶, and the baseline
P_det(140) = 0.9843398 equals the closed-form Erlang expression given in the README.
