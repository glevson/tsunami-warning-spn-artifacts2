# Parameters and their derivation

All times are in **minutes**. Values are the ones declared at the top of
`models/mercury-script/TWS_SPN_sensitivity.mry`; equation numbers refer to the paper.

## 1. Baseline values (scenario S4-EE)

| Symbol (script) | Value | Meaning | Origin |
|---|---|---|---|
| `FBPT` | 30 | mean wave travel time, earthquake → buoy 1 | generic geometry: 400 km at 5000 m depth, $d/\sqrt{gh} = 400\,000/\sqrt{9.81\cdot5000} \approx 1806$ s ≈ 30 min |
| `IBPT` | 30 | mean wave travel time between consecutive buoys | same generic spacing |
| `BCPT` | 30 | mean wave travel time, last buoy → coast | same generic spacing |
| `SP` | 0.90 | probability that an operational buoy detects the wave | baseline of the sensitivity range 0.80–0.98 (illustrative range, see paper) |
| `TTSM` | 3 | mean warning transmission time (exponential) | baseline transmission assumption |
| `A_sc` | 0.998 | stationary availability of the communication service | reported Iridium service availability (paper, Sect. 7.5) |
| `MTTRSC` | 15 | mean recovery time of the communication service | scenario assumption |
| `MTTFSC` | 7485 | mean up time of the communication service | $\mathrm{MTTF} = \mathrm{MTTR}\cdot A/(1-A) = 15 \cdot 0.998/0.002 = 7485$ |
| `TW` | 140 | mission window at which the metrics are evaluated | paper, Sect. 7 |
| `MTTFBS` | 68556.34 | MTTF of the integrated buoy + GPS subsystem | Eq. (26); reproduced by `parameters/MTTF_GPS_4of27_and_buoy.mry` |
| `TTRBSUP` | 1800 | buoy recovery time, used only in scenario UP | scenario assumption (not a maintenance estimate) |

Initial state of the paper version: every active buoy is operational when the earthquake occurs; the communication service starts from its stationary availability (exact mixture of the runs started with the service up and down, weights 0.998 and 0.002).

## 2. Buoy + GPS MTTF (68,556.34 min)

* Buoy subsystem (series RBD of its components, without GPS): $\mathrm{MTTF}_{bs} = 125\,641.43$ min.
* GPS constellation: 4-out-of-27 satellites, each with $\mathrm{MTTF}_{sat} = 49\,275$ min → $\mathrm{MTTF}_{gps} = 101\,414.03$ min.
* Integrated subsystem (buoy in series with the 4-out-of-27 GPS block), Eq. (25)–(26): $\mathrm{MTTF}_{gps+bs} = 68\,556.34$ min.

`models/mercury-script/parameters/MTTF_GPS_4of27_and_buoy.mry` reproduces both values with two CTMCs solved in Mercury. Because Mercury has no direct MTTF keyword for scripts, the failed state is connected back to the initial state with rate `MU = 1` (renewal), so that

$$\mathrm{MTTF} = \frac{1 - P\{F\}}{P\{F\}\cdot MU}.$$

Mercury output (stationary analysis): $P\{F\} = 9.860472\times10^{-6}$ (GPS 4-out-of-27) → MTTF = 101,414.03 min; $P\{F\} = 1.458633\times10^{-5}$ (buoy + GPS) → MTTF = 68,556.33 min.

## 3. Sensitivity scenarios (one parameter changed from S4-EE)

| Scenario | Changed parameter | Values |
|---|---|---|
| N1, N2 | number of active buoys | 1, 2 (inactive buoys never receive the wave; a miss at the last active buoy goes to `P0`) |
| SP80 … SP98 | `SP` | 0.80, 0.85, 0.95, 0.98 |
| TT1, TT10, TT30 | `TTSM` | 1, 10, 30 min |
| SR1, SR60, SR720 | `MTTRSC` with `MTTFSC = 499·MTTRSC` | 1, 60, 720 min (availability fixed at 0.998) |
| UP | buoys modeled with failure (`MTTFBS`) and repair (`TTRBSUP`) during the event, all up at t = 0 | — |
| N × SP grid | `N` ∈ {1, 2, 3} × `SP` ∈ {0.80, 0.85, 0.90, 0.95, 0.98} | used for the transient-curve figures |

## 4. Variant with stationary buoy availability

`models/mercury-script/variants/TWS_SPN_stationary_buoys.mry` keeps the same structure but adds the weights
`A_b` / `1 − A_b` (with `A_b = 0.84`) on the routes `BiUpPath` / `BiDownPath`, i.e. each buoy is operational at the arrival of the wave with probability 0.84. This variant is quoted in the Conclusions (baseline warning probability ≈ 0.959). Its results are in `results/mercury-script/stationary_buoys_variant/`.
