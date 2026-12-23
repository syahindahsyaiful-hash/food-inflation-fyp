"""
Step 3e - Clean the Producer Price Index (PPI): prices received by Malaysian producers.

What this script does, in simple words:
  1. Read the raw PPI file (data/raw is never changed). It holds three kinds of numbers:
     'abs' (the index level itself), 'growth_yoy' and 'growth_mom' (ready-made % changes).
     We keep only 'abs' and calculate the 12-month change ourselves, in the same way as
     for FAO, so all our % changes are made by one clear rule.
  2. Keep 4 divisions and give them short names:
       01 -> ppi_crop_animal      (crop and animal production)
       03 -> ppi_fishing          (fishing and aquaculture)
       10 -> ppi_food_mfg         (food manufacturing)
       19 -> ppi_refined_petrol   (refined petroleum products)
  3. 12-month % change (_12m) on the FULL history from Jan 2015, then cut to the study
     period, so Apr 2017 can use Apr 2016 and no study month is lost.
  4. Keep only Apr 2017 - Aug 2026 (113 months), check, save to data/clean/ppi_monthly.csv.
"""
from pathlib import Path

import pandas as pd

# ---- Settings ---------------------------------------------------------------
PROJECT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT / "data" / "raw" / "ppi_2d_2026-10-06.parquet"
OUT_FILE = PROJECT / "data" / "clean" / "ppi_monthly.csv"

START, END = "2017-04", "2026-08"   # study period (first and last month)
EXPECTED_ROWS = 113
# Division codes are text ('01'), not numbers.
NEW_NAMES = {"01": "ppi_crop_animal", "03": "ppi_fishing",
             "10": "ppi_food_mfg", "19": "ppi_refined_petrol"}

# ---- 1. Read the raw file and keep series 'abs' ---------------------------------
raw = pd.read_parquet(RAW_FILE)
print(f"Read {RAW_FILE.name}: {raw.shape[0]} rows x {raw.shape[1]} columns, "
      f"series {sorted(raw['series'].unique())}")
abs_rows = raw[raw["series"] == "abs"]
print(f"Series 'abs': {len(abs_rows)} rows")

# ---- 2. Keep the 4 divisions, one column each ---------------------------------
ppi = abs_rows[abs_rows["division"].isin(list(NEW_NAMES))].copy()
ppi["month"] = ppi["date"].dt.to_period("M")
assert ppi.duplicated(["month", "division"]).sum() == 0, "A division appears twice in one month"
# pivot: one row per month, one column per division
ppi = ppi.pivot(index="month", columns="division", values="index")
ppi = ppi[list(NEW_NAMES)].rename(columns=NEW_NAMES).sort_index()
ppi.columns.name = None
print(f"Monthly PPI for 4 divisions: {len(ppi)} months, {ppi.index.min()} to {ppi.index.max()}")

# The 12-month change compares a row with the row 12 places earlier, so the full
# history must have no gaps for that to mean "one year earlier".
full_range = pd.period_range(ppi.index.min(), ppi.index.max(), freq="M")
assert len(ppi) == len(full_range), "The full history has skipped months"
assert ppi.isna().sum().sum() == 0, "Some PPI values are missing in the full history"

# ---- 3. 12-month % change on the FULL history ---------------------------------
for col in NEW_NAMES.values():
    ppi[f"{col}_12m"] = ppi[col].pct_change(periods=12) * 100

# ---- 4. Keep only the study period ------------------------------------------
study = ppi.loc[pd.Period(START, "M"):pd.Period(END, "M")].reset_index()

# ---- 5. Checks ----------------------------------------------------------------
print("\nChecks for the study period", START, "to", END)
print(f"  Shape: {study.shape[0]} rows x {study.shape[1] - 1} columns + month (expected 113 x 8)")
assert study.shape == (EXPECTED_ROWS, 9), f"Expected 113 x 8 (+ month), got {study.shape}"

n_missing = int(study.isna().sum().sum())
n_dup = study["month"].duplicated().sum()
skipped = sorted(set(pd.period_range(START, END, freq="M")) - set(study["month"]))
print(f"  Missing values: {n_missing}, duplicate months: {n_dup}, skipped months: {len(skipped)}")
assert n_missing == 0 and n_dup == 0 and len(skipped) == 0
assert str(study["month"].iloc[0]) == START and str(study["month"].iloc[-1]) == END

# ---- 6. Save ------------------------------------------------------------------
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
study.to_csv(OUT_FILE, index=False)
print(f"\nAll checks passed. Saved {study.shape[0]} rows x {study.shape[1]} columns "
      f"(month + 8) to {OUT_FILE.relative_to(PROJECT)}")
