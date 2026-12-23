"""
Step D2d - Weekly fuel prices for the dashboard's fuel chart (dashboard only, never a model input).

What this script does, in simple words:
  1. Read the raw fuel file (data/raw is never changed) and keep the price levels (series_type == 'level').
  2. Keep the weekly prices in RM per litre of RON95 (the column used in this project), the two RON95 columns
     that start on 30 Sep 2025 (BUDI 95 and SKPS), and diesel with its column that starts on 10 Jun 2024
     (see docs/data_notes.md).
  3. Keep weeks from Apr 2017 up to the end of Aug 2026 (the same end as the model data).
  4. Save data/clean/fuel_weekly_dashboard.csv.
"""
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT / "data" / "raw" / "fuelprice_2026-10-06.parquet"
OUT_FILE = PROJECT / "data" / "clean" / "fuel_weekly_dashboard.csv"
COLUMNS = ["ron95", "ron95_budi95", "ron95_skps", "diesel", "diesel_skds"]
START, END = "2017-03-01", "2026-08-31"

raw = pd.read_parquet(RAW_FILE)
weekly = raw[raw["series_type"] == "level"][["date"] + COLUMNS].copy()
weekly["date"] = pd.to_datetime(weekly["date"])
weekly = weekly[(weekly["date"] >= START) & (weekly["date"] <= END)].sort_values("date").reset_index(drop=True)

# Checks: no duplicate weeks, main columns complete, the split dates as described in docs/data_notes.md
assert weekly["date"].duplicated().sum() == 0
assert weekly[["ron95", "diesel"]].isna().sum().sum() == 0
first = {c: weekly.loc[weekly[c].notna(), "date"].min() for c in ["ron95_budi95", "ron95_skps", "diesel_skds"]}
assert first["ron95_budi95"] == first["ron95_skps"] == pd.Timestamp("2025-09-30")
assert first["diesel_skds"] == pd.Timestamp("2024-06-10")

weekly["date"] = weekly["date"].dt.strftime("%Y-%m-%d")
weekly.to_csv(OUT_FILE, index=False)
print(f"Saved {OUT_FILE.relative_to(PROJECT)}: {len(weekly)} weeks, {weekly['date'].iloc[0]} to {weekly['date'].iloc[-1]}")
print("First week of the new columns:", {k: f"{v:%Y-%m-%d}" for k, v in first.items()})
