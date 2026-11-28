# 2011 Tohoku illustrative comparison

This folder supports the subsection *Illustrative comparison with the 2011 Tohoku event*
(Table `tab:tohoku_arrivals`). The comparison is a plausibility check, **not** a validation:
a single observed crossing can only be placed within the detection-time distribution
produced by the generic SPN scenario.

| File | Content |
|---|---|
| `tohoku_comparison.py` | distances, $d/\sqrt{gh}$ estimates and the retrospective crossing rule |
| `tohoku_comparison.csv` | output of the script |
| `data/dart<station>_20110301to20110320_meter.txt` | NOAA/NDBC DART records for stations 21418, 21413 and 21419, 1–20 March 2011 (columns: day-of-year, Y, M, D, h, m, s, measured height, predicted tide, residual, flag; metres) |

Source of the records: NOAA National Data Buoy Center (NDBC), DART stations 21418, 21413 and 21419,
11 March 2011. Earthquake reference: 05:46:24 UTC, 38.297° N, 142.373° E.

Method (as in the paper):

1. Great-circle distance with a spherical Earth radius of 6371 km.
2. Point-source, constant-depth travel estimate $d/\sqrt{gh}$ using the station depth.
3. Baseline = mean residual in the 2 h before the earthquake.
4. Crossing = first of two consecutive samples exceeding the baseline by 0.1 m,
   searched from 15 to 180 min after the earthquake.

Results reproduced by the script: distances 552.233 / 1242.047 / 1305.930 km; estimates 39.6 / 86.2 / 95.6 min;
crossings 28.6 / 75.6 / 82.6 min; largest adjusted residuals ≈ 1.87 / 0.78 / 0.55 m at
32.6 / 80.6 / 89.6 min.

Model side (generic scenario SP98, N = 3, `results/mercury-script/transient_curves/TsunamiDetection-TransientAnalysis-threebuoys98.txt`):
$P_{\mathrm{det}}(28.6) \approx 0.607$, $P_{\mathrm{det}}(30) \approx 0.625$.
