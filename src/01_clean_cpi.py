"""
Step 3a - Clean the CPI data (our TARGET).

What this script does, in simple words:
  1. Read the raw CPI file we downloaded (data/raw is never changed).
  2. Keep only division '01' = Food & Beverages.
  3. Rename the columns to food_yoy (our target) and food_mom.
  4. Keep only the study period Apr 2017 - Aug 2026 (113 months).
  5. Check: no missing values, no duplicate months, no skipped months.
  6. Save the result to data/clean/cpi_monthly.csv.
"""
from pathlib import Path

import pandas as pd

# ---- Settings ---------------------------------------------------------------
# Folder of the project (one level above this src/ folder).
PROJECT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT / "data" / "raw" / "cpi_2d_inflation_2026-10-06.parquet"
OUT_FILE = PROJECT / "data" / "clean" / "cpi_monthly.csv"

START, END = "2017-04", "2026-08"   # study period (first and last month)
EXPECTED_ROWS = 113                 # Apr 2017 - Aug 2026

# ---- 1. Read the raw file ---------------------------------------------------
raw = pd.read_parquet(RAW_FILE)
print(f"Read {RAW_FILE.name}: {raw.shape[0]} rows x {raw.shape[1]} columns")

# ---- 2. Keep only Food & Beverages ------------------------------------------
# The division code is text ('01'), not the number 1, so we compare with a string.
food = raw[raw["division"] == "01"].copy()
assert len(food) > 0, "No rows found for division '01'"
print(f"Division '01' (Food & Beverages): {len(food)} rows")

# ---- 3. Sort, rename, drop the division column ------------------------------
food = food.sort_values("date")
food = food.rename(columns={"inflation_yoy": "food_yoy", "inflation_mom": "food_mom"})
food = food.drop(columns="division")

# Turn each date (e.g. 2017-04-01) into a month label (e.g. 2017-04).
food["month"] = food["date"].dt.to_period("M")
food = food[["month", "food_yoy", "food_mom"]]

# ---- 4. Keep only the study period ------------------------------------------
study = food[(food["month"] >= pd.Period(START, "M")) & (food["month"] <= pd.Period(END, "M"))]
study = study.reset_index(drop=True)

# ---- 5. Checks ----------------------------------------------------------------
print("\nChecks for the study period", START, "to", END)

# 5a. Number of rows
print(f"  Rows: {len(study)} (expected {EXPECTED_ROWS})")
assert len(study) == EXPECTED_ROWS, f"Expected {EXPECTED_ROWS} rows, got {len(study)}"

# 5b. Missing values
missing = study.isna().sum()
print(f"  Missing values: food_yoy={missing['food_yoy']}, food_mom={missing['food_mom']}")
assert missing.sum() == 0, "There are missing values in the study period"

# 5c. Duplicate months (the same month appearing twice)
n_dup = study["month"].duplicated().sum()
print(f"  Duplicate months: {n_dup}")
assert n_dup == 0, "Some months appear more than once"

# 5d. Skipped months (a month that should be there but is not)
all_months = pd.period_range(START, END, freq="M")
skipped = sorted(set(all_months) - set(study["month"]))
print(f"  Skipped months: {len(skipped)} {[str(m) for m in skipped]}")
assert len(skipped) == 0, "Some months are missing from the data"

# 5e. First and last month
print(f"  First month: {study['month'].iloc[0]}, last month: {study['month'].iloc[-1]}")
assert str(study["month"].iloc[0]) == START and str(study["month"].iloc[-1]) == END

# 5f. Spot checks: a few known values (from CLAUDE.md), allowed difference 0.0001
TOL = 0.0001
by_month = study.set_index(study["month"].astype(str))
spot_checks = [("2017-04", "food_yoy", 3.7), ("2017-04", "food_mom", 0.1),
               ("2026-08", "food_yoy", 1.9), ("2026-08", "food_mom", 0.2)]
for month, col, expected in spot_checks:
    got = by_month.loc[month, col]
    print(f"  Spot check {month} {col}: {got} (expected {expected})")
    assert abs(got - expected) < TOL, f"{month} {col} is {got}, expected {expected}"
mean_yoy = study["food_yoy"].mean()
print(f"  Spot check mean food_yoy: {mean_yoy:.6f} (expected 2.651327)")
assert abs(mean_yoy - 2.651327) < TOL, f"mean food_yoy is {mean_yoy}, expected 2.651327"

# ---- 6. Save ------------------------------------------------------------------
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
study.to_csv(OUT_FILE, index=False)
print(f"\nAll checks passed. Saved {study.shape[0]} rows x {study.shape[1]} columns "
      f"to {OUT_FILE.relative_to(PROJECT)}")
print("\nFirst 3 rows:\n", study.head(3).to_string(index=False))
print("\nLast 3 rows:\n", study.tail(3).to_string(index=False))
print("\nSummary of food_yoy (%):\n", study["food_yoy"].describe().round(3).to_string())
