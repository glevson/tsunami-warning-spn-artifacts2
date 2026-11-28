# -*- coding: utf-8 -*-
"""
2011 Tohoku illustrative comparison (paper, Table "tab:tohoku_arrivals").

Part 1 (always runs): great-circle distances from the epicenter and the simple
point-source, constant-depth travel estimates d / sqrt(g h).

Part 2 (runs when the NOAA residual series are present in dart/data/):
baseline subtraction (mean of the 2 h before the earthquake) and the
retrospective crossing rule: first of two consecutive samples exceeding the
baseline by 0.1 m, searched from 15 to 180 min after the earthquake.
It also reports the largest absolute baseline-adjusted residual in that interval.

Data files: dart/data/dart<station>_20110301to20110320_meter.txt, as distributed
by NOAA/NDBC (1-min / 15-min water-column records, 1-20 March 2011). Columns:
    day-of-year, year, month, day, hour, minute, second,
    measured height (m), predicted tide (m), residual (m), flag
The residual column (measured minus predicted tide) is used.

Usage:  python dart/tohoku_comparison.py
This rule is a retrospective analysis choice, not the onboard DART algorithm.
"""
import math
import os
from datetime import datetime, timedelta, timezone

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EQ_TIME = datetime(2011, 3, 11, 5, 46, 24, tzinfo=timezone.utc)
EQ_LAT, EQ_LON = 38.297, 142.373
R_EARTH_KM = 6371.0
G = 9.81
STATIONS = [  # station, latitude N, longitude E, depth (m)
    ("21418", 38.718, 148.698, 5500),
    ("21413", 30.528, 152.123, 5874),
    ("21419", 44.455, 155.735, 5285),
]
THRESHOLD_M = 0.1
SEARCH_MIN = (15, 180)


def great_circle_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_EARTH_KM * math.asin(math.sqrt(a))


def crossing(df):
    df = df.copy()
    df["t_min"] = (df["time_utc"] - EQ_TIME).dt.total_seconds() / 60.0
    base = df[(df["t_min"] >= -120) & (df["t_min"] < 0)]["residual_m"].mean()
    df["adj"] = df["residual_m"] - base
    w = df[(df["t_min"] >= SEARCH_MIN[0]) & (df["t_min"] <= SEARCH_MIN[1])].reset_index(drop=True)
    cross = None
    for i in range(len(w) - 1):
        if w.loc[i, "adj"] > THRESHOLD_M and w.loc[i + 1, "adj"] > THRESHOLD_M:
            cross = w.loc[i]
            break
    peak = w.loc[w["adj"].abs().idxmax()] if len(w) else None
    return cross, peak


rows = []
for st, lat, lon, depth in STATIONS:
    d = great_circle_km(EQ_LAT, EQ_LON, lat, lon)
    t_est = d * 1000 / math.sqrt(G * depth) / 60
    row = {"station": st, "lat_N": lat, "lon_E": lon, "depth_m": depth,
           "distance_km": round(d, 3), "d_over_sqrt_gh_min": round(t_est, 1)}
    path = os.path.join(HERE, "data", f"dart{st}_20110301to20110320_meter.txt")
    if os.path.exists(path):
        raw = pd.read_csv(path, sep=r"\s+", header=None)
        df = pd.DataFrame({
            "time_utc": pd.to_datetime(dict(year=raw[1], month=raw[2], day=raw[3],
                                            hour=raw[4], minute=raw[5], second=raw[6]), utc=True),
            "residual_m": raw[9]}).sort_values("time_utc").drop_duplicates("time_utc")
        c, p = crossing(df)
        if c is not None:
            row["crossing_min"] = round(c["t_min"], 1)
            row["crossing_utc"] = (EQ_TIME + timedelta(minutes=float(c["t_min"]))).strftime("%H:%M")
        if p is not None:
            row["peak_min"] = round(p["t_min"], 1)
            row["peak_adj_m"] = round(p["adj"], 2)
    rows.append(row)

out = pd.DataFrame(rows)
out.to_csv(os.path.join(HERE, "tohoku_comparison.csv"), index=False)
print(out.to_string(index=False))
