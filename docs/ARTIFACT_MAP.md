# Artifact-to-paper map

| Paper element | Values | Source artifact | Regenerate with |
|---|---|---|---|
| Table `tab:sensitivity_results` (14 scenarios at T_w = 140 min) | e.g. S4-EE: P_det 0.9843, P_nondet 0.00084, P_warn 0.9828 | `results/mercury-script/sensitivity_t140.csv` | Mercury: `models/mercury-script/TWS_SPN_sensitivity.mry` → `tools/make_tables.py` |
| Table `tab:pivoted_metrics` (N = 3, SP 0.80–0.98) | P_warn 0.9690 … 0.9885 | `results/mercury-script/grid_NxSP_t140.csv` | same as above |
| LaTeX of both tables | — | `tables/*.tex` | `python tools/make_tables.py` |
| Transient-curve figures (N × SP, 15 PDFs) | curves 0–140 min | `results/mercury-script/transient_curves/*.txt` → `figures/transient_curves/*.pdf` | `tools/run_transient_curves.py` (Mercury JAR) → `tools/make_figures.py` |
| T50 / T90 / T95 of P_warn | e.g. N3, SP 0.90: 26.3 / 80.0 / 103.3 min | `figures/transient_curves/summary_at_Tw.csv` | `python tools/make_figures.py` |
| Tohoku subsection: P_det(28.6) ≈ 0.607, P_det(30) ≈ 0.625, T95 detection 91.7 min, T95 warning 94.9 min (N = 3, SP = 0.98) | — | `results/mercury-script/transient_curves/TsunamiDetection-TransientAnalysis-threebuoys98.txt` | — |
| Table `tab:tohoku_arrivals` (distances, d/√(gh), crossings 28.6 / 75.6 / 82.6 min) | 552.233 / 1242.047 / 1305.930 km | `dart/data/*.txt` (NOAA) → `dart/tohoku_comparison.csv` | `python dart/tohoku_comparison.py` |
| MTTF buoy + GPS = 68,556.34 min; GPS 4-out-of-27 = 101,414.03 min | Eq. (25)–(26) | `models/mercury-script/parameters/MTTF_GPS_4of27_and_buoy.mry` | Mercury |
| Communication service MTTF = 7485 min (A = 0.998, MTTR = 15 min) | — | `docs/PARAMETERS.md` | — |
| Conclusions: P_warn ≈ 0.959 with stationary buoy availability A_b = 0.84 | 0.9593 | `results/mercury-script/stationary_buoys_variant/sensitivity_t140_stationary_buoys.csv` | Mercury: `models/mercury-script/variants/TWS_SPN_stationary_buoys.mry` |
| Graphical SPN (model figure) | scenario UP | `models/mercury-gui/Model_Tsunami_Detection-Journal06.xml`, `results/mercury-gui/…TransientAnalysis.txt` | Mercury GUI |

Consistency check performed for this release: the 15 transient curves evaluated at t = 140 min
agree with the console results of `TWS_SPN_sensitivity.mry` to within 5×10⁻⁶, and the baseline
P_det(140) = 0.9843398 equals the closed-form Erlang expression given in the README.
