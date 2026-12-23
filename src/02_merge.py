"""
Step 4 - Merge all cleaned sources into ONE monthly table.

What this script does, in simple words:
  1. Read the 5 cleaned files from data/clean (made by the 01_clean_*.py scripts).
  2. Check that every file has exactly the same 113 months (Apr 2017 - Aug 2026).
  3. Put them side by side, matched by month:
       CPI (2) + fuel (15) + USD (5) + FAO (12) + PPI (8) = 42 columns.
  4. Check: 113 rows x 42 columns, 0 missing values, no skipped months, no column twice.
  5. Save to data/clean/merged_all_monthly.csv.
"""
from pathlib import Path

import pandas as pd

# ---- Settings ---------------------------------------------------------------
PROJECT = Path(__file__).resolve().parents[1]
CLEAN = PROJECT / "data" / "clean"
OUT_FILE = CLEAN / "merged_all_monthly.csv"

START, END = "2017-04", "2026-08"   # study period (first and last month)
EXPECTED_ROWS = 113
# Each cleaned file and how many columns (besides month) it should have.
SOURCES = {"cpi_monthly.csv": 2, "fuel_monthly.csv": 15, "usd_monthly.csv": 5,
           "fao_monthly.csv": 12, "ppi_monthly.csv": 8}
EXPECTED_COLS = sum(SOURCES.values())   # 42

study_months = [str(m) for m in pd.period_range(START, END, freq="M")]

# ---- 1 + 2. Read each file and check its months --------------------------------
tables = []
for name, n_cols in SOURCES.items():
    t = pd.read_csv(CLEAN / name, dtype={"month": str}).set_index("month")
    print(f"Read {name}: {t.shape[0]} rows x {t.shape[1]} columns")
    assert t.shape == (EXPECTED_ROWS, n_cols), f"{name}: expected 113 x {n_cols}, got {t.shape}"
    assert list(t.index) == study_months, f"{name} does not have exactly the months {START}-{END}"
    tables.append(t)

# ---- 3. Put the tables side by side (matched by month) -------------------------
# join="inner" keeps only months found in every table. Because we checked above that
# all tables have the same 113 months, no month can be lost or added here.
merged = pd.concat(tables, axis=1, join="inner").reset_index()

# ---- 4. Checks ----------------------------------------------------------------
print("\nChecks for the merged table")
print(f"  Shape: {merged.shape[0]} rows x {merged.shape[1] - 1} columns + month (expected 113 x 42)")
assert merged.shape == (EXPECTED_ROWS, EXPECTED_COLS + 1), f"Got {merged.shape}"

n_twice = merged.columns.duplicated().sum()
print(f"  Columns that appear twice: {n_twice}")
assert n_twice == 0, "A column name appears in two source files"

n_missing = int(merged.isna().sum().sum())
print(f"  Missing values: {n_missing}")
assert n_missing == 0, "There are missing values"

skipped = sorted(set(study_months) - set(merged["month"]))
print(f"  First month: {merged['month'].iloc[0]}, last month: {merged['month'].iloc[-1]}, "
      f"skipped months: {len(skipped)}")
assert merged["month"].iloc[0] == START and merged["month"].iloc[-1] == END and not skipped

assert list(merged.columns[1:3]) == ["food_yoy", "food_mom"], "The target should come first"

# ---- 5. Save ------------------------------------------------------------------
merged.to_csv(OUT_FILE, index=False)
print(f"\nAll checks passed. Saved {merged.shape[0]} rows x {merged.shape[1]} columns "
      f"(month + 42) to {OUT_FILE.relative_to(PROJECT)}")
